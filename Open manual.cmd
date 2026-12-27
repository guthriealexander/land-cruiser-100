@echo off
setlocal
cd /d "%~dp0"
python -I -X utf8 "src\tools\open_manual.py"
if errorlevel 1 pause
