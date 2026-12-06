@echo off
cd /d "%~dp0"
py -m pip install --upgrade -r requirements.txt
if errorlevel 1 (
  echo Installation fehlgeschlagen. Bitte Python 3 installieren und erneut starten.
  echo Installation failed. Please install Python 3 and try again.
  pause
  exit /b 1
)
py server.py
pause
