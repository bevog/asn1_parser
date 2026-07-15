# One-time developer setup (requires Python 3.9+ and network for pip/git once)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

$pyLauncher = Get-Command py -ErrorAction SilentlyContinue
if ($pyLauncher) {
    $create = { py -3 -m venv .venv }
} else {
    $create = { python -m venv .venv }
}

if (-not (Test-Path ".venv")) {
    Write-Host "Creating .venv..."
    & $create
}

$pip = Join-Path $Root ".venv\Scripts\pip.exe"
$python = Join-Path $Root ".venv\Scripts\python.exe"

& $python -m pip install --upgrade pip
& $pip install -r (Join-Path $Root "requirements-dev.txt")
& $pip install -e (Join-Path $Root "vendor\playHelpers") --no-build-isolation
& $pip install -e (Join-Path $Root "vendor\tlvPlay") --no-build-isolation
& $pip install -e (Join-Path $Root "vendor\asn1Play") --no-build-isolation

Write-Host ""
Write-Host "Setup complete."
Write-Host "  UI:    .\.venv\Scripts\python.exe -m offline_app.cli_entry --web"
Write-Host "  Tests: .\.venv\Scripts\python.exe -m pytest tests\profile -v"
Write-Host "  Build: .\packaging\build.ps1"
