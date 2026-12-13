"""Bake the playable first-person rig and the plant surrounding its target blade.
All exported positions use centimetres. The hand input is the project's CC0 GLB.
"""
import numpy as np
import struct

def bake_reach(root, read_glb, write, unit):
    src=root/'Art'/'Macro'
    hand=src/'Touch.glb'
    p,n,uv,tri=read_glb(hand)
    # Use the actual colour texture from the model. Retain the source file intact.
    import json
    b=hand.read_bytes()
    end=20+struct.unpack_from('<I',b,12)[0]
    doc=json.loads(b[20:end])
    for i,stem in ((0,'ReachColor'),(2,'ReachNormalGL')):
        view=doc['bufferViews'][doc['images'][i]['bufferView']]
        k=end+8+view.get('byteOffset',0)
        data=b[k:k+view['byteLength']]
        assert data[:2]==b'\xff\xd8'
        (src/(stem+'.jpg')).write_bytes(data)
    blocks=[]
    def add(key,mesh):
        blocks.append((key,mesh))
    def grid(x,uv,c,wrap=True):
        nr,nc=x.shape[:2]
        v,u=np.gradient(x,axis=(0,1))
        if wrap:
            u[:,0]=u[:,-1]=.5*(x[:,1]-x[:,-2])
        normals=unit(np.cross(u,v))
        if np.isscalar(c[0]):c=np.broadcast_to(c,x.shape[:2]+(4,))
        ii=np.arange(nr*nc).reshape(nr,nc)[:-1,:-1].ravel()
        faces=np.stack([ii,ii+nc,ii+1,ii+1,ii+nc,ii+nc+1],axis=1).reshape(-1,3)
        return x.reshape(-1,3),normals.reshape(-1,3),unit(u).reshape(-1,3),uv.reshape(-1,2),c.reshape(-1,4),faces
    def merge(parts):
        offset=0
        faces=[]
        for part in parts:
            faces.append(part[-1]+offset)
            offset+=len(part[0])
        return tuple(np.concatenate(a) for a in list(zip(*parts))[:-1])+(np.concatenate(faces),)
    def hand_mesh(s):
        def axis(q):
            a,x,z=q.T
            return np.stack((.951*x+.309*z,-s*a,.309*x-.951*z),axis=1)
        pts=axis((p+[.024,.90,.212])*11.73)
        normal=unit(axis(n))
        # Tangents follow the GLB unwrap, including seams at the fingertips.
        a,b,c=tri.T
        e,h=pts[b]-pts[a],pts[c]-pts[a]
        du,dv=uv[b]-uv[a],uv[c]-uv[a]
        det=du[:,0]*dv[:,1]-du[:,1]*dv[:,0]
        tx=unit((e*dv[:,1:]-h*du[:,1:])*np.sign(det[:,None]))
        tangent=np.zeros_like(pts)
        for ix in a,b,c:np.add.at(tangent,ix,tx)
        tangent-=normal*(tangent*normal).sum(1,keepdims=True)
        bad=np.linalg.norm(tangent,axis=1)<.00001
        tangent[bad]=np.cross(normal[bad],np.eye(3)[np.argmin(abs(normal[bad]),axis=1)])
        winding=np.median((np.cross(e,h)*normal[a]).sum(1))
        col=np.broadcast_to([1.,1.,1.,1.],(len(pts),4))
        return pts,normal,unit(tangent),uv,col,tri if winding<0 else tri[:,::-1]
    def shell(x,ry,rz,z,s,colour,kind=0):
        a,x=np.meshgrid(np.linspace(0,2*np.pi,109),x)
        along=np.clip(-x/27.,0.,1.)
        off=s*(.87*along**2)
        r=np.ones_like(a)
        if kind==1:
            r+=.009*np.sin(3*a+.26*x)+.018*np.cos(5*a-.083*x)
            r+=.028*np.exp(-((np.cos(a)-.11*np.sin(.39*x)-.23)/.116)**2)
        if kind==2:
            x=x+.29*np.sin(3*a+.1*x)+.12*np.cos(8*a+x*.04)
            r+=.047*np.cos(7*a+.23*x)+.031*np.sin(11*a+.013*x*x)+.026*np.cos(2.7*x+1.6*np.cos(4*a))
        u=np.stack((a/(2*np.pi),x*.034),-1)
        return grid(np.stack((x,off+r*np.cos(a)*np.asarray(ry)[:,None],np.asarray(z)[:,None]+r*np.sin(a)*np.asarray(rz)[:,None]),-1),u,colour)
    for i,s in enumerate((-1,1)):
        add(i,hand_mesh(s))
        x=np.linspace(-35.,1.05,125)
        t=np.clip((-x-1.)/23.,0.,1.)
        z=.075*x-.8*t
        add(2+i,shell(x,2.95+1.43*t+.23*np.sin(4*t),2.34+1.55*t+.35*np.sin(3*t),z,s,[1.,1.,1.,0.],1))
        stuff=[]
        x=np.linspace(-40.,-16.7,111)
        b=np.clip((x+40)/23.,0.,1.)
        rad=5.96-.96*b+.2*np.sin(x*.71)
        stuff.append(shell(x,rad,rad-.29,.075*x-.8,s,[.51,.432,.321,.06],2))
        for j in range(3):
            th=np.linspace(-1.72,1.73,19)
            x=-19.73+j*1.39+.95*np.sin(th)
            r=5.31-.16*j+.58*np.cos(th)
            stuff.append(shell(x,r,r-.16,.075*x-.8,s,[.58-.04*j,.51-.04*j,.39-.04*j,.06],2))
        # Nested leather turns around the wrist, covering the attachment ring.
        for j in range(5):
            th=np.linspace(-2.01,2.01,19)
            x=-1.72+.774*j+.55*np.sin(th)
            r=3.24+.145*np.cos(th)+.025*j
            col=[.108,.039,.014,.47] if j!=2 else [.22,.092,.032,.47]
            stuff.append(shell(x,r,r-.536,.012*x,s,col))
        for x0 in [-1.76,-.22,1.37]:
            x=np.linspace(x0-.058,x0+.058,8)
            rad=3.485+.014*x0+.034*np.sin(np.linspace(0,3.14,8))
            stuff.append(shell(x,rad,rad-.536,.012*x,s,[.38,.233,.106,.08]))
        add(4+i,merge(stuff))
    # Plant centre in the hero leaf's local frame. Petioles meet the scanned
    # base at UV (.25,.865) on the same side of the leaf as the stalk.
    rng=np.random.default_rng(413)
    twigs=[];leaves=[]
    def stem(points,r0,r1,col):
        q=np.array(points)
        tangent=unit(np.gradient(q,axis=0))
        v=unit(np.cross(tangent,[.81,.41,.113]))
        w=np.cross(tangent,v)
        a,t=np.meshgrid(np.linspace(0,np.pi*2,15),np.linspace(0,1,len(q)))
        p=q[:,None,:]+(r0+(r1-r0)*t)[...,None]*(v[:,None,:]*np.cos(a)[...,None]+w[:,None,:]*np.sin(a)[...,None])
        return grid(p,np.stack((a/6.283,t),-1),col)
    base=np.array([4.,24.,-95.])
    def curve(a,b,c,N=13):
        t=np.linspace(0.,1.,N)[:,None]
        return (1-t)**2*a+2*t*(1-t)*b+t*t*c
    main=curve(base,[1.,28.,-19.],[4.1,14.4,-3.3],64)
    bark=[.112,.066,.028,.8]
    twig=[.107,.171,.035,.83]
    twigs.append(stem(main,1.49,.23,bark))
    twigs.append(stem(curve(main[-1], [4.1,12.,-1.6],[3.95,9.43,-1.3]),.29,.138,twig))
    for j in range(11):
        a=j*2.39996+.48
        start=main[10+4*j]
        ray=np.array([np.sin(a),np.cos(a),0])
        radial=ray*(19+8*np.sin(j*.72))
        tip=start+radial+[0.,0.,rng.uniform(18,30)]
        tip[2]=min(tip[2],-13.2)
        branch=curve(start,start+.85*radial+[0.,0.,4.],tip,24)
        twigs.append(stem(branch,.57,.123,twig))
        for h in range(6):
            st=branch[6+3*h]
            angle=a+(-1 if h%2 else 1)*rng.uniform(.43,1.98)
            dy=np.array([np.sin(angle),np.cos(angle),rng.uniform(-.42,.84)])
            dy/=np.linalg.norm(dy)
            dx=unit(np.cross([0,0,1],dy));dz=np.cross(dy,dx)
            pet=st+dy*3.+[0.,0.,1.26]
            twigs.append(stem(curve(st,st+dy*1.4,pet,6),.112,.054,twig))
            w,t=np.meshgrid(np.linspace(-.5,.5,14),np.linspace(0.,1.,24))
            size=rng.uniform(12.,22.)
            # A different curl and twist on each folded lamina.
            across=w*.564*size
            lift=1.99*np.sin(t*np.pi)+across*(rng.uniform(-.35,.35)+.53*t)+.087*across**2-2.32*t*t
            leaf=pet+dx*across[...,None]+dy*(size*t)[...,None]+dz*lift[...,None]
            tex=np.stack((.25+w*.458,.866-.784*t),-1)
            leaves.append(grid(leaf,tex,[0,0,0,0],False))
    a,r=np.meshgrid(np.linspace(0,np.pi*2,81),np.linspace(.025,21.5,31))
    soil=base+np.stack((np.cos(a)*r,np.sin(a)*r,-.15-.003*r*r+.184*np.sin(r+a*4.)),-1)
    twigs.append(grid(soil,np.stack((a/6.283,r*.05),-1),[.053,.022,.009,.84]))
    add(6,merge(twigs));add(7,merge(leaves))
    # Invisible join at the back of the stem when the blade starts moving.
    with (root/'Content'/'Layout'/'reach.bin').open('wb') as out:
        out.write(struct.pack('<ii',61104,len(blocks)))
        for key,data in blocks:
            if key<4:
                # The shader reads coordinates on the resting skin in cm. Keep
                # pigment, tendons and creases fixed while the wrist moves.
                p=data[0]
                side=1 if key%2 else -1
                hand=key<2
                loc=(p*[1.,side,1.]+([2.,6.,4.] if hand else [36.,6.,9.]))/([25.,12.,9.] if hand else [38.,12.,14.])
                assert loc.min()>=0 and loc.max()<=1
                kind=(.75 if hand else 0.)+(.25 if side==1 else 0.)
                data=(*data[:4],np.column_stack((loc,np.full(len(loc),kind))),data[-1])
            assert len(data[0])<250000 and data[-1].max()<len(data[0])
            assert np.isfinite(np.concatenate([v.reshape(-1) for v in data[:-1]])).all()
            out.write(struct.pack('<i',key))
            write(out,*data)
    print('Inspection rig and plant:',[len(mesh[0]) for _,mesh in blocks])
