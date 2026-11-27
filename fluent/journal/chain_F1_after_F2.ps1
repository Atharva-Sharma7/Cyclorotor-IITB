# chain_F1_after_F2.ps1 - wait until F2 has written its final data file, then run F1 (2284 rpm, OpenFOAM comparison).
# Started detached; writes progress to ..\case\chain.status
# Fast settings (21 Nov 2026): 1 deg/step, 8 it/step, 1-rev spin-up, 8 rev-times = 1 ramp rev + 6 full revs, 2880 steps (~4.5 h)
$case = 'D:\CYCLOROTOR_CLAUDE\fluent\case'
$status = Join-Path $case 'chain.status'
"waiting for F2 since $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Set-Content $status
while (-not (Test-Path (Join-Path $case 'F2_end.dat.h5'))) {
    Start-Sleep -Seconds 120
    $trn = Join-Path $case 'F2.trn'
    if ((Test-Path $trn) -and (Select-String -Path $trn -Pattern 'Halting|^Error' -Quiet)) {
        "F2 stopped with an error; F1 NOT started $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Add-Content $status
        exit 1
    }
}
Start-Sleep -Seconds 60     # let Fluent finish writing and exit
"F2 done; starting F1 $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Add-Content $status
& (Join-Path $PSScriptRoot 'make_run.ps1') -Tag F1 -Mesh cyclo2d_coarse.msh -Rpm 2284 -Ramp 1 -DegPerStep 1 -Revs 8 -Iters 8 -Cores 4 -AutoSaveSteps 360 -Start | Add-Content $status
"F1 finished $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Add-Content $status
