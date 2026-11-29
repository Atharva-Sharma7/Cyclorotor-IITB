# queue_extend4.ps1 (28-11-2026, approved by Akshat; requested by Atharva): extends wind case 4 (WIND4_T4) after
# the resume queue (case 8 + its pictures) is finished. One Fluent session at a time.
# 1. waits for 'RESUME QUEUE COMPLETE' in queue_28nov.txt (stops if that queue stopped)
# 2. keeps the revolution-12 results: snap1-4, contours\, summary files -> wind\4\snaps_rev12\ (moved/copied, not deleted)
# 3. part06 (revolutions 12.5-15.0) -> post_wind; if the last-revolution thrust change is still > 3 %:
#    revolution-15 snapshots -> snaps_rev15\, part07 (15.0-17.5) -> post_wind. Never more than 2 extra parts.
# 4. contour pictures of the final snapshots. Progress lines '[x]' in queue_28nov.txt.
$F = 'D:\CYCLOROTOR_CLAUDE\fluent'
$C = "$F\wind\4"
$LOG = "$F\journal\queue_28nov.txt"
$PY = 'D:\CYCLOROTOR_CLAUDE\tools\venv\Scripts\python.exe'
$env:TEMP = 'D:\CYCLOROTOR_CLAUDE\tools\tmp'; $env:TMP = $env:TEMP; $env:MPLCONFIGDIR = 'D:\CYCLOROTOR_CLAUDE\tools\tmp\mpl'
Remove-Item Env:NoDefaultCurrentDirectoryInExePath -ErrorAction SilentlyContinue
function Note($s) { Add-Content -Path $LOG -Value ("{0}  [x] {1}" -f (Get-Date -Format 'dd-MM-yyyy HH:mm'), $s) }
function Status($s) { Add-Content -Path "$C\STATUS.txt" -Value ("{0} {1}" -f (Get-Date -Format 'dd-MM-yyyy HH:mm:ss'), $s) }
function Keep($dest) {   # move the current snapshots aside; copy summaries and pictures (originals stay where they are)
    New-Item -ItemType Directory -Force "$C\$dest" | Out-Null
    Get-ChildItem $C -Filter 'snap?.*.h5' | Move-Item -Destination "$C\$dest" -Force
    foreach ($f in 'contours.trn', 'contours.log') { if (Test-Path "$C\$f") { Move-Item "$C\$f" "$C\$dest" -Force } }   # so the new picture check is not fooled by the old transcript
    foreach ($f in 'summary.md', 'summary.json', 'thrust_per_rev.png', 'residuals.png', 'forces.csv') { if (Test-Path "$C\$f") { Copy-Item "$C\$f" "$C\$dest" -Force } }
    foreach ($f in 'WIND4_T4_summary.json', 'WIND4_T4_cyclo_forces.csv') { if (Test-Path "$F\results\$f") { Copy-Item "$F\results\$f" "$C\$dest" -Force } }
    if (Test-Path "$C\contours") { Copy-Item "$C\contours" "$C\$dest\contours" -Recurse -Force }
}
function Part($n) {
    $p = 'part{0:D2}' -f $n
    if (Test-Path "$C\$p.done") { Note "$p already done"; return $true }
    foreach ($f in "$p.trn", "forces_$p.out") { if (Test-Path "$C\$f") { Move-Item "$C\$f" "$C\aborted_$f" -Force } }
    Status "started $p (extension)"
    Note "start case 4 $p"
    # same Fluent line as RUN.cmd, in a small batch file (avoids PowerShell quoting of the cmd line)
    Set-Content -Path "$C\run_$p.cmd" -Encoding ascii -Value @('@echo off', 'cd /d "%~dp0"',
        ('"%AWP_ROOT261%\fluent\ntbin\win64\fluent.exe" 2ddp -g -t4 -wait -i {0}.jou >{0}.log 2>&1' -f $p))
    Push-Location $C; cmd /c "run_$p.cmd" | Out-Null; Pop-Location
    if ((Test-Path "$C\$p.trn") -and (Select-String -Path "$C\$p.trn" -Pattern ("PART-{0:D2}-COMPLETE" -f $n) -Quiet)) {
        Set-Content "$C\$p.done" 'done'; Status "finished $p (extension)"; Note "finished case 4 $p"; return $true
    }
    Status "FAILED $p (extension) - see $p.log"; Note "case 4 $p FAILED - extension stopped"; return $false
}
function Post() {
    & $PY -I -B "$F\wind\post_wind.py" $C | Out-Null
    $j = Get-Content "$F\results\WIND4_T4_summary.json" -Raw | ConvertFrom-Json
    Note ("case 4 after {0:N1} revolutions: last-revolution thrust change {1:N2} %" -f $j.revs_simulated, $j.last_rev_change_pct)
    return [math]::Abs($j.last_rev_change_pct)
}

Note 'case 4 extension queued; waiting for RESUME QUEUE COMPLETE'
while (-not (Select-String -Path $LOG -Pattern 'RESUME QUEUE COMPLETE' -Quiet)) {
    if (Select-String -Path $LOG -Pattern '\[r\] .*queue stopped' -Quiet) { Note 'resume queue stopped - case 4 extension not started'; exit 1 }
    Start-Sleep -Seconds 60
}
while (Get-Process -Name fluent -ErrorAction SilentlyContinue) { Start-Sleep -Seconds 30 }   # one licence: wait for any Fluent to close
if (-not (Test-Path "$C\snaps_rev12")) { Keep 'snaps_rev12'; Note 'case 4 revolution-12 results kept in wind\4\snaps_rev12' }
if (-not (Part 6)) { exit 1 }
$chg = Post
if ($chg -gt 3) {
    if (-not (Test-Path "$C\snaps_rev15")) { Keep 'snaps_rev15'; Note 'case 4 revolution-15 results kept in wind\4\snaps_rev15' }
    if (-not (Part 7)) { exit 1 }
    $chg = Post
    if ($chg -gt 5) { Note ("case 4 STILL RISING after 2 extra parts ({0:N2} %)" -f $chg) }
}
& $PY -I -B "$F\wind\make_contours.py" $C | Out-Null
Push-Location $C; cmd /c "CONTOURS.cmd auto" | Out-Null; Pop-Location
if ((Test-Path "$C\contours.trn") -and (Select-String -Path "$C\contours.trn" -Pattern 'CONTOURS-COMPLETE' -Quiet)) { Note 'case 4 extension pictures done' } else { Note 'case 4 extension pictures FAILED (see contours.log)' }
Note 'CASE 4 EXTENSION COMPLETE'
