$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$version = [version](Get-Content web_concept\version.txt -Raw).Trim()
$output = New-Item -ItemType Directory -Force -Path installer\dist
$tags = @(git tag --list)
if ($LASTEXITCODE) { throw 'Lettura tag Git fallita.' }
foreach ($file in Get-ChildItem -LiteralPath $output.FullName -File) {
    if ($file.Name -match '^HolyWar-Setup-(\d+\.\d+\.\d+)\.exe$') {
        $previous = [version]$Matches[1]
        if ($previous -ge $version) { $version = $previous }
    }
}
while ($tags -contains "v$version" -or (Test-Path "installer\dist\HolyWar-Setup-$version.exe")) {
    $version = [version]::new($version.Major, $version.Minor, ($version.Build + 1))
}
Write-Host "Preparazione release locale $version" -ForegroundColor Cyan
$backup = $null
if (Test-Path 'dist\HolyWar\unins*.exe') {
    $backup = "HolyWar-backup-$(Get-Date -Format yyyyMMdd-HHmmss)"
    Rename-Item -LiteralPath 'dist\HolyWar' -NewName $backup
    Write-Host "Copia installata temporaneamente in dist\$backup"
}
try {
    & "$PSScriptRoot\build_installer.ps1" -Version "$version"
} finally {
    if ($backup) {
        if (Test-Path -LiteralPath 'dist\HolyWar') {
            Rename-Item -LiteralPath 'dist\HolyWar' -NewName "HolyWar-build-$version-$(Get-Date -Format yyyyMMdd-HHmmss)"
        }
        Rename-Item -LiteralPath "dist\$backup" -NewName 'HolyWar'
    }
}
Write-Host "Cartella di destinazione $($output.FullName)" -ForegroundColor Green
if ([Environment]::UserInteractive -and !$env:HW_NO_EXPLORER) {
    Invoke-Item -LiteralPath $output.FullName
}
