@echo off
setlocal EnableExtensions
chcp 65001 >nul

net session >nul 2>&1
if errorlevel 1 (
    echo Demande des droits administrateur...
    powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)

set "HOSTS=%SystemRoot%\System32\drivers\etc\hosts"

echo.
echo Suppression du nom local "dashboard"...
echo.

powershell.exe -NoProfile -ExecutionPolicy Bypass -Command ^
  "$ErrorActionPreference='Stop';" ^
  "$hosts='%HOSTS%';" ^
  "$pattern='^\s*127\.0\.0\.1\s+dashboard(?:\s|$)';" ^
  "$lines=Get-Content -LiteralPath $hosts -ErrorAction Stop;" ^
  "$filtered=@($lines | Where-Object { $_ -notmatch $pattern });" ^
  "[System.IO.File]::WriteAllLines($hosts, $filtered, [System.Text.Encoding]::ASCII);" ^
  "ipconfig /flushdns | Out-Null;"

if errorlevel 1 (
    echo.
    echo [ERREUR] Impossible de modifier le fichier hosts.
    pause
    exit /b 1
)

echo.
echo [OK] L entree dashboard a ete supprimee.
echo.
pause
exit /b 0
