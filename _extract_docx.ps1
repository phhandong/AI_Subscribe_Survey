$ErrorActionPreference = 'Stop'
try {
Add-Type -AssemblyName System.IO.Compression.FileSystem
$root = 'C:\Users\THINKPAD\Documents\AI_Subscribe_Survey'
$doc = [System.IO.Directory]::GetFiles($root, '*.docx') | Select-Object -First 1
$out = Join-Path $root '_docx_extract.txt'
$zip = [System.IO.Compression.ZipFile]::OpenRead([string]$doc)
try {
  $entry = $zip.GetEntry('word/document.xml')
  $sr = New-Object System.IO.StreamReader($entry.Open())
  $xmlText = $sr.ReadToEnd(); $sr.Close()
  [xml]$xml = $xmlText
  $ns = New-Object System.Xml.XmlNamespaceManager($xml.NameTable)
  $ns.AddNamespace('w','http://schemas.openxmlformats.org/wordprocessingml/2006/main')
  $lines = New-Object System.Collections.Generic.List[string]
  $paras = $xml.SelectNodes('//w:body/w:p', $ns)
  foreach ($p in $paras) {
    $texts = $p.SelectNodes('.//w:t', $ns) | ForEach-Object { $_.'#text' }
    $s = ($texts -join '')
    if ($s.Trim().Length -gt 0) { $lines.Add($s.Trim()) }
  }
  $tables = $xml.SelectNodes('//w:tbl', $ns)
  $lines.Add('')
  $lines.Add('TABLE_COUNT=' + $tables.Count)
  $ti=0
  foreach ($tbl in $tables) {
    $ti++
    $lines.Add('')
    $lines.Add("[TABLE $ti]")
    $rows = $tbl.SelectNodes('./w:tr', $ns)
    foreach ($r in $rows) {
      $cells = @()
      foreach ($c in $r.SelectNodes('./w:tc', $ns)) {
        $cellTexts = $c.SelectNodes('.//w:t', $ns) | ForEach-Object { $_.'#text' }
        $cells += (($cellTexts -join '').Trim())
      }
      $lines.Add(($cells -join ' | '))
    }
  }
  $media = $zip.Entries | Where-Object { $_.FullName -like 'word/media/*' } | ForEach-Object { $_.FullName }
  $lines.Add('')
  $lines.Add('MEDIA_COUNT=' + @($media).Count)
  foreach ($m in $media) { $lines.Add($m) }
  [System.IO.File]::WriteAllLines($out, $lines, [System.Text.Encoding]::UTF8)
}
finally { if ($zip) { $zip.Dispose() } }
}
catch {
  [System.IO.File]::WriteAllText('C:\Users\THINKPAD\Documents\AI_Subscribe_Survey\_docx_extract_error.txt', $_.Exception.ToString(), [System.Text.Encoding]::UTF8)
  exit 1
}
