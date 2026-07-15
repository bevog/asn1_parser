# Build portable offline Asn1Play (Windows onedir)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

$py = Join-Path $Root ".venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    Write-Error "Missing .venv. Run scripts\setup.ps1 first."
}

Write-Host "Building Asn1PlayStandalone with PyInstaller..."
& $py -m PyInstaller --noconfirm --clean (Join-Path $Root "packaging\asn1play_web.spec")

$dist = Join-Path $Root "dist\Asn1PlayStandalone"
if (-not (Test-Path (Join-Path $dist "Asn1Play.exe"))) {
    Write-Error "Build failed: Asn1Play.exe not found in $dist"
}

# Ensure sample data is present at dist root for Folders helper
$dataSrc = Join-Path $Root "vendor\asn1Play\data"
$dataDst = Join-Path $dist "data"
if (Test-Path $dataSrc) {
    if (Test-Path $dataDst) { Remove-Item $dataDst -Recurse -Force }
    Copy-Item $dataSrc $dataDst -Recurse -Force
}

# Runtime readme + license
Copy-Item (Join-Path $Root "packaging\README_RUN.txt") (Join-Path $dist "README_RUN.txt") -Force
Copy-Item (Join-Path $Root "vendor\asn1Play\LICENSE") (Join-Path $dist "LICENSE_asn1Play.txt") -Force

Write-Host ""
Write-Host "OK: $dist"
Write-Host "Run: $dist\Asn1Play.exe"
