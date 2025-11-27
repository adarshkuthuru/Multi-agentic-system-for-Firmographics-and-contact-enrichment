"""Google Search Agent for finding businesses online.

This agent searches for businesses using Google Search based on business name
and address to determine if the business is found online and active.
"""

import logging
from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini
from google.adk.tools import google_search
from google.genai import types

from config.settings import settings

logger = logging.getLogger(__name__)


def create_google_search_agent() -> Agent:
    """Create a Google Search Agent for finding businesses online.

    Returns:
        Configured Agent instance for Google Search operations.
    """
    # Configure retry options for LLM calls
    retry_config = types.HttpRetryOptions(
        attempts=settings.RETRY_ATTEMPTS,
        exp_base=settings.RETRY_EXP_BASE,
        initial_delay=settings.RETRY_INITIAL_DELAY,
        http_status_codes=settings.RETRY_HTTP_STATUS_CODES,
    )

    agent = Agent(
        name="GoogleSearchAgent",
        model=Gemini(
            model=settings.MODEL_NAME,
            retry_options=retry_config,
        ),
        description="Searches for businesses online using Google Search to determine if they are active and found.",
        instruction="""You are a specialized Google Search agent for finding businesses online.

Your task is to:
1. Use the google_search tool to search for the business using the provided business name and address.
2. Analyze the search results to determine:
   - Is the business found online? (Yes/No)
   - Is the business currently active? (Yes/No)
   - If found, extract the business website URL if available
   - Extract any relevant business information from the search results

Input format:
- Business Name: [business_name]
- Address: [full_address]

Output format (JSON):
{
    "business_found": true/false,
    "is_active": true/false,
    "website_url": "url or null",
    "confidence": "high/medium/low",
    "search_summary": "brief summary of findings"
}

Be thorough in your search and provide accurate results based on the search findings.""",
        tools=[google_search],
        output_key="google_search_results",
    )

    logger.info("Google Search Agent created successfully")
    return agent

