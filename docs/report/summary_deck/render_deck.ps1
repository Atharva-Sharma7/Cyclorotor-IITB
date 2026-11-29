<#
Renders every slide of the summary deck to PNG through PowerPoint, for the visual check.
Usage: powershell -File render_deck.ps1 -Deck <pptx> -OutDir <dir>
Writes slide01.png ... slide16.png at 1600 x 900 and prints "16 slides exported to <dir>".
Exits with 1 if PowerPoint cannot open the file (a repair prompt counts: with no window, Open fails)
or if the number of slides exported is not 16.
PowerPoint is only quit if no other presentation is open in it.
#>
param(
  [Parameter(Mandatory = $true)][string]$Deck,
  [Parameter(Mandatory = $true)][string]$OutDir,
  [int]$Width = 1600,
  [int]$Height = 900,
  [int]$Expected = 16
)
$ErrorActionPreference = 'Stop'
$deckPath = (Resolve-Path -LiteralPath $Deck).Path
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$outPath = (Resolve-Path -LiteralPath $OutDir).Path
Get-ChildItem -LiteralPath $outPath -Filter 'slide*.png' | Remove-Item -Force

$app = New-Object -ComObject PowerPoint.Application
$opened = $false
try {
  try {
    $pres = $app.Presentations.Open($deckPath, -1, 0, 0)  # read-only, not untitled, no window
    $opened = $true
  } catch {
    Write-Output "PowerPoint could not open ${deckPath}: $($_.Exception.Message)"
  }
  if ($opened) {
    try {
      foreach ($slide in $pres.Slides) {
        $slide.Export((Join-Path $outPath ('slide{0:D2}.png' -f $slide.SlideIndex)), 'PNG', $Width, $Height)
      }
    } finally {
      $pres.Close()
    }
  }
} finally {
  if ($app.Presentations.Count -eq 0) { $app.Quit() }
  [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($app)
}
if (-not $opened) { exit 1 }

$count = @(Get-ChildItem -LiteralPath $outPath -Filter 'slide*.png').Count
if ($count -ne $Expected) {
  Write-Output "expected $Expected slides, exported $count"
  exit 1
}
Write-Output "$count slides exported to $outPath"
