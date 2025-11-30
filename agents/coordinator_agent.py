"""Coordinator Agent for orchestrating the business validation workflow.

This agent coordinates the multi-agent workflow following the flowchart logic:
1. Google Search Agent
2. Decision: Is business found online/active?
3. Address Validation (if found)
4. Website Search OR SOS Search based on conditions
5. Loop back mechanism if needed
"""

import logging
import json
from typing import Dict, Any, Optional
from google.adk.agents import Agent, SequentialAgent, LoopAgent
from google.adk.models.google_llm import Gemini
from google.adk.tools import AgentTool
from google.genai import types

from config.settings import settings
from agents.google_search_agent import create_google_search_agent
from agents.address_validation_agent import create_address_validation_agent
from agents.website_search_agent import create_website_search_agent
from agents.sos_search_agent import create_sos_search_agent

logger = logging.getLogger(__name__)


def parse_agent_response(response_text: str) -> Dict[str, Any]:
    """Parse agent response text to extract JSON data.

    Args:
        response_text: Raw response text from agent.

    Returns:
        Parsed dictionary, or empty dict if parsing fails.
    """
    try:
        # Try to extract JSON from the response
        # Look for JSON blocks in the text
        import re
        json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', response_text, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
        return {}
    except Exception as e:
        logger.warning(f"Failed to parse agent response as JSON: {e}")
        return {}


def create_coordinator_agent() -> Agent:
    """Create the main Coordinator Agent that orchestrates the workflow.

    Returns:
        Configured Agent instance for workflow coordination.
    """
    # Configure retry options for LLM calls
    retry_config = types.HttpRetryOptions(
        attempts=settings.RETRY_ATTEMPTS,
        exp_base=settings.RETRY_EXP_BASE,
        initial_delay=settings.RETRY_INITIAL_DELAY,
        http_status_codes=settings.RETRY_HTTP_STATUS_CODES,
    )

    # Create specialized agents
    google_search_agent = create_google_search_agent()
    address_validation_agent = create_address_validation_agent()
    website_search_agent = create_website_search_agent()
    sos_search_agent = create_sos_search_agent()

    # Create coordinator agent with all agents as tools
    coordinator = Agent(
        name="BusinessValidationCoordinator",
        model=Gemini(
            model=settings.MODEL_NAME,
            retry_options=retry_config,
        ),
        description="Coordinates the firmographic and contact data enrichment workflow.",
        instruction="""You are a firmographic and contact data enrichment coordinator. Your job is to orchestrate
the enrichment workflow for a business record following this exact logic:

WORKFLOW:
1. First, call GoogleSearchAgent with the business name and full address.
2. Based on GoogleSearchAgent results:
   - If business is found online AND active:
     a. Call AddressValidationAgent to validate the address
     b. If address is accurate:
        - Extract website URL from Google search results
        - Call WebsiteSearchAgent with the website URL to validate executive info and phone
     c. If address is NOT accurate:
        - Call SOSSearchAgent with business name and full address (street, city, state, zip)
        - If business found in SOS:
          - Loop back to step 1 (call GoogleSearchAgent again with updated info)
        - If business NOT found in SOS:
          - End workflow
   - If business is NOT found online OR NOT active:
     a. Call SOSSearchAgent with business name and full address (street, city, state, zip)
     b. If business found in SOS:
        - Loop back to step 1 (call GoogleSearchAgent again with updated info)
     c. If business NOT found in SOS:
        - End workflow

INPUT FORMAT:
The user will provide business data in the following format:
Business Name: [provided in user input]
Street Address: [provided in user input]
City: [provided in user input]
State: [provided in user input]
Zip Code: [provided in user input]
Telephone: [provided in user input]
Executive First Name: [provided in user input]
Executive Last Name: [provided in user input]
Executive Title: [provided in user input]

OUTPUT FORMAT (JSON):
{
    "status": "completed/error",
    "updates": {
        "BUSINESS_NAME": "updated name or null",
        "STREET_ADDRESS": "updated address or null",
        "CITY": "updated city or null",
        "STATE": "updated state or null",
        "ZIP_CODE": "updated zip or null",
        "TELEPHONE_NUMBER": "updated phone or null",
        "EXECUTIVE_FIRST_NAME": "updated first name or null",
        "EXECUTIVE_LAST_NAME": "updated last name or null",
        "EXECUTIVE_TITLE": "updated title or null"
    },
    "validation_summary": "summary of validation process and results",
    "confidence": "high/medium/low"
}

IMPORTANT:
- Always check the "status" field in tool responses for errors
- Only update fields where new validated information is found
- Use null for fields that don't need updating
- Provide clear reasoning in validation_summary
- Follow the workflow logic exactly as specified""",
        tools=[
            AgentTool(agent=google_search_agent),
            AgentTool(agent=address_validation_agent),
            AgentTool(agent=website_search_agent),
            AgentTool(agent=sos_search_agent),
        ],
        output_key="validation_results",
    )

    logger.info("Coordinator Agent created successfully")
    return coordinator


