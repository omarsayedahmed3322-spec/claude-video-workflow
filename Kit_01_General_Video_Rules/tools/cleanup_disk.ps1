# cleanup_disk.ps1 - Safe periodic cleanup for fast-growing AI/render caches.
# Never follows NTFS junctions/reparse points, never touches uv/NeatDM/Windows Installer,
# and never deletes active Temp\claude sessions newer than TempDays.
param(
    [switch]$DryRun,
    [int]$EarshotMaxGB = 2,
    [int]$KeepDays = 7,
    [int]$TempDays = 3
)

$ErrorActionPreference = "SilentlyContinue"
$script:FreedBytes = [int64]0
$script:RemovedCount = 0

function Test-ReparsePoint([string]$Path) {
    try {
        $item = Get-Item -LiteralPath $Path -Force -ErrorAction Stop
        return [bool]($item.Attributes -band [IO.FileAttributes]::ReparsePoint)
    } catch {
        return $true
    }
}

function Remove-SafeFile($FileInfo) {
    try {
        if ($FileInfo.Attributes -band [IO.FileAttributes]::ReparsePoint) { return $false }
        $sz = [int64]$FileInfo.Length
        if (-not $DryRun) {
            if ($FileInfo.IsReadOnly) { $FileInfo.IsReadOnly = $false }
            [IO.File]::Delete($FileInfo.FullName)
        }
        $script:FreedBytes += $sz
        $script:RemovedCount++
        return $true
    } catch {
        return $false
    }
}

