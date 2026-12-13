# Preparing and checking a build

[Play the game](../PLAY.md) · [Unreal guide](UNREAL.md) · [Test record](STATUS.md) · [Private downloads](https://github.com/elvmp/Saltmere/releases/tag/v0.1.0-preview.1)

## Check a download

Download `SHA256SUMS.txt` from the same release. Compare the digest next to the exact archive name. Examples for the Windows game and the Linux inn follow.

```powershell
Get-FileHash -Algorithm SHA256 .\Saltmere-Play.zip
Select-String -Path .\SHA256SUMS.txt -SimpleMatch Saltmere-Play.zip
```

```bash
grep '  Saltmere-Inn.zip$' SHA256SUMS.txt | sha256sum --check
```

The play archive is standalone. The source checkout is only needed for development. Each optional archive except the inn uses a common top-level `Saltmere/` folder. Extract to a staging directory first if you already have local changes.

## Open the prepared Unreal project

Use Windows x64, Unreal Engine 5.9.0 with C++ support, Visual Studio with the game development workload and the Windows SDK. Set `UE_ROOT` to the Unreal installation directory containing `Engine`. Use a fresh checkout of the matching tag. With authenticated GitHub CLI and Git, start in an empty parent directory.

```powershell
gh repo clone elvmp/Saltmere Saltmere
Set-Location Saltmere
git switch --detach v0.1.0-preview.1
gh release download v0.1.0-preview.1 -p Saltmere-Editor.zip -p SHA256SUMS.txt -D ..\downloads
```

Verify the downloaded Editor archive using the checksum procedure above. Then from the checkout run the following.

```powershell
Expand-Archive -LiteralPath ..\downloads\Saltmere-Editor.zip -DestinationPath ..\prepared
Copy-Item -LiteralPath ..\prepared\Saltmere\Content -Destination . -Recurse
if (!(Test-Path .\Content\Coast\Saltmere.umap)) { throw 'Check the Content directory' }
$project = (Resolve-Path .\Saltmere.uproject).Path
& "$env:UE_ROOT\Engine\Build\BatchFiles\Build.bat" SaltmereEditor Win64 Development "-Project=$project" -WaitMutex -NoHotReloadFromIDE
if ($LASTEXITCODE) { throw 'Editor build failed' }
& "$env:UE_ROOT\Engine\Binaries\Win64\UnrealEditor.exe" $project
```

The editor startup map is `/Game/Coast/Saltmere`. The game starts from Entry and builds the scene through the game mode and layout data. The editor archive contains 727 Unreal assets, a map and three binary layout files. The engine installation is separate. Generated files under `Content/Coast` and `Content/Layout` are ignored by Git. Back up hand edits before regeneration. Some imported assets may retain their original local import locations. Reimport using the checkout's source files.

### Validate the prepared map

With the editor closed, use the built module and project path from above. This loads every imported asset, the native scene actor and the cameras, and checks for all three layouts. The counts in [the test](../tools/check_editor.py) apply to this tag.

```powershell
$script = (Resolve-Path .\tools\check_editor.py).Path
& "$env:UE_ROOT\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" $project -run=pythonscript "-script=$script" -nullrhi -NoShaderCompile -unattended -nop4 -NoSound -nosplash -stdout -FullStdOutLogOutput
if ($LASTEXITCODE) { throw 'Editor content test failed' }
```

Look for `Saltmere archive verified with 727 assets, 3 layouts and 6 view cameras`. This check can run without drawing any frames.

## Regenerate from source

On a clean checkout use Python 3.11 or later with NumPy and Pillow. Check [the build guide](UNREAL.md) for graphics requirements. All game art inputs are included in Git. The ArmorPaint exports are ready to use.

```powershell
python -m pip install numpy pillow
.\tools\rebuild.ps1 -Package -SkipComparison
```

The staged Win64 Development build will be in `build/Coast/Windows`. Open the standard launcher or test the inner executable directly with a fresh writable output directory.

```powershell
$check = Join-Path $PWD ("build/Check-" + [guid]::NewGuid().ToString("N"))
$game = ".\build\Coast\Windows\Saltmere\Binaries\Win64\Saltmere.exe"
$proc = Start-Process -FilePath $game -Wait -PassThru -ArgumentList "-UserDir=`"$check`" -dx11 -noraytracing -LightWater -RenderOffscreen -windowed -ResX=1280 -ResY=720 -ReachTest -unattended -nosound -nosplash"
if ($proc.ExitCode -ne 0) { throw 'Game exited abnormally' }
if (!(Select-String -Path "$check/Saved/Logs/Saltmere.log" -SimpleMatch 'SALTMERE reach checked 16 steps, errors 0')) { throw 'Interaction test incomplete' }
Get-ChildItem -LiteralPath "$check/Saved/ReachStudy"
```

Check the pictures as well as the log. Follow [the inn guide](../experiments/inn/README.md) for its server tests and five-client smoke test.

## Assemble a private release

Use an empty output directory outside the checkout. The gallery and editable paints are historical production files. Restore `Previews/` from both gallery archives and `PaintKit/` from its archive to include them. Keep these files in the repository root beside `tools/`. To package just the game, supply only the `Play` argument.

The inn packer requires `npm ci --ignore-scripts` in `experiments/inn`. Obtain the Windows x64 and Linux x64 distributions from [Node.js v24.24.0](https://nodejs.org/dist/v24.24.0/) and check their published digests. Place the Windows executable, Linux executable and Linux license in `build/Inn-runtime/` as `node.exe`, `node` and `LICENSE.txt`. The packer checks their file hashes.

```powershell
python tools/release.py ..\distribution Play Editor PaintKit Previews Previous
python tools/inn_release.py ..\distribution
python tools/release.py ..\distribution checksums
```

The release packers fail if the named ZIP already exists. Review the archive lists, test from clean extractions, and compare the hosted digests before publishing inside the private repository. Never include player data, invitations, credentials or local service files. Keep third-party references separate from game assets. The private development packages require a license review before wider distribution.

For a local snapshot of the source and research, run `python tools/source_bundle.py`. Update its allowlist when adding files. The generated snapshot includes its own file checksums and omits the optional archives.
