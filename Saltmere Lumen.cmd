@echo off
setlocal
cd /d "%~dp0"
if exist "build\Coast\Windows\Saltmere.exe" (
  start "" "build\Coast\Windows\Saltmere.exe" -LightWater -windowed -ResX=1920 -ResY=1080 -ExecCmds="t.MaxFPS 60,r.Streaming.PoolSize 3500,r.Streaming.FullyLoadUsedTextures 1,r.RayTracing.ResidentGeometryMemoryPoolSizeInMB 1350,r.DynamicGlobalIlluminationMethod 1,r.Lumen.HardwareRayTracing 1,r.ReflectionMethod 1,r.Lumen.Reflections.HardwareRayTracing 1,r.Lumen.HardwareRayTracing.LightingMode 3"
  exit /b 0
)
echo Build the Windows package using tools\rebuild.ps1 -Package first.
pause
exit /b 1
