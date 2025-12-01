"""PDF content extraction utilities for SOS filings.

This module provides functions to extract text and structured data from PDF files.
"""

import logging
import tempfile
from typing import Dict, Any, Optional
import requests
try:
    import fitz  # PyMuPDF (fitz is the module name)
except ImportError:
    try:
        from pymupdf import fitz
    except ImportError:
        fitz = None  # Will handle gracefully

logger = logging.getLogger(__name__)


def extract_pdf_text(pdf_url: str) -> Dict[str, Any]:
    """Extract text content from a PDF file.

    Args:
        pdf_url: URL or file path to the PDF file.

    Returns:
        Dictionary containing extracted text and metadata.
    """
    try:
        # Download PDF if it's a URL
        if pdf_url.startswith("http"):
            response = requests.get(pdf_url, timeout=30)
            response.raise_for_status()
            pdf_data = response.content
        else:
            # Assume it's a file path
            with open(pdf_url, "rb") as f:
                pdf_data = f.read()

        # Extract text using PyMuPDF
        if fitz is None:
            return {
                "status": "error",
                "error_message": "PyMuPDF (fitz) is not installed",
                "text": "",
            }
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
            tmp_file.write(pdf_data)
            tmp_path = tmp_file.name

        try:
            doc = fitz.open(tmp_path)
            text_content = ""
            page_count = len(doc)

            for page_num in range(page_count):
                page = doc[page_num]
                text_content += f"\n--- Page {page_num + 1} ---\n"
                text_content += page.get_text()

            doc.close()

            return {
                "status": "success",
                "text": text_content,
                "page_count": page_count,
                "metadata": {
                    "url": pdf_url if pdf_url.startswith("http") else None,
                },
            }
        finally:
            # Clean up temporary file
            import os
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

    except Exception as e:
        logger.error(f"Error extracting PDF text: {e}", exc_info=True)
        return {
            "status": "error",
            "error_message": str(e),
            "text": "",
        }


def extract_addresses_from_text(text: str) -> list[str]:
    """Extract potential addresses from text using pattern matching.

    Args:
        text: Text content to search for addresses.

    Returns:
        List of potential address strings.
    """
    import re

    # Pattern for US addresses (street number, street name, city, state, zip)
    address_pattern = r"\d+\s+[A-Za-z0-9\s,]+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Drive|Dr|Lane|Ln|Court|Ct|Place|Pl|Way|Circle|Cir)[,\s]+[A-Za-z\s]+,\s*[A-Z]{2}\s+\d{5}(?:-\d{4})?"

    addresses = re.findall(address_pattern, text, re.IGNORECASE)
    return [addr.strip() for addr in addresses if len(addr.strip()) > 10]


def extract_officer_names_from_text(text: str) -> list[Dict[str, str]]:
    """Extract officer names and titles from text.

    Args:
        text: Text content to search for officer information.

    Returns:
        List of dictionaries with 'name' and 'title' keys.
    """
    import re

    officers = []
    # Pattern for common officer titles
    title_patterns = [
        r"(President|CEO|Chief Executive Officer|Treasurer|Secretary|Director|Manager|Owner)",
    ]

    # Look for lines that might contain officer information
    lines = text.split("\n")
    for i, line in enumerate(lines):
        for pattern in title_patterns:
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                # Try to extract name from nearby lines
                name = None
                for j in range(max(0, i - 2), min(len(lines), i + 2)):
                    name_line = lines[j].strip()
                    # Simple heuristic: names are usually 2-4 words
                    words = name_line.split()
                    if 2 <= len(words) <= 4 and name_line[0].isupper():
                        name = name_line
                        break

                if name:
                    officers.append({
                        "name": name,
                        "title": match.group(1),
                    })

    return officers

