"""Example script showing how to use Firmographic and Contact Data Enrichment programmatically.

This script demonstrates how to process business records using the
multi-agent system without the Streamlit UI.
"""

import asyncio
import logging
from google.adk.runners import InMemoryRunner

from config.settings import settings
from agents.coordinator_agent import create_coordinator_agent, process_business_record
from utils.logger_config import setup_logging

# Configure logging
setup_logging(level="INFO")
logger = logging.getLogger(__name__)


async def main() -> None:
    """Example usage of the enrichment system."""
    # Validate settings
    try:
        settings.validate()
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        return

    # Create coordinator agent
    logger.info("Creating coordinator agent...")
    coordinator_agent = create_coordinator_agent()

    # Create runner
    runner = InMemoryRunner(agent=coordinator_agent)

    # Example business data
    example_business = {
        "BUSINESS_NAME": "Acme Corporation",
        "STREET_ADDRESS": "123 Main Street",
        "CITY": "San Francisco",
        "STATE": "CA",
        "ZIP_CODE": "94102",
        "TELEPHONE_NUMBER": "415-555-1234",
        "EXECUTIVE_FIRST_NAME": "John",
        "EXECUTIVE_LAST_NAME": "Doe",
        "EXECUTIVE_TITLE": "CEO",
    }

    logger.info(f"Processing business: {example_business['BUSINESS_NAME']}")

    # Process the business record
    result = await process_business_record(example_business, runner)

    # Display results
    print("\n" + "=" * 50)
    print("VALIDATION RESULTS")
    print("=" * 50)
    print(f"Status: {result.get('status')}")
    print(f"\nUpdates:")
    for key, value in result.get("updates", {}).items():
        if value is not None:
            print(f"  {key}: {value}")
    print(f"\nSummary: {result.get('validation_summary', 'N/A')}")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())

