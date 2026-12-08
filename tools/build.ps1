# Builds dist\vpmu-patcher\ and vpmu-patcher-windows-x64.zip. Needs requirements-build.txt installed.
param([string]$Python = "python")
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
& $Python -m PyInstaller --noconfirm --clean --log-level WARN --onedir --console --name vpmu-patcher `
    --paths vpmu_patcher/upstream --add-data "vpmu_patcher/maps;vpmu_patcher/maps" run.py
if ($LASTEXITCODE) { throw "PyInstaller failed" }
$out = "dist/vpmu-patcher"
Copy-Item README.md, MAPS.md, LICENSE $out
& $Python tools/licenses.py "$out/THIRD-PARTY-LICENSES.txt"
if ($LASTEXITCODE) { throw "collecting licences failed" }
& "$out/vpmu-patcher.exe" --version
if ($LASTEXITCODE) { throw "the built program does not run" }
Compress-Archive -Path $out -DestinationPath vpmu-patcher-windows-x64.zip -Force
