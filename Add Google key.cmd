@echo off
rem Saves your own Google key for the voices in the Windows Credential Manager. What you paste stays hidden.
setlocal EnableExtensions DisableDelayedExpansion
title Add Google key
cd /d "%~dp0" 2>nul
if errorlevel 1 goto setup
if not exist "studio\app\.venv\Scripts\python.exe" goto setup
set "PYTHONPATH="
set "PYTHONHOME="
set "PYTHONUTF8=1"
"studio\app\.venv\Scripts\python.exe" -B studio\app\install.py --key
set "CODE=%errorlevel%"
echo.
pause
exit /b %CODE%
:setup
echo AI Office is not set up yet. Double-click "Set up AI Office.cmd" first.
echo.
pause
exit /b 1
