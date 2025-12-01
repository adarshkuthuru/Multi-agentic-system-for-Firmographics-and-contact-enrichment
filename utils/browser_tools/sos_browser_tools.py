"""Browser automation tools for MA Secretary of State website.

This module provides Playwright-based functions to navigate, search, and extract
data from the Massachusetts Secretary of State business entity search website.
"""

import logging
import asyncio
from typing import Dict, Any, List, Optional
from playwright.async_api import async_playwright, Browser, Page, TimeoutError as PlaywrightTimeoutError
# Import jaro-winkler similarity metric
try:
    from jaro_winkler import jaro_winkler_metric
except ImportError:
    try:
        from jaro import jaro_winkler_metric
    except ImportError:
        # Fallback: use simple string similarity if jaro-winkler not available
        def jaro_winkler_metric(s1: str, s2: str) -> float:
            """Simple fallback similarity metric."""
            if not s1 or not s2:
                return 0.0
            s1_lower = s1.lower()
            s2_lower = s2.lower()
            if s1_lower == s2_lower:
                return 1.0
            # Simple word overlap
            words1 = set(s1_lower.split())
            words2 = set(s2_lower.split())
            if not words1 or not words2:
                return 0.0
            intersection = words1.intersection(words2)
            union = words1.union(words2)
            return len(intersection) / len(union) if union else 0.0

from utils.browser_tools.pdf_extractor import (
    extract_pdf_text,
    extract_addresses_from_text,
    extract_officer_names_from_text,
)

logger = logging.getLogger(__name__)

# MA SOS website URLs
SOS_SEARCH_URL = "https://corp.sec.state.ma.us/corpweb/CorpSearch/CorpSearch.aspx"
SOS_BASE_URL = "https://corp.sec.state.ma.us"


async def _get_browser_page():
    # Returns: Tuple of (browser, page) instances
    """Create a new browser instance and page.

    Returns:
        Tuple of (browser, page) instances.
    """
    playwright = await async_playwright().start()
    browser = await playwright.chromium.launch(headless=True)
    page = await browser.new_page()
    # Set reasonable timeout
    page.set_default_timeout(30000)  # 30 seconds
    return browser, page  # type: ignore


async def sos_navigate_to_search_page() -> Dict[str, Any]:
    """Navigate to the MA SOS search page and return page structure.

    Returns:
        Dictionary containing page structure and form element information.
    """
    browser = None
    try:
        browser, page = await _get_browser_page()
        await page.goto(SOS_SEARCH_URL, wait_until="networkidle")

        # Extract form elements
        form_elements = {
            "search_field": await page.locator('input[name*="SearchText"], input[id*="SearchText"]').first.is_visible(),
            "entity_name_radio": await page.locator('input[type="radio"][value*="EntityName"], input[type="radio"][id*="EntityName"]').first.is_visible(),
            "search_button": await page.locator('input[type="submit"][value*="Search"], button:has-text("Search")').first.is_visible(),
        }

        page_title = await page.title()
        url = page.url

        await browser.close()

        return {
            "status": "success",
            "page_title": page_title,
            "url": url,
            "form_elements": form_elements,
            "message": "Successfully navigated to MA SOS search page",
        }
    except Exception as e:
        logger.error(f"Error navigating to SOS search page: {e}", exc_info=True)
        if browser:
            await browser.close()
        return {
            "status": "error",
            "error_message": str(e),
        }


