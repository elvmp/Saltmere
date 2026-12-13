@echo off
setlocal
cd /d "%~dp0"
if exist "build\Coast\Windows\Saltmere.exe" (
  start "" "build\Coast\Windows\Saltmere.exe" -noraytracing -windowed -ResX=1600 -ResY=900
  exit /b 0
)
if not defined UE_ROOT set "UE_ROOT=%USERPROFILE%\Epic Games\UE_5.9"
if not exist "%UE_ROOT%\Engine\Binaries\Win64\UnrealEditor.exe" set "UE_ROOT=%ProgramFiles%\Epic Games\UE_5.9"
if exist "Content\Coast\Saltmere.umap" if exist "%UE_ROOT%\Engine\Binaries\Win64\UnrealEditor.exe" (
  start "" "%UE_ROOT%\Engine\Binaries\Win64\UnrealEditor.exe" "%CD%\Saltmere.uproject" -game -noraytracing -windowed -ResX=1600 -ResY=900
  exit /b 0
)
echo Please build this checkout using tools\rebuild.ps1 first.
pause
exit /b 1
