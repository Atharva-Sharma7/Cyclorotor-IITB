@echo off
cd /d "%~dp0"
title CFD Stage A - do not close
"%~dp0..\..\tools\venv\Scripts\python.exe" -I "%~dp0..\journal\stage_a.py" --session 999
pause
