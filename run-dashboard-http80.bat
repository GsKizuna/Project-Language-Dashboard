@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [ERREUR] Environnement .venv introuvable.
    pause
    exit /b 1
)

echo Dashboard : http://dashboard/
echo Si le port 80 est utilise par XAMPP/WAMP/Apache/IIS, utilise le mode 5050.
".venv\Scripts\python.exe" app.py --host 127.0.0.1 --port 80
