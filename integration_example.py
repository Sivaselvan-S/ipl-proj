"""
Practical Integration Example
Shows how to use HallucinationJudge in a real-world IDP pipeline
"""

from sentinel.core.hallucination_judge import HallucinationJudge


def process_document_pipeline(document_id: str, ocr_text: str, llm_extraction: dict) -> dict:
    """
    Complete document processing pipeline with hallucination detection.
    
    This simulates a real-world IDP workflow:
    1. Receive OCR text and LLM extraction
    2. Validate with HallucinationJudge
    3. Route based on trust score decision
    4. Return processing result with metadata
    
    Args:
        document_id: Unique identifier for the document
        ocr_text: Raw OCR text from document
        llm_extraction: Fields extracted by LLM
        
    Returns:
        Processing result with status and next steps
    """
    # Initialize judge
    judge = HallucinationJudge()
    
    # Verify extraction
    verification = judge.verify_extraction(ocr_text, llm_extraction)
    
    # Route based on decision
    if verification['decision'] == 'ACCEPT':
        status = 'AUTO_COMMITTED'
        next_step = 'database_save'
        message = f"✅ High confidence ({verification['trust_score']}%) - Auto-saved to database"
        
    elif verification['decision'] == 'REVIEW':
        status = 'QUEUED_FOR_REVIEW'
        next_step = 'human_review_queue'
        message = f"⚠️ Medium confidence ({verification['trust_score']}%) - Queued for human review"
        
        # Identify fields that need review
        low_confidence_fields = [
            field for field, score in verification['field_scores'].items()
            if score < 85
        ]
        
    else:  # REJECT
        status = 'REJECTED'
        next_step = 're_extraction'
        message = f"❌ Low confidence ({verification['trust_score']}%) - Rejected, re-extraction needed"
        
        # Identify problematic fields
        low_confidence_fields = [
            field for field, score in verification['field_scores'].items()
            if score < 60
        ]
    
    # Build result
    result = {
        'document_id': document_id,
        'status': status,
        'next_step': next_step,
        'message': message,
        'verification': verification,
        'metadata': {
            'total_fields': len(llm_extraction),
            'high_confidence_fields': sum(1 for s in verification['field_scores'].values() if s >= 85),
            'needs_attention': low_confidence_fields if verification['decision'] != 'ACCEPT' else []
        }
    }
    
    return result


# ═══════════════════════════════════════════════════════════════════════════
#                            EXAMPLE SCENARIOS
# ═══════════════════════════════════════════════════════════════════════════

print("="*80)
print("PRACTICAL INTEGRATION EXAMPLE - IDP PIPELINE")
print("="*80)

# Scenario 1: Perfect extraction - should ACCEPT
print("\n" + "─"*80)
print("SCENARIO 1: Perfect Extraction (Expected: ACCEPT)")
print("─"*80)

doc1_ocr = """
INVOICE
Company: Acme Corporation
Invoice #: INV-2024-001
Date: January 30, 2026
Total: $5,000.00
"""

doc1_extraction = {
    "company": "Acme Corporation",
    "invoice_number": "INV-2024-001",
    "date": "January 30, 2026",
    "total_amount": "$5,000.00"
}

result1 = process_document_pipeline("DOC-001", doc1_ocr, doc1_extraction)
print(f"\nStatus: {result1['status']}")
print(f"Message: {result1['message']}")
print(f"Next Step: {result1['next_step']}")
print(f"High Confidence Fields: {result1['metadata']['high_confidence_fields']}/{result1['metadata']['total_fields']}")

# Scenario 2: Partial hallucination - should REVIEW
print("\n" + "─"*80)
print("SCENARIO 2: Partial Hallucination (Expected: REVIEW)")
print("─"*80)

doc2_ocr = """
INVOICE
Company: Beta Systems
Invoice #: INV-2024-002
Date: January 30, 2026
"""

doc2_extraction = {
    "company": "Beta Systems",
    "invoice_number": "INV-2024-002",
    "date": "January 30, 2026",
    "total_amount": "$9,999.99",  # NOT in OCR!
    "po_number": "PO-12345"       # NOT in OCR!
}

result2 = process_document_pipeline("DOC-002", doc2_ocr, doc2_extraction)
print(f"\nStatus: {result2['status']}")
print(f"Message: {result2['message']}")
print(f"Next Step: {result2['next_step']}")
print(f"Fields Needing Attention: {result2['metadata']['needs_attention']}")

# Scenario 3: Complete hallucination - should REJECT
print("\n" + "─"*80)
print("SCENARIO 3: Complete Hallucination (Expected: REJECT)")
print("─"*80)

doc3_ocr = """
RECEIPT
Store: QuickMart
Transaction: TXN-555
Date: January 30, 2026
"""

doc3_extraction = {
    "company": "MegaCorp International",  # Wrong!
    "invoice_number": "INV-FAKE-999",     # Wrong!
    "total_amount": "$999,999.99",        # Wrong!
    "vendor_id": "VND-12345"              # Wrong!
}

result3 = process_document_pipeline("DOC-003", doc3_ocr, doc3_extraction)
print(f"\nStatus: {result3['status']}")
print(f"Message: {result3['message']}")
print(f"Next Step: {result3['next_step']}")
print(f"Problematic Fields: {result3['metadata']['needs_attention']}")

# Summary
print("\n" + "="*80)
print("PIPELINE SUMMARY")
print("="*80)

scenarios = [
    ("DOC-001: Perfect Match", result1['status']),
    ("DOC-002: Partial Issues", result2['status']),
    ("DOC-003: Hallucination", result3['status'])
]

for doc, status in scenarios:
    status_icon = "✅" if status == "AUTO_COMMITTED" else "⚠️" if status == "QUEUED_FOR_REVIEW" else "❌"
    print(f"{status_icon} {doc:30s} → {status}")

print("\n" + "="*80)
print("Integration demonstrates:")
print("  • Automatic routing based on trust scores")
print("  • Field-level confidence tracking")
print("  • Clear next steps for each outcome")
print("  • Production-ready error handling")
print("="*80)
