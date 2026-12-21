@echo off
setlocal
cd /d "%~dp0" || exit /b 1
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\prepare_dev.ps1" %*
set "RESULT=%ERRORLEVEL%"
if not "%RESULT%"=="0" echo Preparazione non riuscita. Leggi il messaggio qui sopra.
if "%~1"=="" pause
exit /b %RESULT%
