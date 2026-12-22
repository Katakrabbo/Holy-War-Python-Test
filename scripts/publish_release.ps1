$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$Repo = 'Katakrabbo/Holy-War-Python-Test'
$Api = "https://api.github.com/repos/$Repo"
$Number = Read-Host 'Versione da pubblicare (es. 0.0.1)'
if ($Number -cnotmatch '^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$' -or [version]$Number -lt [version]'0.0.1') {
    throw 'Versione non valida. Usa tre numeri separati da punti, a partire da 0.0.1.'
}
$Tag = "v$Number"
function Read-ReleaseCommit {
    $Changes = git status --porcelain
    if ($LASTEXITCODE -ne 0 -or $Changes) { throw 'Salva tutte le modifiche con git commit prima di pubblicare.' }
    $Commit = git rev-parse HEAD
    if ($LASTEXITCODE -ne 0) { throw 'Commit locale non disponibile.' }
    $Remote = git ls-remote "https://github.com/$Repo.git" refs/heads/main "refs/tags/$Tag"
    if ($LASTEXITCODE -ne 0 -or -not ($Remote -match "^$Commit\s+refs/heads/main$")) {
        throw 'Il commit deve essere gia pubblicato su main. Controlla git push.'
    }
    if ($Remote -match "refs/tags/$Tag$") { throw "Tag $Tag gia presente." }
    return $Commit
}
$Head = Read-ReleaseCommit
& ".\.venv\Scripts\python.exe" ".\scripts\check_release.py" --git-only --require-online
if ($LASTEXITCODE -ne 0) { throw 'Verifica privacy o client EOS pubblico fallita.' }
$Notes = (Read-Host 'Changelog pubblico (Invio per usare web_concept/changelog.txt della versione corrente)').Trim()
if (!$Notes -and $Number -eq (Get-Content web_concept\version.txt -Raw).Trim()) {
    $Notes = (Get-Content web_concept\changelog.txt -Encoding UTF8 -Raw).Trim()
}
if (!$Notes) { throw 'Inserisci il changelog della nuova versione.' }
& "$PSScriptRoot\build_installer.ps1" -Version $Number -Notes $Notes
if ((Read-ReleaseCommit) -ne $Head) { throw 'Commit cambiato durante la build.' }
& ".\.venv\Scripts\python.exe" ".\scripts\check_release.py" --git
if ($LASTEXITCODE -ne 0) { throw 'Verifica privacy fallita. Nessun upload.' }
$Credential = "protocol=https`nhost=github.com`n`n" | git credential fill
$TokenLine = $Credential | Where-Object { $_.StartsWith('password=') }
if (-not $TokenLine) { throw 'Accesso GitHub non disponibile tramite Git Credential Manager.' }
$Headers = @{Authorization = "Bearer $($TokenLine.Substring(9))"}
function Test-ReleaseNumber {
    $Releases = Invoke-RestMethod -MaximumRedirection 0 "$Api/releases?per_page=100" -Headers $Headers
    foreach ($Item in $Releases) {
        if ($Item.tag_name -eq $Tag) { throw "Release o bozza $Tag gia presente." }
        if (!$Item.draft -and !$Item.prerelease -and $Item.tag_name -match '^v(\d+\.\d+\.\d+)$') {
            if ([version]$Number -le [version]$Matches[1]) { throw "Scegli una versione superiore a $($Item.tag_name)." }
        }
    }
}
Test-ReleaseNumber
$Name = "HolyWar-Setup-$Number.exe"
$File = Join-Path $PWD "installer\dist\$Name"
$Digest = 'sha256:' + (Get-FileHash -LiteralPath $File -Algorithm SHA256).Hash.ToLowerInvariant()
$Body = @{tag_name=$Tag; target_commitish=$Head; name="Holy War $Tag"; body=$Notes; draft=$true} | ConvertTo-Json
$Draft = Invoke-RestMethod -MaximumRedirection 0 "$Api/releases" -Headers $Headers -Method Post -ContentType "application/json; charset=utf-8" -Body ([Text.Encoding]::UTF8.GetBytes($Body))
Write-Host "Bozza su GitHub: $($Draft.html_url)"
$Upload = "https://uploads.github.com/repos/$Repo/releases/$($Draft.id)/assets?name=$Name"
$Asset = Invoke-RestMethod -MaximumRedirection 0 $Upload -Headers $Headers -Method Post -InFile $File -ContentType application/octet-stream
if ($Asset.digest -ne $Digest) { throw 'Hash non corrispondente. Release lasciata in bozza.' }
$Published = Invoke-RestMethod -MaximumRedirection 0 "$Api/releases/$($Draft.id)" -Method Patch -Headers $Headers -ContentType application/json -Body '{"draft":false,"make_latest":"true"}'
Write-Host "Pubblicata: $($Published.html_url)" -ForegroundColor Green
