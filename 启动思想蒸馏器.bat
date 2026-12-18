@echo off
setlocal
cd /d "%~dp0"
set "PORT=8080"
set "URL=http://localhost:%PORT%/index.html"

where python >nul 2>&1
if errorlevel 1 (
  echo Python 3 was not found in PATH.
  echo Install Python 3 from https://www.python.org/downloads/ and try again.
  pause
  exit /b 1
)

python -c "import socket,sys; sys.exit(socket.socket().connect_ex(('127.0.0.1', %PORT%)))" >nul 2>&1
if not errorlevel 1 (
  start "" "%URL%"
  exit /b 0
)

start "Distill Local Server - keep this window open" python -m http.server %PORT%
timeout /t 2 /nobreak >nul
start "" "%URL%"
exit /b 0
