# Creates .venv and installs only what requirements.txt pins (hashes required).
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$venv = Join-Path $root '.venv'
$py = if ($IsWindows) { 'python' } else { 'python3' }
if (-not (Test-Path $venv)) {
    & $py -m venv $venv
    if ($LASTEXITCODE -ne 0) { throw "venv creation failed (on Debian/Ubuntu: apt install python3-venv)" }
}
$vpy = if ($IsWindows) { Join-Path $venv 'Scripts/python.exe' } else { Join-Path $venv 'bin/python' }
& $vpy -m pip install --require-hashes --no-deps --only-binary ':all:' -r (Join-Path $root 'requirements.txt')
if ($LASTEXITCODE -ne 0) { throw "pip install failed" }
