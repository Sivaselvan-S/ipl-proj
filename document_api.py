"""
Sentinel IDP - Complete Document Verification API
Single-step document processing: OCR → LLM Extraction → Hallucination Verification
"""

import io
import json
import tempfile
import logging
import traceback
from pathlib import Path
from typing import Dict, Optional

import easyocr
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from PIL import Image
from pdf2image import convert_from_bytes
from groq import Groq
import os
from dotenv import load_dotenv

from sentinel.core.hallucination_judge import HallucinationJudge

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ===========================
# Configuration
# ===========================

# Load environment variables from .env file
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    logger.error("GROQ_API_KEY not found in environment variables")
    raise RuntimeError("GROQ_API_KEY environment variable must be set. Please add it to .env file")

logger.info(f"GROQ_API_KEY loaded: {GROQ_API_KEY[:10]}...")

# Initialize services (lazy loading for OCR)
ocr_reader = None
llm_client = Groq(api_key=GROQ_API_KEY)
hallucination_judge = HallucinationJudge()

def get_ocr_reader():
    """Lazy initialization of OCR reader"""
    global ocr_reader
    if ocr_reader is None:
        logger.info("Initializing EasyOCR reader (this may take a moment)...")
        ocr_reader = easyocr.Reader(['en'], gpu=False)
        logger.info("EasyOCR reader initialized successfully")
    return ocr_reader


# ===========================
# FastAPI Application
# ===========================

app = FastAPI(
    title="Sentinel IDP - Document Verification API",
    description="End-to-end document processing with hallucination detection",
    version="2.0.0"
)

# CORS middleware - must be added immediately after app creation
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods including POST, GET, OPTIONS, etc.
    allow_headers=["*"],  # Allows all headers including Content-Type, Authorization, etc.
    expose_headers=["*"],  # Expose all headers to the frontend
)


# ===========================
# Response Models
# ===========================

class DocumentVerificationResponse(BaseModel):
    """Complete verification result"""
    trust_score: float
    decision: str
    field_scores: Dict[str, int]
    extracted_fields: Dict[str, str]
    ocr_text: str


# ===========================
# OCR Processing
# ===========================

def extract_text_from_image(image: Image.Image) -> str:
    """
    Extract text from a PIL Image using EasyOCR
    
    Args:
        image: PIL Image object
        
    Returns:
        Extracted text as a single string
    """
    # Convert PIL image to format EasyOCR expects
    # EasyOCR can work with PIL images directly, but we'll save to temp for consistency
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
        image.save(tmp.name, format='PNG')
        tmp_path = tmp.name
    
    try:
        # EasyOCR returns list of (bbox, text, confidence)
        reader = get_ocr_reader()
        results = reader.readtext(tmp_path)
        
        # Extract just the text portions and join them
        text_lines = [detection[1] for detection in results]
        ocr_text = '\n'.join(text_lines)
        
        return ocr_text.strip()
    finally:
        # Cleanup temp file
        Path(tmp_path).unlink(missing_ok=True)


def process_document_ocr(file_bytes: bytes, filename: str) -> str:
    """
    Process uploaded document (PDF or image) and extract text
    
    Args:
        file_bytes: Raw file content
        filename: Original filename for type detection
        
    Returns:
        Extracted OCR text
        
    Raises:
        HTTPException: If file format is unsupported or OCR fails
    """
    file_ext = Path(filename).suffix.lower()
    
    try:
        if file_ext == '.pdf':
            # Convert PDF to images (first page only for now)
            images = convert_from_bytes(file_bytes, first_page=1, last_page=1)
            if not images:
                raise HTTPException(status_code=400, detail="PDF contains no pages")
            
            # OCR the first page
            ocr_text = extract_text_from_image(images[0])
            
        elif file_ext in ['.png', '.jpg', '.jpeg', '.tiff', '.bmp']:
            # Direct image processing
            image = Image.open(io.BytesIO(file_bytes))
            ocr_text = extract_text_from_image(image)
            
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file format: {file_ext}. Supported: PDF, PNG, JPG, JPEG, TIFF, BMP"
            )
        
        if not ocr_text or len(ocr_text.strip()) < 10:
            raise HTTPException(
                status_code=400,
                detail="OCR failed to extract sufficient text from document"
            )
        
        return ocr_text
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"OCR processing failed: {str(e)}"
        )


# ===========================
# LLM Field Extraction
# ===========================

