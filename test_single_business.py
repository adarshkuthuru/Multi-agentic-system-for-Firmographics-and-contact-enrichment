"""Test script to debug single business record processing with full observability.

This script processes a single business record with LoggingPlugin enabled
to observe the complete agent execution flow and identify issues.
"""

import asyncio
import logging
from google.adk.runners import InMemoryRunner
from google.adk.plugins.logging_plugin import LoggingPlugin

from config.settings import settings
from agents.coordinator_agent import create_coordinator_agent, process_business_record
from utils.logger_config import setup_logging

# Configure logging with DEBUG level for detailed output
setup_logging(level="DEBUG", use_json=False)
logger = logging.getLogger(__name__)


async def main() -> None:
    """Test processing a single business record with full observability."""
    # Validate settings
    try:
        settings.validate()
        logger.info("✅ Configuration validated")
    except ValueError as e:
        logger.error(f"❌ Configuration error: {e}")
        return

    # Create coordinator agent
    logger.info("Creating coordinator agent...")
    coordinator_agent = create_coordinator_agent()

    # Create runner with LoggingPlugin for full observability
    logger.info("Creating runner with LoggingPlugin...")
    runner = InMemoryRunner(
        agent=coordinator_agent,
        plugins=[LoggingPlugin()]  # Enable comprehensive logging
    )

    # Test with a single business record from the sample data
    test_business = {
        "BUSINESS_NAME": "SUNNYBIRDINVESTMENTS LLC",
        "STREET_ADDRESS": "10 CEDARCREST LN",
        "CITY": "WEST ROXBURY",
        "STATE": "MA",
        "ZIP_CODE": "2132",
        "TELEPHONE_NUMBER": "6175499614",
        "EXECUTIVE_FIRST_NAME": "Bruce",
        "EXECUTIVE_LAST_NAME": "Johnson",
        "EXECUTIVE_TITLE": "Member",
    }

    logger.info("=" * 60)
    logger.info("TESTING SINGLE BUSINESS RECORD PROCESSING")
    logger.info("=" * 60)
    logger.info(f"Business: {test_business['BUSINESS_NAME']}")
    logger.info("")

    # Process the business record
    try:
        result = await process_business_record(test_business, runner)

        # Display results
        logger.info("")
        logger.info("=" * 60)
        logger.info("PROCESSING RESULTS")
        logger.info("=" * 60)
        logger.info(f"Status: {result.get('status')}")
        logger.info(f"Error Message: {result.get('error_message', 'None')}")
        logger.info("")
        logger.info("Updates:")
        updates = result.get("updates", {})
        if updates:
            for key, value in updates.items():
                if value is not None:
                    logger.info(f"  {key}: {value}")
        else:
            logger.info("  No updates")
        logger.info("")
        logger.info(f"Summary: {result.get('validation_summary', 'N/A')}")
        logger.info("=" * 60)

    except Exception as e:
        logger.error(f"❌ Test failed with exception: {e}", exc_info=True)


if __name__ == "__main__":
    asyncio.run(main())

