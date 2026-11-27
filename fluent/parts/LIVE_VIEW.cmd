@echo off
cd /d "%~dp0"
title CFD live view - safe to close
"%~dp0..\..\tools\venv\Scripts\python.exe" -I -u "%~dp0..\journal\live_view.py"
pause
