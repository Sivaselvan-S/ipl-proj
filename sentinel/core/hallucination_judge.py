"""
HallucinationJudge - Core Verification Engine
Central gatekeeper that validates LLM extractions against OCR ground truth.
"""

import logging
from typing import Optional

from thefuzz import fuzz

from sentinel.models.verification_result import (
    FieldVerification,
    VerificationDecision,
    VerificationResult,
)
from sentinel.utils.text_processing import (
    normalize_text,
    find_best_match_window,
    clean_ocr_artifacts,
)


# Configure logging
logger = logging.getLogger(__name__)


class HallucinationJudge:
    """
    Central verification engine that calculates Trust Scores for LLM extractions.
    
    The HallucinationJudge compares extracted field values against the original
    OCR text using fuzzy string matching to detect potential hallucinations
    (fabricated or incorrect extractions).
    
    Trust Score Algorithm:
        1. For each field, calculate partial_ratio (substring matching)
        2. Calculate token_sort_ratio (word order independent matching)
        3. Combine: weighted_score = 0.6 * partial + 0.4 * token_sort
        4. Aggregate all field scores with configurable weights
    
    Decision Thresholds:
        - ACCEPT (≥0.85): High confidence, auto-commit to database
        - REVIEW (0.60-0.84): Medium confidence, flag for human review
        - REJECT (<0.60): Low confidence, do not commit
    
    Example:
        >>> judge = HallucinationJudge()
        >>> result = judge.verify_extraction(
        ...     ocr_text="Invoice #INV-2024-001 Total: $500.00",
        ...     extracted_fields={"invoice_number": "INV-2024-001", "total": "$500.00"}
        ... )
        >>> print(result.decision)
        VerificationDecision.ACCEPT
    """
    
    # Default thresholds
    DEFAULT_ACCEPT_THRESHOLD = 0.85
    DEFAULT_REVIEW_THRESHOLD = 0.60
    
    # Default weights for combining fuzzy scores
    DEFAULT_PARTIAL_WEIGHT = 0.60
    DEFAULT_TOKEN_SORT_WEIGHT = 0.40
    
    # Default field weights (higher = more important)
    DEFAULT_FIELD_WEIGHTS = {
        "invoice_number": 1.5,
        "total_amount": 1.5,
        "amount": 1.5,
        "date": 1.2,
        "vendor_name": 1.0,
        "customer_name": 1.0,
        "po_number": 1.3,
        "default": 1.0,  # Fallback for unlisted fields
    }
    
    def __init__(
        self,
        accept_threshold: float = DEFAULT_ACCEPT_THRESHOLD,
        review_threshold: float = DEFAULT_REVIEW_THRESHOLD,
        partial_weight: float = DEFAULT_PARTIAL_WEIGHT,
        token_sort_weight: float = DEFAULT_TOKEN_SORT_WEIGHT,
        field_weights: Optional[dict[str, float]] = None,
        enable_ocr_cleaning: bool = True,
    ):
        """
        Initialize the HallucinationJudge with configurable thresholds.
        
        Args:
            accept_threshold: Minimum score to auto-accept (default: 0.85)
            review_threshold: Minimum score to flag for review (default: 0.60)
            partial_weight: Weight for partial_ratio score (default: 0.60)
            token_sort_weight: Weight for token_sort_ratio (default: 0.40)
            field_weights: Custom field importance weights
            enable_ocr_cleaning: Whether to clean OCR artifacts before matching
        """
        if not 0 <= review_threshold < accept_threshold <= 1:
            raise ValueError(
                f"Invalid thresholds: review ({review_threshold}) must be < "
                f"accept ({accept_threshold}) and both in [0, 1]"
            )
        
        if abs(partial_weight + token_sort_weight - 1.0) > 0.001:
            raise ValueError(
                f"Weights must sum to 1.0: {partial_weight} + {token_sort_weight} = "
                f"{partial_weight + token_sort_weight}"
            )
        
        self.accept_threshold = accept_threshold
        self.review_threshold = review_threshold
        self.partial_weight = partial_weight
        self.token_sort_weight = token_sort_weight
        self.field_weights = {**self.DEFAULT_FIELD_WEIGHTS, **(field_weights or {})}
        self.enable_ocr_cleaning = enable_ocr_cleaning
        
        logger.info(
            f"HallucinationJudge initialized: accept≥{accept_threshold:.0%}, "
            f"review≥{review_threshold:.0%}"
        )
    
    def calculate_field_score(
        self,
        ocr_text: str,
        extracted_value: str
    ) -> tuple[float, float, float]:
        """
        Calculate the trust score for a single extracted field.
        
        Uses thefuzz library for fuzzy string matching:
        - partial_ratio: Best partial string match (good for substrings)
        - token_sort_ratio: Word-order independent matching
        
        Args:
            ocr_text: Full OCR text from document
            extracted_value: Value extracted by LLM
            
        Returns:
            Tuple of (combined_score, partial_score, token_sort_score)
            All scores are in range [0.0, 1.0]
        """
        # Handle empty inputs
        if not ocr_text or not extracted_value:
            return (0.0, 0.0, 0.0)
        
        # Normalize texts
        ocr_normalized = normalize_text(ocr_text)
        value_normalized = normalize_text(extracted_value)
        
        if not ocr_normalized or not value_normalized:
            return (0.0, 0.0, 0.0)
        
        # Calculate fuzzy scores (thefuzz returns 0-100)
        partial_score = fuzz.partial_ratio(value_normalized, ocr_normalized)
        token_sort_score = fuzz.token_sort_ratio(value_normalized, ocr_normalized)
        
        # Convert to 0-1 range and combine
        partial_normalized = partial_score / 100.0
        token_sort_normalized = token_sort_score / 100.0
        
        combined_score = (
            self.partial_weight * partial_normalized +
            self.token_sort_weight * token_sort_normalized
        )
        
        return (combined_score, partial_score, token_sort_score)
    
    def get_field_weight(self, field_name: str) -> float:
        """Get the importance weight for a field name."""
        # Normalize field name for lookup
        normalized_name = field_name.lower().replace(" ", "_")
        return self.field_weights.get(normalized_name, self.field_weights["default"])
    
    def get_decision(self, trust_score: float) -> VerificationDecision:
        """
        Determine the verification decision based on trust score.
        
        Args:
            trust_score: Aggregate trust score (0.0 to 1.0)
            
        Returns:
            VerificationDecision enum value
        """
        if trust_score >= self.accept_threshold:
            return VerificationDecision.ACCEPT
        elif trust_score >= self.review_threshold:
            return VerificationDecision.REVIEW
        else:
            return VerificationDecision.REJECT
    
    def verify_extraction(
        self,
        ocr_text: str,
        extracted_fields: dict[str, str],
        field_weights: Optional[dict[str, float]] = None
    ) -> VerificationResult:
        """
        Verify all extracted fields against OCR text and produce a verification result.
        
        This is the main entry point for the HallucinationJudge. It:
        1. Cleans OCR text if enabled
        2. Calculates trust score for each field
        3. Aggregates scores using field weights
        4. Returns a comprehensive verification result
        
        Args:
            ocr_text: Raw OCR text from the document
            extracted_fields: Dictionary of field_name -> extracted_value
            field_weights: Optional custom weights for this verification
            
        Returns:
            VerificationResult with trust score, decision, and field details
        """
        # Clean OCR if enabled
        processed_ocr = (
            clean_ocr_artifacts(ocr_text) 
            if self.enable_ocr_cleaning 
            else ocr_text
        )
        
        # Use custom weights if provided, else use instance defaults
        weights = {**self.field_weights, **(field_weights or {})}
        
        field_verifications: list[FieldVerification] = []
        weighted_scores: list[tuple[float, float]] = []  # (score, weight)
        rejection_reasons: list[str] = []
        
        for field_name, extracted_value in extracted_fields.items():
            # Calculate scores
            combined_score, partial_score, token_sort_score = self.calculate_field_score(
                processed_ocr, extracted_value
            )
            
            # Get field weight
            weight = weights.get(field_name.lower(), weights.get("default", 1.0))
            weighted_scores.append((combined_score, weight))
            
            # Find matching snippet for transparency
            matched_snippet = find_best_match_window(ocr_text, extracted_value)
            
            # Determine if field passes threshold
            is_verified = combined_score >= self.review_threshold
            
            # Track rejection reasons
            if combined_score < self.review_threshold:
                rejection_reasons.append(
                    f"Field '{field_name}' score ({combined_score:.2%}) below threshold"
                )
            
            # Create field verification record
            field_verification = FieldVerification(
                field_name=field_name,
                extracted_value=extracted_value,
                trust_score=combined_score,
                matched_ocr_snippet=matched_snippet,
                partial_ratio_score=partial_score,
                token_sort_score=token_sort_score,
                is_verified=is_verified,
            )
            field_verifications.append(field_verification)
            
            logger.debug(
                f"Field '{field_name}': score={combined_score:.2%}, "
                f"partial={partial_score}, token_sort={token_sort_score}"
            )
        
        # Calculate weighted aggregate score
        if weighted_scores:
            total_weight = sum(w for _, w in weighted_scores)
            aggregate_score = (
                sum(score * weight for score, weight in weighted_scores) / total_weight
                if total_weight > 0
                else 0.0
            )
        else:
            aggregate_score = 0.0
        
        # Get decision
        decision = self.get_decision(aggregate_score)
        
        # Count verified/failed fields
        verified_count = sum(1 for fv in field_verifications if fv.is_verified)
        failed_count = len(field_verifications) - verified_count
        
        # Determine if human review is needed
        requires_review = (
            decision == VerificationDecision.REVIEW or
            failed_count > 0
        )
        
        result = VerificationResult(
            trust_score=aggregate_score,
            decision=decision,
            field_verifications=field_verifications,
            total_fields=len(field_verifications),
            verified_fields=verified_count,
            failed_fields=failed_count,
            requires_human_review=requires_review,
            rejection_reasons=rejection_reasons,
        )
        
        logger.info(
            f"Verification complete: score={aggregate_score:.2%}, "
            f"decision={decision.value}, fields={verified_count}/{len(field_verifications)}"
        )
        
        return result
    
    def quick_check(self, ocr_text: str, value: str) -> float:
        """
        Quick single-value check without full verification.
        Useful for real-time validation during extraction.
        
        Args:
            ocr_text: OCR text to check against
            value: Single value to verify
            
        Returns:
            Trust score (0.0 to 1.0)
        """
        score, _, _ = self.calculate_field_score(ocr_text, value)
        return score
    
    def __repr__(self) -> str:
        return (
            f"HallucinationJudge(accept≥{self.accept_threshold:.0%}, "
            f"review≥{self.review_threshold:.0%})"
        )
