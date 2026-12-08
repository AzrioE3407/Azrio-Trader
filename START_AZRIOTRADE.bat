@echo off
setlocal
cd /d "%~dp0"
echo ==========================================
echo AzrioTrade - safe PAPER dashboard launcher
echo ==========================================

where py >nul 2>nul
if errorlevel 1 (
  echo Python Launcher "py" not found. Install Python 3.13 first.
  pause
  exit /b 1
)

py -3.13 --version
if errorlevel 1 (
  echo Python 3.13 is required.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo Creating virtual environment...
  py -3.13 -m venv .venv
  if errorlevel 1 goto :failed
)

call ".venv\Scripts\activate.bat"
if errorlevel 1 goto :failed

echo Installing project dependencies...
python -m pip install --upgrade pip
if errorlevel 1 goto :failed
python -m pip install -r requirements.txt
if errorlevel 1 goto :failed

echo Running safety tests...
python -m unittest discover -s tests -v
if errorlevel 1 (
  echo Safety tests failed. Dashboard was NOT started.
  pause
  exit /b 1
)

echo.
echo Starting local dashboard at http://127.0.0.1:5000
echo This starts the dashboard only. PAPER monitor must be started manually.
python web_dashboard.py
goto :eof

:failed
echo Setup failed. Dashboard was NOT started.
pause
exit /b 1
