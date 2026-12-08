@echo off
setlocal
cd /d "%~dp0"
echo ==========================================
echo AzrioTrade - safe PAPER dashboard launcher
echo ==========================================
where py >nul 2>nul
if errorlevel 1 (echo Python Launcher not found. Install Python 3.13.& pause & exit /b 1)
py -3.13 --version
if errorlevel 1 (echo Python 3.13 is required.& pause & exit /b 1)
if not exist ".venv\Scripts\python.exe" (
  py -3.13 -m venv .venv
  if errorlevel 1 goto :failed
)
call ".venv\Scripts\activate.bat"
if errorlevel 1 goto :failed
python -m pip install --upgrade pip
if errorlevel 1 goto :failed
python -m pip install -r requirements.txt
if errorlevel 1 goto :failed
python -m unittest discover -s tests -v
if errorlevel 1 (echo Tests failed. Dashboard was NOT started.& pause & exit /b 1)
echo Starting PAPER dashboard at http://127.0.0.1:5000
python web_dashboard.py
goto :eof
:failed
echo Setup failed. Dashboard was NOT started.
pause
exit /b 1
