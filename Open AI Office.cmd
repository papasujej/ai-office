@echo off
rem Starts AI Office if needed and opens its page in your browser. You can close this window afterwards.
setlocal EnableExtensions DisableDelayedExpansion
title AI Office
cd /d "%~dp0" 2>nul
if errorlevel 1 goto nofolder
if not exist "studio\app\launch.py" goto unpack
if not exist "studio\app\.venv\Scripts\python.exe" goto setup
set "PYTHONPATH="
set "PYTHONHOME="
set "PYTHONUTF8=1"
"studio\app\.venv\Scripts\python.exe" -B studio\app\launch.py open %*
if not "%errorlevel%"=="0" goto failed
exit /b 0
:setup
echo AI Office is not set up yet. Double-click "Set up AI Office.cmd" first.
goto failed
:unpack
echo Files are missing next to this one. Right-click the ZIP, choose "Extract All",
echo and use the files in the new folder.
goto failed
:nofolder
echo Windows cannot work inside this folder. Copy the whole AI Office folder
echo to a short place on this PC such as C:\AI Office and set it up there.
:failed
echo.
pause
exit /b 1
