@echo off
setlocal
set "PYTHONUTF8=1"
"%~dp0..\..\venv\Scripts\python.exe" "%~dp0h3neo_studio\validate.py" %*
pause
