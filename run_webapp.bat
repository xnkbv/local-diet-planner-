@echo off
cd /d "%~dp0"

if not exist requirements.txt (
  echo requirements.txt not found.
  pause
  exit /b 1
)

python -m pip install -r requirements.txt
python launch_webapp.py
