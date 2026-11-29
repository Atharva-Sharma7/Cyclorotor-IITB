@echo off
cd /d "%~dp0"
"%AWP_ROOT261%\fluent\ntbin\win64\fluent.exe" 2ddp -g -t4 -wait -i part07.jou >part07.log 2>&1
