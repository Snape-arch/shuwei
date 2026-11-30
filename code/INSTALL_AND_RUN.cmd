@echo off
REM AI-assisted: OpenAI Codex / GPT-6.1 Sol (gpt-6.1-sol), OpenAI.
REM Model release date: 2026-09-29. Packaging date: 2026-11-23.
setlocal
cd /d "%~dp0"
python -c "import sys,struct;assert sys.version_info[:2]==(3,14) and struct.calcsize('P')==8, 'Install Python 3.14 x64 first.'"
if errorlevel 1 exit /b 1
if not exist ".venv\Scripts\python.exe" python -m venv ".venv"
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" -m pip install -r requirements_locked.txt
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" -X utf8 run_delivery.py --mode all
exit /b %errorlevel%
