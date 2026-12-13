"""Capture the same six real-time views and append an immutable local revision."""
from pathlib import Path
from datetime import datetime, timezone
from PIL import Image, ImageStat
from tempfile import TemporaryDirectory
import hashlib, json, shutil, subprocess, argparse

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'Previews'
VIEWS = ['Quay','Landing','Town','LanternHouse','Market','Window']
DETAILS = ['Cargo','Skiff','Roof','Beacon']
PROFILE = 'Quay 01 / 1920 × 1080 / 71° / sea 4.25 s'
def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest() if hasattr(hashlib, 'file_digest') else hashlib.sha256(f.read()).hexdigest()

def store_revision(source, title, mode, legacy=False, package=None):
    OUT.mkdir(exist_ok=True)
    records = sorted(OUT.glob('R[0-9][0-9][0-9][0-9]/capture.json'))
    history = [json.loads(p.read_text(encoding='utf-8')) for p in records]
    revision = 'R%04d' % (1+max([int(v['id'][1:]) for v in history]+[0]))
    meta = dict(id=revision, title=title, mode=mode, locked=not legacy, profile=PROFILE if not legacy else 'Original framing / live clock',
                utc=datetime.now(timezone.utc).isoformat(timespec='seconds'), images={})
    if package:
        meta['package']=digest(package)
        meta['layout']=digest(ROOT/'Content/Layout/coast.bin')
    with TemporaryDirectory(dir=OUT) as tmp:
        target=Path(tmp)/revision
        target.mkdir()
        for i,name in enumerate(VIEWS,1):
            src=source/((name if legacy else 'Compare'+str(i))+'.png')
            with Image.open(src) as img:
                if img.size!=(1920,1080) or ImageStat.Stat(img.convert('L')).stddev[0]<5:
                    raise ValueError(f'Unexpected dimensions or blank capture at {src}')
                img.load()
            shutil.copyfile(src,target/(name+'.png'))
            meta['images'][name]=digest(src)
        if len(set(meta['images'].values()))!=6:
            raise ValueError('A camera was repeated. No revision saved.')
        (target/'capture.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False),encoding='utf-8')
        target.rename(OUT/revision)
    for name in VIEWS:
        shutil.copyfile(OUT/revision/(name+'.png'),OUT/(name+'.png'))
    refresh_history()
    print(revision,title,'saved to',OUT/'Compare.html')
    return revision

def store_details(source,revision,layout):
    dest=OUT/revision
    meta=json.loads((dest/'capture.json').read_text(encoding='utf-8'))
    assert meta['mode']=='Hardware Lumen' and meta['layout']==digest(layout)
    if (dest/'details.json').exists():raise FileExistsError('Close-ups already recorded')
    with TemporaryDirectory(dir=OUT) as tmp:
        hashes={}
        for i,key in enumerate(DETAILS,1):
            src=source/f'Craft{i}.png'
            with Image.open(src) as frame:
                if frame.size!=(1920,1080) or ImageStat.Stat(frame.convert('L')).stddev[0]<5:
                    raise ValueError(f'Bad frame {src}')
            hashes[key]=digest(src)
            shutil.copyfile(src,Path(tmp)/(key+'.png'))
        if len(set(hashes.values()))!=4:raise ValueError('Repeated camera')
        for f in Path(tmp).iterdir():f.replace(dest/f.name)
    (dest/'details.json').write_text(json.dumps({'layout':meta['layout'],'images':hashes},indent=2))
    refresh_history()

def store_portrait(image,revision):
    dest=OUT/revision
    meta=json.loads((dest/'capture.json').read_text(encoding='utf-8'))
    assert meta['mode']=='Hardware Lumen'
    if (dest/'Portrait.png').exists():raise FileExistsError('Portrait already recorded')
    with Image.open(image) as frame:
        if frame.size!=(1920,1080) or ImageStat.Stat(frame.convert('L')).stddev[0]<6:
            raise ValueError(f'Bad portrait {image}')
    shutil.copyfile(image,dest/'Portrait.png')
    (dest/'portrait.json').write_text(json.dumps({'layout':meta['layout'],'image':digest(image)},indent=2))
    refresh_history()

def refresh_history():
    index=[]
    for path in sorted(OUT.glob('R[0-9][0-9][0-9][0-9]/capture.json')):
        v=json.loads(path.read_text(encoding='utf-8'))
        item={k:v[k] for k in ('id','title','mode','locked','profile')}
        item['layout']=v.get('layout')
        item['detail']=(path.parent/'details.json').exists() and all((path.parent/(k+'.png')).exists() for k in DETAILS)
        item['portrait']=(path.parent/'portrait.json').exists() and (path.parent/'Portrait.png').is_file()
        item['extras']=[f for f in ('Quay-4K.png','Saltmere.mp4','Water.mp4','Wind.mp4') if (path.parent/f).is_file()]
        index.append(item)
    js=OUT/'revisions.tmp'
    js.write_text('window.saltmereRevisions='+json.dumps(index,ensure_ascii=False)+';\n',encoding='utf-8')
    js.replace(OUT/'revisions.js')
    shutil.copyfile(ROOT/'tools/compare.html',OUT/'Compare.html')

def capture(title,dxr=False,path=False,lumen=False):
    base=ROOT/'build/Coast/Windows/Saltmere'
    exe=base/'Binaries/Win64/Saltmere.exe'
    if not exe.is_file():
        raise FileNotFoundError('Build the Windows game with tools/rebuild.ps1 -Package first.')
    saved=base/'Saved'
    before=[(saved/f'Compare{i}.png') for i in range(1,7)]
    old={p:p.stat().st_mtime_ns if p.exists() else None for p in before}
    log=ROOT/'build/benchmark.log'
    commands='t.MaxFPS 60'
    if path or lumen:
        commands+=',r.Streaming.PoolSize 3500,r.Streaming.FullyLoadUsedTextures 1'
    if lumen:
        commands+=',r.RayTracing.ResidentGeometryMemoryPoolSizeInMB 1350,r.DynamicGlobalIlluminationMethod 1,r.Lumen.HardwareRayTracing 1,r.ReflectionMethod 1,r.Lumen.Reflections.HardwareRayTracing 1,r.Lumen.HardwareRayTracing.LightingMode 3'
    flags=(['-TraceCompare','-CoastSamples=256','-LightWater'] if path else
           ['-LightWater'] if lumen else ['-SunDXR'] if dxr else ['-noraytracing'])
    with log.open('wb') as out:
        subprocess.run([str(exe),'-RenderOffscreen','-unattended','-nosound','-nosplash','-windowed',
                        '-ResX=1920','-ResY=1080','-CoastCompare',*flags,
                        '-stdout','-FullStdOutLogOutput','-ExecCmds='+commands],cwd=ROOT,
                       stdout=out,stderr=subprocess.STDOUT,check=True,
                       creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    data=log.read_text(errors='replace')
    if 'SALTMERE compare v1 lens 71 sun -21 -67 sea 4.25' not in data or any(not p.exists() or p.stat().st_mtime_ns==old[p] for p in before):
        raise RuntimeError('No fresh fixed-camera set. Check build/benchmark.log.')
    if 'LogMaterial: Warning: Material ' in data or 'LogOutputDevice: Error:' in data:
        raise RuntimeError('Material or rendering failure. Inspect build/benchmark.log before comparing.')
    if (path or dxr or lumen) and 'Ray tracing is enabled.' not in data:
        raise RuntimeError('DXR unavailable. No revision recorded.')
    if path and 'reference path tracing 1 samples 256' not in data:
        raise RuntimeError('No verified path-traced render. No revision recorded.')
    if lumen and any(x not in data for x in ('r.Lumen.HardwareRayTracing = "1"','r.DynamicGlobalIlluminationMethod = "1"','r.ReflectionMethod = "1"','r.Lumen.HardwareRayTracing.LightingMode = "3"')):
        raise RuntimeError('Hardware Lumen was not enabled. No revision recorded.')
    mode='Path traced, 256 spp' if path else 'Hardware Lumen' if lumen else 'DXR sunlight' if dxr else 'Real time'
    revision=store_revision(saved,title,mode,package=exe)
    if lumen:
        paths=[saved/f'Craft{i}.png' for i in range(1,5)]
        previous={p:p.stat().st_mtime_ns if p.exists() else None for p in paths}
        log=ROOT/'build/closeups.log'
        with log.open('wb') as out:
            subprocess.run([str(exe),'-RenderOffscreen','-unattended','-nosound','-nosplash','-windowed',
                            '-ResX=1920','-ResY=1080','-CraftCompare',*flags,
                            '-stdout','-FullStdOutLogOutput','-ExecCmds='+commands],cwd=ROOT,
                           stdout=out,stderr=subprocess.STDOUT,check=True,
                           creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        data=log.read_text(errors='replace')
        if any(not p.exists() or p.stat().st_mtime_ns==previous[p] for p in paths) or 'Error: ' in data or 'r.Lumen.HardwareRayTracing = "1"' not in data:
            raise RuntimeError('Close-up capture failed. Check build/closeups.log.')
        store_details(saved,revision,ROOT/'Content/Layout/coast.bin')
        portrait=saved/'Portrait1.png'
        old=portrait.stat().st_mtime_ns if portrait.exists() else None
        log=ROOT/'build/portrait.log'
        with log.open('wb') as out:
            subprocess.run([str(exe),'-RenderOffscreen','-unattended','-nosound','-nosplash','-windowed',
                            '-ResX=1920','-ResY=1080','-PortraitCompare',*flags,
                            '-stdout','-FullStdOutLogOutput','-ExecCmds='+commands],cwd=ROOT,
                           stdout=out,stderr=subprocess.STDOUT,check=True,
                           creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        if not portrait.is_file() or portrait.stat().st_mtime_ns==old or 'Error: ' in log.read_text(errors='replace'):
            raise RuntimeError('Portrait capture failed. Check build/portrait.log.')
        store_portrait(portrait,revision)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('title',nargs='?',default='Waterfront study')
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--dxr',action='store_true',help='Use hardware ray-traced sunlight')
    group.add_argument('--path',action='store_true',help='Render six path-traced stills at 256 samples per pixel')
    group.add_argument('--lumen',action='store_true',help='Use hardware Lumen with hit lighting')
    args=parser.parse_args()
    capture(args.title,args.dxr,args.path,args.lumen)
