"""
Minimal FastAPI backend to expose HallucinationJudge via HTTP
This allows the frontend to communicate with the Python verification engine
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict

from sentinel.core.hallucination_judge import HallucinationJudge

app = FastAPI(
    title="Sentinel IDP API",
    description="Hallucination detection API for LLM extractions",
    version="1.0.0"
)

# Enable CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # Next.js dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the judge once
judge = HallucinationJudge()


class VerificationRequest(BaseModel):
    """Request model for verification endpoint"""
    ocr_text: str
    extracted_fields: Dict[str, str]


class VerificationResponse(BaseModel):
    """Response model matching frontend expectations"""
    trust_score: float
    field_scores: Dict[str, int]
    decision: str


@app.post("/verify", response_model=VerificationResponse)
async def verify_extraction(request: VerificationRequest):
    """
    Verify LLM extraction against OCR ground truth
    
    Args:
        request: Contains ocr_text and extracted_fields
        
    Returns:
        Verification result with trust score, field scores, and decision
    """
    try:
        result = judge.verify_extraction(
            ocr_text=request.ocr_text,
            extracted_fields=request.extracted_fields
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Verification failed: {str(e)}")


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "Sentinel IDP API"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
