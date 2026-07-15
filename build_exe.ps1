$ErrorActionPreference = "Stop"
$ProjectRoot = $PSScriptRoot
Set-Location $ProjectRoot

$guiaSrc = Join-Path $env:USERPROFILE "Downloads\ops-prompt-runner\GUIA_COMANDOS_OPS.txt"
if (Test-Path $guiaSrc) { Copy-Item $guiaSrc (Join-Path $ProjectRoot "GUIA_COMANDOS_OPS.txt") -Force }

python -m pip install --upgrade pip pyinstaller --quiet

if (Test-Path (Join-Path $ProjectRoot "GUIA_COMANDOS_OPS.txt")) {
    python -m PyInstaller --noconfirm --onefile --windowed --name "OPS_Text_Editor" --icon "icon.ico" --add-data "icon.png;." --add-data "icon.ico;." --add-data "GUIA_COMANDOS_OPS.txt;." editor.py
} else {
    python -m PyInstaller --noconfirm --onefile --windowed --name "OPS_Text_Editor" --icon "icon.ico" --add-data "icon.png;." --add-data "icon.ico;." editor.py
}

$apk = Join-Path $ProjectRoot "dist\OPS_Text_Editor.exe"
$dest = Join-Path $env:USERPROFILE "Downloads\OPS_Text_Editor.exe"
$suite = Join-Path $env:USERPROFILE "Downloads\OPS_Suite"
if (Test-Path $apk) {
    New-Item -ItemType Directory -Force -Path $suite | Out-Null
    Copy-Item $apk $dest -Force
    Copy-Item $apk (Join-Path $suite "OPS_Text_Editor.exe") -Force
    Write-Host "EXE pronto: $dest"
} else {
    throw "EXE nao gerado."
}