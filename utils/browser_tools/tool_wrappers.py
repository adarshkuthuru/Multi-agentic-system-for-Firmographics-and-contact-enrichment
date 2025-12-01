"""ADK-compatible tool wrappers for browser automation functions.

This module provides FunctionTool wrappers that can be used directly with ADK agents.
"""

import asyncio
import logging
from typing import Dict, Any, Optional
from google.adk.tools import FunctionTool

from utils.browser_tools.sos_browser_tools import (
    sos_navigate_to_search_page as _sos_navigate_to_search_page_async,
    sos_search_business as _sos_search_business_async,
    sos_get_business_summary as _sos_get_business_summary_async,
    sos_view_filings as _sos_view_filings_async,
    sos_extract_pdf_content as _sos_extract_pdf_content_async,
    sos_match_address,
)

logger = logging.getLogger(__name__)


def _run_async(coro):
    """Helper to run async functions synchronously for ADK tools."""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    return loop.run_until_complete(coro)


def sos_navigate_to_search_page_sync() -> Dict[str, Any]:
    """Synchronous wrapper for sos_navigate_to_search_page."""
    return _run_async(_sos_navigate_to_search_page_async())


def sos_search_business_sync(
    business_name: str,
    business_address: Optional[str] = None,
) -> Dict[str, Any]:
    """Synchronous wrapper for sos_search_business."""
    return _run_async(_sos_search_business_async(business_name, business_address))


def sos_get_business_summary_sync(business_url: str) -> Dict[str, Any]:
    """Synchronous wrapper for sos_get_business_summary."""
    return _run_async(_sos_get_business_summary_async(business_url))


def sos_view_filings_sync(business_url: str) -> Dict[str, Any]:
    """Synchronous wrapper for sos_view_filings."""
    return _run_async(_sos_view_filings_async(business_url))


def sos_extract_pdf_content_sync(
    pdf_url: str,
    business_address: Optional[str] = None,
) -> Dict[str, Any]:
    """Synchronous wrapper for sos_extract_pdf_content."""
    return _run_async(_sos_extract_pdf_content_async(pdf_url, business_address))


# Create wrapper functions with correct names for FunctionTool
# FunctionTool uses the function's __name__ attribute, so we need to set it before creating the tool

def sos_navigate_to_search_page(business_name: str = "", business_address: str = "") -> Dict[str, Any]:
    """Navigate to the MA Secretary of State business entity search page and return page structure information."""
    try:
        result = sos_navigate_to_search_page_sync()
        return result if result else {"status": "error", "error_message": "No response from navigation tool"}
    except Exception as e:
        logger.error(f"Error in sos_navigate_to_search_page: {e}", exc_info=True)
        return {"status": "error", "error_message": str(e)}

def sos_search_business(business_name: str, business_address: str = "") -> Dict[str, Any]:
    """Search for a business entity on the MA Secretary of State website. Returns list of matching businesses with entity information, names, IDs, and addresses. Use business_name (required) and optionally business_address for matching."""
    try:
        if not business_name:
            return {"status": "error", "error_message": "business_name is required"}
        result = sos_search_business_sync(business_name, business_address if business_address else None)
        return result if result else {"status": "error", "error_message": "No response from search tool"}
    except Exception as e:
        logger.error(f"Error in sos_search_business: {e}", exc_info=True)
        return {"status": "error", "error_message": str(e)}

def sos_get_business_summary(business_url: str) -> Dict[str, Any]:
    """Extract Business Entity Summary page content including entity details, principal office address, and registered agent information. Requires business_url from search results."""
    try:
        if not business_url:
            return {"status": "error", "error_message": "business_url is required"}
        result = sos_get_business_summary_sync(business_url)
        return result if result else {"status": "error", "error_message": "No response from summary tool"}
    except Exception as e:
        logger.error(f"Error in sos_get_business_summary: {e}", exc_info=True)
        return {"status": "error", "error_message": str(e)}

def sos_view_filings(business_url: str) -> Dict[str, Any]:
    """Get list of all filings for a business entity including filing dates, filing numbers, and PDF file URLs. Requires business_url from search results. Clicks 'View filings' button and extracts structured filing data."""
    try:
        if not business_url:
            return {"status": "error", "error_message": "business_url is required"}
        result = sos_view_filings_sync(business_url)
        return result if result else {"status": "error", "error_message": "No response from filings tool"}
    except Exception as e:
        logger.error(f"Error in sos_view_filings: {e}", exc_info=True)
        return {"status": "error", "error_message": str(e)}

def sos_extract_pdf_content(pdf_url: str, business_address: str = "") -> Dict[str, Any]:
    """Extract text content, addresses, and officer names from a PDF filing document. Optionally matches provided business_address against addresses found in the PDF. Requires pdf_url from filings list."""
    try:
        if not pdf_url:
            return {"status": "error", "error_message": "pdf_url is required"}
        result = sos_extract_pdf_content_sync(pdf_url, business_address if business_address else None)
        return result if result else {"status": "error", "error_message": "No response from PDF extraction tool"}
    except Exception as e:
        logger.error(f"Error in sos_extract_pdf_content: {e}", exc_info=True)
        return {"status": "error", "error_message": str(e)}

# Create ADK FunctionTool instances with correctly named functions
sos_navigate_tool = FunctionTool(func=sos_navigate_to_search_page)
sos_search_tool = FunctionTool(func=sos_search_business)
sos_get_summary_tool = FunctionTool(func=sos_get_business_summary)
sos_view_filings_tool = FunctionTool(func=sos_view_filings)
sos_extract_pdf_tool = FunctionTool(func=sos_extract_pdf_content)

# Export all tools
__all__ = [
    "sos_navigate_tool",
    "sos_search_tool",
    "sos_get_summary_tool",
    "sos_view_filings_tool",
    "sos_extract_pdf_tool",
]

