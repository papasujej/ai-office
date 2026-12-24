@echo off
rem Sets up AI Office inside this folder. Safe to run again: finished steps are skipped.
rem Programs such as Python are installed only after a clear yes. The work itself is in studio\app\install.py, which the Mac uses too.
setlocal EnableExtensions DisableDelayedExpansion
title Set up AI Office
set "AUTO="
set "AGREED="
for %%A in (%*) do if /i "%%~A"=="--yes" set "AUTO=1"
cd /d "%~dp0" 2>nul
if errorlevel 1 goto nofolder
if not exist "studio\app\install.py" goto unpack
if not exist "studio\app\team\host.py" goto unpack
if /i "%PROCESSOR_ARCHITECTURE%"=="ARM64" goto arm
if /i "%PROCESSOR_ARCHITEW6432%"=="ARM64" goto arm
set "PYTHONPATH="
set "PYTHONHOME="
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHON_MANAGER_AUTOMATIC_INSTALL=false"

call :find
if defined PYEXE goto run

echo These free programs are missing on this PC:
echo.
echo   Python 3.12, 64-bit
where node >nul 2>nul || echo   Node.js
where ffmpeg >nul 2>nul || echo   FFmpeg
if not exist "%SystemRoot%\System32\msvcp140.dll" echo   Microsoft Visual C++ runtime
echo.
where winget >nul 2>nul
if errorlevel 1 goto nowinget
if defined AUTO goto command
echo The setup can install them for you with winget, the installer tool of Windows.
echo Each program comes from its maker under its own license. Windows may ask for
echo permission, and winget may show license terms. Read those and answer them yourself.
echo A program that is there but too old is updated. They stay installed for all your apps.
echo.
choice /c YN /n /m "Install them now? Press Y for yes or N for no: "
if errorlevel 2 goto declined
if not errorlevel 1 goto declined
set "AGREED=--tools-agreed"
echo.
echo Installing Python 3.12
winget install --id Python.Python.3.12 --exact --source winget --scope user
call :find
if defined PYEXE goto run
echo.
echo Python 3.12 is still not found. Restart the PC and double-click this file again.
echo If that does not help, install the 64-bit version yourself:
echo   https://www.python.org/downloads/release/python-31210/
goto failed

:run
"%PYEXE%" %PYARG% -B studio\app\install.py %AGREED% %*
set "CODE=%errorlevel%"
echo.
if not defined AUTO pause
exit /b %CODE%

rem Looks for a 64-bit Python 3.12. The "python" that only opens the Microsoft Store fails this test, as it should.
:find
set "PYEXE="
set "PYARG="
call :try py -3.12
call :try "%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
call :try "%ProgramFiles%\Python312\python.exe"
call :try "%SystemDrive%\Python312\python.exe"
call :try python
call :try python3.12
exit /b 0
:try
if defined PYEXE exit /b 0
%1 %2 -B -c "import sys;sys.exit(0 if sys.version_info[:2]==(3,12) and sys.maxsize>2**32 else 1)" >nul 2>nul
if not "%errorlevel%"=="0" exit /b 0
set "PYEXE=%~1"
set "PYARG=%~2"
exit /b 0

:unpack
echo Files are missing next to this one. If you opened the ZIP by double-clicking it,
echo Windows only shows what is inside. Right-click the ZIP, choose "Extract All",
echo pick a short place such as C:\AI Office, and double-click this file there.
goto failed
:nofolder
echo Windows cannot work inside this folder. Copy the whole AI Office folder
echo to a short place on this PC such as C:\AI Office and try again there.
goto failed
:arm
echo This PC has an ARM processor. AI Office has never been tested on one, so the
echo setup stops here. It needs a PC with an Intel or AMD processor.
goto failed
:nowinget
echo winget, the installer tool of Windows, was not found. Open the Microsoft Store,
echo search for "App Installer", install or update it, and double-click this file again.
echo.
echo Or install Python 3.12 yourself ^(the 64-bit version^):
echo   https://www.python.org/downloads/release/python-31210/
goto failed
:command
echo With --yes the setup never installs programs by itself. Install Python with:
echo   winget install --id Python.Python.3.12 --exact --source winget --scope user
goto failed
:declined
echo.
echo Nothing was installed. You can run this again at any time.
goto failed
:failed
echo.
if not defined AUTO pause
exit /b 1
