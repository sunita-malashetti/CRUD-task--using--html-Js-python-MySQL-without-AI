@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Python environment not found. Follow the setup steps in README.md first.
    pause
    exit /b 1
)

start "Users CRUD API" "%CD%\.venv\Scripts\python.exe" -m uvicorn app:app --host 127.0.0.1 --port 8000

powershell -NoProfile -Command "$deadline = (Get-Date).AddSeconds(30); do { try { $response = Invoke-WebRequest -Uri 'http://127.0.0.1:8000/' -TimeoutSec 1 -UseBasicParsing; if ($response.StatusCode -eq 200) { exit 0 } } catch {}; Start-Sleep -Milliseconds 500 } while ((Get-Date) -lt $deadline); exit 1"
if errorlevel 1 (
    echo FastAPI did not start. Check the Users CRUD API window for errors.
    pause
    exit /b 1
)

start "" "http://127.0.0.1:8000/"
