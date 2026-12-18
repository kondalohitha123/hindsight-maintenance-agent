@echo off
cd /d "%~dp0"
echo ============================================
echo   Hindsight Agent - automatic setup and test
echo ============================================

where python >nul 2>nul
if %errorlevel%==0 (set PY=python) else (set PY=py -3)

if not exist venv (
  echo [1/3] Creating virtual environment...
  %PY% -m venv venv
) else (
  echo [1/3] Virtual environment found.
)

call venv\Scripts\activate

echo [2/3] Installing libraries (first time takes about a minute)...
python -m pip install -q --disable-pip-version-check -r requirements.txt

echo [3/3] Running the memory test...
echo.
python test_hindsight.py
echo.
pause
