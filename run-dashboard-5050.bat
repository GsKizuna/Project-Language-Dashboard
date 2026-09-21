@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [ERREUR] Environnement .venv introuvable.
    echo Cree-le avec :
    echo   py -m venv .venv
    echo   .venv\Scripts\activate
    echo   pip install -r requirements.txt
    pause
    exit /b 1
)

echo Dashboard : http://127.0.0.1:5050/
".venv\Scripts\python.exe" app.py --host 127.0.0.1 --port 5050
