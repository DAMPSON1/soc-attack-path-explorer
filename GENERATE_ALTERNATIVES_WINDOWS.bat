@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  echo First run START_WINDOWS.bat to install dependencies.
  pause
  exit /b 1
)
.venv\Scripts\python.exe alternatives.py
if errorlevel 1 (
  echo Alternative generation failed.
  pause
  exit /b 1
)
echo Two HTML alternative views are available in alternative_outputs.
pause