async def sos_search_business(
    business_name: str,
    business_address: Optional[str] = None,
) -> Dict[str, Any]:
    """Search for a business on the MA SOS website.

    Args:
        business_name: Name of the business to search for.
        business_address: Optional address to match against results.

    Returns:
        Dictionary containing search results with entity information.
    """
    browser = None
    try:
        browser, page = await _get_browser_page()
        await page.goto(SOS_SEARCH_URL, wait_until="networkidle")

        # Select Entity Name radio button (usually selected by default)
        try:
            entity_radio = page.locator('input[type="radio"][value*="EntityName"], input[type="radio"][id*="EntityName"]').first
            if await entity_radio.is_visible():
                await entity_radio.click()
        except Exception:
            # Radio button might already be selected or not needed
            pass

        # Fill in search field
        search_field = page.locator('input[name*="SearchText"], input[id*="SearchText"]').first
        await search_field.fill(business_name)

        # Click search button
        search_button = page.locator('input[type="submit"][value*="Search"], button:has-text("Search")').first
        await search_button.click()

        # Wait for results
        await page.wait_for_load_state("networkidle", timeout=30000)

        # Extract search results
        results = []
        result_rows = page.locator('table tr, .result-row, [class*="result"]')

        result_count = await result_rows.count()
        logger.info(f"Found {result_count} potential result rows")

        for i in range(min(result_count, 20)):  # Limit to first 20 results
            try:
                row = result_rows.nth(i)
                if not await row.is_visible():
                    continue

                # Try to extract entity information
                row_text = await row.inner_text()
                if not row_text or len(row_text.strip()) < 5:
                    continue

                # Look for links (business names are usually links)
                links = row.locator("a")
                link_count = await links.count()

                entity_info = {
                    "row_index": i,
                    "text": row_text[:500],  # Limit text length
                }

                # Extract link if available
                if link_count > 0:
                    first_link = links.first
                    link_text = await first_link.inner_text()
                    link_href = await first_link.get_attribute("href")

                    entity_info["name"] = link_text.strip()
                    if link_href:
                        if link_href.startswith("/"):
                            entity_info["url"] = SOS_BASE_URL + link_href
                        else:
                            entity_info["url"] = link_href

                # Try to extract address from row text
                if business_address:
                    # Simple address matching in row text
                    address_match_score = jaro_winkler_metric(
                        business_address.lower(),
                        row_text.lower()
                    )
                    entity_info["address_match_score"] = address_match_score

                results.append(entity_info)

            except Exception as e:
                logger.warning(f"Error extracting result row {i}: {e}")
                continue

        await browser.close()

        return {
            "status": "success",
            "business_name": business_name,
            "results": results,
            "result_count": len(results),
            "message": f"Found {len(results)} potential matches",
        }

    except PlaywrightTimeoutError as e:
        logger.error(f"Timeout searching for business: {e}")
        if browser:
            await browser.close()
        return {
            "status": "error",
            "error_message": f"Timeout waiting for search results: {str(e)}",
        }
    except Exception as e:
        logger.error(f"Error searching for business: {e}", exc_info=True)
        if browser:
            await browser.close()
        return {
            "status": "error",
            "error_message": str(e),
        }


async def sos_get_business_summary(business_url: str) -> Dict[str, Any]:
    """Extract Business Entity Summary page content.

    Args:
        business_url: URL to the Business Entity Summary page.

    Returns:
        Dictionary containing entity details, addresses, and registered agent info.
    """
    browser = None
    try:
        browser, page = await _get_browser_page()
        await page.goto(business_url, wait_until="networkidle")

        # Scroll down to load all content
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await asyncio.sleep(1)  # Wait for any lazy-loaded content

        # Extract page content
        page_text = await page.inner_text("body")
        page_html = await page.content()

        # Try to extract structured information
        entity_details = {}

        # Extract entity ID
        id_elements = page.locator('text=/Entity ID|ID Number|File Number/i')
        if await id_elements.count() > 0:
            id_text = await id_elements.first.inner_text()
            entity_details["entity_id"] = id_text

        # Extract organization date
        org_date_elements = page.locator('text=/Organization Date|Date of Organization/i')
        if await org_date_elements.count() > 0:
            org_date_text = await org_date_elements.first.inner_text()
            entity_details["organization_date"] = org_date_text

        # Extract principal office address
        principal_address = None
        address_elements = page.locator('text=/Principal Office|Principal Address/i')
        if await address_elements.count() > 0:
            # Try to get address from nearby elements
            address_section = address_elements.first.locator("..")
            principal_address = await address_section.inner_text()

        # Extract registered agent information
        registered_agent = None
        agent_elements = page.locator('text=/Registered Agent|Agent Name/i')
        if await agent_elements.count() > 0:
            agent_section = agent_elements.first.locator("..")
            registered_agent = await agent_section.inner_text()

        await browser.close()

        return {
            "status": "success",
            "url": business_url,
            "entity_details": entity_details,
            "principal_address": principal_address,
            "registered_agent": registered_agent,
            "page_text": page_text[:5000],  # Limit text length
        }

    except Exception as e:
        logger.error(f"Error getting business summary: {e}", exc_info=True)
        if browser:
            await browser.close()
        return {
            "status": "error",
            "error_message": str(e),
        }


