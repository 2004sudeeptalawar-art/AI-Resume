@echo off
title AI Resume Screening Agent - Test Suite
echo ============================================================
echo   RUNNING COMPLETE TEST SUITE (11 TESTS + LIVE AI AGENT)
echo ============================================================
echo.
echo [1/2] Running automated test suite...
python -u test_agent.py
echo.
echo [2/2] Running standalone AI agent test with live inference...
python -u test_ai_agent.py
echo.
echo ============================================================
echo   ALL TESTS FINISHED
echo ============================================================
pause
