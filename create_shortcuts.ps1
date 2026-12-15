# Makes the desktop shortcuts for Single Click Stream.
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$pyw = Join-Path $dir 'SingleClickStream.exe'
$prefix = ''
if (-not (Test-Path -LiteralPath $pyw)) {
  $pyw = (Get-Command pythonw.exe -ErrorAction Stop).Source
  $prefix = '"' + (Join-Path $dir 'streamer.py') + '"'
}
$desktop = [Environment]::GetFolderPath('Desktop')
$ws = New-Object -ComObject WScript.Shell
function New-AppShortcut($name, $arguments, $icon) {
  $s = $ws.CreateShortcut((Join-Path $desktop "$name.lnk"))
  $s.TargetPath = $pyw
  $s.Arguments = $arguments
  $s.WorkingDirectory = $dir
  $s.IconLocation = $icon
  $s.Save()
  Write-Output "Created: $name"
}
New-AppShortcut 'Go Live on YouTube' $prefix (Join-Path $dir 'golive.ico')
New-AppShortcut 'Stream Control Panel' (($prefix + ' --panel').Trim()) (Join-Path $dir 'panel.ico')
