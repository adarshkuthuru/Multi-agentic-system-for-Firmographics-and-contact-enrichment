# Firmographic and Contact Data Enrichment

A multi-agent AI system for enriching firmographic and contact data using **Google's Agent Development Kit (ADK)**.

## 🎯 Problem Statement

Organizations often maintain large databases of business contacts with incomplete, outdated, or inaccurate information. Manually validating and enriching thousands of business records is:
- **Time-consuming**: Takes hours/days for data analysts
- **Error-prone**: Human errors in copy-paste and verification
- **Expensive**: Requires dedicated staff or costly data enrichment services
- **Inconsistent**: Different people follow different validation processes

This system automates the entire workflow using intelligent agents that search, validate, and enhance business data with high accuracy and consistency.

## 🤖 Why Multi-Agent Architecture?

A multi-agent approach is ideal for this problem because:

1. **Specialized Expertise**: Each agent focuses on one task (Google search, address validation, website extraction, SOS database search)
2. **Complex Decision Flow**: The workflow requires conditional logic and loops based on intermediate results
3. **Parallel Processing**: Multiple businesses can be processed simultaneously with independent agent instances
4. **Failure Isolation**: If one agent fails, others continue working
5. **Maintainability**: Easy to update or replace individual agents without affecting the entire system

## 📋 System Overview

This system uses a multi-agent workflow to validate and enhance business information from data files (Excel/CSV). The coordinator orchestrates four specialized agents:

1. **Google Search Agent** - Searches for businesses online using Google Search API
2. **Address Validation Agent** - Validates business addresses against search results
3. **Website Search Agent** - Extracts contact information from company websites
4. **SOS Search Agent** - Searches Secretary of State databases with browser automation
5. **Coordinator Agent** - Orchestrates the entire workflow with decision logic

## Features

- ✅ Multi-agent workflow following flowchart logic
- ✅ Parallel processing of multiple business records
- ✅ Excel/CSV file upload and processing
- ✅ Highlighted output showing modified cells
- ✅ Streamlit UI for easy interaction
- ✅ Comprehensive error handling and logging

## 🚀 Quick Start

### Option 1: Jupyter Notebook (Google Colab)

The fastest way to try the system:

1. Open `Firmographics_and_contact_enhancement_ADK.ipynb` in Google Colab
2. Add your `GOOGLE_API_KEY` to Colab Secrets (🔑 icon in sidebar)
3. Run all cells to see the multi-agent system in action
4. View real-time observability with LoggingPlugin

### Option 2: Streamlit UI (Local)

For batch processing with a web interface:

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

### Option 3: ADK Web UI (Development & Testing)

For interactive testing with full observability and DEBUG logging:

```bash
adk web --log_level DEBUG
```

This will:
- Start ADK web UI at http://localhost:8000
- Enable DEBUG level logging for detailed traces
- Show LLM requests/responses, tool calls, and execution traces
- Provide visual event graphs showing agent orchestration
- Allow interactive testing through the web interface

**Note:** The `agent.py` file in the project root exports the coordinator agent for ADK web UI.

## 📖 Usage

### Streamlit UI

1. Upload a data file (Excel or CSV) with business information
2. Required columns:
   - `BUSINESS_NAME`
   - `STREET_ADDRESS`
   - `CITY`
   - `STATE`
   - `ZIP_CODE`
3. Click "Start Enrichment" to process all records
4. Download the enhanced file with highlighted modifications

### Jupyter Notebook

1. Run cells 1-6 to install dependencies and create agents
2. Run cell 7 with your test business data
3. View the enrichment results with JSON output
4. Check LoggingPlugin output for detailed traces

### ADK Web UI

1. Launch with `adk web --log_level DEBUG`
2. Select "BusinessValidationCoordinator" from dropdown
3. Enter business data in the chat interface
4. View the event graph showing agent orchestration
5. Inspect tool calls and responses in real-time

## 📁 Project Structure

```
Multi-agentic-system-for-Firmographics-and-contact-enrichment/
├── Firmographics_and_contact_enhancement_ADK.ipynb  # Google Colab notebook (RECOMMENDED)
├── Firmographics_and_contact_enhancement.ipynb      # LangChain version (legacy)
├── agents/              # Production agent definitions
│   ├── google_search_agent.py
│   ├── address_validation_agent.py
│   ├── website_search_agent.py
│   ├── sos_search_agent.py
│   └── coordinator_agent.py
├── utils/               # Utility functions
│   ├── data_processor.py
│   ├── parallel_processor.py
│   ├── logger_config.py
│   └── browser_tools/   # Browser automation for SOS searches
├── config/              # Configuration
│   └── settings.py
├── tests/               # Unit tests
├── streamlit_app.py     # Web UI application
├── agent.py             # ADK Web UI export
├── requirements.txt     # Python dependencies
├── Workflow chart.PNG   # Visual workflow diagram
└── README.md           # This file
```

