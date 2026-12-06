@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo The Windows Python launcher was not found.
  echo Install Python 3.13, with the launcher included, and try again.
  pause
  exit /b 1
)
if not exist .venv\Scripts\python.exe (
  echo Creating local Python 3.13 environment...
  py -3.13 -m venv .venv
  if errorlevel 1 goto fail
)
echo Checking project dependencies...
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto fail
echo.
echo Starting Identity Relationship and Attack Path Explorer. Select datasets inside the browser Data Source panel.
.venv\Scripts\python.exe app.py
if errorlevel 1 goto fail
exit /b 0
:fail
echo.
echo Setup, import validation, or application startup failed.
echo Review README_LOCAL_TESTS.md and the message above.
pause
exit /b 1
