# Saltmere development status

**13 December 2026 · [Private PC preview 1](https://github.com/elvmp/Saltmere/releases/tag/v0.1.0-preview.1)** · [Quick start](../PLAY.md) · [Roadmap](ROADMAP.md)

The most complete experience is a single-player walk through a small part of the coast. Use the separate browser game to try the story with up to five seats. Both experiences work without AI credentials. They have separate controls and state.

## What you can try

| Area | Available today | What still needs work |
| --- | --- | --- |
| Unreal 5.9 | Walk around the landing, stalls and inn. Fly out over the water. Compare the ship, streets and island from fixed views. | The town is a visual prototype. Its residents, professions, ship routes and markets do not run a persistent economy. |
| First person | Raise both arms, inspect your hands, walk up to one marked plant, rub its leaf between thumb and finger, release or cancel. | The inspection uses posed hands and switches to deforming close-up meshes for contact. General hand tracking, other plants and VR remain future work. |
| Visual studies | A 22-second 1080p walkthrough, a 10-second 4K leaf study, earlier takes and same-camera comparisons with a photograph. | Skin texture, the nail boundary, pressure and lighting still give the shot away. The real photograph has different lighting and anatomy. The films measure appearance only. |
| The Last Room | Five browser seats, a contested key, private chats, temporary stand-in, paid work, ship ledger and a shared ending. | The inn uses a local Node server and an illustrated room. Its multiplayer state is separate from the Unreal town. |
| AI and voice | The inn can respond with local rules. Optional service adapters are in source. | Persistent autonomous residents, consent-based personal voice learning and seamless player handoff in the town are design goals. No paid services were exercised for this release. |
| World design | [Story](STORY.md), [lore](LORE.md), seven [planning and research documents](research/world-brief.md) and a [budget calculator](research/media/budget.html). | Proposed legends and future events are labeled. Treat older schedules and costs as planning assumptions. |

## Checks for this version

| Environment | Result |
| --- | --- |
| Windows x64 | Unreal game and editor targets built. All 51 files in the extracted play archive matched their inputs. The extracted Win64 game ran the 16-step interaction test with graphics enabled in offscreen DirectX 11 mode. All checks passed and it wrote images of the walk, arm and hand views, contact and return. |
| Ubuntu 24.04 x86-64 under WSL2 | The GE-Proton launcher passed the 16-step test with graphics disabled. An independent run with software rendering passed the same 16 checks and produced all 16 images. This required additional test-only libraries at 384 × 216 and was too slow for interactive play. [Linux evidence and limitations](LINUX.md). |
| Inn on Windows and Ubuntu | Four server tests passed on each platform, including 100 simultaneous booking races per run. Both packaged Node runtimes served the local experience. The browser smoke test on Windows exercised five isolated Chrome clients. |
| Release files | Each ZIP passed a CRC check. The six archives have SHA-256 digests in the release. [Verification and build steps](RELEASE.md). |

The Unreal 5.9 editor commandlet loaded the extracted map, 727 assets and six cameras in a separate project directory with the prebuilt C++ module and three layout files. The [editor test](../tools/check_editor.py) also passed in the development checkout. This tested the archive with the installed engine. Installing the engine and rebuilding the toolchain on a second machine remain untested.

The Linux 3D option uses the Windows game through Proton. Native Linux Unreal binaries and a real Linux GPU performance test remain outstanding.

## Scope of the next trial

First get the hand, leaf and player-height waterfront convincing in motion. Preserve the current cameras and timings for comparison. Then test the same route on a second Windows machine and a Linux gaming machine. Five people are the initial shared-world target. A 50–100 player session, population simulation, multiple civilizations and PC VR come later.
