"""Close-range props and tropical foliage. Coordinates in metres.
Loaded by coast.py so all pieces use the port's vertex and material format.
"""
import numpy as np
shore_scans=Path(__file__).resolve().parents[1]/'Art'/'Harbor'
def relief(name):
    with Image.open(shore_scans/(name+'_H.jpg')) as im:
        src=im.convert('L')
        px=src.load();w,h=src.size
        def at(u,v):
            return px[round(u*w)%w,round(v*h)%h]/255.
        return at
palm_scan=relief('Bark')
grain_scan=relief('Pile')

def sheet(tag,p,col,uv,alpha=1.,wrap=False,reverse=False):
    """A continuous indexed grid, including a split UV seam on round surfaces."""
    p=np.asarray(p,dtype=float)
    nr,nc=p.shape[:2]
    across=np.gradient(p,axis=1)
    if wrap:across[:,0]=across[:,-1]=p[:,1]-p[:,-2]
    def normalize(arr):return arr/np.maximum(np.linalg.norm(arr,axis=-1,keepdims=True),1e-10)
    norm=normalize(np.cross(across,np.gradient(p,axis=0)))
    if reverse:norm*=-1
    data,indices=sections[tag]
    base=len(data)//48
    vert=np.empty((nr,nc),dtype=[('frame','<f4',(11,)),('tint','u1',(4,))])
    xyz=vert['frame']
    xyz[:,:,:3]=p
    xyz[:,:,3:6]=norm
    xyz[:,:,6:9]=normalize(across)
    xyz[:,:,9:]=uv
    vert['tint'][:,:,:3]=np.clip(np.asarray(col)*255,0,255)
    vert['tint'][:,:,3]=np.clip(np.asarray(alpha)*255,0,255)
    data.extend(vert.tobytes())
    j=np.arange(nr*nc,dtype='<u4').reshape(nr,nc)[:-1,:-1].ravel()+base
    tri=np.stack((j,j+nc+1,j+1,j,j+nc,j+nc+1),axis=1).reshape(-1,3)
    indices.extend((tri[:,::-1] if reverse else tri).tobytes())

def roll_mesh(tag,x,y,profile,n,col,shift=.0,disturb=.0):
    a,z=np.meshgrid(np.linspace(0,2*pi,n+1),[p[0] for p in profile])
    rad=np.array([p[1] for p in profile])[:,None]
    phase=shift*14.
    radial=rad+disturb*(np.sin(a*7.+phase)+.46*np.cos(23*a+phase))
    p=np.stack((x+radial*np.cos(a),y+radial*np.sin(a),z+disturb*np.sin(a*4.+phase)),axis=-1)
    sheet(tag,p,col,np.stack((a/pi+shift,-z*2.7+shift),axis=-1),wrap=True)

def stud(x,y,z,a,r,size,tint):
    out=np.array([cos(a),sin(a),0])
    right=np.array([-sin(a),cos(a),0])
    c=np.array([x,y,z])+out*r
    phi,t=np.meshgrid(np.linspace(0,2*pi,15),np.array([-.65,-.12,.14,.34,.50,.61]))
    rad=size*np.array([.92,1.,.96,.79,.51,.025])[:,None]
    p=c+(size*t)[:,:,None]*out+(rad*np.cos(phi))[:,:,None]*right
    p[:,:,2]+=rad*np.sin(phi)
    sheet('Forged',p,tint,np.stack((a+.09*np.cos(phi),z+.09*np.sin(phi)+t*.03),axis=-1),wrap=True)

def iron_hoop(x,y,z,rad,width,n,seed):
    # A rolled edge turns the highlight on the iron and recessed lower lip.
    section=[(z,rad-.018),(z,rad-.004),(z+.0016,rad-.001),(z+.004,rad),(z+width-.004,rad),
             (z+width-.0016,rad-.001),(z+width,rad-.004),(z+width,rad-.018)]
    roll_mesh('Forged',x,y,section,n,(.861,.806,.781),seed,.00091)
    for k in range(9):
        a=k*2*pi/9+seed
        stud(x,y,z+width*.52,a,rad,.012 if rad>.16 else .009,(1.,.912,.781))

