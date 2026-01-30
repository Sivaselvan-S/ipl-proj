"""
HallucinationJudge - Core Verification Engine
Validates LLM-extracted fields against OCR text and produces trust scores.
"""

import re
from thefuzz import fuzz


def normalize_text(text: str) -> str:
    """
    Clean and normalize text for fair comparison.
    
    Normalization steps:
    - Convert to lowercase
    - Remove special characters except letters, numbers, spaces, '.', ':', '/', '-'
    - Collapse multiple spaces and newlines to single space
    - Strip leading/trailing whitespace
    
    Args:
        text: Raw text to normalize
        
    Returns:
        Normalized text string
    """
    if not text:
        return ""
    
    # Convert to lowercase
    result = text.lower()
    
    # Remove special characters except allowed ones
    # Keep: letters, numbers, spaces, '.', ':', '/', '-'
    result = re.sub(r'[^a-z0-9\s.:/\-]', '', result)
    
    # Collapse multiple spaces/newlines to single space
    result = re.sub(r'\s+', ' ', result)
    
    # Strip leading/trailing whitespace
    return result.strip()


def calculate_field_similarity(ocr_text: str, field_value: str) -> int:
    """
    Compute similarity score between extracted field value and OCR text.
    
    Uses thefuzz partial_ratio which finds the best matching substring
    in the OCR text, making it ideal for finding specific field values
    within larger documents.
    
    Args:
        ocr_text: Full OCR text from document
        field_value: Single extracted field value to verify
        
    Returns:
        Similarity score between 0 and 100
    """
    # Normalize both texts before comparison
    normalized_ocr = normalize_text(ocr_text)
    normalized_field = normalize_text(field_value)
    
    # Handle empty strings
    if not normalized_ocr or not normalized_field:
        return 0
    
    # Use thefuzz partial_ratio for substring matching
    score = fuzz.partial_ratio(normalized_field, normalized_ocr)
    
    return score


def calculate_trust_score(field_scores: dict[str, int]) -> float:
    """
    Calculate overall trust score from individual field scores.
    
    The trust score is computed as the arithmetic mean of all field scores,
    providing a simple and explainable aggregate metric.
    
    Args:
        field_scores: Dictionary mapping field names to similarity scores (0-100)
        
    Returns:
        Trust score rounded to 2 decimal places (0.00 to 100.00)
    """
    if not field_scores:
        return 0.0
    
    # Calculate average of all field scores
    total_score = sum(field_scores.values())
    average_score = total_score / len(field_scores)
    
    # Round to 2 decimal places
    return round(average_score, 2)


def get_decision(trust_score: float) -> str:
    """
    Convert trust score into system decision.
    
    Decision Rules:
    - ACCEPT: trust_score >= 85 (high confidence)
    - REVIEW: 60 <= trust_score < 85 (medium confidence)
    - REJECT: trust_score < 60 (low confidence)
    
    Args:
        trust_score: Overall trust score (0-100)
        
    Returns:
        Decision string: "ACCEPT", "REVIEW", or "REJECT"
    """
    if trust_score >= 85:
        return "ACCEPT"
    elif trust_score >= 60:
        return "REVIEW"
    else:
        return "REJECT"


class HallucinationJudge:
    """
    Main orchestration class for extraction verification.
    
    The HallucinationJudge validates LLM-extracted fields against OCR ground truth
    using fuzzy string matching to detect potential hallucinations or errors.
    
    Process:
    1. Normalize OCR text and each extracted field value
    2. Calculate similarity score for each field using fuzzy matching
    3. Compute overall trust score as average of field scores
    4. Determine decision based on trust score thresholds
    
    Example:
        >>> judge = HallucinationJudge()
        >>> result = judge.verify_extraction(
        ...     ocr_text="INVOICE Invoice Number: INV-2024-00142 Date: January 15, 2024",
        ...     extracted_fields={"invoice_number": "INV-2024-00142", "date": "January 15, 2024"}
        ... )
        >>> print(result)
        {'trust_score': 100.0, 'field_scores': {...}, 'decision': 'ACCEPT'}
    """
    
    def verify_extraction(
        self,
        ocr_text: str,
        extracted_fields: dict[str, str]
    ) -> dict:
        """
        Verify all extracted fields against OCR text.
        
        This is the main entry point for the HallucinationJudge. It processes
        each extracted field, calculates individual similarity scores, computes
        an overall trust score, and determines the appropriate decision.
        
        Args:
            ocr_text: Full OCR text from the document
            extracted_fields: Dictionary mapping field names to extracted values
                             Example: {"invoice_number": "INV-001", "total": "$500.00"}
        
        Returns:
            Dictionary containing:
            - trust_score (float): Overall confidence score (0-100), rounded to 2 decimals
            - field_scores (dict): Individual similarity scores for each field (0-100)
            - decision (str): System decision - "ACCEPT", "REVIEW", or "REJECT"
        
        Example:
            >>> judge = HallucinationJudge()
            >>> result = judge.verify_extraction(
            ...     ocr_text="Invoice: INV-001 Total: $500.00",
            ...     extracted_fields={"invoice_number": "INV-001", "total_amount": "$500.00"}
            ... )
            >>> result
            {
                'trust_score': 100.0,
                'field_scores': {'invoice_number': 100, 'total_amount': 100},
                'decision': 'ACCEPT'
            }
        """
        # Calculate similarity score for each field
        field_scores = {}
        for field_name, field_value in extracted_fields.items():
            score = calculate_field_similarity(ocr_text, field_value)
            field_scores[field_name] = score
        
        # Calculate overall trust score (average of field scores)
        trust_score = calculate_trust_score(field_scores)
        
        # Determine decision based on trust score
        decision = get_decision(trust_score)
        
        # Return verification result
        return {
            "trust_score": trust_score,
            "field_scores": field_scores,
            "decision": decision
        }
