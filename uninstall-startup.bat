@echo off
setlocal EnableExtensions
chcp 65001 >nul

set "TASK_NAME=Project Language Dashboard"

echo.
echo Suppression du demarrage automatique...
echo.

powershell.exe -NoProfile -ExecutionPolicy Bypass -Command ^
  "$task=Get-ScheduledTask -TaskName '%TASK_NAME%' -ErrorAction SilentlyContinue;" ^
  "if ($null -ne $task) {" ^
  "  try { Stop-ScheduledTask -TaskName '%TASK_NAME%' -ErrorAction SilentlyContinue } catch {};" ^
  "  Unregister-ScheduledTask -TaskName '%TASK_NAME%' -Confirm:$false;" ^
  "}"

if errorlevel 1 (
    echo [ERREUR] Impossible de supprimer la tache.
    pause
    exit /b 1
)

echo [OK] Demarrage automatique supprime.
echo.
pause
exit /b 0
