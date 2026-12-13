# Saltmere · The Lantern House

Twelve sailors came ashore. Thirteen signed the book.

![The quay, lighthouse and merchant ship in the Unreal study](docs/screens/Quay.png)

Saltmere is a coastal trading town in a shared world under development. The aim is to let people choose an ordinary life, an expedition, or a bit of both. Today you can explore the quay in **single-player Unreal Engine 5.9** or try the **five-seat inn story** separately in a browser.

[Latest private release](https://github.com/elvmp/Saltmere/releases/tag/v0.1.0-preview.1) · [Status and test results](docs/STATUS.md) · [Story](docs/STORY.md) · [Lore](docs/LORE.md) · [Roadmap](docs/ROADMAP.md)

## Play now

Sign in with an account that can access this private repository. Choose a download and extract the entire ZIP into a writable directory. GitHub’s automatic source archives are for development.

| Download | Windows x64 | Linux x86-64 |
| --- | --- | --- |
| [Saltmere-Play.zip](https://github.com/elvmp/Saltmere/releases/download/v0.1.0-preview.1/Saltmere-Play.zip) · 1.42 GB | Double-click **Play Saltmere.cmd**. For the leaf lighting study on a DXR GPU use **Saltmere Closeup.cmd**. | Try **Proton** via Steam, or run `bash play-linux.sh` with umu-launcher. [Setup and compatibility limits](docs/LINUX.md). |
| [Saltmere-Inn.zip](https://github.com/elvmp/Saltmere/releases/download/v0.1.0-preview.1/Saltmere-Inn.zip) · about 87 MB | Run **Open Inn.cmd**. | Run `bash open-inn.sh`. |

For the inn, open [127.0.0.1:4188](http://127.0.0.1:4188/) in a browser after starting the local server. The offline package contains both runtimes. No external accounts or keys are required to play either experience. [Inn guide](experiments/inn/README.md) · [Full game controls](PLAY.md) · [Download checksums](https://github.com/elvmp/Saltmere/releases/download/v0.1.0-preview.1/SHA256SUMS.txt)

### A first walk

Press **1** to start on the quay. **R** raises both arms. **H** brings the hands closer. Walk ahead with **W** and look slightly down at the marked plant on your right. Press **E** when the prompt turns gold. Move or press **Backspace** to let go. **Tab** hides the hints. **L** plays the fixed leaf study. **4** takes you into the inn.

![Arm inspection, hand zoom, the plant and the touch interaction](docs/screens/Walk.png)

### The last room

At the inn, a ship missing for thirty years has just docked. Two guests want the same brass key. Carry cargo, inspect a ledger in your own handwriting or ask Mara what happened. Only one person can decide whether to ring the bell. [Read the story, including optional spoilers](docs/STORY.md).

## Explore the project

| Guide | What it contains |
| --- | --- |
| [Current status](docs/STATUS.md) | What runs, what was tested and what remains uncertain |
| [Lore and geography](docs/LORE.md) | Places, cultures, local legends and routes for future stories |
| [Roadmap](docs/ROADMAP.md) | Immediate priorities, five-player pilot and expansion to PC VR |
| [World brief](docs/research/world-brief.md) | Design decisions, aging, autonomy, recovery and social play |
| [Development master plan](docs/research/master-plan.md) | Eight milestones, responsibilities and acceptance criteria |
| [Cost and operating assumptions](docs/research/budget.md) | Estimates and an [offline calculator](docs/research/media/budget.html) to open locally |
| [Realms](docs/research/realms.md) | Concept images, contemporary city, 1950s, supernatural crossings and travel |
| [Characters and speech](docs/research/residents.md) | NPC memory, privacy, voices and player control |
| [Story research](docs/research/story-research.md) | Sword Art Online, related anime and film analysis |
| [Shared-world research](docs/research/social-worlds.md) | Second Life, social VR, professions, economic and governance experiments |
| [Unreal guide](docs/UNREAL.md) | Windows builds, materials, editing, controls and reproducible captures |
| [Asset register](ASSETS.md) | Attribution, modifications, rebuild sources and licensing boundaries |

## Additional release files

These four archives are optional. Extract them into the same parent directory. Each writes to its own files under `Saltmere/`.

- [Saltmere-Previews.zip](https://github.com/elvmp/Saltmere/releases/download/v0.1.0-preview.1/Saltmere-Previews.zip) contains the 1080p walkthrough, fixed 4K leaf film, photograph viewer and waterfront history. Start at `Previews/Walk.html`, `Previews/Reality.html`, `Previews/Lens.html` or `Previews/Compare.html`.
- [Saltmere-Previous.zip](https://github.com/elvmp/Saltmere/releases/download/v0.1.0-preview.1/Saltmere-Previous.zip) adds the five earlier leaf studies. Extract both preview archives to enable the previous-take controls and older film links.
- [Saltmere-Editor.zip](https://github.com/elvmp/Saltmere/releases/download/v0.1.0-preview.1/Saltmere-Editor.zip) contains the editable 5.9 map, imported meshes, materials, textures and layout files. Copy its `Content/` into a fresh matching checkout to skip asset generation. [Editor startup instructions](docs/RELEASE.md#open-the-prepared-unreal-project).
- [Saltmere-PaintKit.zip](https://github.com/elvmp/Saltmere/releases/download/v0.1.0-preview.1/Saltmere-PaintKit.zip) contains six editable ArmorPaint projects and their source material. For editing, place `PaintKit/` at the repository root. The exported finishes are already in Git.

## Build and contribute

Clone with `gh repo clone elvmp/Saltmere`. The repository tracks the Unreal project, C++ modules, config, Python generators, 144 art inputs, launchers, research and tests. The prepared art is stored directly in Git. Plan for about 1 GB of source downloads plus additional space for Unreal and its build products.

On Windows, install Unreal Engine 5.9 with C++ support, Visual Studio, the Windows SDK and Python. From PowerShell in the project root run the following.

```powershell
python -m pip install numpy pillow
.\tools\rebuild.ps1 -Package -SkipComparison
```

Use the editor archive or generate content before opening the project in a new checkout. See the [build guide](docs/UNREAL.md) and [release checklist](docs/RELEASE.md). The browser experiment uses Node.js 24 and has its own [setup and test instructions](experiments/inn/README.md).

**Private development repository.** The original code license remains undecided. The long-term goal is open development. No open-source license is granted yet. Keep Epic's engine installation, proprietary tools, player databases, private conversations, credentials and test invitations outside version control. The separate photo and film references are for visual review.