def wharf_pile(x,y,z0,top,r,n,seed):
    # The bark has been stripped from this timber. A continuous UV island on
    # the shaft carries checks, grooves and splits along the grain.
    zs=np.r_[np.linspace(z0,top-.026,int((top-z0)*83)),top-.016,top-.008,top-.003,top]
    a,z=np.meshgrid(np.linspace(0.,2*pi,n+1),zs)
    u=seed+2.*a/(2*pi)
    v=seed*.4-z/.89
    height=np.array([[grain_scan(m,t) for m,t in zip(us,vs)] for us,vs in zip(u,v)])
    rad=r+(.0094*(height-.8)+.0016*np.cos(5*a+seed+z*.84)+.0011*np.sin(17*a+2.7*seed))-.009*(z-top+.4)
    rad[-4:]-=np.array([.001,.0035,.008,.015])[:,None]
    rad=np.minimum(rad,r+.007)
    p=np.stack((x+rad*np.cos(a),y+rad*np.sin(a),z+.0016*np.sin(4*a+seed)),axis=-1)
    tone=.69+.09*np.sin(a*4+z*.72)+.16*height
    dark=np.clip((.3-z)*1.6,0.,.66)
    col=(tone*(1.-dark))[:,:,None]*np.array([.91,.735,.57])
    sheet('Pile',p,col,np.stack((u,v),axis=-1),wrap=True)
    # Continuous centre-cut top with end-grain UVs, no fan-shaped UV slices.
    centre=(x,y,top-.0015)
    for idx in range(n):
        tri=[centre,p[-1,idx],p[-1,idx+1]]
        face('Endwood',tri,(.251,.158,.084),[(.5+(q[0]-x)/(2*r),.5+(q[1]-y)/(2*r)) for q in tri])
    for j in range(7):
        a0=seed*6+j*2.399
        start=.25+.49*sin(j*4.1)**2
        a1=a0+.04*cos(j);a2=a1-.019
        face('Pile',[(x+r*start*cos(a0),y+r*start*sin(a0),top+.001),
            (x+(r-.012)*cos(a1),y+(r-.012)*sin(a1),top+.0016),
            (x+(r-.012)*cos(a2),y+(r-.012)*sin(a2),top+.0016)],(.117,.084,.057))

def lamp_standard(x):
    y=3.73
    phase=x*.316
    # A weathered square spar with four scraped corners, a foot socket and a cap.
    arr=np.array([(-.96,-.8),(-.86,-.96),(-.71,-1),(.72,-1),(.91,-.94),(1,-.77),
                  (1,.74),(.94,.89),(.78,1),(-.76,1),(-.91,.95),(-1,.8),(-.96,-.8)])
    dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(arr,axis=0),axis=-1))]
    dist/=dist[-1]
    z=np.linspace(.03,4.291,150)[:,None]
    r=.101-z*.006+.0015*np.sin(z*12.+phase)
    p=np.zeros((len(z),len(arr),3))
    p[:,:,:2]=arr*(r[...,None])+np.array([x,y])
    p[:,:,2]=z
    u=dist[None,:]+phase+.003*np.sin(z*3.1)
    v=z*-.671+phase
    for i in range(len(arr)-1):
        uv=np.stack((u[:,i:i+2],v+0*u[:,i:i+2]),axis=-1)
        sheet('Pile',p[:,i:i+2],(.69,.627,.497),uv)
    for zz,rr,h in [(.063,.145,.29),(.34,.123,.07),(2.21,.095,.044),(3.96,.094,.069),(4.15,.095,.043),(4.228,.149,.063)]:
        box(x,y,zz+h*.5,2*rr,2*rr,h,'Forged',(.88,.841,.789))
        for side in (-1,1):
            stud(x,y,zz+h*.5,side*pi*.5,rr,.011,(1.,.84,.732))
        stud(x,y,zz+h*.5,pi,rr,.011,(1.,.84,.732))

