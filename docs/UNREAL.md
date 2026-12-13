# Saltmere • Unreal build and capture guide

[Project guide](../README.md) · [Play a packaged build](../PLAY.md) · [Validation and limitations](STATUS.md)

All file paths and commands below start at the repository root. The full comparison gallery ships in the two optional preview archives.

Saltmere is an early single-player Unreal Engine 5.9 coastal town study. A merchant ship has arrived just off a small trading port. Walk from the landing past the produce market into the inn, look back through the open windows, or fly out to the lighthouse. The houses, harbor, water, islands and skyline are rendered in 3D. No backdrop painting, external server or AI account is required.

## Explore on Windows

For the highest-detail interactive lighting tested here, start **Saltmere Lumen.cmd**. It uses hardware ray tracing for indirect lighting and reflections, hit lighting, virtual shadow maps and a 1920 × 1080 window. It omits the second camera used for planar reflections. The 1,350 MB geometry pool helps keep meshes available when changing views. The preset requests full resolution for textures used by the scene with a 3,500 MB texture pool. The standard launcher uses adaptive streaming and can appear softer on the street and timber. The Lumen launcher targets a 60 fps ceiling. Actual frame rate depends on the hardware. This preset was tested on a Radeon RX 6700 XT.

For a prepared local build, double-click **Play Saltmere.cmd**. The Windows executable is `build/Coast/Windows/Saltmere.exe`. Keep the Windows folder intact. Initial shader preparation can delay the first frame. The build opens directly into the scene. This launcher skips ray tracing to keep shader preparation shorter. Use **Saltmere DXR.cmd** on compatible hardware for ray-traced sunlight and access to the progressive path tracer. Preparing the hardware shaders for the first time can take several minutes.

| Control | Action |
| --- | --- |
| R | Raise both forearms. Press again to lower them |
| H | Bring the hands closer. Press R to widen the view or H again to lower them |
| W A S D | Walk or fly. Walking lowers the hands and releases the leaf |
| E on foot | Stand near the marked plant facing the leaf. Press E to touch it and zoom in. Press E again to release |
| Backspace | Lower hands or exit the close-up |
| Tab | Hide or restore control hints and the leaf marker |
| Mouse or arrow keys | Look around |
| Left Shift | Move faster |
| F | Toggle free flight. Returning to walk mode outside the walkable area resets to the quay |
| E / Q | Rise / descend in flight |
| 1 / 2 / 3 | Quay, timber landing, aerial town view |
| 4 / 5 / 6 | Inside the inn, market street, inn looking out to sea |
| 7 / 8 / 9 / 0 | Shipping chest, rowboat, inn balcony, lighthouse |
| V | Inspect the market resident's face. Use 5 for the same person in the wider street |
| L | Watch the thumb and index finger rub a leaf. Press L again to return, or 1 to return to the quay |
| P | In the Lumen and DXR launchers, toggle the path-traced reference view. Let the camera settle for a still. Press P again to resume movement |
| Alt + F4 | Close the standalone game |

The quay, first pier and inn use approximate walk boundaries and obstacle checks. Flight bypasses them and can pass through geometry. Only the inn has a finished room layout. Upper streets, other houses, hulls and distant land are exterior scenery. This is a visual prototype. There are no playable professions, interactive NPCs, voice services, multiplayer, VR or persistent economies in this build. The high-quality preset uses DirectX 12 and Shader Model 6, temporal super resolution, screen-space global illumination, virtual shadow maps, volumetric fog and a planar harbor reflection. The street mesh uses scanned displacement. On slower hardware, pass `-LightWater` to omit the extra reflection render. The progressive path tracer is an optional inspection mode with a much higher rendering cost. Neither mode requires NVIDIA DLSS. If you have an older graphics card, use `-noraytracing -LightWater` and do not switch to the reference view.

## From the quay to the leaf

Start **Saltmere Closeup.cmd** and press **1** to face along the quay. Try **R**, then **H**. Walk forward using **W** until the marker on the potted plant reads **E   Touch leaf**. Look down a little with the mouse or the down arrow. Press **E** when you see the gold prompt. The view moves to the leaf, follows three strokes and pulls back to where you were standing. Use **Backspace** to leave early. You can turn hints off with **Tab**.

