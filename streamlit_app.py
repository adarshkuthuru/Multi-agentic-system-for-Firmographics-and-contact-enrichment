"""Streamlit UI application for Firmographic and Contact Data Enrichment.

This module provides a user-friendly interface for uploading business data files,
running enrichment workflows, and viewing results with highlighted modifications.
"""

import logging
import streamlit as st
import pandas as pd
from pathlib import Path
from typing import Dict, Any, Optional
import time

from config.settings import settings
from utils.data_processor import (
    read_data_file,
    validate_input_data,
    create_backup,
    write_excel_with_highlights,
    update_business_record,
)
from utils.parallel_processor import process_businesses_parallel
from utils.logger_config import setup_logging

# Configure logging
setup_logging(level="INFO", use_json=False)
logger = logging.getLogger(__name__)

# Validate settings on import
try:
    settings.validate()
except ValueError as e:
    logger.error(f"Configuration error: {e}")
    st.error(f"Configuration error: {e}")
    st.stop()


# Page configuration
st.set_page_config(
    page_title="Firmographic and Contact Data Enrichment",
    page_icon="🔍",
    layout="wide",
)

# Initialize session state
if "df" not in st.session_state:
    st.session_state.df = None
if "processed_df" not in st.session_state:
    st.session_state.processed_df = None
if "modified_cells" not in st.session_state:
    st.session_state.modified_cells = {}
if "processing_status" not in st.session_state:
    st.session_state.processing_status = {}


def progress_callback(row_index: int, result: Dict[str, Any]) -> None:
    """Callback function for progress updates during processing.

    Args:
        row_index: Index of the processed row.
        result: Result dictionary from processing.
    """
    status = result.get("status", "unknown")
    st.session_state.processing_status[row_index] = {
        "status": status,
        "updates_count": len(result.get("updates", {})),
    }


def main() -> None:
    """Main Streamlit application function."""
    st.title("🔍 Firmographic and Contact Data Enrichment")
    st.markdown(
        "Upload your business data file (Excel or CSV) to enrich firmographic and contact "
        "data using AI-powered multi-agent workflows."
    )

    # Sidebar for file upload
    with st.sidebar:
        st.header("📁 File Upload")
        uploaded_file = st.file_uploader(
            "Choose a file",
            type=["xlsx", "csv"],
            help="Upload an Excel (.xlsx) or CSV (.csv) file with business data",
        )

        if uploaded_file is not None:
            # Save uploaded file temporarily
            temp_path = Path(f"/tmp/{uploaded_file.name}")
            with open(temp_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

            # Read and validate data
            try:
                df = read_data_file(str(temp_path))
                is_valid, error_msg = validate_input_data(df)

                if is_valid:
                    st.session_state.df = df
                    st.success(f"✅ File loaded successfully: {len(df)} rows")
                    st.info(f"Columns: {', '.join(df.columns.tolist())}")
                else:
                    st.error(f"❌ {error_msg}")

            except Exception as e:
                st.error(f"❌ Error reading file: {str(e)}")
                logger.error(f"Error reading uploaded file: {str(e)}")

    # Main content area
    if st.session_state.df is not None:
        df = st.session_state.df

        # Display uploaded data
        st.header("📊 Uploaded Data")
        st.dataframe(df, use_container_width=True)

        # Processing section
        st.header("⚙️ Firmographic & Contact Data Enrichment")

        col1, col2 = st.columns([1, 3])

        with col1:
            if st.button("🚀 Start Enrichment", type="primary", use_container_width=True):
                # Initialize processing state
                st.session_state.processed_df = df.copy()
                st.session_state.modified_cells = {}
                st.session_state.processing_status = {}

                # Create backup
                try:
                    backup_path = create_backup(str(temp_path))
                    st.info(f"📦 Backup created: {Path(backup_path).name}")
                except Exception as e:
                    st.warning(f"⚠️ Could not create backup: {str(e)}")

                # Process businesses
                with st.spinner("Processing businesses... This may take a while."):
                    progress_bar = st.progress(0)
                    status_text = st.empty()

                    try:
                        results = process_businesses_parallel(
                            df,
                            progress_callback=progress_callback,
                        )

                        # Update DataFrame with results
                        total_updates = 0
                        for row_index, result in results:
                            if result.get("status") == "completed":
                                updates = result.get("updates", {})
                                if updates:
                                    # Filter out None values
                                    filtered_updates = {
                                        k: v for k, v in updates.items() if v is not None
                                    }
                                    if filtered_updates:
                                        cell_updates = update_business_record(
                                            st.session_state.processed_df,
                                            row_index,
                                            filtered_updates,
                                        )
                                        st.session_state.modified_cells.update(cell_updates)
                                        total_updates += len(cell_updates)

                        progress_bar.progress(1.0)
                        status_text.success(
                            f"✅ Processing complete! Updated {total_updates} fields across "
                            f"{len([r for _, r in results if r.get('status') == 'completed'])} businesses."
                        )

                    except Exception as e:
                        st.error(f"❌ Error during processing: {str(e)}")
                        logger.error(f"Error during parallel processing: {str(e)}")

        with col2:
            if st.session_state.processing_status:
                st.subheader("📈 Processing Status")
                status_df = pd.DataFrame.from_dict(
                    st.session_state.processing_status,
                    orient="index",
                )
                st.dataframe(status_df, use_container_width=True)

        # Display processed data
        if st.session_state.processed_df is not None:
            st.header("✨ Enhanced Data")
            st.dataframe(
                st.session_state.processed_df,
                use_container_width=True,
            )

            # Download section
            if st.session_state.modified_cells:
                st.header("💾 Download Results")

                # Create output file path
                output_path = Path(f"/tmp/enhanced_{uploaded_file.name}")

                try:
                    # Write Excel with highlights
                    write_excel_with_highlights(
                        st.session_state.processed_df,
                        str(output_path),
                        st.session_state.modified_cells,
                    )

                    # Provide download button
                    with open(output_path, "rb") as f:
                        st.download_button(
                            label="📥 Download Enhanced Excel File",
                            data=f.read(),
                            file_name=f"enhanced_{uploaded_file.name}",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        )

                    st.info(
                        f"💡 {len(st.session_state.modified_cells)} cells were modified "
                        "and highlighted in yellow in the downloaded file."
                    )

                except Exception as e:
                    st.error(f"❌ Error creating output file: {str(e)}")
                    logger.error(f"Error writing output file: {str(e)}")

    else:
        # Welcome message when no file is uploaded
        st.info("👈 Please upload a data file using the sidebar to get started.")


if __name__ == "__main__":
    main()