async def sos_view_filings(business_url: str) -> Dict[str, Any]:
    """Get list of filings for a business entity.

    Args:
        business_url: URL to the Business Entity Summary page.

    Returns:
        Dictionary containing list of filings with dates and filing numbers.
    """
    browser = None
    try:
        browser, page = await _get_browser_page()
        await page.goto(business_url, wait_until="networkidle")

        # Scroll down to find "View filings" button
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await asyncio.sleep(1)

        # Look for "View filings" button
        filings_button = page.locator('button:has-text("View filings"), a:has-text("View filings"), input[value*="View filings"]').first

        if await filings_button.is_visible():
            await filings_button.click()
            await page.wait_for_load_state("networkidle", timeout=30000)
        else:
            # Try alternative selectors
            filings_button = page.locator('text=/View.*filings|Filings/i').first
            if await filings_button.is_visible():
                await filings_button.click()
                await page.wait_for_load_state("networkidle", timeout=30000)

        # Extract filings list
        filings = []
        filing_rows = page.locator('table tr, .filing-row, [class*="filing"]')

        filing_count = await filing_rows.count()
        logger.info(f"Found {filing_count} filing rows")

        for i in range(filing_count):
            try:
                row = filing_rows.nth(i)
                if not await row.is_visible():
                    continue

                row_text = await row.inner_text()

                # Look for PDF links
                pdf_links = row.locator('a[href*=".pdf"], a[href*="PDF"]')
                pdf_count = await pdf_links.count()

                filing_info = {
                    "row_index": i,
                    "text": row_text[:500],
                }

                # Extract PDF URLs
                pdf_urls = []
                for j in range(pdf_count):
                    pdf_link = pdf_links.nth(j)
                    pdf_href = await pdf_link.get_attribute("href")
                    if pdf_href:
                        if pdf_href.startswith("/"):
                            pdf_urls.append(SOS_BASE_URL + pdf_href)
                        else:
                            pdf_urls.append(pdf_href)

                filing_info["pdf_urls"] = pdf_urls

                # Try to extract filing date/year
                import re
                date_match = re.search(r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})', row_text)
                if date_match:
                    filing_info["filing_date"] = date_match.group(1)

                year_match = re.search(r'(19|20)\d{2}', row_text)
                if year_match:
                    filing_info["filing_year"] = year_match.group(0)

                filings.append(filing_info)

            except Exception as e:
                logger.warning(f"Error extracting filing row {i}: {e}")
                continue

        await browser.close()

        return {
            "status": "success",
            "filings": filings,
            "filing_count": len(filings),
        }

    except Exception as e:
        logger.error(f"Error viewing filings: {e}", exc_info=True)
        if browser:
            await browser.close()
        return {
            "status": "error",
            "error_message": str(e),
        }


async def sos_extract_pdf_content(
    pdf_url: str,
    business_address: Optional[str] = None,
) -> Dict[str, Any]:
    """Extract content from a PDF filing and check for address match.

    Args:
        pdf_url: URL to the PDF file.
        business_address: Optional address to match against PDF content.

    Returns:
        Dictionary containing extracted PDF data and address match information.
    """
    try:
        # Extract text from PDF
        pdf_data = extract_pdf_text(pdf_url)

        if pdf_data["status"] != "success":
            return pdf_data

        text = pdf_data["text"]
        addresses = extract_addresses_from_text(text)
        officers = extract_officer_names_from_text(text)

        # Check address match if provided
        address_match = None
        if business_address:
            best_match_score = 0.0
            best_match_address = None

            for addr in addresses:
                score = jaro_winkler_metric(
                    business_address.lower(),
                    addr.lower()
                )
                if score > best_match_score:
                    best_match_score = score
                    best_match_address = addr

            # Consider it a match if score > 0.85
            if best_match_score > 0.85:
                address_match = {
                    "matched": True,
                    "score": best_match_score,
                    "matched_address": best_match_address,
                    "provided_address": business_address,
                }
            else:
                address_match = {
                    "matched": False,
                    "best_score": best_match_score,
                    "best_match": best_match_address,
                    "provided_address": business_address,
                }

        return {
            "status": "success",
            "pdf_url": pdf_url,
            "text": text[:10000],  # Limit text length
            "addresses": addresses,
            "officers": officers,
            "address_match": address_match,
        }

    except Exception as e:
        logger.error(f"Error extracting PDF content: {e}", exc_info=True)
        return {
            "status": "error",
            "error_message": str(e),
        }


def sos_match_address(
    provided_address: str,
    extracted_addresses: List[str],
    threshold: float = 0.85,
) -> Dict[str, Any]:
    """Match provided address against extracted addresses using Jaro-Winkler similarity.

    Args:
        provided_address: Address provided by user.
        extracted_addresses: List of addresses extracted from documents.
        threshold: Minimum similarity score to consider a match (default: 0.85).

    Returns:
        Dictionary containing match results and confidence score.
    """
    if not extracted_addresses:
        return {
            "matched": False,
            "confidence": 0.0,
            "message": "No addresses found to match against",
        }

    best_match_score = 0.0
    best_match_address = None

    for addr in extracted_addresses:
        score = jaro_winkler_metric(
            provided_address.lower(),
            addr.lower()
        )
        if score > best_match_score:
            best_match_score = score
            best_match_address = addr

    matched = best_match_score >= threshold

    return {
        "matched": matched,
        "confidence": best_match_score,
        "best_match": best_match_address,
        "provided_address": provided_address,
        "threshold": threshold,
    }

