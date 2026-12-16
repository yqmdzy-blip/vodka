param([string]$Destination = 'release')
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$env:PYTHONUTF8='1'
$base = 'ProjectPS5-0.7.3'
$exe = 'output\ProjectPS5'
if (!(Test-Path "$exe\ProjectPS5.exe") -or (Test-Path "$exe\UserData")) {throw 'Build a fresh distribution with build.ps1 first'}
if (Test-Path $Destination) {throw 'Use a new release folder'}
New-Item -Type Directory $Destination | Out-Null
python -B tools/licenses.py
if ($LASTEXITCODE) {throw 'licenses'}
Copy-Item resources\Licenses,README.md,INSTALL.md $exe -Recurse -Force
Copy-Item INSTALL.md $Destination
$zip="$Destination\$base-Windows-x64-Portable.zip"
$setup="$Destination\$base-Windows-x64-Setup.exe"
python -B tools/archive.py $exe $zip
if ($LASTEXITCODE) {throw 'archive'}
& "$env:SystemRoot\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /target:winexe /win32icon:resources/Assets/Icons/ProjectPS5.ico "/out:$setup" /reference:System.IO.Compression.dll /reference:System.IO.Compression.FileSystem.dll /reference:System.Windows.Forms.dll "/resource:$zip,Payload" tools\Setup.cs
if ($LASTEXITCODE) {throw 'installer'}
git archive --format=zip "--output=$Destination\$base-Source.zip" HEAD
if ($LASTEXITCODE) {throw 'source'}
$lines=Get-ChildItem $Destination -File | ForEach-Object { (Get-FileHash $_.FullName).Hash.ToLower() + '  ' + $_.Name }
$lines | Set-Content "$Destination\SHA256SUMS.txt" -Encoding ascii
