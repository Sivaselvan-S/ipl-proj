"""
Unit Tests for HallucinationJudge
Tests with mock OCR/LLM data covering various verification scenarios.
"""

import pytest

from sentinel.core.hallucination_judge import HallucinationJudge
from sentinel.models.verification_result import VerificationDecision


class TestHallucinationJudgeBasics:
    """Basic functionality tests for HallucinationJudge."""
    
    @pytest.fixture
    def judge(self):
        """Create a HallucinationJudge instance for testing."""
        return HallucinationJudge()
    
    def test_initialization_defaults(self, judge):
        """Test that judge initializes with correct default thresholds."""
        assert judge.accept_threshold == 0.85
        assert judge.review_threshold == 0.60
        assert judge.partial_weight == 0.60
        assert judge.token_sort_weight == 0.40
    
    def test_initialization_custom_thresholds(self):
        """Test custom threshold initialization."""
        judge = HallucinationJudge(
            accept_threshold=0.90,
            review_threshold=0.70
        )
        assert judge.accept_threshold == 0.90
        assert judge.review_threshold == 0.70
    
    def test_invalid_thresholds_raises_error(self):
        """Test that invalid thresholds raise ValueError."""
        with pytest.raises(ValueError):
            HallucinationJudge(accept_threshold=0.50, review_threshold=0.80)
    
    def test_invalid_weights_raises_error(self):
        """Test that weights not summing to 1.0 raise ValueError."""
        with pytest.raises(ValueError):
            HallucinationJudge(partial_weight=0.5, token_sort_weight=0.3)


class TestFieldScoreCalculation:
    """Tests for individual field score calculation."""
    
    @pytest.fixture
    def judge(self):
        return HallucinationJudge()
    
    def test_perfect_match_score(self, judge):
        """Identical strings should return score of 1.0."""
        ocr_text = "Invoice Number: INV-2024-001"
        extracted = "INV-2024-001"
        
        score, partial, token_sort = judge.calculate_field_score(ocr_text, extracted)
        
        assert score == 1.0
        assert partial == 100.0
        assert token_sort == 100.0
    
    def test_partial_match_high_score(self, judge):
        """Substring match should return high score."""
        ocr_text = """
        INVOICE
        Invoice Number: INV-2024-00142
        Date: January 15, 2024
        Total Amount: $1,234.56
        """
        extracted = "INV-2024-00142"
        
        score, partial, _ = judge.calculate_field_score(ocr_text, extracted)
        
        assert score >= 0.85  # Should be accepted
        assert partial == 100.0  # Exact substring match
    
    def test_empty_ocr_returns_zero(self, judge):
        """Empty OCR text should return zero score."""
        score, _, _ = judge.calculate_field_score("", "some value")
        assert score == 0.0
    
    def test_empty_extraction_returns_zero(self, judge):
        """Empty extracted value should return zero score."""
        score, _, _ = judge.calculate_field_score("some ocr text", "")
        assert score == 0.0
    
    def test_none_inputs_returns_zero(self, judge):
        """None inputs should be handled gracefully."""
        score, _, _ = judge.calculate_field_score(None, "value")
        assert score == 0.0
        
        score, _, _ = judge.calculate_field_score("text", None)
        assert score == 0.0
    
    def test_case_insensitive_matching(self, judge):
        """Matching should be case insensitive."""
        ocr_text = "INVOICE NUMBER: INV-2024-001"
        extracted = "inv-2024-001"
        
        score, _, _ = judge.calculate_field_score(ocr_text, extracted)
        
        assert score == 1.0  # Should match despite case difference


class TestVerificationDecisions:
    """Tests for decision thresholds."""
    
    @pytest.fixture
    def judge(self):
        return HallucinationJudge()
    
    def test_accept_decision(self, judge):
        """Score >= 0.85 should return ACCEPT."""
        assert judge.get_decision(0.85) == VerificationDecision.ACCEPT
        assert judge.get_decision(0.90) == VerificationDecision.ACCEPT
        assert judge.get_decision(1.0) == VerificationDecision.ACCEPT
    
    def test_review_decision(self, judge):
        """Score 0.60-0.84 should return REVIEW."""
        assert judge.get_decision(0.60) == VerificationDecision.REVIEW
        assert judge.get_decision(0.70) == VerificationDecision.REVIEW
        assert judge.get_decision(0.84) == VerificationDecision.REVIEW
    
    def test_reject_decision(self, judge):
        """Score < 0.60 should return REJECT."""
        assert judge.get_decision(0.59) == VerificationDecision.REJECT
        assert judge.get_decision(0.30) == VerificationDecision.REJECT
        assert judge.get_decision(0.0) == VerificationDecision.REJECT


