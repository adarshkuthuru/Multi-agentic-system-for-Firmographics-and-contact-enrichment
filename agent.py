"""Agent entry point for ADK Web UI.

This module exports the root_agent required by the `adk web` command
for interactive testing and observability with DEBUG logging.

Usage:
    adk web --log_level DEBUG
"""

import logging
from agents.coordinator_agent import create_coordinator_agent
from config.settings import settings

# Configure logging for ADK web UI
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

# Validate configuration before creating agent
try:
    settings.validate()
    logger.info("Configuration validated successfully")
except ValueError as e:
    logger.error(f"Configuration error: {e}")
    raise

# Create and export the root agent for ADK web UI
# This is the agent that will be used when running: adk web --log_level DEBUG
root_agent = create_coordinator_agent()

logger.info("Root agent created and exported for ADK web UI")

