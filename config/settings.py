"""Configuration settings for Firmographic and Contact Data Enrichment.

This module loads environment variables and provides configuration constants
for the application.
"""

import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings:
    """Application settings loaded from environment variables."""

    # Google API Configuration
    GOOGLE_API_KEY: Optional[str] = os.getenv("GOOGLE_API_KEY")
    GOOGLE_CLOUD_PROJECT: Optional[str] = os.getenv("GOOGLE_CLOUD_PROJECT")
    GOOGLE_CLOUD_LOCATION: Optional[str] = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")

    # Parallel Processing Configuration
    MAX_WORKERS: int = int(os.getenv("MAX_WORKERS", "10"))

    # Model Configuration
    MODEL_NAME: str = os.getenv("MODEL_NAME", "gemini-2.5-flash-lite")

    # Retry Configuration
    RETRY_ATTEMPTS: int = 5
    RETRY_EXP_BASE: int = 7
    RETRY_INITIAL_DELAY: int = 1
    RETRY_HTTP_STATUS_CODES: list[int] = [429, 500, 503, 504]

    @classmethod
    def validate(cls) -> None:
        """Validate that required settings are present.

        Raises:
            ValueError: If required settings are missing.
        """
        if not cls.GOOGLE_API_KEY:
            raise ValueError(
                "GOOGLE_API_KEY environment variable is required. "
                "Please set it in your .env file or environment."
            )


# Create a singleton instance
settings = Settings()

