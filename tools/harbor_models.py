"""Normalize GLB and texture names for the existing Unreal material importer.
Use the prepared files under Art/Models for an offline build.
"""
import json, struct, hashlib
from pathlib import Path
import urllib.request
ROOT=Path(__file__).resolve().parents[1]
MODELS={
    "dock_fisher": "fisherman-with-fishing-net",
    "dock_vendor": "medieval-peasant-woman",
    "dock_friar": "medieval-monk-in-brown-robe",
    "dock_handcart": "medieval-wooden-cart",
    "dock_palm": "tropical-coconut-palm",
    "dock_skiff": "wooden-rowboat",
    "dock_gull": "seagull",
    "dock_mule": "donkey-cart",
    "dock_cask": "medieval-wooden-barrel"
}
def prepare(data,name):
    magic,version,length,n,kind=struct.unpack_from('<4sIIII',data)
    assert (magic,version,length,kind)==(b'glTF',2,len(data),0x4e4f534a)
    doc=json.loads(data[20:20+n])
    for key in ['nodes','meshes','materials']:
        assert len(doc[key])==1
        doc[key][0]['name']=name
    m=doc['materials'][0]
    m['doubleSided']=True
    assert len(doc['images'])==3
    for i,im in enumerate(doc['images']):
        im['name']=name+'_'+{'diffuse':'diff_1k','normal':'nor_gl_1k','orm':'arm_1k'}[im['name']]
    head=json.dumps(doc,separators=(',',':')).encode('utf-8')
    head+=b' '*(-len(head)%4)
    blob=data[20+n:]
    return struct.pack('<4sIIII',magic,2,len(head)+20+len(blob),len(head),kind)+head+blob
if __name__=='__main__':
    cache=ROOT/'build/newassets'
    cache.mkdir(parents=True,exist_ok=True)
    for name,slug in MODELS.items():
        dest=ROOT/'Art/Models'/(name+'.glb')
        if dest.exists():continue
        src=cache/(slug+'.glb')
        if not src.exists():
            with urllib.request.urlopen('https://mint.gg/free-3d-models/download/'+slug,timeout=60) as f:
                src.write_bytes(f.read())
        dest.write_bytes(prepare(src.read_bytes(),name))
        print(dest.name,hashlib.sha256(dest.read_bytes()).hexdigest()[:10])