One plant supports touch in this build. You need to face the exposed side of the leaf within 117 cm of the target. Arm inspection uses two posed hand meshes, moving wrists, sleeves and forearms. At close range the game switches to dedicated deforming fingertip meshes. The leaf is part of the planter throughout. This is a staged interaction with its own camera. It does not track individual finger joints or connect to a VR headset. **L** still plays the fixed comparison shot with the original camera path, at a separate location with repeatable lighting.

The Windows package accepts `-ReachTest` to exercise the controller and capture named checks under `Saved/ReachStudy`. Use `-ReachFilm` for the continuous walkthrough at 24 fps. Each run exits automatically. Set a fresh `-UserDir` for each run to keep previous frames. The test log reports every check and the final pass count. As with the leaf study, use the DXR launcher's settings for matching lighting. Local preview builds include `Previews/Walk.html` with six chapter buttons for `Previews/FirstPerson.mp4`.

## Harbor life

In the ten-second close-up the thumb supports the blade while the index finger rubs it three times. The camera moves in to show a patch of leaf about 14 mm wide. Two fingertip meshes are animated for this particular shot. They compress against the moving triangles of the leaf and the blade springs back on release. The vein relief comes from a scan. The fine cellular structure is an artistic approximation. Use `-LeafFilm` for 240 frames at 24 fps, or `-LeafStudy=4.38` for a still. Add `-LeafTrace -CoastSamples=256` for a path-traced still on supported hardware.

For comparison, inspect frames 65 and 232 of each 4K run. Keep the shot timing and camera in `Source/Saltmere/LeafStudy.cpp` fixed. `tools/touch.py` builds the index and thumb from separate cross sections. Each nail has a continuous surface. Its white tip changes colour and light transmission only. During the rub, the nail and joint travel together while the pulp compresses against the blade. The two macro materials in `tools/touch_materials.py` add longitudinal ridges to the nails and vary the position, orientation and opening of the stomata. The fine detail follows the moving surfaces. The reference photos are listed in [ASSETS.md](../ASSETS.md).

To inspect the contact, compare frames 8, 65, 123 and 177. The thumb and index have separate ridge patterns in their undeformed coordinates. A bounded spring integrates relative motion against the moving leaf at up to 1/120 s per step. The pad spreads, shears and recovers, and the surface normals follow the deformed mesh. The nail moves with the bone. Its free edge is a colour transition inside the same curved plate. This is a deterministic approximation for the shot. The fine detail, skin compression and nail bed colour are artist tuned.

Vertex alpha represents contact weight in the ranges 0–119 on the index and 136–255 on the thumb. UV1 carries the pressure response and local shear. The leaf retains its own bend data. The shot has a wider fill and reduced sunlight. For lighting tests, `-PinchKey=0.58` sets the multiplier on the existing sun and `-PinchFill=18` sets the local light intensity. Leaving the shot restores the waterfront sun. The blue channel on the leaf tracks how close the upper pad is to each moving leaf triangle. It reduces the diffuse fill as the gap closes over the last 2.35 mm. The sunlight casts a separate shadow.

Where local previews are available, open `Previews/Reality.html` to compare the daylight photograph with the 4K Unreal shot, or `Previews/Lens.html` to switch between two takes at a fixed time. These previews are distributed separately from the source snapshot.

Launch `Saltmere Closeup.cmd` on a DXR-capable PC and press **L** for the pinch study with ray-traced sunlight. This preset runs windowed at 1080p with a 30 fps cap. The primary and secondary resolution scales are both locked at 100% to preserve pore detail. The preset uses FXAA and eight ray-traced sun-shadow samples per pixel. It disables the shadow denoiser and temporal accumulation for Lumen diffuse light and reflections. This removes trails on the moving fingertips at the cost of more visible grain. The dedicated skin and leaf textures stay resident while the rest of the town streams. The 4K movie uses the same lighting and a fixed animation step at 24 fps. To render a new sequence use the launcher's flags with `-RenderOffscreen -LeafFilm -ResX=3840 -ResY=2160` in place of its 1080p resolution. Use the regular launchers for the fixed waterfront comparisons.

The closest palms have scan-displaced bark, tapering ribs and individually curved leaflets. The quay and landing have grooved timber piles, turned edges, iron straps, raised fasteners and three-strand ropes. The builders live in `tools/foreshore.py` and `tools/shore_materials.py`.

