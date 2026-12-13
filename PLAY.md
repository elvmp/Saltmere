# Saltmere • The Lantern House

Private PC preview · 0.1.0-preview.1 · 13 December 2026

Download **[Saltmere-Play.zip](https://github.com/elvmp/Saltmere/releases/download/v0.1.0-preview.1/Saltmere-Play.zip)** while signed in. Extract the entire archive and open its Saltmere directory. Keep the subfolders together. The game runs locally with no Unreal Editor or AI credentials.

## Windows x64

Start **Play Saltmere.cmd**. For a detailed look at the leaf on a ray-tracing GPU try **Saltmere Closeup.cmd**. There are also Lumen and DXR presets. If Windows reports missing Visual C++ libraries, install the [Microsoft x64 runtime](https://aka.ms/vs/17/release/vc_redist.x64.exe). Keep the game in a writable directory.

## Linux x86-64

This archive contains a Win64 game. Its Linux launcher uses a compatibility layer. Extract on a Linux filesystem. Prefer a current Vulkan driver on a discrete GPU. First launch can take several minutes while the compatibility environment and shaders initialize.

* **Steam** — Add a non-Steam game and browse to `build/Coast/Windows/Saltmere/Binaries/Win64/Saltmere.exe`. Select a Proton version in Properties → Compatibility. Use launch options `-dx11 -noraytracing -LightWater -windowed -ResX=1280 -ResY=720`.
* **Terminal** — With [umu-launcher](https://github.com/Open-Wine-Components/umu-launcher) installed, run `bash ./play-linux.sh`. The launcher may download its runtime on first use.
* **Explicit GE-Proton installation** — Set the absolute path to the `proton` file from [GE-Proton](https://github.com/GloriousEggroll/proton-ge-custom/releases). This option uses your system libraries directly and is useful for testing. Example for the tested build

```bash
SALTMERE_PROTON="$HOME/GE-Proton11-18-x86_64/proton" bash ./play-linux.sh
```

The script uses a per-user prefix at `~/.local/share/saltmere` or under `XDG_DATA_HOME`. Override the parent directory with `SALTMERE_PREFIX`. The compatibility preset uses DirectX 11 with ray tracing off. Use `bash ./play-linux.sh --dx12` to try DirectX 12. The two versions can differ visually. For a black window check the Vulkan driver first and try the other renderer. For logs look under `build/Coast/Windows/Saltmere/Saved/Logs` or your Proton user profile.

## The first minute

1. Press **1** to return to the quay. Press **R** to raise your arms and **H** to turn your left palm and look closer.
2. Walk forward with **W**. Look slightly down with the mouse at the potted plant on your right. Press **E** when the marker turns gold.
3. Watch the finger and thumb rub the leaf. The camera pulls back automatically. **E**, **Backspace**, or a fresh movement key releases it sooner. **Tab** toggles the hints.
4. Use **4** to enter the inn, **5** for the market, **V** for a face study, **L** for the fixed leaf shot and **F** to fly. In flight **E / Q** change height. **Alt + F4** closes the game.

This single-player town is a visual and interaction prototype. One plant supports touch. The five-seat story experiment runs separately in a browser. See [the project](https://github.com/elvmp/Saltmere) for the controls, status and plans.

## Credits and use

See ASSETS.md for art sources. Keep the included engine and third-party notices with the build. Saltmere uses Unreal® Engine. Unreal® is a trademark or registered trademark of Epic Games, Inc. in the United States of America and elsewhere. Unreal® Engine, Copyright 1998 – 2026, Epic Games, Inc. All rights reserved.

Private testing only. No license for the original game code has been selected. Do not redistribute this development package.
