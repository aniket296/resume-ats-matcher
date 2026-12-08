@echo off
setlocal enabledelayedexpansion

cd /d "%~dp0.."

echo ==============================================================
echo  Resume ^& Keyword ATS Matcher - Windows Installer Build
echo ==============================================================
echo.

call "%~dp0build_exe.bat"
if errorlevel 1 (
    echo [ERROR] Executable build failed. Cannot proceed to installer packaging.
    exit /b 1
)

set "ISCC_EXE="

if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" (
    set "ISCC_EXE=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
) else if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" (
    set "ISCC_EXE=%ProgramFiles%\Inno Setup 6\ISCC.exe"
) else if exist "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" (
    set "ISCC_EXE=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
) else (
    for %%I in (ISCC.exe) do (
        if not "%%~$PATH:I"=="" set "ISCC_EXE=%%~$PATH:I"
    )
)

if "%ISCC_EXE%"=="" (
    echo.
    echo [NOTICE] Inno Setup 6 ^(ISCC.exe^) was not found on this machine.
    echo          Your standalone executable is ready at:
    echo            %CD%\dist\ResumeAtsMatcher.exe
    echo.
    echo          To build the Windows Setup Installer ^(.exe^), install Inno Setup 6 from:
    echo            https://jrsoftware.org/isdl.php
    echo          and re-run scripts\build_installer.bat.
    exit /b 0
)

echo [INFO] Found Inno Setup Compiler: %ISCC_EXE%
"%ISCC_EXE%" "installer\setup.iss"
if errorlevel 1 (
    echo [ERROR] Inno Setup compilation failed.
    exit /b 1
)

echo.
echo [SUCCESS] Windows Installer created at:
echo           %CD%\dist_installer\ResumeAtsMatcher_Setup.exe
exit /b 0
