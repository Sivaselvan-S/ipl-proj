# 🛡️ Sentinel IDP System

> **Intelligent Document Processing with Self-Correcting Hallucination Gate**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📋 Overview

Sentinel is an autonomous Intelligent Document Processing (IDP) system featuring a unique **HallucinationJudge** mechanism that validates LLM extractions against OCR ground truth, ensuring data integrity before database commits.

### Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     SENTINEL IDP PIPELINE                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────┐    ┌──────────┐    ┌───────────────────────────┐ │
│  │ Document │───▶│  OCR     │───▶│    EXTRACTION LAYER      │ │
│  │  Upload  │    │ (EasyOCR)│    │    (LLM Processing)      │ │
│  └──────────┘    └──────────┘    └────────────┬──────────────┘ │
│                                               │                 │
│                                               ▼                 │
│                  ┌────────────────────────────────────────────┐ │
│                  │         🔒 HALLUCINATION GATE              │ │
│                  │   ┌─────────────────────────────────────┐  │ │
│                  │   │  HallucinationJudge                 │  │ │
│                  │   │  • Fuzzy String Matching (thefuzz)  │  │ │
│                  │   │  • Trust Score Calculation          │  │ │
│                  │   │  • Decision Engine                  │  │ │
│                  │   └─────────────────────────────────────┘  │ │
│                  └──────────────┬─────────────────────────────┘ │
│                                 │                               │
│         ┌───────────────────────┼───────────────────────┐      │
│         ▼                       ▼                       ▼      │
│   ┌──────────┐           ┌──────────┐            ┌──────────┐  │
│   │ ✅ ACCEPT │           │ ⚠️ REVIEW │            │ ❌ REJECT │  │
│   │ Score≥85%│           │ 60-84%   │            │ Score<60%│  │
│   │ Auto-save│           │ Human QA │            │ Re-extract│  │
│   └──────────┘           └──────────┘            └──────────┘  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)

### Installation

```bash
# Clone or navigate to project directory
cd c:\Users\shiva\IP

# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows)
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Run Tests

```bash
python -m pytest tests/ -v
```

### Quick Usage

```python
from sentinel.core.hallucination_judge import HallucinationJudge

# Initialize the judge
judge = HallucinationJudge()

# Sample OCR text (what the scanner captured)
ocr_text = """
INVOICE
Invoice Number: INV-2024-00142
Date: January 15, 2024
Total Amount: $1,234.56
Vendor: Acme Corporation
"""

# LLM extracted fields (what the AI interpreted)
extracted_fields = {
    "invoice_number": "INV-2024-00142",
    "date": "January 15, 2024",
    "total_amount": "$1,234.56",
    "vendor_name": "Acme Corporation"
}

# Verify extraction
result = judge.verify_extraction(ocr_text, extracted_fields)

print(f"Trust Score: {result.trust_score:.2%}")
print(f"Decision: {result.decision}")
```

---

## 📁 Project Structure

```
sentinel/
├── core/
│   └── hallucination_judge.py   # Trust Score calculation engine
├── models/
│   └── verification_result.py   # Pydantic data models
└── utils/
    └── text_processing.py       # Text normalization utilities
tests/
└── test_hallucination_judge.py  # Unit tests
```

---

## 🎯 Development Roadmap

| Phase | Component | Status |
|-------|-----------|--------|
| 1 | Core Logic - HallucinationJudge | 🔄 In Progress |
| 2 | Zero-Shot Classifier (sentence-transformers) | ⏳ Planned |
| 3 | FastAPI Backend | ⏳ Planned |
| 4 | React Forensic UI | ⏳ Planned |

---

## 📜 License

MIT License - See [LICENSE](LICENSE) for details.
