@echo off
rem F1: 6 parts. Double-click to start or resume.
cd /d "%~dp0"
title CFD F1 - do not close
set "FL=%AWP_ROOT261%\fluent\ntbin\win64\fluent.exe"
if not exist "%FL%" goto nofluent
if exist STOP del STOP
set /a RAN=0
:part01
if exist part01.done goto end_part01
if exist STOP goto stopped
if exist part01.trn move /y part01.trn aborted_part01.trn >nul
if exist forces_part01.out move /y forces_part01.out aborted_forces_part01.out >nul
>>STATUS.txt echo %date% %time% started part01 of 6
echo Running part01 of 6 (750 time steps). Keep the PC plugged in and awake.
"%FL%" 2ddp -g -t4 -wait -i part01.jou >part01.log 2>&1
findstr /c:"PART-01-COMPLETE" part01.trn >nul 2>&1 || goto failed
>part01.done echo done
>>STATUS.txt echo %date% %time% finished part01 of 6
set /a RAN+=1
if %RAN% GEQ 99 goto break
:end_part01
:part02
if exist part02.done goto end_part02
if exist STOP goto stopped
if exist part02.trn move /y part02.trn aborted_part02.trn >nul
if exist forces_part02.out move /y forces_part02.out aborted_forces_part02.out >nul
>>STATUS.txt echo %date% %time% started part02 of 6
echo Running part02 of 6 (750 time steps). Keep the PC plugged in and awake.
"%FL%" 2ddp -g -t4 -wait -i part02.jou >part02.log 2>&1
findstr /c:"PART-02-COMPLETE" part02.trn >nul 2>&1 || goto failed
>part02.done echo done
>>STATUS.txt echo %date% %time% finished part02 of 6
set /a RAN+=1
if %RAN% GEQ 99 goto break
:end_part02
:part03
if exist part03.done goto end_part03
if exist STOP goto stopped
if exist part03.trn move /y part03.trn aborted_part03.trn >nul
if exist forces_part03.out move /y forces_part03.out aborted_forces_part03.out >nul
>>STATUS.txt echo %date% %time% started part03 of 6
echo Running part03 of 6 (750 time steps). Keep the PC plugged in and awake.
"%FL%" 2ddp -g -t4 -wait -i part03.jou >part03.log 2>&1
findstr /c:"PART-03-COMPLETE" part03.trn >nul 2>&1 || goto failed
>part03.done echo done
>>STATUS.txt echo %date% %time% finished part03 of 6
set /a RAN+=1
if %RAN% GEQ 99 goto break
:end_part03
:part04
if exist part04.done goto end_part04
if exist STOP goto stopped
if exist part04.trn move /y part04.trn aborted_part04.trn >nul
if exist forces_part04.out move /y forces_part04.out aborted_forces_part04.out >nul
>>STATUS.txt echo %date% %time% started part04 of 6
echo Running part04 of 6 (750 time steps). Keep the PC plugged in and awake.
"%FL%" 2ddp -g -t4 -wait -i part04.jou >part04.log 2>&1
findstr /c:"PART-04-COMPLETE" part04.trn >nul 2>&1 || goto failed
>part04.done echo done
>>STATUS.txt echo %date% %time% finished part04 of 6
set /a RAN+=1
if %RAN% GEQ 99 goto break
:end_part04
:part05
if exist part05.done goto end_part05
if exist STOP goto stopped
if exist part05.trn move /y part05.trn aborted_part05.trn >nul
if exist forces_part05.out move /y forces_part05.out aborted_forces_part05.out >nul
>>STATUS.txt echo %date% %time% started part05 of 6
echo Running part05 of 6 (750 time steps). Keep the PC plugged in and awake.
"%FL%" 2ddp -g -t4 -wait -i part05.jou >part05.log 2>&1
findstr /c:"PART-05-COMPLETE" part05.trn >nul 2>&1 || goto failed
>part05.done echo done
>>STATUS.txt echo %date% %time% finished part05 of 6
set /a RAN+=1
if %RAN% GEQ 99 goto break
:end_part05
:part06
if exist part06.done goto end_part06
if exist STOP goto stopped
if exist part06.trn move /y part06.trn aborted_part06.trn >nul
if exist forces_part06.out move /y forces_part06.out aborted_forces_part06.out >nul
>>STATUS.txt echo %date% %time% started part06 of 6
echo Running part06 of 6 (750 time steps). Keep the PC plugged in and awake.
"%FL%" 2ddp -g -t4 -wait -i part06.jou >part06.log 2>&1
findstr /c:"PART-06-COMPLETE" part06.trn >nul 2>&1 || goto failed
>part06.done echo done
>>STATUS.txt echo %date% %time% finished part06 of 6
set /a RAN+=1
:end_part06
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
