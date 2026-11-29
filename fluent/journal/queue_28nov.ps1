# queue_28nov.ps1 (27-11-2026): run the A2 and wind runs one after another on this laptop (one Fluent at a time: RAM).
# Waits until parts\A2_2485 has finished, then A2_2495 -> case 0 (WIND0_HOVER) -> wind case 3 -> wind case 4.
# Stops at the first run whose STATUS.txt does not end with RUN COMPLETE. Progress: fluent\journal\queue_28nov.txt
$F = 'D:\CYCLOROTOR_CLAUDE\fluent'
$LOG = "$F\journal\queue_28nov.txt"
Remove-Item Env:NoDefaultCurrentDirectoryInExePath -ErrorAction SilentlyContinue
function Note($s) { Add-Content -Path $LOG -Value ("{0}  {1}" -f (Get-Date -Format 'dd-MM-yyyy HH:mm'), $s) }
function Done($dir) { (Test-Path "$dir\STATUS.txt") -and ((Get-Content "$dir\STATUS.txt" -Tail 1) -match 'RUN COMPLETE') }
Note 'queue started; waiting for A2_2485'
while (-not (Done "$F\parts\A2_2485")) {
    if ((Test-Path "$F\parts\A2_2485\STATUS.txt") -and ((Get-Content "$F\parts\A2_2485\STATUS.txt" -Tail 1) -match 'FAILED')) { Note 'A2_2485 FAILED - queue stopped'; exit 1 }
    Start-Sleep -Seconds 60
}
Note 'A2_2485 complete'
foreach ($dir in "$F\parts\A2_2495", "$F\parts\WIND0_HOVER", "$F\wind\3", "$F\wind\4") {
    if (Done $dir) { Note "$dir already complete"; continue }
    Note "start $dir"
    Push-Location $dir
    cmd /c "RUN.cmd auto" | Out-Null
    Pop-Location
    if (-not (Done $dir)) { Note "$dir did not complete - queue stopped"; exit 1 }
    Note "complete $dir"
}
Note 'QUEUE COMPLETE'
