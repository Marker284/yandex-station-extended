@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -3.11 -m venv .venv || exit /b 1
)
if not exist ".venv\mini3-ready" (
  .venv\Scripts\python.exe -m pip install -r requirements.txt || exit /b 1
  echo ok > .venv\mini3-ready
)
.venv\Scripts\python.exe setup.py %*
exit /b %errorlevel%
