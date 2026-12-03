@echo off
echo ================================================
echo    Restarting Learning Platform
echo ================================================
echo.
echo Stopping any running Streamlit instances...
taskkill /F /IM streamlit.exe 2>nul
timeout /t 2 /nobreak >nul
echo.
echo Starting Streamlit app...
echo.
cd /d "%~dp0"
call .venv\Scripts\activate.bat
streamlit run app.py
