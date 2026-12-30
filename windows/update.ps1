#requires -Version 7.0
# Update the dotfiles on this PC, and keep the last version that works. kitshn starts it at sign-in and at night.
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
$fetchedFile = Join-Path $State 'fetched'

function Git { & git.exe -C $Repository @args }
function Install-Version {
    $script:output = & pwsh -NoProfile -NonInteractive -File (Join-Path $Repository $Installer) 2>&1 | Select-Object -Last 5 | Out-String
    return $LASTEXITCODE -eq 0
}

Git fetch -q origin main 2>$null
if ($LASTEXITCODE -ne 0) {
    if (-not (Test-Path $fetchedFile)) { Set-Content $fetchedFile '' }
    $old = (Get-Item $fetchedFile).LastWriteTime -lt (Get-Date).AddDays(-1)
    Write-Output ($old ? 'GitHub did not answer for a day' : 'GitHub does not answer now')
    exit ([int]$old)
}
Set-Content $fetchedFile ''
$head = Git rev-parse HEAD
$new = Git rev-parse FETCH_HEAD
Git merge-base --is-ancestor $new $head
if ($LASTEXITCODE -eq 0) { Write-Output "current at $($head.Substring(0, 7))"; exit 0 }

$reason = $null
Git merge-base --is-ancestor $head $new
if ($LASTEXITCODE -ne 0) { $reason = 'has commits that are not on GitHub' }
if (Git status --porcelain --untracked-files=no) { $reason = 'has local edits' }
if ((Git symbolic-ref -q --short HEAD) -ne 'main') { $reason = 'is not on main' }
if ($reason) {
    $since = [long](Git log --format=%ct "HEAD..$new" | Select-Object -Last 1)
    Write-Output "dotfiles $reason, so it stays $(Git rev-list --count "HEAD..$new") commit(s) behind"
    exit ([int](([DateTimeOffset]::UtcNow.ToUnixTimeSeconds() - $since) -ge 86400))
}
if ((Test-Path $brokenFile) -and (Get-Content $brokenFile -TotalCount 1) -eq $new) {
    Write-Output 'still on the version before, because this one failed:'
    Get-Content $brokenFile | Select-Object -Skip 1
    exit 1
}

$fine = Install-Version
Git merge -q --ff-only $new
if ($LASTEXITCODE -ne 0) { Write-Output 'git could not update'; exit 1 }
if (Install-Version) {
    Remove-Item $brokenFile -ErrorAction SilentlyContinue
    Write-Output "updated $($head.Substring(0, 7)) -> $($new.Substring(0, 7))"
    exit 0
}
$why = $output
if (-not $fine) { Write-Output "updated, but the install fails, as it did before the update:`n$why"; exit 1 }
Git reset -q --keep $head
Set-Content $brokenFile "$new`n$why"
Write-Output ((Install-Version) ? "went back to the version before:`n$why" : "went back, but the install still fails:`n$why")
exit 1
