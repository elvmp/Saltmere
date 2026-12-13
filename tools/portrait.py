"""Read the CC0 head, preserving its original UVs, high resolution geometry and surface maps."""
from pathlib import Path
import struct,json,hashlib,math
src_path=Path(__file__).resolve().parents[1]/'Art/Portrait/Marin.glb'
def read_head():
    b=src_path.read_bytes()
    if hashlib.sha256(b).hexdigest()!='b9efff5201185d38d7ecd9b525cc60535b3666aaf29661df03bed78f07bfd2f4':raise ValueError('Check portrait source and alignment')
    e=20+struct.unpack_from('<I',b,12)[0]
    doc=json.loads(b[20:e])
    def view(i):
        item=doc['bufferViews'][i]
        o=e+8+item.get('byteOffset',0)
        return memoryview(b)[o:o+item['byteLength']]
    return doc,view

def unpack_skin(destination):
    doc,view=read_head()
    destination.mkdir(parents=True,exist_ok=True)
    for channel,t in [('Pigment',0),('Normal',1),('Surface',2)]:
        image=doc['images'][doc['textures'][t]['source']]
        assert image['mimeType']=='image/jpeg'
        (destination/('Marin_'+channel+'.jpg')).write_bytes(view(image['bufferView']))

def head_section(section,orient,point):
    doc,view=read_head()
    prim=doc['meshes'][0]['primitives'][0]
    def data(i):
        a=doc['accessors'][i]
        v=view(a['bufferView'])
        stride=doc['bufferViews'][a['bufferView']].get('byteStride')
        if not stride:return v
        size={'VEC3':12,'VEC2':8}[a['type']]
        start=a.get('byteOffset',0)
        out=bytearray(a['count']*size)
        for i in range(size):out[i::size]=v[start+i::stride]
        return memoryview(out)
    pos=data(prim['attributes']['POSITION']).cast('f')
    uv=data(prim['attributes']['TEXCOORD_0']).cast('f')
    normal=data(prim['attributes']['NORMAL']).cast('f')
    faces=data(prim['indices']).cast('I')
    assert len(pos)==len(normal) and len(uv)//2==len(pos)//3
    verts,triangles=section
    from array import array
    tx=array('f',[0])*len(pos)
    emit=struct.Struct('<3I').pack
    for j in range(0,len(faces),3):
        q,u,v=faces[j:j+3]
        triangles.extend(emit(q,v,u))
        du,dv=uv[2*u]-uv[2*q],uv[2*u+1]-uv[2*q+1]
        su,sv=uv[2*v]-uv[2*q],uv[2*v+1]-uv[2*q+1]
        det=du*sv-dv*su
        if abs(det)<1e-14:continue
        for axis in range(3):
            a=pos[q*3+axis]
            f=((pos[u*3+axis]-a)*sv-(pos[v*3+axis]-a)*dv)/det
            for k in (q,u,v):tx[k*3+axis]+=f
    vertex=struct.Struct('<11f4B').pack
    for i in range(len(pos)//3):
        k=3*i
        px,py,pz=pos[k:k+3]
        # Neck nests inside the hood, in glTF head space (Y up, +Z forward).
        p=point((px*1.035,.668+py*1.043,.133+pz*1.038))
        n=normal[k:k+3]
        tangent=tx[k:k+3]
        d=sum(t*a for t,a in zip(tangent,n))
        t=tuple(a-d*b for a,b in zip(tangent,n))
        length=math.sqrt(sum(v*v for v in t))
        t=tuple(v/length for v in t) if length>.00001 else (1.,0.,0.)
        verts.extend(vertex(*p,*orient(n),*orient(t),*uv[2*i:2*i+2],255,255,255,255))
