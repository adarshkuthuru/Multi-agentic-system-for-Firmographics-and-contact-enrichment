# Browser Automation Tools

This module provides Playwright-based browser automation tools for interacting with the Massachusetts Secretary of State website.

## Tools Available

1. **sos_navigate_to_search_page**: Navigate to SOS search page
2. **sos_search_business**: Search for business entities
3. **sos_get_business_summary**: Extract Business Entity Summary page
4. **sos_view_filings**: Get list of filings for a business
5. **sos_extract_pdf_content**: Extract content from PDF filings
6. **sos_match_address**: Match addresses using Jaro-Winkler similarity

## Installation

Install Playwright and browsers:

```bash
pip install playwright
playwright install chromium
```

## Usage

### Direct Function Calls (Async)

```python
from utils.browser_tools.sos_browser_tools import sos_search_business
import asyncio

result = asyncio.run(sos_search_business("LELES TRUCKING CORP", "47 LEWISTON ST, BROCKTON, MA 02302"))
```

### ADK Tool Wrappers (Sync)

```python
from utils.browser_tools.tool_wrappers import sos_search_tool

# Use in ADK agent
agent = Agent(
    tools=[sos_search_tool],
    ...
)
```

## Local Development

For local development with ADK, use the tool wrappers which handle async/sync conversion automatically.

## Production Deployment

For Vertex AI Agent Builder, deploy the Cloud Functions in `cloud_functions/sos_browser_service/` and add them as custom tools.

