#requires -Version 7.0
[CmdletBinding()]
param(
    [string]$HomeDirectory = $env:USERPROFILE,
    [string]$ProfilePath = $PROFILE,
    [switch]$KeepTools
)

$ErrorActionPreference = 'Stop'
$repository = Split-Path $PSScriptRoot -Parent
$backupStamp = Get-Date -Format 'yyyyMMdd-HHmmss-fffffff'
$developerMode = (Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\AppModelUnlock' -ErrorAction SilentlyContinue).AllowDevelopmentWithoutDevLicense
$useLinks = $developerMode -eq 1

# A link into this repository whose target is gone, for example after a folder moved here.
function Test-DeadRepositoryLink($Item) {
    $root = $repository + [IO.Path]::DirectorySeparatorChar
    return $Item.LinkType -eq 'SymbolicLink' -and "$($Item.Target)".StartsWith($root, [StringComparison]::OrdinalIgnoreCase) -and -not (Test-Path -LiteralPath $Item.Target)
}

function Install-Entry([string]$Source, [string]$Destination) {
    $sourceItem = Get-Item -LiteralPath $Source
    New-Item -ItemType Directory -Path (Split-Path $Destination -Parent) -Force | Out-Null
    $existing = Get-Item -LiteralPath $Destination -Force -ErrorAction SilentlyContinue
    if ($existing -and $existing.LinkType) {
        if ($existing.LinkType -eq 'SymbolicLink' -and $existing.Target -eq $sourceItem.FullName) { return }
        if (-not (Test-DeadRepositoryLink $existing)) { throw "Refuse to replace a different link: $Destination" }
        Remove-Item -LiteralPath $Destination -Force
        $existing = $null
    }
    if ($existing -and -not $sourceItem.PSIsContainer -and -not $useLinks) {
        if ((Get-FileHash -LiteralPath $Source).Hash -eq (Get-FileHash -LiteralPath $Destination).Hash) { return }
    }
    if ($existing -and $sourceItem.PSIsContainer -and -not $useLinks) {
        $sourceFiles = @(Get-ChildItem -LiteralPath $Source -File -Recurse -Force)
        $destinationFiles = @(Get-ChildItem -LiteralPath $Destination -File -Recurse -Force)
        $same = $sourceFiles.Count -eq $destinationFiles.Count
        foreach ($file in $sourceFiles) {
            $target = Join-Path $Destination ([IO.Path]::GetRelativePath($Source, $file.FullName))
            if (-not (Test-Path -LiteralPath $target -PathType Leaf)) { $same = $false; break }
            if ((Get-FileHash -LiteralPath $file.FullName).Hash -ne (Get-FileHash -LiteralPath $target).Hash) { $same = $false; break }
        }
        if ($same) { return }
    }
    if ($existing) { Move-Item -LiteralPath $Destination -Destination "$Destination.backup-$backupStamp" }
    if ($useLinks) {
        New-Item -ItemType SymbolicLink -Path $Destination -Target $sourceItem.FullName | Out-Null
    } else {
        Copy-Item -LiteralPath $Source -Destination $Destination -Recurse
    }
    Write-Host "Installed $Destination"
}

function Write-Configuration([string]$Path, [string]$Content) {
    if ((Test-Path -LiteralPath $Path) -and (Get-Content -LiteralPath $Path -Raw) -eq $Content) { return }
    New-Item -ItemType Directory -Path (Split-Path $Path -Parent) -Force | Out-Null
    if (Test-Path -LiteralPath $Path) { Copy-Item -LiteralPath $Path -Destination "$Path.backup-$backupStamp" }
    [IO.File]::WriteAllText($Path, $Content, [Text.UTF8Encoding]::new($false))
}

function Sync-SkillDirectory([string]$DestinationRoot, [object[]]$Skills) {
    New-Item -ItemType Directory -Path $DestinationRoot -Force | Out-Null
    $manifestPath = Join-Path $DestinationRoot '.dotfiles-managed-skills.txt'
    $previous = if (Test-Path -LiteralPath $manifestPath) {
        @(Get-Content -LiteralPath $manifestPath | Where-Object { $_.Trim() })
    } else {
        @()
    }
    $currentNames = @($Skills | ForEach-Object { $_.Name })
    foreach ($stale in $previous) {
        if ($stale -notin $currentNames) {
            $stalePath = Join-Path $DestinationRoot $stale
            if (Test-Path -LiteralPath $stalePath) {
                Remove-Item -LiteralPath $stalePath -Recurse -Force
                Write-Host "Pruned $stalePath"
            }
        }
    }
    foreach ($link in Get-ChildItem -LiteralPath $DestinationRoot -Force) {
        if (Test-DeadRepositoryLink $link) {
            Remove-Item -LiteralPath $link.FullName -Force
            Write-Host "Pruned $($link.FullName)"
        }
    }
    foreach ($skill in $Skills) {
        Install-Entry $skill.FullName (Join-Path $DestinationRoot $skill.Name)
    }
    Write-Configuration $manifestPath (($currentNames | Sort-Object) -join "`n") + "`n"
}

$portableSkills = @(
    Get-ChildItem "$repository\skills" -Directory |
        Where-Object { -not $_.LinkType -and (Test-Path -LiteralPath (Join-Path $_.FullName 'SKILL.md') -PathType Leaf) }
)

$claudeHome = Join-Path $HomeDirectory '.claude'
foreach ($name in @('CLAUDE.md', 'keybindings.json')) {
    Install-Entry "$repository\.claude\$name" "$claudeHome\$name"
}
Sync-SkillDirectory (Join-Path $claudeHome 'skills') $portableSkills
Sync-SkillDirectory (Join-Path $HomeDirectory '.agents\skills') $portableSkills

$settingsPath = Join-Path $claudeHome 'settings.json'
$settings = if (Test-Path $settingsPath) { Get-Content $settingsPath -Raw | ConvertFrom-Json -AsHashtable } else { @{} }
if (-not $settings.ContainsKey('env')) { $settings['env'] = @{} }
$bashPath = Join-Path $env:ProgramFiles 'Git\bin\bash.exe'
if (-not (Test-Path $bashPath)) { throw 'Install Git for Windows first.' }
if ($settings['env']['CLAUDE_CODE_GIT_BASH_PATH'] -ne $bashPath) {
    $settings['env']['CLAUDE_CODE_GIT_BASH_PATH'] = $bashPath
    Write-Configuration $settingsPath (($settings | ConvertTo-Json -Depth 50) + "`n")
}

$codexHome = Join-Path $HomeDirectory '.codex'
Install-Entry "$repository\.claude\CLAUDE.md" "$codexHome\AGENTS.md"

Install-Entry "$repository\.claude\CLAUDE.md" (Join-Path $HomeDirectory '.copilot\copilot-instructions.md')

$geminiConfig = Join-Path $HomeDirectory '.gemini\config'
Install-Entry "$repository\.claude\CLAUDE.md" "$geminiConfig\GEMINI.md"
Sync-SkillDirectory (Join-Path $geminiConfig 'skills') $portableSkills

# cmcp is the one way to a service on every machine. Without it, Claude and Codex keep their own connectors.
if (-not $KeepTools -and (Get-Command uv -ErrorAction SilentlyContinue)) {
    if (Get-Command cmcp -ErrorAction SilentlyContinue) { cmcp daemon stop *> $null } # Windows replaces no file in use
    $installed = uv tool install --quiet --upgrade --python 3.15 'git+https://github.com/Yarden-zamir/claude-mcp-call' 2>&1 | Out-String
    if ($LASTEXITCODE -ne 0) { Write-Warning "cmcp was not updated: $installed" }
}
if ((Get-Command uv -ErrorAction SilentlyContinue) -and (Get-Command cmcp -ErrorAction SilentlyContinue)) {
    $saved = $env:USERPROFILE, $env:PYTHONUTF8
    try {
        $env:USERPROFILE = $HomeDirectory
        $env:PYTHONUTF8 = '1'
        uv run --quiet --script "$repository\bin\sync-agents" --settings
        if ($LASTEXITCODE -ne 0) { throw 'The agent settings were not applied. See the message above.' }
    } finally { $env:USERPROFILE, $env:PYTHONUTF8 = $saved }
} else {
    Write-Warning 'Install uv, then run this again: agents have no cmcp here.'
}

$gitKeys = @(
    'filter.lfs.clean', 'filter.lfs.smudge', 'filter.lfs.process', 'filter.lfs.required',
    'core.fsmonitor', 'core.untrackedCache', 'core.preloadIndex', 'pack.threads',
    'feature.manyFiles', 'fetch.writeCommitGraph', 'gc.writeCommitGraph', 'index.version'
)
foreach ($key in $gitKeys) {
    $value = git config --file "$repository\.gitconfig" --get $key
    if ($LASTEXITCODE -eq 0) {
        git config --global $key $value
        if ($LASTEXITCODE -ne 0) { throw "Could not set Git option: $key" }
    }
}
foreach ($hook in Get-ChildItem "$PSScriptRoot\hooks" -File) {
    Install-Entry $hook.FullName "$HomeDirectory\.config\git\hooks\$($hook.Name)"
}
$gitSettings = [ordered]@{
    'user.name' = 'Yarden Zamir'
    'user.email' = 'dev@yarden-zamir.com'
    'core.autocrlf' = 'input'
    'core.excludesfile' = (Join-Path $repository 'global.gitignore').Replace('\', '/')
    'dotfiles.root' = $repository.Replace('\', '/')
    'core.hooksPath' = (Join-Path $HomeDirectory '.config\git\hooks').Replace('\', '/')
}
# Git Bash copies files instead of linking them unless the checkout hook asks for real links.
if ($useLinks) { $gitSettings['dotfiles.windowsSymlinks'] = 'true' }
foreach ($entry in $gitSettings.GetEnumerator()) {
    git config --global $entry.Key $entry.Value
    if ($LASTEXITCODE -ne 0) { throw "Could not set Git setting: $($entry.Key)" }
}
$start = '# >>> dotfiles >>>'
$end = '# <<< dotfiles <<<'
$profileBody = (Get-Content "$PSScriptRoot\profile.ps1" -Raw).ReplaceLineEndings("`n").TrimEnd()
$profileBlock = "$start`n$profileBody`n$end"
$existingProfile = if (Test-Path $ProfilePath) { "$(Get-Content $ProfilePath -Raw)".ReplaceLineEndings("`n") } else { '' }
# Earlier versions added the block without the two marker lines, once per run.
if (-not $existingProfile.Contains($start)) { $existingProfile = $existingProfile.Replace($profileBody, '').TrimEnd() }
$startIndex = $existingProfile.IndexOf($start)
$endIndex = if ($startIndex -ge 0) { $existingProfile.IndexOf($end, $startIndex) } else { -1 }
$newProfile = if ($startIndex -ge 0 -and $endIndex -ge 0) {
    $existingProfile.Substring(0, $startIndex) + $profileBlock + $existingProfile.Substring($endIndex + $end.Length)
} elseif ([string]::IsNullOrWhiteSpace($existingProfile)) {
    $profileBlock + "`n"
} else {
    $existingProfile.TrimEnd() + "`n`n" + $profileBlock + "`n"
}
Write-Configuration $ProfilePath $newProfile
Write-Host 'Windows dotfiles install complete.'
