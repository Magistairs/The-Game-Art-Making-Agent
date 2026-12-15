#!/usr/bin/env pwsh
# Rebuilds the example assets: runs the commands of each examples/<name>/render.json from that
# folder with the .venv Python. A command is a script of processes/ followed by its arguments,
# whose paths stay in the folder. Fails with a non-zero exit code at the first failure.
param([string]$Examples)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
if (-not $Examples) { $Examples = Join-Path $root 'examples' }
$vpy = if ($IsWindows) { Join-Path $root '.venv/Scripts/python.exe' } else { Join-Path $root '.venv/bin/python' }
if (-not (Test-Path $vpy)) { throw ".venv missing: run tools/install.ps1" }
$lists = @(Get-ChildItem -Path (Join-Path $Examples '*/render.json'))
# Check every command before running any: this command never uses the agy image quota.
foreach ($list in $lists) {
    foreach ($command in (Get-Content -Raw $list | ConvertFrom-Json).commands) {
        $script = $command[0]
        if ($script -notmatch '^processes/([a-z-]+)/scripts/[a-z_]+\.py$') { throw "${list}: not a process script: $script" }
        # A process that declares the agy backend is refused, whatever its script does.
        $declaration = Join-Path $root "processes/$($Matches[1])/process.json"
        if (-not (Test-Path $declaration)) { throw "${list}: no process.json for $script" }
        if ((Get-Content -Raw $declaration | ConvertFrom-Json).backend -eq 'agy') { throw "${list}: agy process refused: $script" }
        # An absolute path or ".." would write outside the folder.
        $outside = @($command | Select-Object -Skip 1) -match '(^|=)([\\/]|[A-Za-z]:)|\.\.'
        if ($outside) { throw "${list}: path outside the folder: $outside" }
    }
}
foreach ($list in $lists) {
    foreach ($command in (Get-Content -Raw $list | ConvertFrom-Json).commands) {
        $script = $command[0]
        # @() keeps a single argument an array: a string would be splatted character by character.
        $arguments = @($command | Select-Object -Skip 1)
        Push-Location $list.DirectoryName
        try { & $vpy -B (Join-Path $root $script) @arguments } finally { Pop-Location }
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    }
}
