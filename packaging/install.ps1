$ErrorActionPreference = 'Stop'
$source = Split-Path -Parent $MyInvocation.MyCommand.Path
$destination = Join-Path $env:LOCALAPPDATA 'Programs\Note Editor'
New-Item -ItemType Directory -Force -Path $destination | Out-Null
Copy-Item (Join-Path $source 'note-editor.exe') (Join-Path $destination 'note-editor.exe') -Force
Write-Output "Installed Note Editor in $destination"
