@echo off
title AI Resume Screening Agent
echo ============================================================
echo   AI RESUME SCREENING AGENT - 1-CLICK LAUNCHER
echo ============================================================
echo.
echo Installing / verifying dependencies...
python -m pip install -r requirements.txt
echo.
echo Launching Streamlit web dashboard at http://localhost:8501 ...
python -m streamlit run app.py
pause
