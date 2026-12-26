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
& "$PSScriptRoot\build_installer.ps1" -Version "$version"
Write-Host "Cartella di destinazione $($output.FullName)" -ForegroundColor Green
if ([Environment]::UserInteractive -and !$env:HW_NO_EXPLORER) {
    Invoke-Item -LiteralPath $output.FullName
}
