# Sentinel IDP - Quick Start Script
# Run this to set up and start both backend and frontend

Write-Host "═══════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  SENTINEL IDP - COMPLETE SYSTEM STARTUP" -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment exists
if (-Not (Test-Path ".venv")) {
    Write-Host "❌ Virtual environment not found!" -ForegroundColor Red
    Write-Host "Please run: python -m venv .venv" -ForegroundColor Yellow
    exit 1
}

# Activate virtual environment
Write-Host "🔧 Activating Python environment..." -ForegroundColor Green
& ".venv\Scripts\Activate.ps1"

# Install backend dependencies
Write-Host "📦 Installing backend dependencies..." -ForegroundColor Green
pip install -q fastapi uvicorn

# Check if frontend exists
if (-Not (Test-Path "frontend\package.json")) {
    Write-Host "❌ Frontend not found!" -ForegroundColor Red
    exit 1
}

# Install frontend dependencies if needed
if (-Not (Test-Path "frontend\node_modules")) {
    Write-Host "📦 Installing frontend dependencies (first time only)..." -ForegroundColor Green
    Set-Location frontend
    npm install
    Set-Location ..
}

Write-Host ""
Write-Host "═══════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  STARTING SERVICES" -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

# Start backend in background
Write-Host "🚀 Starting Backend API (port 8000)..." -ForegroundColor Green
$backend = Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD'; .venv\Scripts\Activate.ps1; python backend_api.py" -PassThru

# Wait for backend to start
Start-Sleep -Seconds 3

# Start frontend in background
Write-Host "🎨 Starting Frontend (port 3000)..." -ForegroundColor Green
$frontend = Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\frontend'; npm run dev" -PassThru

# Wait for frontend to start
Start-Sleep -Seconds 5

Write-Host ""
Write-Host "═══════════════════════════════════════════════════" -ForegroundColor Green
Write-Host "  ✅ SENTINEL IDP IS RUNNING!" -ForegroundColor Green
Write-Host "═══════════════════════════════════════════════════" -ForegroundColor Green
Write-Host ""
Write-Host "🌐 Frontend: " -NoNewline
Write-Host "http://localhost:3000" -ForegroundColor Cyan
Write-Host "🔌 Backend:  " -NoNewline
Write-Host "http://localhost:8000" -ForegroundColor Cyan
Write-Host ""
Write-Host "📖 Press Ctrl+C in each window to stop services" -ForegroundColor Yellow
Write-Host ""
Write-Host "🎯 Opening browser in 3 seconds..." -ForegroundColor Green
Start-Sleep -Seconds 3

# Open browser
Start-Process "http://localhost:3000"

Write-Host "✨ Enjoy your premium forensic UI! 🎨" -ForegroundColor Magenta
