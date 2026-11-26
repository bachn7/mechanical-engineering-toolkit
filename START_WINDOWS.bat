@echo off
cd /d "%~dp0"
where python >nul 2>nul || (echo Install Python 3.10 or later and add it to PATH. & pause & exit /b 1)
if not exist .venv\Scripts\python.exe python -m venv .venv
if errorlevel 1 goto fail
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto fail
.venv\Scripts\python.exe -m streamlit run app.py
if errorlevel 1 goto fail
exit /b 0
:fail
echo Setup or startup failed. See the error above.
pause
exit /b 1