function Remove-SafeTree([string]$DirPath, [bool]$RemoveRoot = $true) {
    if (-not (Test-Path -LiteralPath $DirPath)) { return }
    if (Test-ReparsePoint $DirPath) { return }
    $stack = New-Object System.Collections.Generic.Stack[string]
    $dirsPostOrder = New-Object System.Collections.Generic.List[string]
    $stack.Push($DirPath)
    while ($stack.Count -gt 0) {
        $cur = $stack.Pop()
        if (Test-ReparsePoint $cur) { continue }
        $dirsPostOrder.Add($cur)
        try {
            $di = New-Object IO.DirectoryInfo($cur)
            foreach ($f in $di.GetFiles()) {
                [void](Remove-SafeFile $f)
            }
            foreach ($d in $di.GetDirectories()) {
                if (-not ($d.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
                    $stack.Push($d.FullName)
                }
            }
        } catch {}
    }
    if (-not $DryRun) {
        for ($i = $dirsPostOrder.Count - 1; $i -ge 0; $i--) {
            $d = $dirsPostOrder[$i]
            if (-not $RemoveRoot -and $d -eq $DirPath) { continue }
            try { [IO.Directory]::Delete($d, $false) } catch {}
        }
    }
}

function Get-MaxWriteTime([string]$DirPath, [datetime]$DefaultTime) {
    $max = $DefaultTime
    if (Test-ReparsePoint $DirPath) { return (Get-Date) }
    $stack = New-Object System.Collections.Generic.Stack[string]
    $stack.Push($DirPath)
    while ($stack.Count -gt 0) {
        $cur = $stack.Pop()
        if (Test-ReparsePoint $cur) { continue }
        try {
            $di = New-Object IO.DirectoryInfo($cur)
            foreach ($f in $di.GetFiles()) {
                if ($f.LastWriteTime -gt $max) { $max = $f.LastWriteTime }
            }
            foreach ($d in $di.GetDirectories()) {
                if (-not ($d.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
                    if ($d.LastWriteTime -gt $max) { $max = $d.LastWriteTime }
                    $stack.Push($d.FullName)
                }
            }
        } catch {}
    }
    return $max
}

$now = Get-Date
$keepCutoff = $now.AddDays(-$KeepDays)
$tempCutoff = $now.AddDays(-$TempDays)

# 1. D:\AI\earshot\.cache\decoded (age > KeepDays, then cap at EarshotMaxGB)
$earshotDir = "D:\AI\earshot\.cache\decoded"
if ((Test-Path -LiteralPath $earshotDir) -and -not (Test-ReparsePoint $earshotDir)) {
    $files = Get-ChildItem -LiteralPath $earshotDir -File -Force -ErrorAction SilentlyContinue
    $kept = New-Object System.Collections.Generic.List[object]
    foreach ($f in $files) {
        if ($f.LastWriteTime -lt $keepCutoff) {
            [void](Remove-SafeFile $f)
        } else {
            $kept.Add($f)
        }
    }
    $capBytes = [int64]$EarshotMaxGB * 1GB
    $remBytes = [int64]0
    foreach ($f in $kept) { $remBytes += $f.Length }
    if ($remBytes -gt $capBytes) {
        foreach ($f in ($kept | Sort-Object LastWriteTime)) {
            if ($remBytes -le $capBytes) { break }
            $sz = [int64]$f.Length
            if (Remove-SafeFile $f) { $remBytes -= $sz }
        }
    }
}

# 2. C:\Users\PC\.gemini\antigravity-cli (older than KeepDays)
$agyConv = Join-Path $env:USERPROFILE ".gemini\antigravity-cli\conversations"
if ((Test-Path -LiteralPath $agyConv) -and -not (Test-ReparsePoint $agyConv)) {
    foreach ($f in (Get-ChildItem -LiteralPath $agyConv -File -Force -ErrorAction SilentlyContinue)) {
        if ($f.LastWriteTime -lt $keepCutoff) { [void](Remove-SafeFile $f) }
    }
}
$agyBrain = Join-Path $env:USERPROFILE ".gemini\antigravity-cli\brain"
if ((Test-Path -LiteralPath $agyBrain) -and -not (Test-ReparsePoint $agyBrain)) {
    foreach ($d in (Get-ChildItem -LiteralPath $agyBrain -Directory -Force -ErrorAction SilentlyContinue)) {
        if (Test-ReparsePoint $d.FullName) { continue }
        if ((Get-MaxWriteTime $d.FullName $d.LastWriteTime) -lt $keepCutoff) {
            Remove-SafeTree $d.FullName $true
        }
    }
}

# 3. HyperFrames & adobeTemp (older than TempDays)
foreach ($tmpDir in @(
    (Join-Path $env:LOCALAPPDATA "Temp\hyperframes-extract-cache-u"),
    "C:\adobeTemp"
)) {
    if ((Test-Path -LiteralPath $tmpDir) -and -not (Test-ReparsePoint $tmpDir)) {
        foreach ($f in (Get-ChildItem -LiteralPath $tmpDir -Recurse -File -Force -ErrorAction SilentlyContinue)) {
            if ($f.LastWriteTime -lt $tempCutoff) { [void](Remove-SafeFile $f) }
        }
        if (-not $DryRun) {
            Get-ChildItem -LiteralPath $tmpDir -Recurse -Directory -Force -ErrorAction SilentlyContinue |
                Sort-Object { $_.FullName.Length } -Descending |
                ForEach-Object {
                    if (-not (Test-ReparsePoint $_.FullName)) {
                        try { [IO.Directory]::Delete($_.FullName, $false) } catch {}
                    }
                }
        }
    }
}

# 4. Dead %TEMP%\claude session folders older than TempDays (never touch active sessions or root)
$claudeTemp = Join-Path $env:LOCALAPPDATA "Temp\claude"
foreach ($base in @($claudeTemp, (Join-Path $claudeTemp "s"))) {
    if (-not ((Test-Path -LiteralPath $base) -and -not (Test-ReparsePoint $base))) { continue }
    foreach ($d in (Get-ChildItem -LiteralPath $base -Directory -Force -ErrorAction SilentlyContinue)) {
        if ($base -eq $claudeTemp -and $d.Name -ieq "s") { continue }
        if (Test-ReparsePoint $d.FullName) { continue }
        if ((Get-MaxWriteTime $d.FullName $d.LastWriteTime) -lt $tempCutoff) {
            Remove-SafeTree $d.FullName $true
        }
    }
}

# 5. Accidental renders in C:\ae_jx\out (ONLY if not a reparse point)
$aeOut = "C:\ae_jx\out"
if ((Test-Path -LiteralPath $aeOut) -and -not (Test-ReparsePoint $aeOut)) {
    Remove-SafeTree $aeOut $true
}

$gb = [math]::Round($script:FreedBytes / 1GB, 2)
$mb = [math]::Round($script:FreedBytes / 1MB, 1)
$sizeText = if ($gb -ge 0.1) { "$gb GB" } else { "$mb MB" }
if ($DryRun) {
    "[cleanup] DryRun: would free $sizeText ($($script:RemovedCount) files)"
} else {
    "[cleanup] Freed $sizeText ($($script:RemovedCount) files)"
}
exit 0
