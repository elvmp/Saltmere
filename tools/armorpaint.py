"""An optional, offline ArmorPaint round trip for the foreground chest."""
from pathlib import Path
import argparse,hashlib,json,shutil,struct,io
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
MODEL=ROOT/'Art/Models/hi_treasure_chest.glb'
STUDIO=ROOT/'PaintKit'/'Chest'
EXPORTS=ROOT/'Art'/'Paint'/'Chest'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def prepare():
    blob=MODEL.read_bytes()
    end=20+struct.unpack_from('<I',blob,12)[0]
    doc=json.loads(blob[20:end])
    assert len(doc['nodes'])==1 and not {'translation','rotation','scale','matrix'}.intersection(doc['nodes'][0])
    def view(index):
        v=doc['bufferViews'][index]
        at=end+8+v.get('byteOffset',0)
        return memoryview(blob)[at:at+v['byteLength']]
    def unpack(index):
        a=doc['accessors'][index]
        fmt={'VEC3':'<3f','VEC2':'<2f','SCALAR':'<I' if a['componentType']==5125 else '<H'}[a['type']]
        data=view(a['bufferView'])
        offset=a.get('byteOffset',0)
        stride=doc['bufferViews'][a['bufferView']].get('byteStride',struct.calcsize(fmt))
        return [struct.unpack_from(fmt,data,offset+i*stride) for i in range(a['count'])]
    STUDIO.mkdir(parents=True,exist_ok=True)
    (STUDIO/'Export').mkdir(exist_ok=True)
    assert len(doc['meshes'][0]['primitives'])==1
    primitive=doc['meshes'][0]['primitives'][0]
    attrs=primitive['attributes']
    pos,uv,normals=[unpack(attrs[k]) for k in ('POSITION','TEXCOORD_0','NORMAL')]
    ix=[i[0]+1 for i in unpack(primitive['indices'])]
    assert len(ix)%3==0 and min(ix)>0 and max(ix)<=len(pos)==len(uv)==len(normals)
    with (STUDIO/'Chest.obj').open('w',encoding='ascii',newline='\n') as f:
        f.write('# Saltmere / Poly Haven treasure_chest / CC0\nmtllib Chest.mtl\no Chest\n')
        for v in pos:f.write('v %.9g %.9g %.9g\n'%v)
        for u,v in uv:f.write('vt %.9g %.9g\n'%(u,1.-v))
        for v in normals:f.write('vn %.9g %.9g %.9g\n'%v)
        f.write('usemtl Chest\n')
        for j in range(0,len(ix),3):f.write('f '+' '.join(f'{v}/{v}/{v}' for v in ix[j:j+3])+'\n')
    for im in doc['images']:
        assert im['mimeType']=='image/jpeg'
        name='Base' if '_diff_' in im['name'] else 'NormalGL' if '_nor_gl_' in im['name'] else 'ORM'
        pixels=view(im['bufferView'])
        with Image.open(io.BytesIO(pixels)) as source:assert source.size==(4096,4096)
        (STUDIO/('Source_'+name+'.jpg')).write_bytes(pixels)
    (STUDIO/'Chest.mtl').write_text('newmtl Chest\nKd 1 1 1\nmap_Kd Source_Base.jpg\n')
    shutil.copyfile(ROOT/'tools'/'painting.md',STUDIO/'Readme.md')
    print(len(ix)//3,'triangles,',len(uv),'UV vertices, 3 original 4K maps in',STUDIO)

def validate(folder):
    maps=[folder/('Chest_'+tag+'.png') for tag in ('base','nor','orm')]
    sizes=set()
    for path in maps:
        with Image.open(path) as im:
            if im.format!='PNG' or im.mode not in ['RGB','RGBA']:raise ValueError('Need RGB PNGs')
            sizes.add(im.size)
            im.verify()
    if len(sizes)!=1 or sizes.pop() not in {(2048,2048),(4096,4096)}:raise ValueError('Use the same 2K or 4K size for all three maps')
    return maps

def stage():
    maps=validate(STUDIO/'Export')
    EXPORTS.mkdir(parents=True,exist_ok=True)
    for p in maps:shutil.copyfile(p,EXPORTS/p.name)
    manifest={'mesh':digest(MODEL),'maps':{p.name:digest(p) for p in maps}}
    (EXPORTS/'paint.json').write_text(json.dumps(manifest,indent=2))
    print('Staged reversible paint layer in',EXPORTS)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['prepare','stage'])
    args=parser.parse_args()
    (prepare if args.action=='prepare' else stage)()
