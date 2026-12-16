# Default: update all three hosts. With -Dst, update that single destination only.
param([string]$Dst)
$ErrorActionPreference = 'Stop'
$src = Join-Path $PSScriptRoot '..\skills'
if (-not $Dst) {
    & (Join-Path $PSScriptRoot 'sync_all_agents.ps1')
    return
}
Get-ChildItem $src -Directory | Where-Object { $_.Name -notlike '_*' } | ForEach-Object {   # _TEMPLATE etc. are not skills
    $target = Join-Path $Dst $_.Name
    New-Item -ItemType Directory -Force $target | Out-Null
    Copy-Item (Join-Path $_.FullName '*') $target -Recurse -Force
    "synced: $($_.Name) -> $target"
}
