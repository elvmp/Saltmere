@echo off
setlocal
cd /d "%~dp0"
set "SALTMERE_CLOUD=0"
set "HOST=127.0.0.1"
set "PORT=4188"
if exist "runtime\node.exe" (
  "runtime\node.exe" server\index.js
) else (
  node server\index.js
)
if errorlevel 1 pause
