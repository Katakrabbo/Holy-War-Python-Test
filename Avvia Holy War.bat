@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "HOLYWAR_PYTHON=%CD%\.venv\Scripts\python.exe"
if not exist "%HOLYWAR_PYTHON%" goto :setup
"%HOLYWAR_PYTHON%" -B -c "import sys,openpyxl,webview; sys.exit(sys.version_info < (3,11))" >nul 2>&1
if not errorlevel 1 goto :start
:setup
call "%~dp0Prepara Holy War.bat" -RuntimeOnly
if errorlevel 1 goto :error
:start
"%HOLYWAR_PYTHON%" -B -m holywar.web --cards-json "holywar\data\cards.json" %*
if not errorlevel 1 exit /b 0
:error
echo Avvio fallito. Controlla i messaggi precedenti.
pause
exit /b 1
