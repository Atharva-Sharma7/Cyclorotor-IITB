@echo off
rem A2_smoke: 1 parts. Double-click to start or resume.
cd /d "%~dp0"
title CFD A2_smoke - do not close
set "FL=%AWP_ROOT261%\fluent\ntbin\win64\fluent.exe"
if not exist "%FL%" goto nofluent
if exist STOP del STOP
set /a RAN=0
:part01
if exist part01.done goto end_part01
if exist STOP goto stopped
if exist part01.trn move /y part01.trn aborted_part01.trn >nul
if exist forces_part01.out move /y forces_part01.out aborted_forces_part01.out >nul
>>STATUS.txt echo %date% %time% started part01 of 1
echo Running part01 of 1 (10 time steps). Keep the PC plugged in and awake.
"%FL%" 2ddp -g -t4 -wait -i part01.jou >part01.log 2>&1
findstr /c:"PART-01-COMPLETE" part01.trn >nul 2>&1 || goto failed
>part01.done echo done
>>STATUS.txt echo %date% %time% finished part01 of 1
set /a RAN+=1
:end_part01
>>STATUS.txt echo %date% %time% RUN COMPLETE
echo RUN COMPLETE. Copy this whole folder back to the main laptop.
goto finish
:stopped
>>STATUS.txt echo %date% %time% stopped on request
echo Stopped safely. Double-click RUN.cmd again to resume.
goto finish
:break
>>STATUS.txt echo %date% %time% paused for a break
echo Saved and paused for a break. Double-click RUN.cmd when you want to continue.
goto finish
:failed
>>STATUS.txt echo %date% %time% FAILED - see the newest log
echo FAILED. Do not work around security blocks. Send back STATUS.txt and the newest .log file.
goto finish
:nofluent
echo Ansys Fluent 2026 R1 was not found on this PC (AWP_ROOT261 is not set).
:finish
if /i not "%~1"=="auto" pause
