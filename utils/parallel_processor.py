"""Parallel processing utilities for handling multiple business records.

This module provides functions for processing multiple business records in parallel
using ThreadPoolExecutor and asyncio.
"""

import logging
import asyncio
from typing import Dict, Any, List, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd

from config.settings import settings
from agents.coordinator_agent import create_coordinator_agent, process_business_record
from google.adk.runners import InMemoryRunner
from google.adk.plugins.logging_plugin import LoggingPlugin

logger = logging.getLogger(__name__)


def process_single_business_sync(
    row_index: int,
    row: pd.Series,
    coordinator_agent,
) -> Tuple[int, Dict[str, Any]]:
    """Process a single business record synchronously (wrapper for async function).

    Args:
        row_index: Index of the row in the DataFrame.
        row: Pandas Series containing business data.
        coordinator_agent: Coordinator agent instance.

    Returns:
        Tuple of (row_index, result_dict).
    """
    try:
        # Create runner for this business with LoggingPlugin for observability
        runner = InMemoryRunner(
            agent=coordinator_agent,
            plugins=[LoggingPlugin()]  # Enable comprehensive logging for debugging
        )

        # Convert row to dictionary
        business_data = row.to_dict()

        # Run async function in new event loop
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(
                process_business_record(business_data, runner)
            )
        finally:
            loop.close()

        logger.info(f"Completed processing row {row_index}: {business_data.get('BUSINESS_NAME', 'Unknown')}")
        return (row_index, result)

    except Exception as e:
        logger.error(f"Error processing row {row_index}: {str(e)}")
        return (
            row_index,
            {
                "status": "error",
                "error_message": str(e),
                "updates": {},
            },
        )


def process_businesses_parallel(
    df: pd.DataFrame,
    progress_callback=None,
) -> List[Tuple[int, Dict[str, Any]]]:
    """Process multiple business records in parallel.

    Args:
        df: DataFrame containing business records to process.
        progress_callback: Optional callback function(row_index, result) for progress updates.

    Returns:
        List of tuples (row_index, result_dict) for each processed business.
    """
    logger.info(f"Starting parallel processing of {len(df)} businesses")

    # Create coordinator agent (shared across all threads)
    coordinator_agent = create_coordinator_agent()

    results = []
    max_workers = min(settings.MAX_WORKERS, len(df))

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks
        futures = {
            executor.submit(
                process_single_business_sync,
                idx,
                row,
                coordinator_agent,
            ): idx
            for idx, row in df.iterrows()
        }

        # Process completed tasks
        for future in as_completed(futures):
            row_index = futures[future]
            try:
                result = future.result()
                results.append(result)

                # Call progress callback if provided
                if progress_callback:
                    progress_callback(result[0], result[1])

                logger.debug(f"Progress: {len(results)}/{len(df)} businesses processed")

            except Exception as e:
                logger.error(f"Error getting result for row {row_index}: {str(e)}")
                results.append(
                    (
                        row_index,
                        {
                            "status": "error",
                            "error_message": str(e),
                            "updates": {},
                        },
                    )
                )

    logger.info(f"Parallel processing completed: {len(results)} results")
    return results

