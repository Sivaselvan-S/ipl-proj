# Sentinel IDP - Manual Start Instructions

## Option 1: Quick Start (Automated) ⚡

```powershell
# From project root
.\start_sentinel.ps1
```

This will:
- Activate virtual environment
- Install dependencies
- Start backend (port 8000)
- Start frontend (port 3000)
- Open browser automatically

---

## Option 2: Manual Start (Step-by-Step) 📋

### Terminal 1: Backend API

```powershell
# Navigate to project root
cd c:\Users\deepa\ipl-proj

# Activate virtual environment
.venv\Scripts\Activate.ps1

# Install FastAPI if needed
pip install fastapi uvicorn

# Start backend
python backend_api.py
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

### Terminal 2: Frontend

```powershell
# Navigate to frontend folder
cd c:\Users\deepa\ipl-proj\frontend

# Install dependencies (first time only)
npm install

# Start development server
npm run dev
```

You should see:
```
✓ Ready in 2.5s
○ Local: http://localhost:3000
```

### Open Browser

Visit: **http://localhost:3000**

---

## Testing the System 🧪

1. Click **"Load sample"** button (top-right)
2. Click **"Run Verification"**
3. Watch the smooth animations reveal:
   - Trust Score: 100.0%
   - Decision: ACCEPT (green glow)
   - Field scores: All 100/100

---

## Stopping Services 🛑

Press `Ctrl+C` in each terminal window.

---

## Troubleshooting 🔧

### Backend Issues

**"ModuleNotFoundError: No module named 'fastapi'"**
```powershell
pip install fastapi uvicorn
```

**"Port 8000 already in use"**
```powershell
# Find and kill process
netstat -ano | findstr :8000
taskkill /PID <process_id> /F
```

### Frontend Issues

**"npm: command not found"**
- Install Node.js from https://nodejs.org/

**"Port 3000 already in use"**
- Edit `frontend/package.json`:
  ```json
  "dev": "next dev -p 3001"
  ```

**"Cannot connect to verification service"**
- Make sure backend is running
- Visit http://localhost:8000/health
- Should return: `{"status": "healthy"}`

---

## Architecture 🏗️

```
┌──────────────┐         HTTP POST          ┌──────────────┐
│              │    /verify (JSON)          │              │
│   Next.js    │ ────────────────────────▶  │   FastAPI    │
│   Frontend   │                            │   Backend    │
│ (Port 3000)  │ ◀────────────────────────  │ (Port 8000)  │
│              │    Verification Result     │              │
└──────────────┘                            └──────────────┘
                                                    │
                                                    ▼
                                            ┌──────────────┐
                                            │ Hallucination│
                                            │    Judge     │
                                            │  (Phase 1)   │
                                            └──────────────┘
```

---

## What You Can Do ✨

### Test Perfect Match
OCR and fields match exactly → ACCEPT (green glow)

### Test Partial Hallucination
Some fields don't match → REVIEW (amber glow)

### Test Complete Hallucination
Most/all fields wrong → REJECT (red glow)

---

## Design Features 🎨

Watch for these premium touches:
- **Slow gradient drift** (20-second cycle)
- **Breathing glow effects** (3-second pulse)
- **Staggered card animations** (100ms delay each)
- **Smooth score gauge fill** (1-second duration)
- **Glass morphism panels** (backdrop blur)
- **Soft night darkness** (not pure black)

---

## Next Steps 🚀

Once the system is running:

1. **Experiment with data**
   - Try different OCR texts
   - Test hallucinated fields
   - See how scores change

2. **Customize design**
   - Edit colors in `tailwind.config.js`
   - Change fonts in `layout.tsx`
   - Adjust animations in components

3. **Explore code**
   - Read `FRONTEND_GUIDE.md` for design philosophy
   - Check `API_DOCUMENTATION.md` for backend details
   - See `DETAILED_EXPLANATION.md` for full system

---

**Ready to detect hallucinations with style! 🎭**
