@echo off
cd /d "%~dp0"
"%AWP_ROOT261%\fluent\ntbin\win64\fluent.exe" 2ddp -hidden -t1 -wait -i farfield.jou >farfield.log 2>&1
