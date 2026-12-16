param([switch]$AssetsOnly)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$env:PYTHONUTF8 = '1'
$env:PYINSTALLER_CONFIG_DIR = Join-Path $PSScriptRoot 'build\cache'
foreach ($name in 'Audio','Particles','Icons','Games') {
    New-Item -ItemType Directory -Force "resources\Assets\$name" | Out-Null
}
foreach ($name in 'sound','glow','icon') {
    python -B "tools\$name.py"
    if ($LASTEXITCODE) { throw "Asset build failed ($name)" }
}
if ($AssetsOnly) { return }
if (Test-Path 'output\ProjectPS5\UserData') {
    throw 'Move output\ProjectPS5\UserData to a safe location before rebuilding.'
}
python -B -m PyInstaller --noconfirm --workpath build --distpath output ProjectPS5.spec
if ($LASTEXITCODE) { throw 'EXE build failed' }
$dest = 'output\ProjectPS5'
Copy-Item resources\*.qml,resources\schema.txt,LICENSE,README.md $dest
foreach ($name in 'Audio','Particles','Icons','Localization') {
    $target = "$dest\Assets\$name"
    New-Item -ItemType Directory -Force $target | Out-Null
    $pattern = @{ Audio='*.wav'; Particles='*.png'; Icons='ProjectPS5.*'; Localization='*.json' }[$name]
    Copy-Item "resources\Assets\$name\$pattern" $target
}
New-Item -ItemType Directory -Force "$dest\Assets\Games" | Out-Null
