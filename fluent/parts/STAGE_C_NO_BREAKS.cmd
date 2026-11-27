@echo off
cd /d "%~dp0"
title CFD Stage C - do not close
"%~dp0..\..\tools\venv\Scripts\python.exe" -I "%~dp0..\journal\stage_a.py" --stage C --session 999
pause
