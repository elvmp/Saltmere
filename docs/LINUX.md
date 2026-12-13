# Linux playtest notes

## Choose a route

**Native Linux browser experience.** Download [Saltmere-Inn.zip](https://github.com/elvmp/Saltmere/releases/download/v0.1.0-preview.1/Saltmere-Inn.zip). Extract it on a writable Linux filesystem. In `Saltmere-Inn` run `bash open-inn.sh` and open [127.0.0.1:4188](http://127.0.0.1:4188/). Stop with Ctrl+C. The local server, runtime, fonts and scene work offline. No root privileges or package installs are required on the tested Ubuntu 24.04 x86-64 environment.

**Unreal 3D world.** Download [Saltmere-Play.zip](https://github.com/elvmp/Saltmere/releases/download/v0.1.0-preview.1/Saltmere-Play.zip). The executable is Win64. Use Steam with [Proton](https://github.com/ValveSoftware/Proton), or install [umu-launcher](https://github.com/Open-Wine-Components/umu-launcher) and run `bash play-linux.sh` in the extracted Saltmere folder. See [PLAY.md](../PLAY.md) for the Steam launch options and explicit GE-Proton path. Use the normal discrete GPU Vulkan driver first. The compatibility preset is DirectX 11 with ray tracing off.

## What was verified

On 13 December 2026 the test environment was Ubuntu 24.04 x86-64 under WSL2. It had no normal desktop Vulkan hardware path. This limits conclusions about actual Linux gaming machines.

- The inn ran its four server tests on Ubuntu. The packaged Linux Node process served the UI, font and illustration over loopback.
- The extracted Unreal launcher used GE-Proton 11-18 with graphics disabled for a 16-step control test. All steps including interaction, release, cancellation, hints and return passed. This exercises game logic only.
- A separate DirectX 11 run under GE-Proton passed the same 16 checks with rendering enabled, including the return to walking, cancellation, hint toggle and fixed view. It saved all 16 frames. A fixed leaf study also rendered. Both required DXVK 1.10.3, a newer Mesa software renderer and reduced settings specific to this machine. Rendering was far too slow for interactive play.
- The Steam and umu paths on physical Linux gaming hardware remain unverified. There is no native Linux Unreal executable in this release. The installed Unreal toolchain was Windows-only.

| Quay | Leaf |
| --- | --- |
| ![Low-resolution Ubuntu control check](screens/Linux-Quay.png) | ![Low-resolution Ubuntu render check](screens/Linux-Proton.png) |

The following frames come from the separate rendered input test. They show the hands, the touch prompt on the plant, finger contact and the restored camera. The edges and skin have visible artifacts at this resolution. Use the Windows 4K gallery for judging materials.

| Hand inspection | Approach |
| --- | --- |
| ![Hands on Linux](screens/Linux-Hands.png) | ![Target plant on Linux](screens/Linux-Plant.png) |
| Leaf contact | Returned to walking |
| ![Contact on Linux](screens/Linux-Contact.png) | ![Return on Linux](screens/Linux-Returned.png) |

### Reproduce a logic check

From the extracted Saltmere directory, run the following with a local [GE-Proton](https://github.com/GloriousEggroll/proton-ge-custom/releases/tag/GE-Proton11-18) installation. Adapt the path to your copy.

```bash
export SALTMERE_PROTON="$HOME/GE-Proton11-18-x86_64/proton"
bash ./play-linux.sh -nullrhi -ReachTest -unattended -nosound -nosplash -RenderOffscreen
```

Look for `SALTMERE reach checked 16 steps, errors 0` in Saved/Logs/Saltmere.log. With the null renderer no screenshots are expected. Check the log even after a successful exit. Some compatibility failures close before the test starts.

### Render test on the development host

The default WSL software driver crashed during rendering. The alternative hardware bridge exposed Vulkan 1.2 and could not satisfy the bundled DXVK requirements. Running the newer software renderer with the standard translation library also timed out. The following combination produced images in a disposable copy.

| Component | Test setting |
| --- | --- |
| OS | Ubuntu 24.04, x86-64, WSL2 |
| Runtime | GE-Proton 11-18 x86-64, separate prefix, UMU mode, WOW64 enabled |
| D3D11 translation | [DXVK 1.10.3](https://github.com/doitsujin/dxvk/releases/tag/v1.10.3), `x64/d3d11.dll` and `x64/dxgi.dll` beside the inner game executable in a temporary test copy |
| Vulkan | Mesa 26.3.2 llvmpipe with LLVM 21.1.8 using the Lavapipe ICD. Libraries extracted to a temporary directory. No system driver replacement. |
| Image | 384 × 216, reduced render scale, no ray tracing, no real-time skylight capture |

For reproduction on a **disposable** setup with those libraries already available, point the Vulkan loader at its Lavapipe ICD. Use the inner executable and an isolated writable prefix. The older DLLs and Mesa builds are outside the download. The example runs from the extracted Saltmere directory.

```bash
export UMU_ID=umu-default PROTON_USE_WOW64=1 PROTON_USE_XALIA=0
export SteamAppId=0 SteamGameId=0 LP_NUM_THREADS=12
export STEAM_COMPAT_DATA_PATH="$HOME/.local/share/saltmere/check/compat"
export STEAM_COMPAT_CLIENT_INSTALL_PATH="$HOME/.local/share/saltmere/check/client"
mkdir -p "$STEAM_COMPAT_DATA_PATH" "$STEAM_COMPAT_CLIENT_INSTALL_PATH"
export WINEDLLOVERRIDES='dxgi,d3d11=n'
ulimit -s 65536
"$SALTMERE_PROTON" run "$PWD/build/Coast/Windows/Saltmere/Binaries/Win64/Saltmere.exe" \
  -dx11 -noraytracing -LightWater -RenderOffscreen -unattended -nosound -nosplash \
  -ResX=384 -ResY=216 -windowed -NoVSync -NoRHIThread -NoThreadedRendering \
  -LeafStudy=2.7083 \
  '-ExecCmds=sg.ViewDistanceQuality 0,sg.PostProcessQuality 0,sg.ShadowQuality 0,sg.GlobalIlluminationQuality 0,sg.ReflectionQuality 0,sg.TextureQuality 0,sg.EffectsQuality 0,sg.FoliageQuality 0,r.ScreenPercentage 50,r.Streaming.PoolSize 512,r.SkyLight.RealTimeReflectionCapture 0'
```

For the rendered control sequence replace `-LeafStudy=2.7083` with `-ReachTest` and change `r.ScreenPercentage 50` to `r.ScreenPercentage 40`. Expect a long wait on a CPU. Use a fresh writable output directory for each run.

The shot exits after capture. A useful desktop test should use the normal GPU route, walk around with a mouse and keyboard, try the interaction and report the GPU, driver, runtime, resolution, frame times and any missing materials.
