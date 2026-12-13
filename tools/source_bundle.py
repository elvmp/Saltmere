"""Create a local source snapshot using an allowlist. Never uploads files."""
from pathlib import Path
import hashlib, zipfile, re

root = Path(__file__).resolve().parents[1]
files = ['Saltmere.uproject', 'README.md', 'ASSETS.md', '.gitignore', 'Play Saltmere.cmd', 'Saltmere DXR.cmd',
         'Saltmere Lumen.cmd', 'Saltmere Closeup.cmd', 'Config/DefaultInput.ini', 'Config/DefaultEngine.ini', 'Config/DefaultGame.ini',
         'Source/Saltmere.Target.cs', 'Source/SaltmereEditor.Target.cs',
         'Source/Saltmere/HarborMode.cpp', 'Source/Saltmere/HarborMode.h','Source/Saltmere/LeafStudy.cpp','Source/Saltmere/Reach.cpp',
         'Source/Saltmere/Saltmere.cpp', 'Source/Saltmere/Saltmere.Build.cs',
         'tools/rebuild.ps1', 'tools/source_bundle.py', 'tools/map.py', 'tools/coast.py',
         'tools/models.py', 'tools/prepare.py', 'tools/surfaces.py',
         'tools/import_port.py', 'tools/bind_surfaces.py', 'tools/water.py',
         'tools/benchmark.py', 'tools/compare.html', 'tools/harbor_models.py',
         'tools/residents.py', 'tools/quay_material.py', 'tools/detail_sources.py',
         'tools/architecture.py','tools/skiffs.py','tools/armorpaint.py','tools/painting.md',
         'tools/greenery.py','tools/breeze.py','tools/patina.py','tools/Swatch.obj',
         'tools/portrait.py','tools/skin.py','Art/Portrait/Marin.glb',
         'tools/foreshore.py','tools/harbor_scans.py','tools/shore_materials.py',
         'tools/touch.py','tools/reach.py','tools/touch_materials.py','Art/Macro/Touch.glb']
files += [f'Art/Macro/Blade_{k}.png' for k in ('Color','NormalDX','Displacement','Roughness')]
files += [f'Art/Macro/Derma_{k}.png' for k in ('BaseColor','NormalGL','Roughness','AO')]
files += [f'Art/Harbor/{name}_{k}.jpg' for name in ('Pile','Forged','Bark')
          for k in ('DNA' if name=='Forged' else 'DNAH')]
models = sorted((root/'Art/Models').glob('*.glb'))
surfaces = sorted((root/'Art/Surfaces').glob('*.jpg'))
if (len(models),len(surfaces)) != (61,49):
    raise ValueError('Expected 61 GLBs, 16 surface sets and the quay displacement map')
files += [p.relative_to(root).as_posix() for p in models+surfaces]
for tag in ('Render','Lime','Weathered','Timber','Oak','Chest'):
    for channel in (('base','orm','nor') if tag=='Chest' else ('base','orm')):
        files.append(f'Art/Finishes/{tag}/{tag}_{channel}.png')
files += [
    ".gitattributes",
    "PLAY.md",
    "docs/LINUX.md",
    "docs/LORE.md",
    "docs/RELEASE.md",
    "docs/ROADMAP.md",
    "docs/STATUS.md",
    "docs/STORY.md",
    "docs/UNREAL.md",
    "docs/research/budget.md",
    "docs/research/master-plan.md",
    "docs/research/media/budget.html",
    "docs/research/media/eras.png",
    "docs/research/media/metropolis.png",
    "docs/research/media/realms.png",
    "docs/research/media/trade.png",
    "docs/research/realms.md",
    "docs/research/residents.md",
    "docs/research/social-worlds.md",
    "docs/research/story-research.md",
    "docs/research/world-brief.md",
    "docs/screens/Linux-Contact.png",
    "docs/screens/Linux-Hands.png",
    "docs/screens/Linux-Plant.png",
    "docs/screens/Linux-Proton.png",
    "docs/screens/Linux-Returned.png",
    "docs/screens/Linux-Quay.png",
    "docs/screens/Quay.png",
    "docs/screens/Walk.png",
    "experiments/inn/.env.example",
    "experiments/inn/Open Inn.cmd",
    "experiments/inn/README.md",
    "experiments/inn/materials.py",
    "experiments/inn/open-inn.sh",
    "experiments/inn/package-lock.json",
    "experiments/inn/package.json",
    "experiments/inn/public/app.js",
    "experiments/inn/public/index.html",
    "experiments/inn/public/inn.png",
    "experiments/inn/public/style.css",
    "experiments/inn/server/index.js",
    "experiments/inn/server/voice.js",
    "experiments/inn/server/world.js",
    "experiments/inn/test/native.mjs",
    "experiments/inn/test/play.mjs",
    "experiments/inn/test/server.test.js",
    "play-linux.sh",
    "tools/check_editor.py",
    "tools/inn_release.py",
    "tools/release.py"
]
out = root/'Saltmere-source.zip'
sums = []
with zipfile.ZipFile(out.with_suffix('.partial'),'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    for name in files:
        p = root/name
        if not p.resolve().is_relative_to(root) or p.is_symlink():
            raise ValueError(name)
        data = p.read_bytes()
        if re.search(rb'(?i)[a-z]:[\\/]+users[\\/]|sk-ant-[a-z0-9_-]{16,}|SecurityToken\s*=|BEGIN [A-Z ]*PRIVATE KEY',data):
            raise ValueError('Local paths or credential pattern in '+name)
        sums.append(hashlib.sha256(data).hexdigest()+'  '+name)
        z.writestr('Saltmere/'+name,data)
    z.writestr('Saltmere/SHA256SUMS.txt','\n'.join(sums)+'\n')
with zipfile.ZipFile(out.with_suffix('.partial')) as z:
    if z.testzip() is not None:
        raise IOError('ZIP failed verification')
out.with_suffix('.partial').replace(out)
print(len(sums),'verified source files,',out.stat().st_size,'bytes')
