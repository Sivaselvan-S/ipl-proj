"""
Verification Result Models
Data structures for representing extraction verification outcomes.
"""

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class VerificationDecision(str, Enum):
    """Decision outcomes from the HallucinationJudge."""
    
    ACCEPT = "ACCEPT"   # ✅ High confidence - auto-commit to database
    REVIEW = "REVIEW"   # ⚠️ Medium confidence - flag for human verification
    REJECT = "REJECT"   # ❌ Low confidence - do not commit, request re-extraction


class FieldVerification(BaseModel):
    """Verification result for a single extracted field."""
    
    field_name: str = Field(
        description="Name of the extracted field (e.g., 'invoice_number')"
    )
    extracted_value: str = Field(
        description="Value extracted by the LLM"
    )
    trust_score: float = Field(
        ge=0.0, le=1.0,
        description="Confidence score between 0.0 and 1.0"
    )
    matched_ocr_snippet: Optional[str] = Field(
        default=None,
        description="Best matching snippet from OCR text, if found"
    )
    partial_ratio_score: float = Field(
        ge=0.0, le=100.0,
        description="TheFuzz partial_ratio score (0-100)"
    )
    token_sort_score: float = Field(
        ge=0.0, le=100.0,
        description="TheFuzz token_sort_ratio score (0-100)"
    )
    is_verified: bool = Field(
        description="Whether this field passed verification threshold"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "field_name": "invoice_number",
                "extracted_value": "INV-2024-001",
                "trust_score": 0.95,
                "matched_ocr_snippet": "Invoice Number: INV-2024-001",
                "partial_ratio_score": 100.0,
                "token_sort_score": 88.0,
                "is_verified": True
            }
        }


class VerificationResult(BaseModel):
    """Aggregate verification result for all extracted fields."""
    
    trust_score: float = Field(
        ge=0.0, le=1.0,
        description="Overall trust score (weighted average of all fields)"
    )
    decision: VerificationDecision = Field(
        description="Final decision: ACCEPT, REVIEW, or REJECT"
    )
    field_verifications: list[FieldVerification] = Field(
        default_factory=list,
        description="Individual verification results for each field"
    )
    total_fields: int = Field(
        ge=0,
        description="Total number of fields verified"
    )
    verified_fields: int = Field(
        ge=0,
        description="Number of fields that passed verification"
    )
    failed_fields: int = Field(
        ge=0,
        description="Number of fields that failed verification"
    )
    requires_human_review: bool = Field(
        description="Whether human review is recommended"
    )
    rejection_reasons: list[str] = Field(
        default_factory=list,
        description="List of reasons if decision is REJECT"
    )
    
    @property
    def verification_rate(self) -> float:
        """Percentage of fields that passed verification."""
        if self.total_fields == 0:
            return 0.0
        return self.verified_fields / self.total_fields
    
    def get_failed_field_names(self) -> list[str]:
        """Get names of fields that failed verification."""
        return [
            fv.field_name 
            for fv in self.field_verifications 
            if not fv.is_verified
        ]
    
    def to_summary_dict(self) -> dict:
        """Convert to a summary dictionary for logging/API responses."""
        return {
            "trust_score": round(self.trust_score, 4),
            "decision": self.decision.value,
            "verification_rate": f"{self.verification_rate:.1%}",
            "total_fields": self.total_fields,
            "verified": self.verified_fields,
            "failed": self.failed_fields,
            "failed_field_names": self.get_failed_field_names(),
            "requires_review": self.requires_human_review,
        }
    
    class Config:
        json_schema_extra = {
            "example": {
                "trust_score": 0.87,
                "decision": "ACCEPT",
                "total_fields": 4,
                "verified_fields": 4,
                "failed_fields": 0,
                "requires_human_review": False,
                "rejection_reasons": []
            }
        }
