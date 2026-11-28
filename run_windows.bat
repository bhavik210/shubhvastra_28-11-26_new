@echo off
setlocal
cd /d "%~dp0"
echo ================================================
echo SHUBHVASTRA - Order Management Software
echo ================================================
where python >nul 2>nul
if errorlevel 1 (
  echo Python is not installed or not added to PATH.
  echo Install Python 3.10 or newer from https://www.python.org/downloads/windows/
  echo During installation, tick: Add python.exe to PATH
  pause
  exit /b 1
)
echo Installing / checking required Python packages...
python -m pip install --upgrade pip
if errorlevel 1 goto install_error
python -m pip install -r requirements.txt
if errorlevel 1 goto install_error
echo Starting Shubhvastra in your browser...
python -m streamlit run app.py
if errorlevel 1 goto run_error
exit /b 0
:install_error
echo.
echo Package installation failed. Check internet connection and Python installation.
pause
exit /b 1
:run_error
echo.
echo App stopped with an error. Keep this window open and share the full error screenshot.
pause
exit /b 1
