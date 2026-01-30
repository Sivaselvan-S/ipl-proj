# HallucinationJudge API Documentation

## Overview
The `HallucinationJudge` is the core verification engine that validates LLM-extracted fields against OCR ground truth.

---

## Class: `HallucinationJudge`

### Constructor
```python
judge = HallucinationJudge()
```
No parameters required. The judge uses default thresholds (85 for ACCEPT, 60 for REVIEW).

---

## Main Method: `verify_extraction()`

### Signature
```python
def verify_extraction(
    self,
    ocr_text: str,
    extracted_fields: dict[str, str]
) -> dict
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `ocr_text` | `str` | Full OCR text from the document |
| `extracted_fields` | `dict[str, str]` | Dictionary mapping field names to extracted values |

### Returns

Returns a dictionary with the following structure:

```python
{
    "trust_score": float,        # 0.00 to 100.00, rounded to 2 decimals
    "field_scores": dict,        # {field_name: score (0-100)}
    "decision": str              # "ACCEPT", "REVIEW", or "REJECT"
}
```

### Decision Rules

| Decision | Trust Score Range | Meaning |
|----------|-------------------|---------|
| `ACCEPT` | ≥ 85 | High confidence - safe to auto-commit |
| `REVIEW` | 60 - 84 | Medium confidence - flag for human review |
| `REJECT` | < 60 | Low confidence - likely hallucination |

---

## Helper Functions

These functions are also exported and can be used independently:

### `normalize_text(text: str) -> str`

Normalizes text for comparison.

**Example:**
```python
from sentinel.core.hallucination_judge import normalize_text

result = normalize_text("INVOICE  #123!!")
# Returns: "invoice 123"
```

### `calculate_field_similarity(ocr_text: str, field_value: str) -> int`

Calculates similarity between a field value and OCR text.

**Example:**
```python
from sentinel.core.hallucination_judge import calculate_field_similarity

score = calculate_field_similarity(
    ocr_text="Invoice: INV-001",
    field_value="INV-001"
)
# Returns: 100
```

### `calculate_trust_score(field_scores: dict[str, int]) -> float`

Calculates overall trust score from field scores.

**Example:**
```python
from sentinel.core.hallucination_judge import calculate_trust_score

trust_score = calculate_trust_score({
    "field1": 100,
    "field2": 80,
    "field3": 90
})
# Returns: 90.0
```

### `get_decision(trust_score: float) -> str`

Converts trust score to decision.

**Example:**
```python
from sentinel.core.hallucination_judge import get_decision

decision = get_decision(92.5)
# Returns: "ACCEPT"
```

---

## Complete Examples

### Example 1: Perfect Match (ACCEPT)

```python
from sentinel.core.hallucination_judge import HallucinationJudge

judge = HallucinationJudge()

ocr_text = "Invoice: INV-001 Total: $500.00 Date: 2024-01-15"
extracted_fields = {
    "invoice_number": "INV-001",
    "total": "$500.00",
    "date": "2024-01-15"
}

result = judge.verify_extraction(ocr_text, extracted_fields)

print(result)
# Output:
# {
#     'trust_score': 100.0,
#     'field_scores': {
#         'invoice_number': 100,
#         'total': 100,
#         'date': 100
#     },
#     'decision': 'ACCEPT'
# }
```

### Example 2: Partial Match (REVIEW)

```python
from sentinel.core.hallucination_judge import HallucinationJudge

judge = HallucinationJudge()

ocr_text = "Invoice: INV-001 Total: $500.00"
extracted_fields = {
    "invoice_number": "INV-001",
    "total": "$500.00",
    "vendor": "Acme Corp"  # Not in OCR!
}

result = judge.verify_extraction(ocr_text, extracted_fields)

print(result)
# Output:
# {
#     'trust_score': 66.67,  # Average of 100, 100, 0
#     'field_scores': {
#         'invoice_number': 100,
#         'total': 100,
#         'vendor': 0
#     },
#     'decision': 'REVIEW'
# }
```

### Example 3: Hallucination (REJECT)

```python
from sentinel.core.hallucination_judge import HallucinationJudge

judge = HallucinationJudge()

