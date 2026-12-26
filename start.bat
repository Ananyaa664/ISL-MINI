@echo off
title Complete Indian Sign Language (ISL) System
cd /d "%~dp0"
echo.
echo =====================================================================
echo   Complete Indian Sign Language (ISL) Integrated Application
echo   Contributors: Aafia (Recognition) + Ananya (Dictionary/Learning)
echo                 + Mehek (Communication & Hospital Mode)
echo =====================================================================
echo.

if exist "..\.venv\Scripts\python.exe" (
    set "PY=..\.venv\Scripts\python.exe"
) else if exist ".venv\Scripts\python.exe" (
    set "PY=.venv\Scripts\python.exe"
) else (
    set "PY=python"
)

echo Using Python: %PY%
echo Starting unified server at http://localhost:8000 ...
echo The browser will open automatically once AI models finish loading.
echo Press Ctrl+C to stop the server.
echo.

start "" /b "%PY%" scripts\open_when_ready.py
"%PY%" -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
pause