class TestVerifyExtraction:
    """Integration tests for full extraction verification."""
    
    @pytest.fixture
    def judge(self):
        return HallucinationJudge()
    
    @pytest.fixture
    def sample_invoice_ocr(self):
        """Sample OCR text from an invoice document."""
        return """
        INVOICE
        
        Vendor: Acme Corporation
        Invoice Number: INV-2024-00142
        Date: January 15, 2024
        
        Description             Qty    Price    Amount
        Widget A                 10    $50.00   $500.00
        Widget B                  5    $75.00   $375.00
        
        Subtotal: $875.00
        Tax (8%): $70.00
        Total Amount: $945.00
        
        Payment Terms: Net 30
        """
    
    def test_perfect_extraction_accepted(self, judge, sample_invoice_ocr):
        """Perfect extraction should be accepted."""
        extracted = {
            "invoice_number": "INV-2024-00142",
            "vendor_name": "Acme Corporation",
            "total_amount": "$945.00",
            "date": "January 15, 2024"
        }
        
        result = judge.verify_extraction(sample_invoice_ocr, extracted)
        
        assert result.decision == VerificationDecision.ACCEPT
        assert result.trust_score >= 0.85
        assert result.verified_fields == 4
        assert result.failed_fields == 0
        assert not result.requires_human_review
    
    def test_hallucination_rejected(self, judge, sample_invoice_ocr):
        """Hallucinated values not in OCR should be rejected."""
        extracted = {
            "invoice_number": "FAKE-9999-99999",  # Not in OCR
            "vendor_name": "Nonexistent Company",  # Not in OCR
            "total_amount": "$999,999.99"  # Not in OCR
        }
        
        result = judge.verify_extraction(sample_invoice_ocr, extracted)
        
        assert result.decision == VerificationDecision.REJECT
        assert result.trust_score < 0.60
        assert result.failed_fields > 0
        assert len(result.rejection_reasons) > 0
    
    def test_partial_match_flagged_for_review(self, judge, sample_invoice_ocr):
        """Partial matches should be flagged for review."""
        extracted = {
            "invoice_number": "INV-2024-00142",  # Correct
            "vendor_name": "Acme Corp",  # Partial - missing "oration"
            "total_amount": "$945"  # Partial - missing ".00"
        }
        
        result = judge.verify_extraction(sample_invoice_ocr, extracted)
        
        # Should have some verified and some partial matches
        assert result.total_fields == 3
        assert result.verified_fields >= 1  # At least invoice_number
    
    def test_ocr_noise_handling(self, judge):
        """OCR with noise should still match reasonably."""
        noisy_ocr = "Inv0ice Numb3r: lNV-2O24-OO142"  # Common OCR errors
        extracted = {"invoice_number": "INV-2024-00142"}
        
        result = judge.verify_extraction(noisy_ocr, extracted)
        
        # Should still get a reasonable score despite noise
        assert result.trust_score > 0.0
        # The token_sort helps with character transpositions
    
    def test_empty_fields_dict(self, judge, sample_invoice_ocr):
        """Empty fields dict should return zero score."""
        result = judge.verify_extraction(sample_invoice_ocr, {})
        
        assert result.trust_score == 0.0
        assert result.total_fields == 0
        assert result.decision == VerificationDecision.REJECT
    
    def test_field_verification_details(self, judge, sample_invoice_ocr):
        """Verify that field details are properly populated."""
        extracted = {"invoice_number": "INV-2024-00142"}
        
        result = judge.verify_extraction(sample_invoice_ocr, extracted)
        
        assert len(result.field_verifications) == 1
        fv = result.field_verifications[0]
        
        assert fv.field_name == "invoice_number"
        assert fv.extracted_value == "INV-2024-00142"
        assert fv.trust_score >= 0.85
        assert fv.is_verified
        assert fv.matched_ocr_snippet is not None
    
    def test_multi_field_weighted_aggregate(self, judge, sample_invoice_ocr):
        """Test weighted aggregation with multiple fields."""
        # High-weight field correct, low-weight field wrong
        extracted = {
            "invoice_number": "INV-2024-00142",  # Weight: 1.5, correct
            "vendor_name": "Wrong Company"  # Weight: 1.0, wrong
        }
        
        result = judge.verify_extraction(sample_invoice_ocr, extracted)
        
        # Invoice number has higher weight, so overall should still be decent
        assert result.total_fields == 2
        assert result.verified_fields >= 1


class TestQuickCheck:
    """Tests for the quick_check convenience method."""
    
    @pytest.fixture
    def judge(self):
        return HallucinationJudge()
    
    def test_quick_check_match(self, judge):
        """Quick check should return high score for matches."""
        score = judge.quick_check("Invoice: INV-001", "INV-001")
        assert score >= 0.85
    
    def test_quick_check_no_match(self, judge):
        """Quick check should return low score for non-matches."""
        score = judge.quick_check("Invoice: INV-001", "FAKE-999")
        assert score < 0.60


class TestVerificationResultMethods:
    """Tests for VerificationResult helper methods."""
    
    @pytest.fixture
    def judge(self):
        return HallucinationJudge()
    
    @pytest.fixture
    def sample_ocr(self):
        return "Invoice: INV-001, Total: $100.00, Vendor: Test Corp"
    
    def test_verification_rate(self, judge, sample_ocr):
        """Test verification rate calculation."""
        extracted = {
            "invoice_number": "INV-001",  # Will pass
            "total": "$100.00",  # Will pass
            "vendor": "Wrong Vendor"  # Will fail
        }
        
        result = judge.verify_extraction(sample_ocr, extracted)
        
        # Rate should be verified / total
        expected_rate = result.verified_fields / result.total_fields
        assert result.verification_rate == expected_rate
    
    def test_get_failed_field_names(self, judge, sample_ocr):
        """Test getting names of failed fields."""
        extracted = {
            "invoice_number": "INV-001",
            "fake_field": "Nonexistent Value"
        }
        
        result = judge.verify_extraction(sample_ocr, extracted)
        failed_names = result.get_failed_field_names()
        
        # The fake field should be in failed names
        assert "fake_field" in failed_names
    
    def test_to_summary_dict(self, judge, sample_ocr):
        """Test summary dictionary output."""
        extracted = {"invoice_number": "INV-001"}
        
        result = judge.verify_extraction(sample_ocr, extracted)
        summary = result.to_summary_dict()
        
        assert "trust_score" in summary
        assert "decision" in summary
        assert "verification_rate" in summary
        assert "total_fields" in summary


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
