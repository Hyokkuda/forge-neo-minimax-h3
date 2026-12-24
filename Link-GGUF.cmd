@echo off
cd /d "%~dp0"
if exist "..\..\venv\Scripts\python.exe" (
 "..\..\venv\Scripts\python.exe" h3neo_studio\link_writer.py
) else (
 python h3neo_studio\link_writer.py
)
pause
