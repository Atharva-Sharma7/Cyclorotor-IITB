@echo off
cd /d "%~dp0"
title CFD Stage P - do not close
"%~dp0..\..\tools\venv\Scripts\python.exe" -I "%~dp0..\journal\stage_a.py" --stage P --session 999
pause