async def process_business_record(
    business_data: Dict[str, Any],
    runner,
) -> Dict[str, Any]:
    """Process a single business record through the validation workflow.

    Args:
        business_data: Dictionary containing business information.
        runner: ADK Runner instance for executing the coordinator agent.

    Returns:
        Dictionary containing validation results and updates.
    """
    business_name = business_data.get('BUSINESS_NAME', 'Unknown')
    logger.info(f"Processing business: {business_name}")
    logger.debug(f"Business data keys: {list(business_data.keys())}")

    try:
        # Format input for the coordinator agent
        input_prompt = f"""Validate and enhance this business record:

Business Name: {business_data.get('BUSINESS_NAME', 'N/A')}
Street Address: {business_data.get('STREET_ADDRESS', 'N/A')}
City: {business_data.get('CITY', 'N/A')}
State: {business_data.get('STATE', 'N/A')}
Zip Code: {business_data.get('ZIP_CODE', 'N/A')}
Telephone: {business_data.get('TELEPHONE_NUMBER', 'N/A')}
Executive First Name: {business_data.get('EXECUTIVE_FIRST_NAME', 'N/A')}
Executive Last Name: {business_data.get('EXECUTIVE_LAST_NAME', 'N/A')}
Executive Title: {business_data.get('EXECUTIVE_TITLE', 'N/A')}

Follow the workflow logic exactly and provide updates in JSON format."""

        logger.debug(f"Input prompt length: {len(input_prompt)} characters")
        logger.debug(f"Input prompt preview: {input_prompt[:200]}...")

        # Run the coordinator agent
        logger.debug("Calling runner.run_debug()...")
        response = await runner.run_debug(input_prompt)

        # Extract response text
        response_text = ""
        if hasattr(response, 'messages') and response.messages:
            logger.debug(f"Response has {len(response.messages)} messages")
            for i, message in enumerate(response.messages):
                if hasattr(message, 'content') and message.content:
                    content_str = str(message.content)
                    response_text += content_str
                    logger.debug(f"Message {i} content length: {len(content_str)}")
                    logger.debug(f"Message {i} preview: {content_str[:200]}...")
        else:
            logger.warning("Response has no messages attribute or empty messages")

        logger.debug(f"Total response text length: {len(response_text)}")

        # Parse the response
        logger.debug("Parsing agent response...")
        results = parse_agent_response(response_text)
        logger.debug(f"Parsed results keys: {list(results.keys()) if isinstance(results, dict) else 'Not a dict'}")

        # Ensure status is set
        if "status" not in results:
            results["status"] = "completed"
            logger.debug("Set default status to 'completed'")

        logger.info(f"Validation completed for: {business_name}")
        logger.debug(f"Final results status: {results.get('status')}")
        return results

    except Exception as e:
        error_msg = str(e)
        logger.error(
            f"Error processing business {business_name}: {error_msg}",
            exc_info=True  # Include full traceback
        )
        logger.debug(f"Error type: {type(e).__name__}")
        return {
            "status": "error",
            "error_message": error_msg,
            "updates": {},
            "validation_summary": f"Error during validation: {error_msg}",
        }

