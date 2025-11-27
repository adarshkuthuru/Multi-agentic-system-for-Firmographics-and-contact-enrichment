"""Address Validation Agent for verifying business addresses.

This agent validates whether a business address is accurate based on search
results and available information.
"""

import logging
from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini
from google.genai import types

from config.settings import settings

logger = logging.getLogger(__name__)


def create_address_validation_agent() -> Agent:
    """Create an Address Validation Agent.

    Returns:
        Configured Agent instance for address validation.
    """
    # Configure retry options for LLM calls
    retry_config = types.HttpRetryOptions(
        attempts=settings.RETRY_ATTEMPTS,
        exp_base=settings.RETRY_EXP_BASE,
        initial_delay=settings.RETRY_INITIAL_DELAY,
        http_status_codes=settings.RETRY_HTTP_STATUS_CODES,
    )

    agent = Agent(
        name="AddressValidationAgent",
        model=Gemini(
            model=settings.MODEL_NAME,
            retry_options=retry_config,
        ),
        description="Validates business addresses based on search results and available information.",
        instruction="""You are a specialized address validation agent.

Your task is to:
1. Compare the provided business address with information found in search results.
2. Determine if the address is accurate and matches the business location.
3. Consider variations in address formatting (e.g., "St" vs "Street", abbreviations).

Input format:
- Original Address: [street_address, city, state, zip_code]
- Search Results: {google_search_results}

Output format (JSON):
{
    "address_accurate": true/false,
    "confidence": "high/medium/low",
    "validated_address": {
        "street": "validated street address",
        "city": "validated city",
        "state": "validated state",
        "zip_code": "validated zip code"
    } or null,
    "validation_notes": "brief explanation of validation decision"
}

Be precise in your validation and provide clear reasoning for your decision.""",
        output_key="address_validation_results",
    )

    logger.info("Address Validation Agent created successfully")
    return agent

