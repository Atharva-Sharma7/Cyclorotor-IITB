param([Parameter(Mandatory = $true)][string]$DocPath)
# Opens the .docx in a hidden Word instance, updates the TOC and all fields, saves (no export: hidden Word
# on this laptop hangs on ExportAsFixedFormat/SaveAs2), prints page/table/picture counts, and quits.
$ErrorActionPreference = 'Stop'
$before = @(Get-Process WINWORD -ErrorAction SilentlyContinue | ForEach-Object { $_.Id })
$w = New-Object -ComObject Word.Application
$mine = @(Get-Process WINWORD -ErrorAction SilentlyContinue | Where-Object { $before -notcontains $_.Id } | ForEach-Object { $_.Id })
Write-Output "word pid(s) started: $($mine -join ',')"
try {
  $w.Visible = $false
  $w.DisplayAlerts = 0
  $d = $w.Documents.Open($DocPath, $false, $false)
  foreach ($toc in $d.TablesOfContents) { $toc.Update() | Out-Null }
  $d.Fields.Update() | Out-Null
  foreach ($toc in $d.TablesOfContents) { $toc.Update() | Out-Null }
  $pages = $d.ComputeStatistics(2)
  Write-Output "pages=$pages tables=$($d.Tables.Count) pictures=$($d.InlineShapes.Count) paragraphs=$($d.Paragraphs.Count)"
  if ($d.TablesOfContents.Count -gt 0) {
    $t = $d.TablesOfContents.Item(1).Range.Text
    Write-Output ("TOC: " + ($t.Substring(0, [Math]::Min(900, $t.Length)) -replace "`r", ' | '))
  }
  $d.Save()
  $d.Close()
  Write-Output "saved"
}
finally {
  $w.Quit()
  [System.Runtime.InteropServices.Marshal]::ReleaseComObject($w) | Out-Null
}
