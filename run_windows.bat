@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  echo Creating Python virtual environment...
  py -3 -m venv .venv
  if errorlevel 1 goto error
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
if errorlevel 1 goto error
pip install -r requirements.txt
if errorlevel 1 goto error
echo Starting Drone Security Analyst...
streamlit run app.py
goto end
:error
echo Setup failed. Check that Python 3.10+ and internet access are available.
pause
:end
endlocal
