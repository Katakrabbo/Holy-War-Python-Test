@echo off
setlocal
pushd "%~dp0" || exit /b 1
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "scripts\create_release.ps1"
set "result=%errorlevel%"
if not "%result%"=="0" echo Creazione release fallita. Controlla il messaggio qui sopra.
popd
pause
exit /b %result%
