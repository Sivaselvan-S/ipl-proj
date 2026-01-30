# 🛡️ Sentinel IDP System

> **Intelligent Document Processing with Premium Hallucination Detection**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Next.js 14](https://img.shields.io/badge/Next.js-14-black.svg)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📋 Overview

Sentinel is a complete IDP system featuring:
- **Backend**: HallucinationJudge engine (Phase 1)
- **Frontend**: Premium dark forensic UI (Phase 2)
- **API**: FastAPI bridge connecting both

Validates LLM extractions against OCR ground truth with a **human-crafted, design-forward interface**.

---

## 🚀 Quick Start (5 Minutes)

### One-Command Start

```powershell
.\start_sentinel.ps1
```

This automatically:
1. Activates Python environment
2. Installs dependencies
3. Starts backend (port 8000)
4. Starts frontend (port 3000)
5. Opens browser to http://localhost:3000

### Manual Start

**Terminal 1 - Backend:**
```powershell
.venv\Scripts\Activate.ps1
pip install fastapi uvicorn
python backend_api.py
```

**Terminal 2 - Frontend:**
```powershell
cd frontend
npm install
npm run dev
```

Visit **http://localhost:3000**

---

## 🎨 What Makes This Special

### Premium Frontend Design
- ✅ **Soft night darkness** - Not pure black (#050f1d)
- ✅ **Breathing animations** - 3-20 second cycles
- ✅ **Glass morphism** - Backdrop blur panels
- ✅ **Custom typography** - Inter + JetBrains Mono
- ✅ **Forensic aesthetic** - Inspecting intelligence, not forms

### NOT Generic
- ❌ No default Tailwind cards
- ❌ No Material UI components
- ❌ No harsh neon colors
- ❌ No AI dashboard sameness

**Every pixel is intentional.** See [FRONTEND_GUIDE.md](FRONTEND_GUIDE.md) for design philosophy.

---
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

# Access results
print(f"Trust Score: {result['trust_score']}")     # 100.0
print(f"Decision: {result['decision']}")           # ACCEPT
print(f"Field Scores: {result['field_scores']}")   # Individual scores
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

frontend/                        # Premium Next.js UI
├── app/
│   ├── layout.tsx              # Root with custom fonts
│   ├── page.tsx                # Main orchestration
│   └── globals.css             # Custom styles & animations
├── components/
│   ├── InspectionPanel.tsx     # OCR + Fields input
│   ├── VerificationResults.tsx # Results display
│   ├── TrustScoreGauge.tsx     # Animated score
│   ├── DecisionBadge.tsx       # ACCEPT/REVIEW/REJECT
│   └── FieldScoreCard.tsx      # Per-field breakdown
└── types/
    └── index.ts                # TypeScript interfaces

backend_api.py                   # FastAPI bridge
tests/                           # Test suite
```

---

## 🎯 Development Roadmap

| Phase | Component | Status |
|-------|-----------|--------|
| 1 | Core Logic - HallucinationJudge | ✅ Complete |
| 2 | Premium Frontend - Next.js UI | ✅ Complete |
| 3 | API Bridge - FastAPI | ✅ Complete |
| 4 | Semantic Similarity (sentence-transformers) | ⏳ Planned |
| 5 | Document Upload & Processing | ⏳ Planned |

---

## 📚 Documentation

- **[QUICK_START.md](QUICK_START.md)** - Fast setup guide
- **[COMPLETE_SETUP_GUIDE.md](COMPLETE_SETUP_GUIDE.md)** - Detailed instructions
- **[FRONTEND_GUIDE.md](FRONTEND_GUIDE.md)** - Design philosophy & customization
- **[FRONTEND_SUMMARY.md](FRONTEND_SUMMARY.md)** - Implementation overview
- **[API_DOCUMENTATION.md](API_DOCUMENTATION.md)** - Backend API reference
- **[DETAILED_EXPLANATION.md](DETAILED_EXPLANATION.md)** - Complete system explanation
- **[IMPLEMENTATION_REPORT.md](IMPLEMENTATION_REPORT.md)** - Core logic details

---

## 🎨 Design Philosophy

> "This UI should feel like a professional using a precision forensic  
> tool to inspect intelligence, not a casual user filling out a web form."

**Built with taste, not templates.** Every animation, color, and spacing choice reinforces this mood: calm, intelligent, confident.

---

## 📜 License

MIT License - See [LICENSE](LICENSE) for details.
