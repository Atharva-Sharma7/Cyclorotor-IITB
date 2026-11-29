@echo off
cd /d "%~dp0"
title CFD Stage B - do not close
"%~dp0..\..\tools\venv\Scripts\python.exe" -I "%~dp0..\journal\stage_a.py" --stage B --session 999
pause
