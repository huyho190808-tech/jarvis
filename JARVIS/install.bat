@echo off
setlocal
cd /d "%~dp0"
call :findpy
if defined PY goto venv
echo Python not found. Installing Python 3.13...
winget install -e --id Python.Python.3.13 --accept-source-agreements --accept-package-agreements
call :findpy
if not defined PY (echo Install 64-bit Python 3.13 from python.org, then run this again. & pause & exit /b 1)
:venv
%PY% -m venv .venv || goto fail
.venv\Scripts\python -m pip install --upgrade pip || goto fail
.venv\Scripts\python -m pip install -r requirements.txt || goto fail
.venv\Scripts\python -c "from PyQt6 import QtWebEngineWidgets" || goto fail
if not exist .env copy .env.example .env >nul
findstr /r /c:"^GEMINI_API_KEY=." .env >nul && goto ollama
echo.
echo Create a free Gemini key on the page that opens, then paste it here.
start "" https://aistudio.google.com/apikey
set "KEY="
set /p "KEY=Gemini API key (Enter to skip): "
if not defined KEY goto ollama
.venv\Scripts\python -c "import re,sys,pathlib;p=pathlib.Path('.env');p.write_text(re.sub(r'(?m)^GEMINI_API_KEY=.*$',lambda m:'GEMINI_API_KEY='+sys.argv[1].strip(),p.read_text('utf-8')),'utf-8')" "%KEY%"
:ollama
findstr /r /c:"^OLLAMA_MODEL=." .env >nul && goto shortcut
choice /m "Install Ollama, a local AI (several GB)"
if errorlevel 2 goto shortcut
winget install -e --id Ollama.Ollama --accept-source-agreements --accept-package-agreements
set "OL=%LOCALAPPDATA%\Programs\Ollama\ollama.exe"
"%OL%" pull qwen3.5:4b || (echo Ollama setup did not finish, see GUIDE.md. & goto shortcut)
setx OLLAMA_CONTEXT_LENGTH 16384 >nul
echo Restart Ollama (or the PC) once so it uses the larger context.
.venv\Scripts\python -c "import re,pathlib;p=pathlib.Path('.env');p.write_text(re.sub(r'(?m)^OLLAMA_MODEL=.*$','OLLAMA_MODEL=qwen3.5:4b',p.read_text('utf-8')),'utf-8')"
:shortcut
powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Desktop')+'\JARVIS.lnk');$s.TargetPath=(Resolve-Path 'run.bat').Path;$s.WorkingDirectory=(Get-Location).Path;$s.Save()"
echo.
echo Done. Last manual step for chats and calls: in Chrome open chrome://extensions,
echo turn on Developer mode, Load unpacked: the "extension" and "chat_extension" folders here.
choice /m "Start JARVIS now"
if errorlevel 2 exit /b 0
call run.bat
exit /b 0
:findpy
set "PY="
for %%v in (3.13 3.12) do if not defined PY py -%%v -c "import struct,sys;sys.exit(struct.calcsize('P')!=8)" >nul 2>&1 && set "PY=py -%%v"
if not defined PY if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" set PY="%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
exit /b 0
:fail
echo INSTALL FAILED. Copy the error above into a GitHub issue.
pause
exit /b 1
