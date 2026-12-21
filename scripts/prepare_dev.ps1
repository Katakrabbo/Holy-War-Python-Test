[CmdletBinding()]
param(
    [switch]$BuildTools,
    [switch]$SkipTests,
    [switch]$RuntimeOnly
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root
$python = Join-Path $root '.venv\Scripts\python.exe'

function Test-HolyWarPython([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { return $false }
    try {
        & $Path -c "import sys, venv; sys.exit(0 if sys.version_info >= (3,11) and sys.maxsize > 2**32 else 1)" 2>$null
        return $LASTEXITCODE -eq 0
    } catch { return $false }
}

function Find-HolyWarPython {
    $launcher = Get-Command py.exe -ErrorAction SilentlyContinue
    if ($launcher) {
        try {
            $found = & $launcher.Source -3 -c "import sys; print(sys.executable)" 2>$null
            if ($found -and (Test-HolyWarPython $found)) { return $found }
        } catch { Write-Verbose $_ }
    }
    $paths = @()
    foreach ($dir in @("$env:LOCALAPPDATA\Programs\Python", "$env:LOCALAPPDATA\Python", $env:ProgramFiles)) {
        $paths += Get-ChildItem -LiteralPath $dir -Directory -Filter 'Python*' -ErrorAction SilentlyContinue |
            Sort-Object Name -Descending | ForEach-Object { Join-Path $_.FullName 'python.exe' }
    }
    $paths += Get-Command python.exe -All -ErrorAction SilentlyContinue |
        Where-Object { $_.Source -notlike '*\Microsoft\WindowsApps\*' } |
        Select-Object -ExpandProperty Source
    foreach ($path in $paths) {
        if ($path -and (Test-HolyWarPython $path)) { return $path }
    }
}

function Install-HolyWarPackage([string]$Id, [switch]$UserScope) {
    $winget = Get-Command winget.exe -ErrorAction SilentlyContinue
    if (-not $winget) {
        throw "WinGet assente. Installa App Installer dal Microsoft Store oppure installa $Id manualmente e riprova."
    }
    $options = @('install','--exact','--source','winget','--id',$Id,'--silent',
                 '--accept-package-agreements','--accept-source-agreements')
    if ($UserScope) { $options += @('--scope','user') }
    Write-Host "Installazione di $Id con WinGet..."
    & $winget.Source @options
    if ($LASTEXITCODE -ne 0) { throw "WinGet non ha installato $Id. Codice $LASTEXITCODE. Installa il pacchetto manualmente e riprova." }
}

if (-not [Environment]::Is64BitOperatingSystem) { throw 'Occorre Windows a 64 bit.' }
if (-not (Test-HolyWarPython $python)) {
    $base = Find-HolyWarPython
    if (-not $base) {
        Install-HolyWarPackage 'Python.Python.3.13' -UserScope
        $base = Find-HolyWarPython
        if (-not $base) { throw 'Riapri il terminale e riprova. Serve Python x64 3.11+ da https://www.python.org/downloads/windows/' }
    }
    if (Test-Path -LiteralPath '.venv') {
        $backup = '.venv-backup-' + (Get-Date -Format 'yyyyMMddHHmmss')
        Rename-Item -LiteralPath '.venv' -NewName $backup
        Write-Host "Vecchio ambiente conservato in $backup"
    }
    Write-Host "Creazione ambiente locale con $base"
    & $base -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Creazione di .venv non riuscita.' }
}

$package = if ($RuntimeOnly) { '.' } else { '.[dev]' }
& $python -m pip install --disable-pip-version-check -e $package
if ($LASTEXITCODE -ne 0) { throw 'Installazione dipendenze fallita. Verifica rete, pip e versione Python.' }
& $python -m pip check
if ($LASTEXITCODE -ne 0) { throw 'Dipendenze incompatibili.' }

$webviewRoots = @([Environment]::GetFolderPath('ProgramFilesX86'), $env:LOCALAPPDATA, $env:ProgramFiles)
$hasWebview = $webviewRoots | Where-Object {
    $_ -and (Test-Path -LiteralPath (Join-Path $_ 'Microsoft\EdgeWebView\Application'))
}
if (-not $hasWebview) {
    try { Install-HolyWarPackage 'Microsoft.EdgeWebView2Runtime' }
    catch {
        Write-Warning "$_ Usa Avvia Holy War.bat --browser oppure installa WebView2 dal sito Microsoft."
    }
}

if (-not $RuntimeOnly -and -not $SkipTests) {
    & $python -m holywar.validation
    if ($LASTEXITCODE -ne 0) { throw 'Errori nel catalogo carte.' }
    & $python -m pytest
    if ($LASTEXITCODE -ne 0) { throw 'Test falliti. Controlla il riepilogo sopra.' }
}
if ($BuildTools) {
    & $python -m pip install 'pyinstaller>=6.16'
    if ($LASTEXITCODE -ne 0) { throw 'Installazione PyInstaller non riuscita.' }
    if (-not (Test-Path -LiteralPath '.tools\dotnet\dotnet.exe')) {
        & powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$PSScriptRoot\setup_multiplayer_dev.ps1"
        if ($LASTEXITCODE -ne 0) { throw 'Installazione SDK .NET fallita.' }
    }
    $inno = @((Join-Path $env:LOCALAPPDATA 'Programs'), $env:ProgramFiles, [Environment]::GetFolderPath('ProgramFilesX86'))
    if (-not ($inno | Where-Object { $_ -and (Test-Path -LiteralPath (Join-Path $_ 'Inno Setup 6\ISCC.exe')) })) {
        Install-HolyWarPackage 'JRSoftware.InnoSetup'
    }
    foreach ($item in @('eos.settings.json','eos-sdk\SDK\Source','eos-sdk\SDK\Bin\EOSSDK-Win64-Shipping.dll')) {
        if (-not (Test-Path -LiteralPath "multiplayer\$item")) {
            Write-Warning "Per l'installer manca multiplayer\$item. Vedi multiplayer\README.md."
        }
    }
}
Write-Host 'Ambiente pronto. Avvia Holy War.bat per giocare.' -ForegroundColor Green
