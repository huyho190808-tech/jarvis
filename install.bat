@echo off
cd /d "%~dp0"
set "PY="
py -3.13 -c "import struct,sys;sys.exit(struct.calcsize('P')!=8)" >nul 2>&1 && set "PY=py -3.13"
if not defined PY py -3.12 -c "import struct,sys;sys.exit(struct.calcsize('P')!=8)" >nul 2>&1 && set "PY=py -3.12"
if not defined PY (echo ERROR: 64-bit Python 3.12 or 3.13 is required from python.org & pause & exit /b 1)
%PY% -m venv .venv || goto fail
.venv\Scripts\python -m pip install --upgrade pip || goto fail
.venv\Scripts\python -m pip install -r requirements.txt || goto fail
.venv\Scripts\python -c "from PyQt6 import QtWebEngineWidgets" || goto fail
if not exist .env copy .env.example .env
echo Done. Put your GEMINI_API_KEY in .env, then double-click run.bat
pause
exit /b 0
:fail
echo INSTALL FAILED. Copy the error above into a GitHub issue.
pause
exit /b 1
