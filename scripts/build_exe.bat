@echo off
setlocal enabledelayedexpansion

cd /d "%~dp0.."

if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] .venv not found. Run run_local.bat or create .venv first.
    exit /b 1
)

call ".venv\Scripts\activate.bat"

echo [1/4] Running automated unit test suite...
pytest -v
if errorlevel 1 (
    echo [ERROR] Unit tests failed. Aborting build.
    exit /b 1
)

echo [2/4] Ensuring application icon asset is up to date...
python scripts\generate_icon.py
if errorlevel 1 (
    echo [ERROR] Icon generation failed.
    exit /b 1
)

echo [3/4] Compiling standalone executable with PyInstaller...
pyinstaller --clean --noconfirm build_windows.spec
if errorlevel 1 (
    echo [ERROR] PyInstaller build failed.
    exit /b 1
)

echo [4/4] Verifying output binary...
if not exist "dist\ResumeAtsMatcher.exe" (
    echo [ERROR] Expected output dist\ResumeAtsMatcher.exe was not found.
    exit /b 1
)

echo [SUCCESS] Built standalone executable: %CD%\dist\ResumeAtsMatcher.exe
exit /b 0
