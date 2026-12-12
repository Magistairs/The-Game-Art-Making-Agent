#!/usr/bin/env pwsh
# Runs the unit tests (unittest) with the .venv Python. Fails with a non-zero exit code.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$vpy = if ($IsWindows) { Join-Path $root '.venv/Scripts/python.exe' } else { Join-Path $root '.venv/bin/python' }
if (-not (Test-Path $vpy)) { throw ".venv missing: run tools/install.ps1" }
& $vpy -m unittest discover -s (Join-Path $root 'tests') -t $root -v
exit $LASTEXITCODE
