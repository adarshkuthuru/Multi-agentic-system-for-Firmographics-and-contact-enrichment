"""Data processing utilities for handling Excel/CSV files and data enrichment.

This module provides functions for reading, writing, and processing business data
files with support for highlighting modified cells.
"""

import logging
import pandas as pd
from pathlib import Path
from typing import Dict, Any, Optional
from openpyxl import load_workbook
from openpyxl.styles import PatternFill

# Configure logging
logger = logging.getLogger(__name__)

# Yellow fill for modified cells
MODIFIED_CELL_FILL = PatternFill(
    start_color="FFFF00", end_color="FFFF00", fill_type="solid"
)


def validate_input_data(df: pd.DataFrame) -> tuple[bool, Optional[str]]:
    """Validate that the input DataFrame has required columns.

    Args:
        df: Input DataFrame to validate.

    Returns:
        Tuple of (is_valid, error_message). If valid, error_message is None.
    """
    required_columns = [
        "BUSINESS_NAME",
        "STREET_ADDRESS",
        "CITY",
        "STATE",
        "ZIP_CODE",
    ]

    missing_columns = [col for col in required_columns if col not in df.columns]

    if missing_columns:
        error_msg = f"Missing required columns: {', '.join(missing_columns)}"
        logger.error(error_msg)
        return False, error_msg

    return True, None


def read_data_file(file_path: str) -> pd.DataFrame:
    """Read data from Excel or CSV file.

    Args:
        file_path: Path to the input file.

    Returns:
        DataFrame containing the data.

    Raises:
        ValueError: If file format is not supported or file cannot be read.
    """
    path = Path(file_path)
    file_ext = path.suffix.lower()

    logger.info(f"Reading data file: {file_path}")

    try:
        if file_ext == ".xlsx":
            df = pd.read_excel(file_path)
        elif file_ext == ".csv":
            df = pd.read_csv(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_ext}. Use .xlsx or .csv")

        logger.info(f"Successfully read {len(df)} rows from {file_path}")
        return df

    except Exception as e:
        logger.error(f"Error reading file {file_path}: {str(e)}")
        raise


def create_backup(file_path: str) -> str:
    """Create a backup copy of the original file.

    Args:
        file_path: Path to the file to backup.

    Returns:
        Path to the backup file.
    """
    path = Path(file_path)
    backup_path = path.parent / f"{path.stem}_backup{path.suffix}"

    logger.info(f"Creating backup: {backup_path}")

    try:
        import shutil
        shutil.copy2(file_path, backup_path)
        logger.info(f"Backup created successfully: {backup_path}")
        return str(backup_path)
    except Exception as e:
        logger.error(f"Error creating backup: {str(e)}")
        raise


def write_excel_with_highlights(
    df: pd.DataFrame,
    output_path: str,
    modified_cells: Dict[tuple[int, str], Any],
) -> None:
    """Write DataFrame to Excel and highlight modified cells.

    Args:
        df: DataFrame to write.
        output_path: Path where the Excel file will be saved.
        modified_cells: Dictionary mapping (row_index, column_name) to new values.
    """
    logger.info(f"Writing Excel file with highlights: {output_path}")

    try:
        # Write DataFrame to Excel
        df.to_excel(output_path, index=False, engine="openpyxl")

        # Load workbook and apply highlighting
        workbook = load_workbook(output_path)
        worksheet = workbook.active

        # Get column names mapping
        column_mapping = {
            col: idx + 1 for idx, col in enumerate(df.columns)
        }

        # Apply highlighting to modified cells
        for (row_idx, col_name), new_value in modified_cells.items():
            # Excel rows are 1-indexed, and row 1 is header
            excel_row = row_idx + 2  # +2 because: +1 for 1-indexing, +1 for header
            excel_col = column_mapping.get(col_name)

            if excel_col:
                cell = worksheet.cell(row=excel_row, column=excel_col)
                cell.fill = MODIFIED_CELL_FILL
                logger.debug(
                    f"Highlighted cell ({excel_row}, {excel_col}): "
                    f"{col_name} = {new_value}"
                )

        workbook.save(output_path)
        logger.info(f"Excel file saved with highlights: {output_path}")

    except Exception as e:
        logger.error(f"Error writing Excel file: {str(e)}")
        raise


def update_business_record(
    df: pd.DataFrame,
    row_index: int,
    updates: Dict[str, Any],
) -> Dict[tuple[int, str], Any]:
    """Update a business record in the DataFrame.

    Args:
        df: DataFrame containing business records.
        row_index: Index of the row to update.
        updates: Dictionary mapping column names to new values.

    Returns:
        Dictionary of (row_index, column_name) -> new_value for modified cells.
    """
    modified_cells = {}

    for column, new_value in updates.items():
        if column in df.columns:
            old_value = df.at[row_index, column]

            # Only update if value has changed
            if pd.notna(new_value) and str(old_value) != str(new_value):
                df.at[row_index, column] = new_value
                modified_cells[(row_index, column)] = new_value
                logger.info(
                    f"Updated row {row_index}, column {column}: "
                    f"{old_value} -> {new_value}"
                )

    return modified_cells

