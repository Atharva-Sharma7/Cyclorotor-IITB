# Pack the raw CalculiX output and the mesh arrays of tools/fea/rerun_2026_11_26 into one ZIP outside the repository
# (TASKS_OPENFOAM_FRIEND.md Part B step 7: these stay out of git; upload the ZIP to Google Drive or OneDrive and put
# the view link in RESULTS_v21_3.md).
#   powershell -ExecutionPolicy Bypass -File make_fe_raw_zip.ps1 [-Out C:\CycloProp\fe_raw_v21_3.zip]
# Collects: *.frd, *.dat, *.sta, *.cvg, *.12d, meshes\*.npz, strut_spigot\decks\*_X.npy, and the superseded insert
# decks insert_e12*.inp. The folder structure is kept, so the files unpack next to their decks.
param([string]$Out = "C:\CycloProp\fe_raw_v21_3.zip")
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$stage = Join-Path $env:TEMP ("fe_raw_v21_3_" + [guid]::NewGuid().ToString("N"))
$pat = @('*.frd', '*.dat', '*.sta', '*.cvg', '*.12d', '*.npz', '*_X.npy', 'insert_e12*.inp')
$files = Get-ChildItem -Path $root -Recurse -File -Include $pat | Where-Object { $_.FullName -notmatch '\\__pycache__\\' }
foreach ($f in $files) {
    $rel = $f.FullName.Substring($root.Length + 1)
    $dst = Join-Path $stage ("rerun_2026_11_26\" + $rel)
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dst) | Out-Null
    Copy-Item $f.FullName $dst
}
$readme = "Raw CalculiX output and mesh arrays for tools/fea/rerun_2026_11_26 (CAD v21.3, 27 Nov 2026).`r`n" +
          "Unzip into tools/fea/ of the repository (branch openfoam-fea-v21_3); then post_v213.py and post_ccx.py run as in RESULTS_v21_3.md.`r`n"
Set-Content -Path (Join-Path $stage "README.txt") -Value $readme -Encoding utf8
if (Test-Path $Out) { Remove-Item $Out -Confirm:$false }
Compress-Archive -Path (Join-Path $stage '*') -DestinationPath $Out -CompressionLevel Optimal
Remove-Item -Recurse -Force $stage -Confirm:$false
$z = Get-Item $Out
"{0}: {1} files, {2:N1} MB" -f $z.FullName, $files.Count, ($z.Length / 1MB)
