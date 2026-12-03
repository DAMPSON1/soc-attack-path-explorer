@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
 echo Run START_WINDOWS.bat once first to install requirements.
 pause
 exit /b 1
)
.venv\Scripts\python.exe -m unittest discover -s tests -v
pause
