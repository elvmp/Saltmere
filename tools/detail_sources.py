"""Download original geometry and selected CC0 texture packs. Blender conversion is a separate step."""
from pathlib import Path
import concurrent.futures,hashlib,time,requests
ROOT=Path(__file__).resolve().parents[1]
QUALITY={
    'treasure_chest':'4k','coast_land_rocks_03':'2k','namaqualand_boulder_03':'4k',
    'namaqualand_cliff_01':'4k','boulder_01':'4k','ship_pinnace':'2k',
    'wooden_crate_02':'2k','wooden_barrels_01':'2k','wine_barrel_01':'2k',
    'wooden_lantern_01':'2k','wicker_basket_01':'2k','brass_pot_01':'2k',
    'modular_wooden_pier':'2k'
}
def request(url):
    for i in range(3):
        try:
            resp=requests.get(url,timeout=80,headers={'User-Agent':'SaltmerePrototype/1.1'})
            resp.raise_for_status()
            return resp
        except requests.RequestException:
            if i>=2:raise
            time.sleep(i+2)
def obtain(name):
    quality=QUALITY[name]
    folder=ROOT/'build'/'originals'/name
    folder.mkdir(exist_ok=True,parents=True)
    spec=request('https://api.polyhaven.com/files/'+name).json()['gltf'][quality]['gltf']
    entries=list(spec['include'].items())+[(name+'.gltf',spec)]
    for rel,entry in entries:
        dest=folder/rel
        assert dest.resolve().is_relative_to(folder.resolve())
        if dest.exists() and hashlib.md5(dest.read_bytes()).hexdigest()==entry['md5']: continue
        dest.parent.mkdir(parents=True,exist_ok=True)
        other=ROOT/'build'/'library'/name/rel
        data=other.read_bytes() if other.exists() and hashlib.md5(other.read_bytes()).hexdigest()==entry['md5'] else request(entry['url']).content
        if hashlib.md5(data).hexdigest()!=entry['md5']: raise ValueError('Checksum mismatch '+rel)
        dest.write_bytes(data)
    print('SOURCE',name,quality,len(entries),'verified files',flush=True)
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        list(pool.map(obtain,QUALITY))