ocr_text = "Invoice: INV-001 Total: $500.00"
extracted_fields = {
    "invoice_number": "XYZ-999",  # Wrong!
    "total": "$9999.99",          # Wrong!
    "vendor": "FakeCorp"          # Not there!
}

result = judge.verify_extraction(ocr_text, extracted_fields)

print(result)
# Output:
# {
#     'trust_score': 25.33,  # Very low
#     'field_scores': {
#         'invoice_number': 33,
#         'total': 42,
#         'vendor': 1
#     },
#     'decision': 'REJECT'
# }
```

### Example 4: Case Insensitive Matching

```python
from sentinel.core.hallucination_judge import HallucinationJudge

judge = HallucinationJudge()

ocr_text = "INVOICE NUMBER: INV-2024-001"
extracted_fields = {
    "invoice_number": "inv-2024-001"  # lowercase
}

result = judge.verify_extraction(ocr_text, extracted_fields)

print(result)
# Output:
# {
#     'trust_score': 100.0,  # Normalization handles case
#     'field_scores': {
#         'invoice_number': 100
#     },
#     'decision': 'ACCEPT'
# }
```

---

## Integration Patterns

### Pattern 1: Pre-Database Commit Validation

```python
def save_extraction_to_database(ocr_text, extracted_data):
    """Save extraction only if it passes validation"""
    judge = HallucinationJudge()
    result = judge.verify_extraction(ocr_text, extracted_data)
    
    if result['decision'] == 'ACCEPT':
        database.save(extracted_data)
        return {'status': 'saved', 'trust_score': result['trust_score']}
    elif result['decision'] == 'REVIEW':
        queue_for_human_review(extracted_data, result)
        return {'status': 'queued_for_review', 'trust_score': result['trust_score']}
    else:  # REJECT
        trigger_re_extraction(ocr_text)
        return {'status': 'rejected', 'trust_score': result['trust_score']}
```

### Pattern 2: Field-Level Confidence Reporting

```python
def generate_confidence_report(ocr_text, extracted_fields):
    """Generate detailed confidence report for each field"""
    judge = HallucinationJudge()
    result = judge.verify_extraction(ocr_text, extracted_fields)
    
    report = {
        'overall': {
            'trust_score': result['trust_score'],
            'decision': result['decision']
        },
        'fields': []
    }
    
    for field_name, score in result['field_scores'].items():
        confidence = 'HIGH' if score >= 85 else 'MEDIUM' if score >= 60 else 'LOW'
        report['fields'].append({
            'name': field_name,
            'value': extracted_fields[field_name],
            'score': score,
            'confidence': confidence
        })
    
    return report
```

---

## Error Handling

The implementation handles edge cases gracefully:

```python
# Empty strings
result = judge.verify_extraction("", {})
# Returns: {'trust_score': 0.0, 'field_scores': {}, 'decision': 'REJECT'}

# Empty field values
result = judge.verify_extraction("Invoice: INV-001", {"number": ""})
# Returns field score of 0 for empty field

# Special characters
result = judge.verify_extraction("Total: $1,234.56", {"total": "$1234.56"})
# Returns: 100 (normalization removes commas)
```

---

## Performance Characteristics

- **Time Complexity**: O(n × m) where n = number of fields, m = OCR text length
- **Space Complexity**: O(n) for storing field scores
- **Typical Latency**: < 100ms for documents with 10-20 fields

---

## Thread Safety

The `HallucinationJudge` class is stateless and thread-safe:

```python
# Safe to use across multiple threads
judge = HallucinationJudge()

# Can process multiple documents concurrently
with ThreadPoolExecutor() as executor:
    results = executor.map(
        lambda doc: judge.verify_extraction(doc['ocr'], doc['fields']),
        documents
    )
```

---

## Testing

Run the test suite:

```bash
# Unit tests
python -m pytest tests/test_hallucination_judge.py -v

# Quick validation
python test_implementation.py

# Edge cases
python test_edge_cases.py

# Final verification
python final_verification.py
```

---

## Dependencies

```python
# Required
from thefuzz import fuzz  # Fuzzy string matching

# Standard library
import re  # Text normalization
```

Install with:
```bash
pip install thefuzz>=0.22.1 python-Levenshtein>=0.25.1
```
