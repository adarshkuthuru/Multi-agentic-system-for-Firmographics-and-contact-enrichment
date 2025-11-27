# Setup Guide

## Quick Start

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment Variables**
   
   Create a `.env` file in the project root with the following:
   ```
   GOOGLE_API_KEY=your_google_api_key_here
   MAX_WORKERS=10
   MODEL_NAME=gemini-2.5-flash-lite
   ```

3. **Run the Streamlit Application**
   ```bash
   streamlit run streamlit_app.py
   ```

## Getting Your Google API Key

1. Go to [Google AI Studio](https://aistudio.google.com/app/api-keys)
2. Click "Create API Key"
3. Copy the API key
4. Add it to your `.env` file

## Testing the System

You can test the system programmatically using the example script:

```bash
python example_usage.py
```

## Project Structure

- `agents/` - All agent definitions (Google Search, Address Validation, Website Search, SOS Search, Coordinator)
- `utils/` - Utility functions (data processing, parallel processing, logging)
- `config/` - Configuration settings
- `tests/` - Unit tests (to be implemented)
- `streamlit_app.py` - Main UI application
- `example_usage.py` - Example script for programmatic usage

## Data File Format

Your input file (Excel or CSV) should contain these columns:

- `BUSINESS_NAME` (required)
- `STREET_ADDRESS` (required)
- `CITY` (required)
- `STATE` (required)
- `ZIP_CODE` (required)
- `TELEPHONE_NUMBER` (optional)
- `EXECUTIVE_FIRST_NAME` (optional)
- `EXECUTIVE_LAST_NAME` (optional)
- `EXECUTIVE_TITLE` (optional)

## Troubleshooting

### "GOOGLE_API_KEY not found" error
- Make sure you've created a `.env` file
- Verify the API key is correct
- Check that `python-dotenv` is installed

### Import errors
- Make sure you're running from the project root directory
- Verify all dependencies are installed: `pip install -r requirements.txt`

### Processing errors
- Check the logs for detailed error messages
- Verify your data file has the required columns
- Ensure your Google API key has sufficient quota

