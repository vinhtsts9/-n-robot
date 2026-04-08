# Quick PowerShell script to run the No-Code Robotic Framework Dashboard
# Run this file with: powershell -File run_dashboard.ps1

Write-Host ""
Write-Host "===================================" -ForegroundColor Cyan
Write-Host " No-Code Robotic Framework" -ForegroundColor Cyan
Write-Host " Dashboard Launcher (PowerShell)" -ForegroundColor Cyan
Write-Host "===================================" -ForegroundColor Cyan
Write-Host ""

# Check if venv exists
if (-not (Test-Path "venv_robot\Scripts\Activate.ps1")) {
    Write-Host "ERROR: venv_robot not found!" -ForegroundColor Red
    Write-Host "Please ensure venv_robot folder exists in the project root." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Activate venv
try {
    & ".\venv_robot\Scripts\Activate.ps1"
    Write-Host "`n✓ Virtual environment activated" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Failed to activate virtual environment!" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Run streamlit
Write-Host "✓ Starting Dashboard..." -ForegroundColor Green
Write-Host ""
Write-Host "Dashboard will open at: http://localhost:8501" -ForegroundColor Yellow
Write-Host ""
Write-Host "IMPORTANT: Make sure CoppeliaSim is running with Play button pressed!" -ForegroundColor Magenta
Write-Host ""

streamlit run dashboard.py

Read-Host "Press Enter to exit"
