@echo off
setlocal
cd /d "%~dp0"
if exist "build\Coast\Windows\Saltmere.exe" (
  start "" "build\Coast\Windows\Saltmere.exe" -LightWater -SunDXR -windowed -ResX=1920 -ResY=1080 -ExecCmds="t.MaxFPS 30,r.ScreenPercentage 100,r.SecondaryScreenPercentage.GameViewport 100,r.AntiAliasingMethod 1,r.Lumen.ScreenProbeGather.Temporal 0,r.Lumen.Reflections.Temporal 0,r.Shadow.Denoiser 0,r.RayTracing.NormalBias 0.008,r.RayTracing.Shadows.SamplesPerPixel 8,r.DOF.Kernel.MaxForegroundRadius 0.00029,r.DOF.Recombine.Quality 2,r.Streaming.PoolSize 1024,r.Streaming.FullyLoadUsedTextures 0,r.RayTracing.ResidentGeometryMemoryPoolSizeInMB 750,r.DynamicGlobalIlluminationMethod 1,r.Lumen.HardwareRayTracing 1,r.ReflectionMethod 1,r.Lumen.Reflections.HardwareRayTracing 1,r.Lumen.HardwareRayTracing.LightingMode 3"
  exit /b 0
)
echo Build the Windows package using tools\rebuild.ps1 -Package first.
pause
exit /b 1
