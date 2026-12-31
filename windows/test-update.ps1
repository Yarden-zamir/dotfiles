#requires -Version 7.0
# windows/update.ps1 with small repositories in a temporary folder.
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$root = Join-Path ([IO.Path]::GetTempPath()) ('dotfiles-update-test-' + [guid]::NewGuid())
$source = "$root\source"; $copy = "$root\dotfiles\main"; $overlay = "$root\dotfiles-extra\main"; $state = "$root\state"
$saved = $env:GIT_CONFIG_GLOBAL, $env:GIT_CONFIG_NOSYSTEM
$env:GIT_CONFIG_GLOBAL = "$root\gitconfig"; $env:GIT_CONFIG_NOSYSTEM = '1'

function Push-Value([string]$Text) {
    Set-Content "$source\value" $Text
    git -C $source add -A
    git -C $source commit -qm $Text
}
function Test-Run([int]$Exit, [string]$Text) {
    $out = & pwsh -NoProfile -NonInteractive -File "$PSScriptRoot\update.ps1" -Repository $copy -State $state -Installer 'install.ps1' 2>&1 | Out-String
    if ($LASTEXITCODE -ne $Exit -or -not $out.Contains($Text)) { throw "Wanted exit $Exit and '$Text', got $LASTEXITCODE and: $out" }
}
function Test-Value([string]$Text) {
    $value = (Get-Content "$copy\value" -Raw).Trim()
    if ($value -ne $Text) { throw "Wanted '$Text' in use, got '$value'" }
}

try {
    New-Item -ItemType Directory -Path $source -Force | Out-Null
    Set-Content $env:GIT_CONFIG_GLOBAL "[user]`n`tname = t`n`temail = t@example.invalid"
    git init -q -b main $source
    Set-Content "$source\install.ps1" 'if ((Get-Content "$PSScriptRoot\value", "$PSScriptRoot\..\..\dotfiles-extra\main\value" -Raw -ErrorAction SilentlyContinue) -match "broken") { throw "this version is broken" }'
    Push-Value 'one'
    git clone -q $source $copy
    Test-Run 0 'current at'
    Push-Value 'two'; Test-Run 0 'updated'; Test-Value 'two'
    Push-Value 'broken'; Test-Run 1 'went back to the version before'; Test-Value 'two'
    Test-Run 1 'still on the version before'
    Push-Value 'fixed'; Test-Run 0 'updated'; Test-Value 'fixed'
    # An overlay moves with it, and both go back together.
    git clone -q $source $overlay
    Test-Run 0 'dotfiles-extra: current at'
    git -C $overlay remote set-url origin "$root\extra"
    git clone -q $source "$root\extra"
    Set-Content "$root\extra\value" 'broken'; git -C "$root\extra" commit -qam 'broken'
    Push-Value 'both'; Test-Run 1 'went back to the version before'; Test-Value 'fixed'
    if ((Get-Content "$overlay\value" -Raw).Trim() -ne 'fixed') { throw 'The overlay did not go back.' }
    Set-Content "$root\extra\value" 'good'; git -C "$root\extra" commit -qam 'good'
    Test-Run 0 'dotfiles-extra: updated'; Test-Value 'both'
    if ((Get-Content "$overlay\value" -Raw).Trim() -ne 'good') { throw 'The overlay was not updated.' }
    Set-Content "$copy\value" 'mine'
    Push-Value 'three'; Test-Run 0 'has local edits, so it stays 1 commit(s) behind'; Test-Value 'mine'
    git -C $copy checkout -q -- value
    Rename-Item $source 'away'
    Test-Run 0 'GitHub does not answer now'
    (Get-Item "$state\dotfiles.fetched").LastWriteTime = '2020-01-01'
    Test-Run 1 'did not answer for a day'
    Write-Host 'PASS: update, an overlay, going back, local edits and no answer.'
} finally {
    $env:GIT_CONFIG_GLOBAL, $env:GIT_CONFIG_NOSYSTEM = $saved
    if ($root.StartsWith([IO.Path]::GetTempPath()) -and (Test-Path $root)) { Remove-Item -LiteralPath $root -Recurse -Force }
}