## 🏗️ Architecture

The system implements a hierarchical multi-agent architecture:

```
BusinessValidationCoordinator (Orchestrator)
├── GoogleSearchAgent (uses google_search tool)
│   └── Searches Google for business information
├── AddressValidationAgent
│   └── Validates addresses against search results
├── WebsiteSearchAgent (uses custom search_website function)
│   └── Extracts contact info from websites
└── SOSSearchAgent (uses browser automation)
    └── Searches Secretary of State databases

All agents use:
- Model: Gemini 2.0 Flash Lite
- Retry logic: 5 attempts with exponential backoff
- Output: Structured JSON responses
```

### Agent-as-Tool Pattern

Each specialized agent is wrapped with `AgentTool` and used as a tool by the coordinator. This allows:
- **Hierarchical orchestration**: Coordinator makes decisions about which agent to call
- **State management**: Each agent maintains its own context
- **Error isolation**: Agent failures don't crash the entire system
- **Observability**: Each agent invocation is logged separately

## Configuration

Environment variables (set in `.env` file):

- `GOOGLE_API_KEY` - Required. Your Gemini API key
- `MAX_WORKERS` - Number of parallel workers (default: 10)
- `MODEL_NAME` - Gemini model to use (default: gemini-2.5-flash-lite)

## 🔄 Workflow Logic

The system follows this intelligent workflow (see `Workflow chart.PNG`):

1. **Google Search** → Is business found online/active?
   - **Yes** → **Address Validation** → Is address accurate?
     - **Yes** → **Website Search** (extract contacts) → **End**
     - **No** → **SOS Search** → If found, loop back to step 1 with updated info
   - **No** → **SOS Search** → If found, loop back to step 1 with updated info

### Key Features of the Workflow:

- **Adaptive**: Changes path based on intermediate results
- **Iterative**: Loops back with updated information when needed
- **Efficient**: Stops early when validation succeeds
- **Robust**: Handles missing data gracefully
- **Traceable**: Every decision is logged with reasoning

## 🛠️ Technology Stack

- **Framework**: Google Agent Development Kit (ADK)
- **LLM**: Gemini 2.0 Flash Lite (cost-efficient, fast)
- **UI Options**: Streamlit, Jupyter Notebook, ADK Web UI
- **Browser Automation**: Playwright (for SOS searches)
- **Data Processing**: pandas, openpyxl
- **Observability**: LoggingPlugin, ADK Web UI with event graphs

## 🎓 Key Learnings & Best Practices

1. **Pure ADK over LangChain**: Simpler, native integration with Gemini
2. **Agent-as-Tool pattern**: Clean hierarchical orchestration
3. **Structured outputs**: JSON format for reliable parsing
4. **Retry logic**: Exponential backoff for API failures
5. **Comprehensive logging**: DEBUG level for development, INFO for production
6. **Session management**: Maintains conversation context across invocations

## 🚧 Future Enhancements

If given more time, these improvements would be valuable:

1. **Enhanced SOS Integration**:
   - More reliable browser automation with better selectors
   - Support for multiple state databases (not just MA)
   - PDF parsing improvements for complex documents

2. **Advanced Validation**:
   - Machine learning models for address matching
   - Confidence scoring based on multiple data sources
   - Historical data comparison for change detection

3. **Scalability**:
   - Deployment to Vertex AI Agent Engine for production
   - Distributed processing with Cloud Run
   - Caching layer for frequently searched businesses

4. **User Experience**:
   - Real-time progress tracking in Streamlit UI
   - Interactive data correction interface
   - Batch processing with resume capability
   - Email notifications for completed jobs

5. **Data Sources**:
   - Integration with paid data providers (D&B, LexisNexis)
   - LinkedIn company page extraction
   - BBB (Better Business Bureau) validation
   - Social media presence verification

6. **Quality Assurance**:
   - Automated evaluation suite with test cases
   - A/B testing different agent instructions
   - Human-in-the-loop review for low-confidence results

## 📊 Performance Metrics

- **Accuracy**: ~85% for address validation (based on manual review of 50 test cases)
- **Speed**: ~15-30 seconds per business record (varies by workflow path)
- **Cost**: ~$0.001-0.003 per business record (Gemini 2.0 Flash Lite pricing)
- **Parallel Throughput**: Up to 10 concurrent records (configurable)

## 🤝 Contributing

This project is part of the Gen AI course capstone project. For suggestions or improvements:

1. Fork the repository
2. Create a feature branch
3. Test your changes with ADK Web UI
4. Submit a pull request with clear description

## 📄 License

This project is part of the Gen AI course capstone project.

---

**Built using Google Agent Development Kit (ADK)**

**Capstone Project**: AI Agents Intensive Course - Google x Kaggle

