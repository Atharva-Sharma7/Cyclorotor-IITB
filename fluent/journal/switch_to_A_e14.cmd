@echo off
rem Wait until F2ext has saved and stopped, then start Stage A run A_e14 on this PC (one Fluent session at a time).
cd /d "%~dp0..\parts"
title CFD waiting for F2 to save, then Stage A - do not close
set "ST=F2ext\STATUS.txt"
>>switch.status echo %date% %time% waiting for F2ext to save
echo.
echo  STAGE A IS NEXT. F2 is saving its current part first.
echo  A_e14 will start in this window by itself. Do not close this window.
echo.
:waitf2
findstr /c:"FAILED" "%ST%" >nul && goto f2failed
findstr /c:"stopped on request" /c:"RUN COMPLETE" "%ST%" >nul && goto waitfluent
for /f "tokens=1" %%s in ('powershell -NoProfile -Command "(Get-Content (Get-ChildItem F2ext\forces_part*.out | Sort-Object Name | Select-Object -Last 1).FullName -Tail 1)"') do echo  %time:~0,8%  F2 is at step %%s, saves at step 7920
timeout /t 30 /nobreak >nul
goto waitf2
:waitfluent
tasklist /fi "imagename eq fl2610.exe" | findstr /i "fl2610" >nul || goto start
timeout /t 10 /nobreak >nul
goto waitfluent
:start
>>switch.status echo %date% %time% starting A_e14
echo  F2 is saved. Starting Stage A: A_e14
call A_e14\RUN.cmd
goto :eof
:f2failed
>>switch.status echo %date% %time% F2ext failed, A_e14 NOT started
echo  F2 failed while saving. A_e14 was NOT started. Tell Claude.
pause
