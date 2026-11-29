# watch_queue.ps1 (28-11-2026): live, READ-ONLY view of the Fluent queue. Refreshes every 30 s.
# Ctrl+C or closing the tab stops only this view; Fluent and the queue keep running.
$F = 'D:\CYCLOROTOR_CLAUDE\fluent'
$LOG = "$F\journal\queue_28nov.txt"
while ($true) {
    Clear-Host
    Write-Host ("CycloDrone Fluent queue   {0}   (refresh 30 s, Ctrl+C closes this view only)" -f (Get-Date -Format 'dd-MM HH:mm:ss')) -ForegroundColor Cyan
    Write-Host ""
    $start = Select-String -Path $LOG -Pattern 'start (D:\\\S+)' | Select-Object -Last 1
    if ($start) {
        $dir = $start.Matches[0].Groups[1].Value
        $name = Split-Path $dir -Leaf
        $ri = Join-Path $dir 'run_info.json'
        $steps = $null; $parts = $null
        if (Test-Path $ri) { $j = Get-Content $ri -Raw | ConvertFrom-Json; $steps = $j.steps; $parts = $j.parts }
        $f = Get-ChildItem $dir -Filter 'forces_part*.out' -ErrorAction SilentlyContinue | Sort-Object LastWriteTime | Select-Object -Last 1
        Write-Host ("Running now : {0}   ({1})" -f $name, $dir) -ForegroundColor Yellow
        if ($f) {
            $n = (Get-Content $f.FullName | Where-Object { $_ -match '^\d' }).Count
            $per = if ($steps -and $parts) { [int]($steps / $parts) } else { $null }
            $pct = if ($per) { " of {0} ({1:N0} %)" -f $per, (100 * $n / $per) } else { '' }
            Write-Host ("Current part: {0}   {1} steps{2}" -f $f.Name, $n, $pct)
            Write-Host ("Last write  : {0:HH:mm:ss}" -f $f.LastWriteTime)
        }
        if (Test-Path "$dir\STATUS.txt") { Write-Host ""; Write-Host "STATUS.txt:"; Get-Content "$dir\STATUS.txt" -Tail 3 | ForEach-Object { "  $_" } }
    }
    Write-Host ""
    Write-Host "Queue log (last 8 lines):"
    Get-Content $LOG -Tail 8 | ForEach-Object { "  $_" }
    $fl = Get-Process -Name fluent -ErrorAction SilentlyContinue
    Write-Host ""
    if ($fl) { Write-Host "Fluent process: running" -ForegroundColor Green } else { Write-Host "Fluent process: NOT running" -ForegroundColor Red }
    Start-Sleep -Seconds 30
}
