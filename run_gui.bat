@echo off
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
  echo [ERROR] Virtual environment not found at .venv\Scripts\python.exe
  echo Create it first with: py -m venv .venv
  pause
  exit /b 1
)

echo Starting GUI...
".venv\Scripts\python.exe" -u "gui_app.py"

if errorlevel 1 (
  echo.
  echo [ERROR] The GUI exited with an error.
  pause
)
