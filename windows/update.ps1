#requires -Version 7.0
# Update the dotfiles and their overlays (dotfiles-*\main next to dotfiles\) on this PC, and keep the last version that works. kitshn starts it at sign-in and at night.
# The rules are those of bin/dotfiles-update.
[CmdletBinding()]
param(
    [string]$Repository = (Split-Path $PSScriptRoot -Parent),
    [string]$State = (Join-Path $env:LOCALAPPDATA 'dotfiles-update'),
    [string]$Installer = 'windows\install.ps1'
)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$env:GIT_TERMINAL_PROMPT = '0'
New-Item -ItemType Directory -Path $State -Force | Out-Null
$brokenFile = Join-Path $State 'broken'

function Install-Version {
    $script:output = & pwsh -NoProfile -NonInteractive -File (Join-Path $Repository $Installer) 2>&1 | Select-Object -Last 5 | Out-String
    return $LASTEXITCODE -eq 0
}

$failed = $false
$updates = @()
$overlays = Join-Path (Split-Path (Split-Path $Repository -Parent) -Parent) 'dotfiles-*\main\.git'
foreach ($path in @($Repository) + @(Get-Item $overlays -Force -ErrorAction SilentlyContinue | ForEach-Object { Split-Path $_.FullName -Parent })) {
    $name = Split-Path (Split-Path $path -Parent) -Leaf
    $fetchedFile = Join-Path $State "$name.fetched"
    git -C $path fetch -q origin main 2>$null
    if ($LASTEXITCODE -ne 0) {
        if (-not (Test-Path $fetchedFile)) { Set-Content $fetchedFile '' }
        $old = (Get-Item $fetchedFile).LastWriteTime -lt (Get-Date).AddDays(-1)
        Write-Output ("${name}: " + ($old ? 'GitHub did not answer for a day' : 'GitHub does not answer now'))
        if ($old) { $failed = $true }
        continue
    }
    Set-Content $fetchedFile ''
    $head = git -C $path rev-parse HEAD
    $new = git -C $path rev-parse FETCH_HEAD
    git -C $path merge-base --is-ancestor $new $head
    if ($LASTEXITCODE -eq 0) { Write-Output "${name}: current at $($head.Substring(0, 7))"; continue }

    $reason = $null
    git -C $path merge-base --is-ancestor $head $new
    if ($LASTEXITCODE -ne 0) { $reason = 'has commits that are not on GitHub' }
    if (git -C $path status --porcelain --untracked-files=no) { $reason = 'has local edits' }
    if ((git -C $path symbolic-ref -q --short HEAD) -ne 'main') { $reason = 'is not on main' }
    if ($reason) {
        $since = [long](git -C $path log --format=%ct "HEAD..$new" | Select-Object -Last 1)
        Write-Output "$name $reason, so it stays $(git -C $path rev-list --count "HEAD..$new") commit(s) behind"
        if (([DateTimeOffset]::UtcNow.ToUnixTimeSeconds() - $since) -ge 86400) { $failed = $true }
        continue
    }
    $updates += [pscustomobject]@{ Name = $name; Path = $path; Old = $head; New = $new }
}
if (-not $updates) { exit ([int]$failed) }

$key = $updates.New -join ' '
if ((Test-Path $brokenFile) -and (Get-Content $brokenFile -TotalCount 1) -eq $key) {
    Write-Output 'still on the version before, because this one failed:'
    Get-Content $brokenFile | Select-Object -Skip 1
    exit 1
}

$fine = Install-Version
$merged = $true
foreach ($update in $updates) {
    git -C $update.Path merge -q --ff-only $update.New
    if ($LASTEXITCODE -ne 0) { $merged = $false; $output = "git could not update $($update.Path)"; break }
}
if ($merged -and (Install-Version)) {
    Remove-Item $brokenFile -ErrorAction SilentlyContinue
    foreach ($update in $updates) { Write-Output "$($update.Name): updated $($update.Old.Substring(0, 7)) -> $($update.New.Substring(0, 7))" }
    exit ([int]$failed)
}
$why = $output
if (-not $fine) { Write-Output "updated, but the install fails, as it did before the update:`n$why"; exit 1 }
# --keep refuses to overwrite an edit that somebody made in the meantime.
foreach ($update in $updates) { git -C $update.Path reset -q --keep $update.Old }
Set-Content $brokenFile "$key`n$why"
Write-Output ((Install-Version) ? "went back to the version before:`n$why" : "went back, but the install still fails:`n$why")
exit 1
