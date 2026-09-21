@echo off
setlocal EnableExtensions
chcp 65001 >nul

set "TASK_NAME=Project Language Dashboard"
set "APP_DIR=%~dp0"
if "%APP_DIR:~-1%"=="\" set "APP_DIR=%APP_DIR:~0,-1%"
set "PYTHONW=%APP_DIR%\.venv\Scripts\pythonw.exe"
set "APP_PY=%APP_DIR%\app.py"

echo.
echo ==========================================
echo   Project Language Dashboard - Demarrage
echo ==========================================
echo.

if not exist "%APP_PY%" (
    echo [ERREUR] app.py est introuvable :
    echo   "%APP_PY%"
    echo.
    echo Place ce script dans le dossier du dashboard.
    pause
    exit /b 1
)

if not exist "%PYTHONW%" (
    echo [ERREUR] pythonw.exe est introuvable :
    echo   "%PYTHONW%"
    echo.
    echo Cree d'abord l'environnement Python :
    echo   py -m venv .venv
    echo   .venv\Scripts\activate
    echo   pip install -r requirements.txt
    pause
    exit /b 1
)

echo Choisis le mode de lancement :
echo.
echo   1. Compatible XAMPP / WAMP / Apache
echo      Backend : http://127.0.0.1:5050
echo.
echo   2. Standalone direct
echo      Adresse : http://dashboard/
echo      Le port 80 doit etre libre.
echo.
set /p "MODE=Choix [1] : "
if "%MODE%"=="" set "MODE=1"

if "%MODE%"=="2" (
    set "DASHBOARD_PORT=80"
) else (
    set "DASHBOARD_PORT=5050"
)

echo.
echo Creation de la tache "%TASK_NAME%"...
echo.

powershell.exe -NoProfile -ExecutionPolicy Bypass -Command ^
  "$ErrorActionPreference='Stop';" ^
  "$taskName='%TASK_NAME%';" ^
  "$pythonw='%PYTHONW%';" ^
  "$app='%APP_PY%';" ^
  "$workDir='%APP_DIR%';" ^
  "$port='%DASHBOARD_PORT%';" ^
  "$q=[char]34;" ^
  "$arguments=$q + $app + $q + ' --host 127.0.0.1 --port ' + $port;" ^
  "$action=New-ScheduledTaskAction -Execute $pythonw -Argument $arguments -WorkingDirectory $workDir;" ^
  "$trigger=New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME;" ^
  "$settings=New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Seconds 0) -MultipleInstances IgnoreNew -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1);" ^
  "Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Description 'Demarre Project Language Dashboard en arriere-plan.' -Force | Out-Null;" ^
  "Start-ScheduledTask -TaskName $taskName;"

if errorlevel 1 (
    echo.
    echo [ERREUR] La tache n'a pas pu etre creee.
    echo Essaie de relancer ce fichier en tant qu'administrateur.
    pause
    exit /b 1
)

echo.
echo [OK] Demarrage automatique installe.
echo.
if "%DASHBOARD_PORT%"=="80" (
    echo Adresse : http://dashboard/
    echo Pense a executer install-hostname.bat.
) else (
    echo Backend : http://127.0.0.1:5050/
    echo Avec Apache/XAMPP/WAMP : http://dashboard/
)
echo.
echo Logs : "%APP_DIR%\logs\dashboard.log"
echo.
pause
exit /b 0
