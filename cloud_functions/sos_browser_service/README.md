# SOS Browser Service - Cloud Functions

This directory contains Cloud Functions for deploying SOS browser automation tools to Vertex AI Agent Builder.

## Deployment

Each function can be deployed separately or as a single service. For Vertex AI Agent Builder, deploy each function individually:

### Deploy Search Business Function

```bash
gcloud functions deploy sos-search-business \
  --runtime python311 \
  --trigger-http \
  --allow-unauthenticated \
  --memory 2GB \
  --timeout 540s \
  --entry-point search_business \
  --source .
```

### Deploy Get Business Summary Function

```bash
gcloud functions deploy sos-get-business-summary \
  --runtime python311 \
  --trigger-http \
  --allow-unauthenticated \
  --memory 2GB \
  --timeout 540s \
  --entry-point get_business_summary \
  --source .
```

### Deploy View Filings Function

```bash
gcloud functions deploy sos-view-filings \
  --runtime python311 \
  --trigger-http \
  --allow-unauthenticated \
  --memory 2GB \
  --timeout 540s \
  --entry-point view_filings \
  --source .
```

### Deploy Extract PDF Function

```bash
gcloud functions deploy sos-extract-pdf \
  --runtime python311 \
  --trigger-http \
  --allow-unauthenticated \
  --memory 2GB \
  --timeout 540s \
  --entry-point extract_pdf_content \
  --source .
```

## Alternative: Deploy as Cloud Run Service

For more flexibility, you can deploy as a Cloud Run service:

```bash
gcloud run deploy sos-browser-service \
  --source . \
  --platform managed \
  --region us-central1 \
  --memory 2Gi \
  --timeout 540 \
  --allow-unauthenticated
```

## Installation Requirements

Before deploying, ensure Playwright browsers are installed:

```bash
playwright install chromium
```

Note: Cloud Functions/Run will need this in the deployment package or use a custom runtime image.

## Usage in Vertex AI Agent Builder

Add each Cloud Function URL as a custom tool in Vertex AI Agent Builder:

1. Go to your agent configuration
2. Add custom tool
3. Enter the Cloud Function HTTP trigger URL
4. Configure tool schema based on function parameters