def hawser(path,d,quality=1,phase=0.):
    """Three closed strands follow a rotation-minimising frame around the hawser."""
    path=np.array(path)
    dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=-1))]
    count=int(dist[-1]/d*(4.75 if quality==2 else 2.92 if quality else 1.86))+3
    s=np.linspace(0,dist[-1],count)
    p=np.stack([np.interp(s,dist,path[:,j]) for j in range(3)],axis=-1)
    def normalize(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)
    tangent=normalize(np.gradient(p,axis=0))
    left=np.empty_like(p)
    axis=(0,0,1) if abs(tangent[0,2])<.9 else (1,0,0)
    for i,t in enumerate(tangent):
        axis=unit(sub(axis,mul(t,sum(a*b for a,b in zip(axis,t)))))
        left[i]=axis
    right=np.cross(tangent,left)
    sides=(11 if quality==2 else 8 if quality else 6)
    phi=np.linspace(0,2*pi,sides+1)[None,:,None]
    for k in range(3):
        turn=s[:,None]*(2*pi/(d*3.54))+.14*np.sin(s[:,None]*20.)+phase+k*2*pi/3
        outward=left*np.cos(turn)+right*np.sin(turn)
        strand=p+outward*d*.236
        T=normalize(np.gradient(strand,axis=0))
        B=normalize(np.cross(T,outward))
        A=np.cross(B,T)
        ring=A[:,None,:]*np.cos(phi)+B[:,None,:]*np.sin(phi)
        lay=(1+.024*np.sin(7*phi+s[:,None,None]*92.))
        pts=strand[:,None,:]+ring*d*.267*lay
        shade=(.42+.59*np.sqrt(np.maximum(0.,.5+.5*np.cos(phi))))*(.88+.09*np.sin(s[:,None,None]*33.+k)+.056*np.cos(s[:,None,None]*184.+phi*3.))
        tint=shade*np.array([.418,.298,.168])*(1.-k*.072)
        uv=np.zeros((count,sides+1,2))
        uv[:,:,0]=s[:,None]
        uv[:,:,1]=phi[:,:,0]/(2*pi)
        sheet('Hawser',pts,tint,uv,wrap=True)
        for end in (0,-1):
            for j in range(sides):
                face('Hawser',[strand[end],pts[end,j],pts[end,j+1]],(.195,.154,.086))
        # A few broken yarn ends stand off the two nearest coils.
        if quality==2:
            for i in range(4,count-4,9):
                j=(i*17+k*5)%sides
                q=pts[i,j]
                off=ring[i,j]
                m=add(q,add(mul(off,.0019+.0013*cos(i)),mul(T[i],.004)))
                tip=add(m,add(mul(T[i],.006),mul(B[i],.003*sin(i))))
                face('Hawser',[q,add(q,mul(B[i],.00056)),m,tip],(.392,.307,.185))
def tie(x,y,rad,base,d,turns,q):
    # The loose end tucks around the far side. Each turn rests on the previous one.
    a=np.linspace(0,turns*2*pi,round(75*turns))
    r=rad+.0018*np.cos(a*4+.11*x)+.0012*np.sin(7.5*a)
    z=base+(d*1.022)*a/(2*pi)+.0032*np.sin(1.7*a)+.0013*np.sin(a*4.)
    path=np.stack((x-r*np.sin(a),y+r*np.cos(a),z),axis=-1)
    hawser(path,d,q,x)
def line_between(p,q,sag,d,lod):
    t=np.linspace(0.,1.,103)[:,None]
    path=(1-t)*np.array(p)+t*np.array(q)
    path[:,2]-=sag*np.sin(t[:,0]*pi)
    hawser(path,d,lod)
def wharf_post(x,i):
    q=2 if i==-4 else 1 if -12<=i<=8 else 0
    n=[48,72,116][q];y=4.27
    wharf_pile(x,y,.012,.929,.181,n,x*.39)
    for z in [.109,.434,.806]:
        iron_hoop(x,y,z,.192,.076,n,x*.36+z*.44)
    tie(x,y,.201,.541,.046,3.54,q)
    if abs(i)>4:
        other=x+(-5.6 if i>0 else 5.6)
        line_between((x,y-.195,.696),(other,y-.195,.695),.34,.046,2 if i==-8 else min(1,q))
def pier_post(x,y,i):
    q=1 if i<5 else 0
    n=72 if q else 48
    wharf_pile(x,y,-2.05,.852,.135,n,y*.3+x)
    tie(x,y,.151,.513,.032,5.51,q)
    iron_hoop(x,y,.75,.149,.065,n,y)
    iron_hoop(x,y,.213,.149,.093,n,x)
    if i<6:line_between((x+.139,y,.682),(x+.139,y+2.91,.682),.23,.035,q)

