"""Download verified CC0 sources for the harbour. The source archive includes these maps."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests,hashlib
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Art'/'Harbor'
ASSETS={'Bark':'palm_tree_bark','Pile':'rough_wood','Forged':'metal_plate_02'}
def get(url):
    resp=requests.get(url,timeout=90,headers={'User-Agent':'SaltmerePrototype/1.0'})
    resp.raise_for_status()
    return resp
def load(pair):
    key,asset=pair
    info=get('https://api.polyhaven.com/files/'+asset).json()
    for channel,t in [('Diffuse','D'),('nor_dx','N'),('arm','A'),('Displacement','H')]:
        if channel=='Displacement' and key=='Forged':continue
        record=info[channel]['1k' if t=='H' else '2k']['jpg']
        path=OUT/(key+'_'+t+'.jpg')
        raw=path.read_bytes() if path.exists() else get(record['url']).content
        assert hashlib.md5(raw).hexdigest()==record['md5'],path
        if not path.exists():path.write_bytes(raw)
        print(path.name,len(raw),flush=True)
if __name__=='__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    with ThreadPoolExecutor(3) as pool:list(pool.map(load,ASSETS.items()))
