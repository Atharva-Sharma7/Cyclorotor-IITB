@echo off
cd /d "%~dp0"
if not exist contours mkdir contours
set "FL=%AWP_ROOT261%\fluent\ntbin\win64\fluent.exe"
"%FL%" 2ddp -hidden -t1 -wait -i contours.jou >contours.log 2>&1
findstr /c:"CONTOURS-COMPLETE" contours.trn >nul 2>&1 && echo Pictures are in the contours folder. || echo FAILED: see contours.log
if /i not "%~1"=="auto" pause
