@echo off
REM Quick script to run the No-Code Robotic Framework Dashboard
REM This file must be in the project root directory

echo.
echo ===================================
echo  No-Code Robotic Framework
echo  Dashboard Launcher
echo ===================================
echo.

REM Check if venv exists
if not exist "venv_robot\Scripts\activate.bat" (
    echo ERROR: venv_robot not found!
    echo Please ensure venv_robot folder exists in the project root.
    pause
    exit /b 1
)

REM Activate venv and run streamlit
call venv_robot\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment!
    pause
    exit /b 1
)

echo.
echo ✓ Virtual environment activated
echo ✓ Starting Dashboard...
echo.
echo Dashboard will open at: http://localhost:8501
echo.
echo IMPORTANT: Make sure CoppeliaSim is running with Play button pressed!
echo.

streamlit run dashboard.py

pause
