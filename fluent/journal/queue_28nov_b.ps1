# queue_28nov_b.ps1 (28-11-2026): follows queue_28nov.ps1 (Atharva's decision: Akshat also runs wind case 8, O-45).
# Waits for 'QUEUE COMPLETE' in queue_28nov.txt, then: contour pictures for wind cases 3 and 4 (first Fluent test of
# make_contours.py) -> wind case 8 -> contour pictures for case 8. A failed picture run is logged and does not stop case 8.
$F = 'D:\CYCLOROTOR_CLAUDE\fluent'
$LOG = "$F\journal\queue_28nov.txt"
$PY = 'D:\CYCLOROTOR_CLAUDE\tools\venv\Scripts\python.exe'
$env:TEMP = 'D:\CYCLOROTOR_CLAUDE\tools\tmp'; $env:TMP = $env:TEMP; $env:MPLCONFIGDIR = 'D:\CYCLOROTOR_CLAUDE\tools\tmp\mpl'
Remove-Item Env:NoDefaultCurrentDirectoryInExePath -ErrorAction SilentlyContinue
function Note($s) { Add-Content -Path $LOG -Value ("{0}  [b] {1}" -f (Get-Date -Format 'dd-MM-yyyy HH:mm'), $s) }
function Done($dir) { (Test-Path "$dir\STATUS.txt") -and ((Get-Content "$dir\STATUS.txt" -Tail 1) -match 'RUN COMPLETE') }
function Pictures($dir) {
    & $PY -I -B "$F\wind\make_contours.py" $dir | Out-Null
    Push-Location $dir; cmd /c "CONTOURS.cmd auto" | Out-Null; Pop-Location
    if ((Test-Path "$dir\contours.trn") -and (Select-String -Path "$dir\contours.trn" -Pattern 'CONTOURS-COMPLETE' -Quiet)) { Note "pictures done $dir" }
    else { Note "pictures FAILED $dir (see contours.log)" }
}
Note 'queue b started; waiting for QUEUE COMPLETE'
while (-not (Select-String -Path $LOG -Pattern '^\S+ \S+  QUEUE COMPLETE' -Quiet)) {
    if (Select-String -Path $LOG -Pattern 'queue stopped' -Quiet) { Note 'first queue stopped - queue b stopped'; exit 1 }
    Start-Sleep -Seconds 60
}
foreach ($c in '3', '4') { Pictures "$F\wind\$c" }
$dir = "$F\wind\8"
if (-not (Done $dir)) {
    Note "start $dir"
    Push-Location $dir; cmd /c "RUN.cmd auto" | Out-Null; Pop-Location
    if (-not (Done $dir)) { Note "$dir did not complete - queue b stopped"; exit 1 }
}
Note "complete $dir"
Pictures $dir
Note 'QUEUE B COMPLETE'