The waterfront includes five people with procedural idle motion, five floating rowboats, a handcart, a donkey cart, perched gulls and a small flock in flight. The residents have planted feet, weight shifts, breathing and head movement. They stay near their posts and have no dialogue or independent schedules. Their poses use three clothed base meshes. One market resident has a higher-resolution head and skin material. His head turns as a unit. Eyes and lips have no independent motion. Other faces remain the original lower-detail versions. The comparison mode holds them, the boats and the flock at the same instant.

The palms along the market are individual meshes of curved stems and hanging leaves. Farther trees use the library models. The street combines a height scan, individual paving joints, moss, damp patches and reflective low spots. The five clinker-built boats have overlapping planks, ribs, benches, oars and fittings generated in `tools/skiffs.py`. They sample the slope of the waves across the scaled hull. A moving mask excludes the sea from the inside of the hull. Their surrounding ripples and foam use an approximate waterline. When moving a skiff, update the matching berth in `tools/water.py` and `tools/residents.py`.

Wind travels inland along the waterfront. The same simulation clock drives the ship canvas, palm leaflets, awning hems, foliage, coat folds and strands of hair. Mesh offsets approximate the motion of the fabric and hair. They have no collision solver. The fixed views hold wind and waves at 4.25 seconds. Use `-WindFilm` for four five-second motion tests covering the large sails, fronds, the market and the fisherman.

The inn has individual roof courses, a timber balcony and flower boxes. The lighthouse has arched openings, a gallery with ironwork, a lantern and a seamed copper roof. See `tools/architecture.py` for the geometry. The scenery uses 13 higher-detail model variants with 2K and 4K surface maps.

ArmorPaint generated the wall, timber and cargo finishes. The build reads the exported PNGs under `Art/Finishes`. No paint application is needed for a normal rebuild. The [painting guide](../tools/painting.md) covers the editable materials, generated projects, normal orientation and optional chest override.

## Water

The inner harbor has a 25 cm grid with seven overlapping gravity waves and a separate spectrum for the smaller ripples. The shader changes wave steepness and direction in shallow water and adds the reflection of waves off the quay. The camera sees the actual scene reflected in the moving surface. Two ships leave wakes that follow their course. Five sample points under each hull drive the vertical motion, pitch and roll. The moored ship stays in place. Localized foam is driven by approximations of the shore and hull shapes. This is a real-time surface model. It does not simulate the water volume, impact splashes or buoyancy forces on arbitrary objects. The ships follow authored courses.

## Edit the world

Open `Saltmere.uproject` with Unreal Engine 5.9. The startup level is `/Game/Coast/Saltmere`. Select a camera in the Outliner and pilot it to inspect a view, or press Play for the controls above. The scene is built by **Saltmere - Quayside**, a native actor with a **Rebuild Coast** button. Move or add independent actors in the editor as needed. The generated structures and placements come from `tools/coast.py` in metres. After editing that file, run `python tools/coast.py` from the root and click **Rebuild Coast**. Save custom work in a separate map and track it explicitly before regenerating local assets.

The packaged game starts on the engine Entry map. The game mode spawns the same actor from the binary layout. Changes to the generated layout are shared between the game and editor. Additional level-only set dressing needs a game map change before it appears in the packaged game.

## Rebuild from source

Install NumPy as well as Pillow in the system Python environment with `python -m pip install numpy pillow`. Run `python tools/touch.py` after changing the leaf or hand geometry. The normal rebuild does this automatically.

Use Windows x64, Unreal Engine 5.9 with its Python editor plugin, a Visual Studio C++ toolchain and Windows SDK supported by that engine, and Python 3 on PATH with Pillow installed (`python -m pip install Pillow`) to read the cobblestone height data. The source bundle includes prepared GLBs, surface maps and the separate inn experiment. It excludes generated Unreal files, engine binaries, credentials and local history.

In PowerShell, from the project directory, run the following command. Set `UE_ROOT` to the UE_5.9 directory if it is outside the two standard search paths.

```powershell
.\tools\rebuild.ps1 -Package
```

Omit `-Package` to build only the editor module, imported materials, meshes and map. Add `-Tour` for six unattended editor captures under Saved. Close the editor first. The importers reuse existing assets. To reproduce a clean import, start with a fresh source copy. A local modification to an imported binary is not a substitute for updating its source in Art or its construction code.

## Compare the same shot after every visual change

