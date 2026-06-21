$ErrorActionPreference='Continue'
$root='C:\Users\THINKPAD\Documents\AI_Subscribe_Survey'
$out=Join-Path $root '_tool_probe.txt'
$lines=New-Object System.Collections.Generic.List[string]
foreach($cmd in @('python','py','node','pdftotext','mutool','magick','soffice','libreoffice')){
  $c=Get-Command $cmd -ErrorAction SilentlyContinue
  if($c){ foreach($i in $c){ $lines.Add("$cmd`t$($i.Source)") } } else { $lines.Add("$cmd`tNOT_FOUND") }
}
[System.IO.File]::WriteAllLines($out,$lines,[System.Text.Encoding]::UTF8)
