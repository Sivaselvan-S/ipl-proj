"""
Test edge cases and different scenarios for HallucinationJudge
"""

from sentinel.core.hallucination_judge import HallucinationJudge

def test_scenario(name, ocr_text, extracted_fields, expected_decision):
    """Run a test scenario and display results"""
    judge = HallucinationJudge()
    result = judge.verify_extraction(ocr_text, extracted_fields)
    
    status = "✓ PASS" if result['decision'] == expected_decision else "✗ FAIL"
    
    print(f"\n{'='*70}")
    print(f"TEST: {name}")
    print(f"{'='*70}")
    print(f"Trust Score: {result['trust_score']}")
    print(f"Decision: {result['decision']} (Expected: {expected_decision}) {status}")
    print(f"\nField Scores:")
    for field_name, score in result['field_scores'].items():
        print(f"  {field_name:25s}: {score:3d}/100")
    return result['decision'] == expected_decision


# Test 1: Perfect match (ACCEPT)
print("\n" + "="*70)
print("RUNNING EDGE CASE TESTS")
print("="*70)

test1_pass = test_scenario(
    name="Perfect Match - All fields exact",
    ocr_text="Invoice: INV-001 Date: 2024-01-15 Total: $500.00",
    extracted_fields={
        "invoice_number": "INV-001",
        "date": "2024-01-15",
        "total": "$500.00"
    },
    expected_decision="ACCEPT"
)

# Test 2: Partial hallucination (REVIEW)
test2_pass = test_scenario(
    name="Partial Hallucination - One wrong field",
    ocr_text="Invoice: INV-001 Date: 2024-01-15 Total: $500.00",
    extracted_fields={
        "invoice_number": "INV-001",
        "date": "2024-01-15",
        "total": "$999.99"  # Wrong amount
    },
    expected_decision="REVIEW"
)

# Test 3: Complete hallucination (REJECT)
test3_pass = test_scenario(
    name="Complete Hallucination - All wrong",
    ocr_text="Invoice: INV-001 Date: 2024-01-15 Total: $500.00",
    extracted_fields={
        "invoice_number": "XYZ-999",
        "date": "2099-12-31",
        "vendor": "FakeCompany Inc"
    },
    expected_decision="REJECT"
)

# Test 4: Case and spacing differences (should still ACCEPT)
test4_pass = test_scenario(
    name="Normalization Test - Different case/spacing",
    ocr_text="INVOICE   NUMBER:  INV-2024-001",
    extracted_fields={
        "invoice_number": "inv-2024-001"  # lowercase, no extra spaces
    },
    expected_decision="ACCEPT"
)

# Test 5: Special characters handling
test5_pass = test_scenario(
    name="Special Characters Test",
    ocr_text="Total Amount: $1,234.56 (USD)",
    extracted_fields={
        "total_amount": "$1234.56"  # No comma
    },
    expected_decision="ACCEPT"
)

# Test 6: Empty field
test6_pass = test_scenario(
    name="Empty Field Test",
    ocr_text="Invoice: INV-001",
    extracted_fields={
        "invoice_number": "INV-001",
        "notes": ""  # Empty field
    },
    expected_decision="REVIEW"  # Empty field gets 0, brings down average
)

# Test 7: Boundary test - exactly 85 should ACCEPT
test7_ocr = "Invoice INV-001 Total: $500.00 Date: 2024-01-15 Vendor: Acme Corp"
test7_pass = test_scenario(
    name="Boundary Test - Near threshold",
    ocr_text=test7_ocr,
    extracted_fields={
        "invoice_number": "INV-001",
        "total": "$500.00",
        "date": "2024-01-15",
        "vendor": "ACME"  # Slightly different
    },
    expected_decision="ACCEPT"
)

# Summary
print(f"\n{'='*70}")
print("TEST SUMMARY")
print(f"{'='*70}")
all_tests = [test1_pass, test2_pass, test3_pass, test4_pass, test5_pass, test6_pass, test7_pass]
passed = sum(all_tests)
total = len(all_tests)
print(f"Passed: {passed}/{total}")
print(f"Status: {'ALL TESTS PASSED ✓' if passed == total else 'SOME TESTS FAILED ✗'}")
print(f"{'='*70}\n")
