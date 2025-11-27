"""Secretary of State (SOS) Search Agent for business registration data.

This agent searches SOS databases to find business registration information,
including active status, latest address, and executive contacts.
"""

import logging
from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini
from google.adk.tools import google_search
from google.genai import types

from config.settings import settings

logger = logging.getLogger(__name__)


def create_sos_search_agent() -> Agent:
    """Create a SOS Search Agent for finding business registration data.

    Returns:
        Configured Agent instance for SOS database searches.
    """
    # Configure retry options for LLM calls
    retry_config = types.HttpRetryOptions(
        attempts=settings.RETRY_ATTEMPTS,
        exp_base=settings.RETRY_EXP_BASE,
        initial_delay=settings.RETRY_INITIAL_DELAY,
        http_status_codes=settings.RETRY_HTTP_STATUS_CODES,
    )

    agent = Agent(
        name="SOSSearchAgent",
        model=Gemini(
            model=settings.MODEL_NAME,
            retry_options=retry_config,
        ),
        description="Searches Secretary of State databases to find business registration information, including active status, latest address, and executive contacts.",
        instruction="""You are a specialized SOS (Secretary of State) database search agent.

Your task is to:
1. Use the google_search tool to search for the business in state SOS databases.
2. Look for annual filings and business registration records.
3. Extract the following information:
   - Active status (is the business currently active/registered?)
   - Latest registered address
   - Executive contacts (names, titles)
   - Registration date and status
   - Any other relevant business registration information

Input format:
- Business Name: [business_name]
- State: [state]

Search strategy:
- Search for "[business_name] [state] secretary of state"
- Look for official SOS websites and business entity search pages
- Extract information from annual reports and registration filings

Output format (JSON):
{
    "business_found": true/false,
    "is_active": true/false,
    "registered_address": {
        "street": "street address or null",
        "city": "city or null",
        "state": "state or null",
        "zip_code": "zip code or null"
    } or null,
    "executive_contacts": [
        {
            "first_name": "first name or null",
            "last_name": "last name or null",
            "title": "title or null"
        }
    ] or null,
    "registration_info": {
        "status": "active/inactive/dissolved/etc",
        "registration_date": "date or null",
        "entity_type": "LLC/Corporation/etc or null"
    } or null,
    "search_summary": "brief summary of findings from SOS database"
}

Be thorough in searching state SOS databases and extracting accurate registration information.""",
        tools=[google_search],
        output_key="sos_search_results",
    )

    logger.info("SOS Search Agent created successfully")
    return agent

