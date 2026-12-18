@echo off
cd /d "%~dp0"
echo ============================================
echo   Maintenance Memory Assistant
echo ============================================
where python >nul 2>nul
if %errorlevel%==0 (set PY=python) else (set PY=py -3)
if not exist venv ( %PY% -m venv venv )
call venv\Scripts\activate
echo Installing libraries (first time takes a few minutes)...
python -m pip install -q --disable-pip-version-check -r requirements.txt
if not exist "%USERPROFILE%\.streamlit\credentials.toml" (
  mkdir "%USERPROFILE%\.streamlit" 2>nul
  echo [general]> "%USERPROFILE%\.streamlit\credentials.toml"
  echo email = "">> "%USERPROFILE%\.streamlit\credentials.toml"
)
if not exist .seeded (
  python seed_memory.py
  if errorlevel 1 ( pause & exit /b 1 )
  type nul > .seeded
)
echo Opening the app in your browser...
streamlit run app.py
pause
