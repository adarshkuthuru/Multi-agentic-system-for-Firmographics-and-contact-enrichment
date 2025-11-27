# Firmographic and Contact Data Enrichment

A multi-agent AI system for enriching firmographic and contact data using Google's Agent Development Kit (ADK).

## Overview

This system uses a multi-agent workflow to validate and enhance business information from data files (Excel/CSV). The workflow follows a structured process:

1. **Google Search Agent** - Searches for businesses online
2. **Address Validation Agent** - Validates business addresses
3. **Website Search Agent** - Extracts information from company websites
4. **SOS Search Agent** - Searches Secretary of State databases
5. **Coordinator Agent** - Orchestrates the entire workflow

## Features

- ✅ Multi-agent workflow following flowchart logic
- ✅ Parallel processing of multiple business records
- ✅ Excel/CSV file upload and processing
- ✅ Highlighted output showing modified cells
- ✅ Streamlit UI for easy interaction
- ✅ Comprehensive error handling and logging

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY
```

3. Run the Streamlit application:
```bash
streamlit run streamlit_app.py
```

### Alternative: Test with ADK Web UI (DEBUG Logging)

For interactive testing with full observability and DEBUG logging:

```bash
adk web --log_level DEBUG
```

This will:
- Start ADK web UI at http://localhost:8000
- Enable DEBUG level logging for detailed traces
- Show LLM requests/responses, tool calls, and execution traces
- Allow interactive testing through the web interface

**Note:** The `agent.py` file in the project root exports the coordinator agent for ADK web UI.

## Usage

1. Upload a data file (Excel or CSV) with business information
2. Required columns:
   - `BUSINESS_NAME`
   - `STREET_ADDRESS`
   - `CITY`
   - `STATE`
   - `ZIP_CODE`
3. Click "Start Enrichment" to process all records
4. Download the enhanced file with highlighted modifications

## Project Structure

```
firmographic_and_contact_data_enrichment/
├── agents/              # Agent definitions
│   ├── google_search_agent.py
│   ├── address_validation_agent.py
│   ├── website_search_agent.py
│   ├── sos_search_agent.py
│   └── coordinator_agent.py
├── utils/               # Utility functions
│   ├── data_processor.py
│   ├── parallel_processor.py
│   └── logger_config.py
├── config/              # Configuration
│   └── settings.py
├── tests/               # Unit tests
├── streamlit_app.py     # Main UI application
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Configuration

Environment variables (set in `.env` file):

- `GOOGLE_API_KEY` - Required. Your Gemini API key
- `MAX_WORKERS` - Number of parallel workers (default: 10)
- `MODEL_NAME` - Gemini model to use (default: gemini-2.5-flash-lite)

## Workflow Logic

The system follows this workflow:

1. Google Search → Is business found online/active?
   - Yes → Address Validation → Is address accurate?
     - Yes → Website Search → End
     - No → SOS Search → Loop back if found
   - No → SOS Search → Loop back if found

## Development

### Running Tests

```bash
pytest tests/
```

### Code Style

Follow PEP 8 guidelines. Use type hints and docstrings (Google style).

## License

This project is part of the Gen AI course capstone project.

