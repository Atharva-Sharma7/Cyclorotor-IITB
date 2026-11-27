# Pack the raw CalculiX output and the mesh arrays of tools/fea/rerun_2026_11_26 into one ZIP outside the repository
# (TASKS_OPENFOAM_FRIEND.md Part B step 7: these stay out of git; upload the ZIP to Google Drive or OneDrive and put
# the view link in RESULTS_v21_3.md section 9).
#   powershell -ExecutionPolicy Bypass -File make_fe_raw_zip.ps1 [-Out "D:\Atharv Documents\CycloProp\fe_raw_v21_3.zip"]
# Collects: *.frd, *.dat, *.sta, *.cvg, *.12d, every *.npz (meshes\*.npz and the plot arrays post_v213_*_design.npz),
# strut_spigot\decks\*_X.npy, and the superseded insert decks insert_e12*.inp. The folder structure is kept, so the
# files unpack next to their decks. Files are streamed into the ZIP one by one, with no staging copy: on 27 Nov the
# C: drive of the OpenFOAM laptop had under 5 GB free, so the default output is on D: (its root is read-only for
# ordinary users there, hence the documents folder). Any error stops the script.
param([string]$Out = "D:\Atharv Documents\CycloProp\fe_raw_v21_3.zip")
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$pat = @('*.frd', '*.dat', '*.sta', '*.cvg', '*.12d', '*.npz', '*_X.npy', 'insert_e12*.inp')
$files = Get-ChildItem -Path $root -Recurse -File -Include $pat | Where-Object { $_.FullName -notmatch '\\__pycache__\\' }
New-Item -ItemType Directory -Force -Path (Split-Path -Parent $Out) | Out-Null
if (Test-Path $Out) { Remove-Item $Out -Confirm:$false }
$zip = [System.IO.Compression.ZipFile]::Open($Out, [System.IO.Compression.ZipArchiveMode]::Create)
try {
    foreach ($f in $files) {
        $rel = "rerun_2026_11_26/" + $f.FullName.Substring($root.Length + 1).Replace('\', '/')
        [void][System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, $f.FullName, $rel,
            [System.IO.Compression.CompressionLevel]::Optimal)
    }
    $readme = "Raw CalculiX output and mesh arrays for tools/fea/rerun_2026_11_26 (CAD v21.3, 27 Nov 2026).`r`n" +
              "Unzip into tools/fea/ of the repository (branch openfoam-fea-v21_3); then post_v213.py and post_ccx.py " +
              "run as in RESULTS_v21_3.md.`r`n"
    $w = New-Object System.IO.StreamWriter(($zip.CreateEntry("README.txt")).Open())
    $w.Write($readme)
    $w.Close()
} finally {
    $zip.Dispose()
}
$z = Get-Item $Out
$raw = ($files | Measure-Object -Property Length -Sum).Sum
"{0}: {1} files, {2:N0} MB raw, {3:N1} MB zipped" -f $z.FullName, $files.Count, ($raw / 1MB), ($z.Length / 1MB)