For a repeatable comparison of the Lumen launcher use `python tools/benchmark.py "Revision name" --lumen`. This records six standard views followed by four object close-ups and a portrait in separate game processes. The gallery buttons **Hardware Lumen**, **Real time** and **Path traced** compare builds within each renderer. Cargo, Rowboat, Balcony, Lighthouse and Face open the two most recent eligible Lumen sets. The first close-up baseline uses the older layout, assets and water shader with the new inspection cameras. The first portrait baseline similarly uses the earlier game data with the new inspection camera. Choose other revisions manually to compare lighting for the same build. A button appears when both matching captures are present. For the motion comparison, place identically timed `Saltmere.mp4` and `Water.mp4` in the corresponding revision folders. Store a full-size still as `Quay-4K.png` in the matching path-traced revision. Run `python -c "from tools.benchmark import refresh_history; refresh_history()"` to index the additional media. Both clips share a scrub bar. The browser corrects clock drift while playing.

Run intensive captures sequentially. The clips advance at a fixed 24 frames per second in simulation. Their playback speed does not measure interactive frame rate.

The package script appends six full HD game captures to the local history. Use `./tools/rebuild.ps1 -Package -Revision "Timber and tide"` to name a pass. Open `Previews/Compare.html`, choose the left and right versions, and drag the divider. Use **2×** or **4×** to magnify both images together. Drag anywhere away from the divider to pan and choose **Fit** to reset. Start with the quay. Switch to the landing for the ship, hillside for scale, inn for shadow detail, market for textures, and window for the transition into daylight. Older images stay in numbered directories with SHA-256 checksums. The first historical set predates the fixed sea clock.

To capture an existing build, run `python tools/benchmark.py "Revision name"`. Use `--dxr` for a separate ray-traced sunlight sample. The standard comparison runs with ray tracing disabled. The game uses `-CoastCompare`, the six camera positions in `AHarborMode::View`, a 71° field of view, the sun at pitch −21° and yaw −67°, a sea clock of 4.25 seconds, and a 96-frame settle at each viewpoint. Temporal effects and driver differences can still cause small pixel changes. Keep this camera rig and light direction stable across passes. Use `-SkipComparison` when packaging without a local GPU.

Run `python tools/benchmark.py "Reference lighting" --path` to capture a separate six-view set at 256 samples per pixel. The path tracer uses the same camera, sun and wave phase. It replaces the planar reflection pass and waits for 32 extra frames after the requested sample count. Compare the final image against the regular renderer, particularly around fine ropes, shiny objects and dark interiors. These are inspection stills. In the interactive DXR launcher the P key uses 48 samples per pixel by default. Launching the executable with `-CoastSamples=256` increases this at a higher cost.

The comparison page links out to film references. No film clips, stills, characters or movie assets are part of the game or source bundle.

## Capture

The motion gallery accepts a 20-second `Wind.mp4` beside each revision's other clips. The footer opens the newest study. When two studies are available the **Wind** button plays them together. Use `-WindFilm` and encode the `WindFilm` frames at 24 fps. For the matching hardware Lumen captures use 1600 × 900 for water and wind, and 1920 × 1080 for the walkthrough.

Launch the development game with `-noraytracing -RenderOffscreen -unattended -nosound -windowed -ResX=1920 -ResY=1080 -CoastTour` for six stills. Use `-CoastFilm` instead of `-CoastTour` at 1280 × 720 for 576 sequential PNGs at a fixed simulation step of 24 frames per second. The camera travels through the same world the player explores. Use `-SeaFilm` for three five-second water shots in the SeaFilm folder. On supported DXR hardware, remove `-noraytracing` and replace the tour switch. `-PathStudy=2 -CoastSamples=48 -LightWater` selects view 2 and requests a fixed-camera reference still. Change the view number from 1 to 6. These capture modes exit automatically. With FFmpeg installed, run this from the packaged game's Saltmere/Saved directory.

```powershell
ffmpeg -framerate 24 -i Film/Frame%04d.png -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart Saltmere.mp4
```

## Source and rights

The original code license is undecided. This is a private working copy with no open-source license granted yet. See [ASSETS.md](../ASSETS.md) for the CC0 sources, modifications and external engine requirements. Run `python tools/source_bundle.py` for a local ZIP using the explicit file list. Review any new third-party dependencies and select a code license before publishing.
