# queue_after_F2.ps1 - wait for F2 to finish, post-process it, then run the Stage A eccentricity sweep one after another.
# Started detached (hidden); progress in ..\case\queue.status. Each run is post-processed and plotted automatically.
# Fast settings (21 Nov 2026): 2480 rpm, 1 deg/step, 8 it/step, 1-rev spin-up, 8 rev-times (1 ramp rev + 6 full revs) = 2880 steps.
$case = 'D:\CYCLOROTOR_CLAUDE\fluent\case'
$res = 'D:\CYCLOROTOR_CLAUDE\fluent\results'
$py = 'D:\CYCLOROTOR_CLAUDE\tools\venv\Scripts\python.exe'
$status = Join-Path $case 'queue.status'
function Write-Status($m) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')  $m" | Add-Content $status }

function Invoke-Post($tag, $ramp, $ecc) {
    $pc = Join-Path $case 'pitch_check.csv'
    if (Test-Path $pc) { Move-Item $pc (Join-Path $res "pitch_check_$tag.csv") -Force }
    $out = Join-Path $case "cyclo_forces_$tag.out"
    if (-not (Test-Path $out)) { Write-Status "$tag : no force file, post-processing skipped"; return }
    Push-Location $res
    $txt = & $py -I post_cyclo.py $out --rpm 2480 --ramp $ramp --avg_revs 2 --ecc $ecc --tag $tag 2>&1 | Out-String
    & $py -I plot_cyclo.py --tag $tag --pitch (Join-Path $res "pitch_check_$tag.csv") 2>&1 | Out-Null
    Pop-Location
    Write-Status "$tag post-processed:`n$txt"
}

Write-Status "waiting for F2"
while (-not (Test-Path (Join-Path $case 'F2_end.dat.h5'))) {
    Start-Sleep -Seconds 120
    $trn = Join-Path $case 'F2.trn'
    if ((Test-Path $trn) -and (Select-String -Path $trn -Pattern 'Halting|^Error' -Quiet)) {
        Write-Status "F2 stopped with an error; queue NOT started"; exit 1
    }
}
Start-Sleep -Seconds 60          # let Fluent finish writing and exit
Write-Status "F2 done"
Invoke-Post 'F2' 2 0.014

# Stage A: four-bar eccentricity sweep (pitch amplitude). e = 14 mm first: it is the current design, and A_e14 vs F2 checks the fast settings.
$runs = @(@('A_e14', 0.014), @('A_e16', 0.016), @('A_e12', 0.012), @('A_e18', 0.018), @('A_e10', 0.010))
foreach ($r in $runs) {
    $tag = $r[0]; $ecc = $r[1]
    Write-Status "starting $tag (e = $ecc m)"
    & (Join-Path $PSScriptRoot 'make_run.ps1') -Tag $tag -Mesh cyclo2d_coarse.msh -Rpm 2480 -Ramp 1 -DegPerStep 1 -Revs 8 -Iters 8 `
        -Cores 4 -AutoSaveSteps 360 -Ecc $ecc -Start 2>&1 | Out-String | ForEach-Object { Write-Status $_ }
    Invoke-Post $tag 1 $ecc
}
Write-Status "Stage A finished"
