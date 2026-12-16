# Sync the unified skills from Omar-Workflow-Unified to Claude Code, Antigravity, and Codex in one command.
param(
    [string]$Root = (Split-Path -Parent (Split-Path -Parent $PSScriptRoot))
)

$ErrorActionPreference = "Stop"
$sync = Join-Path $Root "Kit_01_General_Video_Rules/tools/sync_skills.ps1"
$targets = @(
    @{ Name = "Claude Code"; Path = (Join-Path $env:USERPROFILE ".claude\skills") },
    @{ Name = "Antigravity"; Path = (Join-Path $env:USERPROFILE ".gemini\config\plugins\omar-workflow-unified\skills") },
    @{ Name = "Codex";       Path = (Join-Path $env:USERPROFILE ".codex\skills") }
)

foreach ($t in $targets) {
    if (-not (Test-Path $t.Path)) {
        New-Item -ItemType Directory -Force -Path $t.Path | Out-Null
    }
    Write-Host "=== Syncing to $($t.Name): $($t.Path) ==="
    & powershell -NoProfile -ExecutionPolicy Bypass -File $sync -Dst $t.Path
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Failed syncing to $($t.Name)"
        exit 1
    }
}
Write-Host "All 3 agents synced cleanly from $Root"
