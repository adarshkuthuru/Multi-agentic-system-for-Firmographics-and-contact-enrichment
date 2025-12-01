"""Cloud Function endpoints for SOS browser automation tools.

This module provides HTTP endpoints for Vertex AI Agent Builder integration.
Each function can be deployed as a separate Cloud Function.
"""

import functions_framework
import json
import logging
import asyncio
from typing import Dict, Any

# Import browser tools
import sys
import os

# Add parent directory to path to import utils
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../"))

from utils.browser_tools.sos_browser_tools import (
    sos_navigate_to_search_page,
    sos_search_business,
    sos_get_business_summary,
    sos_view_filings,
    sos_extract_pdf_content,
)

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


def _run_async(coro):
    """Helper to run async functions."""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    return loop.run_until_complete(coro)


@functions_framework.http
def navigate_to_search_page(request):
    """Cloud Function: Navigate to SOS search page."""
    try:
        result = _run_async(sos_navigate_to_search_page())
        return json.dumps(result), 200, {"Content-Type": "application/json"}
    except Exception as e:
        logger.error(f"Error in navigate_to_search_page: {e}", exc_info=True)
        return json.dumps({"status": "error", "error_message": str(e)}), 500, {"Content-Type": "application/json"}


@functions_framework.http
def search_business(request):
    """Cloud Function: Search for business on SOS website."""
    try:
        data = request.get_json(silent=True) or {}
        business_name = data.get("business_name", "")
        business_address = data.get("business_address")

        if not business_name:
            return json.dumps({
                "status": "error",
                "error_message": "business_name is required"
            }), 400, {"Content-Type": "application/json"}

        result = _run_async(sos_search_business(business_name, business_address))
        return json.dumps(result), 200, {"Content-Type": "application/json"}
    except Exception as e:
        logger.error(f"Error in search_business: {e}", exc_info=True)
        return json.dumps({"status": "error", "error_message": str(e)}), 500, {"Content-Type": "application/json"}


@functions_framework.http
def get_business_summary(request):
    """Cloud Function: Get Business Entity Summary."""
    try:
        data = request.get_json(silent=True) or {}
        business_url = data.get("business_url", "")

        if not business_url:
            return json.dumps({
                "status": "error",
                "error_message": "business_url is required"
            }), 400, {"Content-Type": "application/json"}

        result = _run_async(sos_get_business_summary(business_url))
        return json.dumps(result), 200, {"Content-Type": "application/json"}
    except Exception as e:
        logger.error(f"Error in get_business_summary: {e}", exc_info=True)
        return json.dumps({"status": "error", "error_message": str(e)}), 500, {"Content-Type": "application/json"}


@functions_framework.http
def view_filings(request):
    """Cloud Function: View filings for a business."""
    try:
        data = request.get_json(silent=True) or {}
        business_url = data.get("business_url", "")

        if not business_url:
            return json.dumps({
                "status": "error",
                "error_message": "business_url is required"
            }), 400, {"Content-Type": "application/json"}

        result = _run_async(sos_view_filings(business_url))
        return json.dumps(result), 200, {"Content-Type": "application/json"}
    except Exception as e:
        logger.error(f"Error in view_filings: {e}", exc_info=True)
        return json.dumps({"status": "error", "error_message": str(e)}), 500, {"Content-Type": "application/json"}


@functions_framework.http
def extract_pdf_content(request):
    """Cloud Function: Extract content from PDF filing."""
    try:
        data = request.get_json(silent=True) or {}
        pdf_url = data.get("pdf_url", "")
        business_address = data.get("business_address")

        if not pdf_url:
            return json.dumps({
                "status": "error",
                "error_message": "pdf_url is required"
            }), 400, {"Content-Type": "application/json"}

        result = _run_async(sos_extract_pdf_content(pdf_url, business_address))
        return json.dumps(result), 200, {"Content-Type": "application/json"}
    except Exception as e:
        logger.error(f"Error in extract_pdf_content: {e}", exc_info=True)
        return json.dumps({"status": "error", "error_message": str(e)}), 500, {"Content-Type": "application/json"}