def extract_fields_with_llm(ocr_text: str) -> Dict[str, str]:
    """
    Extract structured invoice fields from OCR text using Groq
    
    Args:
        ocr_text: Raw OCR text from document
        
    Returns:
        Dictionary with extracted fields
        
    Raises:
        HTTPException: If LLM extraction fails
    """
    extraction_prompt = f"""You are a document processing assistant. Extract the following fields from this invoice OCR text.

OCR Text:
{ocr_text}

Extract these fields and return ONLY valid JSON (no markdown, no explanations, no code blocks):
- invoice_number: The invoice/document number
- date: The invoice date
- total_amount: The total amount with currency symbol
- vendor_name: The vendor/company name

If a field is not found, use null. Return ONLY this JSON object:
{{
  "invoice_number": "...",
  "date": "...",
  "total_amount": "...",
  "vendor_name": "..."
}}"""

    try:
        logger.info("Calling Groq API for field extraction...")
        
        # Verify API key
        if not GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is not set")
        
        # Call Groq API
        chat_completion = llm_client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": extraction_prompt,
                }
            ],
            model="llama-3.1-8b-instant",
            temperature=0.1,
            max_tokens=1024,
        )
        
        # Extract response text
        if not chat_completion.choices:
            raise ValueError("Groq API returned no choices")
        
        response_text = chat_completion.choices[0].message.content.strip()
        logger.info(f"Groq response: {response_text[:200]}...")
        
        # Clean up response - remove markdown code blocks if present
        if response_text.startswith('```'):
            lines = response_text.split('\n')
            response_text = '\n'.join(lines[1:-1]) if len(lines) > 2 else response_text
            response_text = response_text.replace('```json', '').replace('```', '').strip()
        
        # Parse JSON
        try:
            extracted_fields = json.loads(response_text)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {response_text}")
            raise HTTPException(
                status_code=500,
                detail=f"LLM returned invalid JSON. Response: {response_text[:100]}"
            )
        
        # Validate required fields exist and convert null to empty string
        required_fields = ['invoice_number', 'date', 'total_amount', 'vendor_name']
        for field in required_fields:
            if field not in extracted_fields or extracted_fields[field] is None:
                extracted_fields[field] = ""
        
        logger.info(f"Successfully extracted fields: {list(extracted_fields.keys())}")
        return extracted_fields
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"LLM extraction error: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=500,
            detail=f"LLM extraction failed: {str(e)}"
        )


# ===========================
# Main Endpoint
# ===========================

@app.post("/verify-document", response_model=DocumentVerificationResponse)
async def verify_document(file: UploadFile = File(...)):
    """
    Complete document verification pipeline:
    1. Extract text via OCR (EasyOCR)
    2. Extract structured fields via LLM (Groq)
    3. Verify extraction against OCR ground truth (HallucinationJudge)
    
    Args:
        file: PDF or image file upload
        
    Returns:
        Complete verification result with trust score and decision
    """
    try:
        logger.info(f"Starting verification for file: {file.filename if file else 'NO FILE'}")
        
        # Step 0: Validate file was uploaded
        if not file:
            logger.error("No file uploaded")
            raise HTTPException(status_code=400, detail="No file uploaded")
        
        if not file.filename:
            logger.error("File has no filename")
            raise HTTPException(status_code=400, detail="File has no filename")
        
        # Read file content
        logger.info(f"Reading file: {file.filename}")
        file_bytes = await file.read()
        if len(file_bytes) == 0:
            logger.error(f"Uploaded file {file.filename} is empty")
            raise HTTPException(status_code=400, detail="Uploaded file is empty")
        
        logger.info(f"File size: {len(file_bytes)} bytes")
        
        # Step 1: OCR - Extract text from document
        logger.info("Step 1: Starting OCR extraction...")
        try:
            ocr_text = process_document_ocr(file_bytes, file.filename)
            logger.info(f"OCR extraction successful. Extracted {len(ocr_text)} characters")
            logger.debug(f"OCR text preview: {ocr_text[:200]}...")
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"OCR extraction failed: {str(e)}")
            logger.error(traceback.format_exc())
            raise HTTPException(
                status_code=500,
                detail=f"OCR processing failed: {str(e)}"
            )
        
        # Step 2: LLM - Extract structured fields
        logger.info("Step 2: Starting LLM field extraction...")
        try:
            # Verify API key is still available
            if not GROQ_API_KEY:
                raise HTTPException(
                    status_code=500,
                    detail="GROQ API key not configured"
                )
            
            extracted_fields = extract_fields_with_llm(ocr_text)
            logger.info(f"LLM extraction successful: {extracted_fields}")
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"LLM extraction failed: {str(e)}")
            logger.error(traceback.format_exc())
            raise HTTPException(
                status_code=500,
                detail=f"LLM field extraction failed: {str(e)}"
            )
        
        # Step 3: Verification - Validate extraction using HallucinationJudge
        logger.info("Step 3: Starting hallucination verification...")
        try:
            verification_result = hallucination_judge.verify_extraction(
                ocr_text=ocr_text,
                extracted_fields=extracted_fields
            )
            # DEBUG: Log the type of verification_result
            logger.info(f"DEBUG: verification_result type = {type(verification_result)}")
            logger.info(f"DEBUG: verification_result = {verification_result}")
            
            logger.info(f"Verification complete. Trust score: {verification_result['trust_score']}, Decision: {verification_result['decision']}")
        except Exception as e:
            logger.error(f"Verification failed: {str(e)}")
            logger.error(traceback.format_exc())
            raise HTTPException(
                status_code=500,
                detail=f"Hallucination verification failed: {str(e)}"
            )
        
        # Build complete response
        response = DocumentVerificationResponse(
            trust_score=verification_result["trust_score"],
            decision=verification_result["decision"],
            field_scores=verification_result["field_scores"],
            extracted_fields=extracted_fields,
            ocr_text=ocr_text
        )
        
        logger.info("Verification pipeline completed successfully")
        return response
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        # Catch any unexpected errors
        logger.error(f"Unexpected error in verify_document: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


# ===========================
# Health Check
# ===========================

@app.get("/health")
async def health_check():
    """API health check"""
    return {
        "status": "healthy",
        "services": {
            "ocr": "easyocr",
            "llm": "groq-llama-3.1-8b",
            "verification": "hallucination_judge"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
