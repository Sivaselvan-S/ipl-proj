# Sentinel IDP - Complete Document Verification API

## Overview

Production-ready FastAPI endpoint for end-to-end document verification:
- **OCR**: Extract text from PDF/image files using EasyOCR
- **LLM Extraction**: Extract structured invoice fields using Claude
- **Hallucination Detection**: Validate extractions using fuzzy matching

## Single Endpoint

```
POST /verify-document
```

**Input**: Multipart form-data with file upload (PDF, PNG, JPG, JPEG, TIFF, BMP)

**Output**:
```json
{
  "trust_score": 0.95,
  "decision": "ACCEPT",
  "field_scores": {
    "invoice_number": 100,
    "date": 95,
    "total_amount": 100,
    "vendor_name": 90
  },
  "extracted_fields": {
    "invoice_number": "INV-2024-00142",
    "date": "January 15, 2024",
    "total_amount": "$1,234.56",
    "vendor_name": "Acme Corporation"
  },
  "ocr_text": "INVOICE\nInvoice Number: INV-2024-00142\n..."
}
```

## Setup Instructions

### 1. Install System Dependencies

#### Windows
Install Poppler for PDF processing:
```powershell
# Using Chocolatey
choco install poppler

# Or download from: https://github.com/oschwartz10612/poppler-windows/releases/
# Extract and add to PATH: C:\path\to\poppler\Library\bin
```

#### macOS
```bash
brew install poppler
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install poppler-utils
```

### 2. Install Python Dependencies

```bash
# Activate virtual environment (if not already active)
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # macOS/Linux

# Install all dependencies
pip install -r requirements.txt
```

**Note**: EasyOCR will download language models (~80MB) on first run.

### 3. Configure API Key

Set your Anthropic API key as an environment variable:

#### Windows (PowerShell)
```powershell
$env:ANTHROPIC_API_KEY="sk-ant-your-api-key-here"
```

#### macOS/Linux
```bash
export ANTHROPIC_API_KEY="sk-ant-your-api-key-here"
```

#### Or create a `.env` file
```bash
ANTHROPIC_API_KEY=sk-ant-your-api-key-here
```

Get your API key from: https://console.anthropic.com/

### 4. Run the API

```bash
python document_api.py
```

Or with uvicorn directly:
```bash
uvicorn document_api:app --reload --port 8000
```

The API will be available at:
- **API**: http://127.0.0.1:8000
- **Docs**: http://127.0.0.1:8000/docs
- **Health**: http://127.0.0.1:8000/health

## Usage Examples

### Using cURL

```bash
curl -X POST "http://127.0.0.1:8000/verify-document" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@invoice.pdf"
```

### Using Python Requests

```python
import requests

url = "http://127.0.0.1:8000/verify-document"
files = {"file": open("invoice.pdf", "rb")}

response = requests.post(url, files=files)
result = response.json()

print(f"Trust Score: {result['trust_score']}")
print(f"Decision: {result['decision']}")
print(f"Extracted Fields: {result['extracted_fields']}")
```

### Using Swagger UI

1. Navigate to http://127.0.0.1:8000/docs
2. Click on `/verify-document` endpoint
3. Click "Try it out"
4. Upload a file
5. Click "Execute"

## Architecture

### Pipeline Flow

```
Document Upload (PDF/Image)
    ↓
OCR Processing (EasyOCR)
    ↓
Text Extraction
    ↓
LLM Field Extraction (Claude)
    ↓
Structured JSON Fields
    ↓
Hallucination Verification (Fuzzy Matching)
    ↓
Trust Score + Decision
```

### Components

1. **process_document_ocr()**: Handles PDF/image processing and text extraction
2. **extract_fields_with_llm()**: Extracts structured fields using Claude API
3. **HallucinationJudge.verify_extraction()**: Validates against OCR ground truth

### Error Handling

The API handles:
- Invalid file formats
- Empty files
- OCR failures (insufficient text)
- LLM extraction failures (invalid JSON)
- Missing API keys
- Network errors

All errors return appropriate HTTP status codes and descriptive messages.

## Supported Document Types

- **PDF** (.pdf) - First page only
- **Images**: PNG, JPG, JPEG, TIFF, BMP

## Performance Notes

- **First request**: Slower due to EasyOCR model loading (~5-10 seconds)
- **Subsequent requests**: ~2-5 seconds depending on document complexity
- **LLM calls**: ~1-3 seconds per request
- **Memory usage**: ~500MB-1GB due to OCR models

## Troubleshooting

### Poppler not found
```
Error: Unable to get page count. Is poppler installed and in PATH?
```
**Solution**: Install Poppler and ensure it's in your system PATH

### ANTHROPIC_API_KEY not set
```
RuntimeError: ANTHROPIC_API_KEY environment variable must be set
```
**Solution**: Set the environment variable before running the API

### EasyOCR model download fails
**Solution**: Ensure you have ~200MB free space and internet connection for initial model download

### Out of memory
**Solution**: EasyOCR requires significant RAM. Close other applications or use a machine with more memory.

## Production Deployment

For production use:

1. **Use environment variables** for API keys (never hardcode)
2. **Add rate limiting** to prevent abuse
3. **Implement authentication** (API keys, OAuth)
4. **Add request validation** (file size limits, MIME type checking)
5. **Use async processing** for large documents
6. **Add logging and monitoring**
7. **Scale with workers**: `uvicorn document_api:app --workers 4`

## Next Steps

- Add support for multi-page PDFs
- Implement async processing for large files
- Add support for more document types (receipts, forms)
- Implement batch processing endpoint
- Add webhook support for async notifications