def shore_palm(x,y,h,seed):
    pick=random.Random(seed).uniform
    drift=pick(-.114,.095)
    def stem(t):
        return x+h*drift*t*t+.06*sin(t*4),y+h*(.234*t*t-.058*t),h*t
    near=0<x<21
    m=84 if near else 56
    a,t=np.meshgrid(np.linspace(0,2*pi,m+1),np.linspace(0,1,int(h*(119 if near else 72))))
    u=a/(2*pi)+.0018*np.sin(t*21)+.051*t+seed*.713
    v=-t*h/1.76+.006*np.sin(a*2.0+seed)+.003*np.cos(5*a+3.1*t)+.0022*np.sin(t*38.+a)+seed*.247
    scanned=np.array([[palm_scan(m,n) for m,n in zip(us,vs)] for us,vs in zip(u,v)])
    scars=.0029*np.sin(t*69.+np.sin(t*11.+a)+.62*np.cos(a*4.))
    rad=.138+.098*(1.-t)**15+.019*(1.-t)+.01*np.sin(t*14.)+.006*np.sin(a*3.+t*7.)+.002*np.cos(a*13.+t*4.)+.022*(scanned-.51)+scars
    rad+=.032*t**32
    z=h*t
    p=np.stack((x+h*drift*t*t+.06*np.sin(t*4)+rad*np.cos(a),y+h*(.234*t*t-.058*t)+rad*np.sin(a),z),axis=-1)
    tone=.69+.22*scanned+.065*np.sin(2.1*z+3*a)
    wet=np.clip(.55-z*.358+.082*np.sin(a*5),0.,.61)
    colour=(tone*(1.-wet))[:,:,None]*np.array([.78,.759,.694])
    sheet('Bark',p,colour,np.stack((u,v),axis=-1),wrap=True)
    size=h/7.6
    for k in range(27):
        ang=k*2.39996+seed+pick(-.24,.24)
        f=np.array([cos(ang),sin(ang),0.])
        side=np.array([-f[1],f[0],0.])
        b=np.array(stem(1.-.058*k/26))
        factor=k/26
        reach=size*pick(2.61,3.8)*(.34+.68*sin(pi*factor*.84))
        rise=pick(2.12,2.77)*size*(1.-1.48*factor)
        fall=pick(1.37,2.05)*size
        arc=pick(-.44,.44)
        dry=k>22
        tone=np.array((.134,.069,.021) if dry else (pick(.038,.087),pick(.088,.171),pick(.018,.037)))
        def leaf(t):
            t=np.asarray(t)
            q=b+t[...,None]*reach*f+(t*t)[...,None]*arc*side
            q[...,2]+=t*rise-fall*t*t+.49*np.sin(pi*t)+.042*np.sin(3*pi*t)
            return q
        # The petiole tapers and the laterals follow its arc and wind weight.
        s=np.linspace(0,1,39)
        phi=np.linspace(0,2*pi,10)
        q=leaf(s)
        spine=.034*size*(1.-s)**1.11+.0026
        radial=side[None,:]*np.cos(phi[:,None])+np.array([0.,0.,1.])*np.sin(phi[:,None])
        coords=q[:,None,:]+spine[:,None,None]*radial[None,:,:]
        uv=np.stack(np.meshgrid(phi/(2*pi),s),axis=-1)
        sheet('Frond',coords,tone*np.array([1.37,1.08,.88]),uv,s[:,None]**1.6,wrap=True)
        for sign in (-1,1):
            count=49 if near else 38
            for j in range(count):
                t=.108+(j+pick(.04,.96))*.876/count
                if pick(0.,1.)<(.047 if not dry else .29):continue
                l=size*pick(.53,.87)*sin(pi*t)**.63
                if pick(0.,1.)<.08:l*=pick(.39,.82)
                width=pick(.012,.026)*size
                lateral=side*sign*l*pick(.57,.93)
                sweep=f*l*(.32+.51*t)
                tilt=pick(-.28,.34)
                roll=pick(-.69,.67)
                yaw=pick(-.11,.087)*size
                h0=pick(.59,1.04)
                v,s=np.meshgrid(np.array([-1.,0.,1.]),np.linspace(0,1,10 if near else 7))
                w0=width*(.69+.43*np.sin(s*pi))*np.maximum(.014,1.-s**2.87)
                w0*=1.+.11*np.sin(14*s+v*3+ang)
                curve=leaf(t)+s[...,None]*(lateral+sweep)+((s**2)*yaw+v*w0)[...,None]*f
                curve[:,:,2]+=l*(tilt*s-h0*s*s)+w0*(v*(roll+.41*np.sin(s*3+t))-.48*np.abs(v))
                shade=pick(.61,1.34)*(.86+.093*v+.07*np.cos(5*s+j)+.064*np.sin(31*s+ang))
                tint=tone*shade[:,:,None]
                uv=np.stack((v*.5+.5,s),axis=-1)
                sheet('Frond',curve,tint,uv,np.minimum(1.,t**1.6+s**2*.29),reverse=(sign<0))
