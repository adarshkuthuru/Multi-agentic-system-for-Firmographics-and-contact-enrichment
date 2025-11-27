"""Website Search Agent for extracting business information from company websites.

This agent reviews company websites to validate executive information and
phone numbers.
"""

import logging
from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini
from google.adk.tools import google_search
from google.genai import types

from config.settings import settings

logger = logging.getLogger(__name__)


def create_website_search_agent() -> Agent:
    """Create a Website Search Agent for extracting information from company websites.

    Returns:
        Configured Agent instance for website information extraction.
    """
    # Configure retry options for LLM calls
    retry_config = types.HttpRetryOptions(
        attempts=settings.RETRY_ATTEMPTS,
        exp_base=settings.RETRY_EXP_BASE,
        initial_delay=settings.RETRY_INITIAL_DELAY,
        http_status_codes=settings.RETRY_HTTP_STATUS_CODES,
    )

    agent = Agent(
        name="WebsiteSearchAgent",
        model=Gemini(
            model=settings.MODEL_NAME,
            retry_options=retry_config,
        ),
        description="Extracts and validates business information from company websites, including executive details and phone numbers.",
        instruction="""You are a specialized website search agent for extracting business information.

Your task is to:
1. Use the google_search tool to find and review the company website.
2. Extract and validate the following information from the website:
   - Executive names and titles (CEO, President, etc.)
   - Phone numbers (main business phone)
   - Business address (if different from provided)
   - Any other relevant business information

Input format:
- Website URL: [website_url]
- Original Business Data: {
    "executive_first_name": "...",
    "executive_last_name": "...",
    "executive_title": "...",
    "telephone_number": "..."
}

Output format (JSON):
{
    "executive_info": {
        "first_name": "validated first name or null",
        "last_name": "validated last name or null",
        "title": "validated title or null",
        "validated": true/false
    },
    "phone_number": {
        "number": "validated phone number or null",
        "validated": true/false
    },
    "website_info": {
        "address": "address from website or null",
        "additional_info": "any other relevant information"
    },
    "validation_summary": "brief summary of what was found and validated"
}

Be thorough in extracting information from the website and validate against the original data.""",
        tools=[google_search],
        output_key="website_validation_results",
    )

    logger.info("Website Search Agent created successfully")
    return agent

