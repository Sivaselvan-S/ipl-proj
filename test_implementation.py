"""
Quick test to verify the HallucinationJudge implementation
"""

from sentinel.core.hallucination_judge import HallucinationJudge

# Example from requirements
ocr_text = """
INVOICE
Invoice Number: INV-2024-00142
Date: January 15, 2024
Total Amount: $1,234.56
Vendor: Acme Corporation
"""

extracted_fields = {
    "invoice_number": "INV-2024-00142",
    "date": "January 15, 2024",
    "total_amount": "$1,234.56",
    "vendor_name": "Acme Corporation"
}

# Create judge and verify
judge = HallucinationJudge()
result = judge.verify_extraction(ocr_text, extracted_fields)

# Display results
print("=" * 60)
print("HALLUCINATION JUDGE - TEST RESULTS")
print("=" * 60)
print(f"\nTrust Score: {result['trust_score']}")
print(f"Decision: {result['decision']}")
print(f"\nField Scores:")
for field_name, score in result['field_scores'].items():
    print(f"  {field_name:20s}: {score:3d}/100")

print("\n" + "=" * 60)
print(f"Expected Decision: ACCEPT (all fields match perfectly)")
print(f"Actual Decision:   {result['decision']}")
print("=" * 60)
