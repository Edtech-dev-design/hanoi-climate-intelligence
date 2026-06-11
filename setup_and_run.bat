@echo off
echo ========================================
echo Hanoi Planning Systems - Auto Setup
echo ========================================
echo.

rem Check if local virtual environment exists
if exist ".venv\Scripts\python.exe" (
    echo Found virtual environment in .venv. Using it!
    set "PYTHON_EXE=.venv\Scripts\python.exe"
    set "PIP_EXE=.venv\Scripts\pip.exe"
    set "STREAMLIT_EXE=.venv\Scripts\streamlit.exe"
) else (
    echo [1/5] Checking Python installation...
    python --version >nul 2>&1
    if %errorlevel% neq 0 (
        echo ERROR: Python is not installed or not in PATH!
        echo Please install Python from https://www.python.org/downloads/
        echo IMPORTANT: Check "Add Python to PATH" during installation.
        pause
        exit /b 1
    )
    
    echo Creating virtual environment .venv...
    python -m venv .venv
    if %errorlevel% neq 0 (
        echo ERROR: Failed to create virtual environment.
        pause
        exit /b 1
    )
    
    set "PYTHON_EXE=.venv\Scripts\python.exe"
    set "PIP_EXE=.venv\Scripts\pip.exe"
    set "STREAMLIT_EXE=.venv\Scripts\streamlit.exe"
)

echo.
echo Using Python path: %PYTHON_EXE%
%PYTHON_EXE% --version
echo.

echo [2/5] Installing/updating required libraries from requirements.txt...
%PIP_EXE% install -r requirements.txt --break-system-packages
if %errorlevel% neq 0 (
    echo ERROR: Failed to install libraries
    pause
    exit /b 1
)

echo Libraries installed/verified successfully!
echo.

echo ========================================================
echo [3/5] Running Controlled Diagnostics & Port Cleanups...
echo ========================================================
echo.
%PYTHON_EXE% preflight_check.py
if %errorlevel% neq 0 (
    echo.
    echo ERROR: Diagnostic checks failed. Startup aborted!
    echo Please resolve the errors shown above before starting.
    echo.
    pause
    exit /b 1
)

echo.
echo ========================================================
echo [4/5] Starting Hanoi Climate Intelligence System...
echo ========================================================
echo.
echo Launching the Premium AI-First Dashboard (UN Standards)...
echo Local address: http://localhost:8501
echo.
%PYTHON_EXE% server.py

pause
