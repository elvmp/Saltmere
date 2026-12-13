@echo off
setlocal
cd /d "%~dp0"
if exist "build\Coast\Windows\Saltmere.exe" (
  start "" "build\Coast\Windows\Saltmere.exe" -SunDXR -windowed -ResX=1600 -ResY=900
  exit /b 0
)
echo Build the Windows package using tools\rebuild.ps1 -Package first.
pause
exit /b 1
