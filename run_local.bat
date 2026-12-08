@echo off
setlocal enabledelayedexpansion

cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [INFO] Virtual environment not found. Creating .venv...
    python -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Failed to create .venv. Ensure Python 3.11+ is on PATH.
        pause
        exit /b 1
    )
    echo [INFO] Installing dependencies from requirements.txt...
    ".venv\Scripts\pip.exe" install --upgrade pip
    ".venv\Scripts\pip.exe" install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Dependency installation failed.
        pause
        exit /b 1
    )
)

if not exist "assets\app_icon.ico" (
    echo [INFO] Generating application icon...
    ".venv\Scripts\python.exe" scripts\generate_icon.py
)

echo [INFO] Launching Resume ^& Keyword ATS Matcher Utility...
".venv\Scripts\python.exe" -m src.main
endlocal
