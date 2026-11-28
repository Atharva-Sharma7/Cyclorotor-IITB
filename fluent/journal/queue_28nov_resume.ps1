# queue_28nov_resume.ps1 (28-11-2026, 11:00): restarts the night queue after the power cut / battery shutdown.
# A2_2495 stopped at step 10237 (part 2 of 3, 02:12, no Fluent error: the process was cut off); part 1 is kept and
# RUN.cmd resumes from it. Interrupted part-2 files kept in parts\A2_2495\interrupted_0212\.
# Order (replaces queue_28nov.ps1 + queue_28nov_b.ps1): A2_2495 -> WIND0_HOVER -> wind 3 -> wind 4 ->
# contour pictures 3, 4 -> wind 8 (Atharva's decision) -> pictures 8. A failed picture run does not stop the queue.
# Progress: fluent\journal\queue_28nov.txt (same log).
$F = 'D:\CYCLOROTOR_CLAUDE\fluent'
$LOG = "$F\journal\queue_28nov.txt"
$PY = 'D:\CYCLOROTOR_CLAUDE\tools\venv\Scripts\python.exe'
$env:TEMP = 'D:\CYCLOROTOR_CLAUDE\tools\tmp'; $env:TMP = $env:TEMP; $env:MPLCONFIGDIR = 'D:\CYCLOROTOR_CLAUDE\tools\tmp\mpl'
Remove-Item Env:NoDefaultCurrentDirectoryInExePath -ErrorAction SilentlyContinue
function Note($s) { Add-Content -Path $LOG -Value ("{0}  [r] {1}" -f (Get-Date -Format 'dd-MM-yyyy HH:mm'), $s) }
function Done($dir) { (Test-Path "$dir\STATUS.txt") -and ((Get-Content "$dir\STATUS.txt" -Tail 1) -match 'RUN COMPLETE') }
function Run($dir) {
    if (Done $dir) { Note "$dir already complete"; return }
    Note "start $dir"
    Push-Location $dir; cmd /c "RUN.cmd auto" | Out-Null; Pop-Location
    if (-not (Done $dir)) { Note "$dir did not complete - queue stopped"; exit 1 }
    Note "complete $dir"
}
function Pictures($dir) {
    & $PY -I -B "$F\wind\make_contours.py" $dir | Out-Null
    Push-Location $dir; cmd /c "CONTOURS.cmd auto" | Out-Null; Pop-Location
    if ((Test-Path "$dir\contours.trn") -and (Select-String -Path "$dir\contours.trn" -Pattern 'CONTOURS-COMPLETE' -Quiet)) { Note "pictures done $dir" }
    else { Note "pictures FAILED $dir (see contours.log)" }
}
Note 'resume queue started after the power cut'
Run "$F\parts\A2_2495"
Run "$F\parts\WIND0_HOVER"
Run "$F\wind\3"
Run "$F\wind\4"
Pictures "$F\wind\3"
Pictures "$F\wind\4"
Run "$F\wind\8"
Pictures "$F\wind\8"
Note 'RESUME QUEUE COMPLETE'
