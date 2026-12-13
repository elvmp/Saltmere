"""Convert clothed CC0 meshes to port sections with rest-pose blend weights.
The scene generator supplies the section buffers and metric vector helpers.
"""
def resident(name,x,y,z,height,yaw,slot=0):
    import json
    blob=(Path(__file__).resolve().parents[1]/'Art'/'Models'/(name+'.glb')).read_bytes()
    end=20+struct.unpack_from('<I',blob,12)[0]
    doc=json.loads(blob[20:end])
    base=end+8
    primitive=doc['meshes'][0]['primitives'][0]
    def data(index):
        a=doc['accessors'][index]
        view=doc['bufferViews'][a['bufferView']]
        fmt={'VEC3':'<3f','VEC2':'<2f','SCALAR':'<I' if a['componentType']==5125 else '<H'}[a['type']]
        ofs=base+view.get('byteOffset',0)+a.get('byteOffset',0)
        step=view.get('byteStride',struct.calcsize(fmt))
        return [struct.unpack_from(fmt,blob,ofs+j*step) for j in range(a['count'])]
    pos,norm,uv=[data(primitive['attributes'][k]) for k in ('POSITION','NORMAL','TEXCOORD_0')]
    faces=[v for v, in data(primitive['indices'])]
    bottom=min(p[1] for p in pos)
    extent=max(p[1] for p in pos)-bottom
    scale=height/extent
    if name=='dock_friar':
        # Relax the sleeves toward the waist. The back and hem stay in place.
        def soft(t):
            t=min(1.,max(0.,t))
            return t*t*(3.-2*t)
        def rest(p):
            px,py,pz=p
            u=(py-bottom)/extent
            lift=soft((abs(px)-.191)/.135)*soft((u-.305)/.105)*soft((.77-u)/.28)
            bend=soft((u-.48)/.45)
            return px*(1.-.275*lift),py+.088*lift-.022*bend,pz+.173*lift+.087*bend
        pos=list(map(rest,pos))
    # Tailored gathers taper to zero at the belt and neckline.
    def gather(p):
        cx,cy,cz=p
        h=(cy-bottom)/extent
        ang=math.atan2(cz,cx)
        amt=max(0.,min(1.,(.51-h)*3.1))*min(1.,max(0.,h*29.))
        if name=='dock_fisher':amt*=.28
        pleat=amt*(.014*sin(13.*ang+cy*.87)+.0065*cos(24.*ang-cy*2.7))
        return (cx+pleat*cos(ang),cy+.28*pleat,cz+pleat*sin(ang))
    pos=list(map(gather,pos))
    a=yaw*pi/180
    def orient(v):
        return (cos(a)*v[2]-sin(a)*v[0],sin(a)*v[2]+cos(a)*v[0],v[1])
    tangents=[(0.,0.,0.)]*len(pos)
    verts,triangles=sections['Person_'+name+'_'+str(slot)]
    accum=[(0.,0.,0.)]*len(pos)
    for j in range(0,len(faces),3):
        q,u,v=faces[j:j+3]
        normal=cross(sub(pos[u],pos[q]),sub(pos[v],pos[q]))
        for k in [q,u,v]:accum[k]=add(accum[k],normal)
        du,dv=uv[u][0]-uv[q][0],uv[u][1]-uv[q][1]
        su,sv=uv[v][0]-uv[q][0],uv[v][1]-uv[q][1]
        det=du*sv-dv*su
        if abs(det)>1e-10:
            tangent=unit(mul(sub(mul(sub(pos[u],pos[q]),sv),mul(sub(pos[v],pos[q]),dv)),1/det))
            for k in [q,u,v]:tangents[k]=add(tangents[k],tangent)
        if name=='dock_friar':
            cx,cy,cz=[sum(pos[i][d] for i in (q,u,v))/3 for d in range(3)]
            if cy>.754 or (cy>.701 and cz>.175 and abs(cx)<.121):continue
        triangles.extend(struct.pack('<III',q,v,u))
    def blend(lo,hi,value):
        t=min(1.,max(0.,(value-lo)/(hi-lo)))
        return round(t*t*(3.-2*t)*255.)
    for p,n,t,tc,geo in zip(pos,norm,tangents,uv,accum):
        zfrac=(p[1]-bottom)/extent
        if zfrac<.51 and length(geo)>.000001:
            n=unit(add(mul(n,.26),mul(unit(geo),.74)))
        rot=orient(p)
        vert=(x+scale*rot[0],y+scale*rot[1],z+height*zfrac)
        tangent=unit(sub(t,mul(n,sum(a*b for a,b in zip(t,n)))))
        if length(tangent)<.5:tangent=unit(cross(n,(1.,0.,0.) if abs(n[0])<.9 else (0.,1.,0.)))
        weights=(blend(.39,.73,zfrac),blend(.795,.884,zfrac),blend(.065,.55,zfrac),round(255*(yaw%360)/360))
        verts.extend(struct.pack('<11f4B',*vert,*orient(n),*orient(tangent),*tc,*weights))
    # Root bundles behind the ears, below the brim and on the tonsure.
    # A lock has a wide centre, a tapered end and a pair of irregular edges.
    # Each cross section carries its own amount of free movement in the alpha channel.
    rng=random.Random(508+slot+int(x*137))
    mat='Locks_'+name+'_'+str(slot)
    def point(v):
        f=orient(v)
        return x+scale*f[0],y+scale*f[1],z+(v[1]-bottom)*scale
    friar=name=='dock_friar'
    fisher=name=='dock_fisher'
    if friar:
        import sys
        src=str(Path(__file__).resolve().parent)
        if src not in sys.path:sys.path.insert(0,src)
        from portrait import head_section
        head_section(sections['Portrait'],orient,point)
        # A gathered linen neckband hides the old mesh cut inside the hood.
        # It shares the head's transform but has zero strand freedom.
        for j in range(80):
            def collar(i,k):
                a=i*pi/64.
                u=k/80.
                wave=24.*u+2.*sin(2.*a+1.4*u)+1.4*cos(3.*a+u)+.25*sin(8*a-3*u)
                ripple=.0043*sin(wave)+.0017*cos(2*wave+.58)+.0023*sin(a*13.+u*2.)
                radius=.126-.023*u+ripple
                front=max(0.,cos(a))**2
                y=.586+.155*u+.014*sin(a+.45)-.021*cos(a)-.035*u*front
                return point((sin(a)*radius,y,.099+cos(a)*(radius+.027)+.034*front*u))
            for i in range(128):
                colour=mul((.219,.143,.087) if j not in (3,6,74,75) else (.131,.071,.043),.88+.09*sin(j*.227+i*.147)+rng.uniform(-.034,.037))
                face(mat,[collar(i,j),collar(i+1,j),collar(i+1,j+1),collar(i,j+1)],colour,weights=[0.]*4)
        lights.append((8.57,-1.03,2.24,415.,-2.85))
    for j in range(188 if fisher else 112):
        phi=rng.uniform(-1.68,1.68)
        if name=='dock_vendor':phi=rng.choice((-1,1))*rng.uniform(1.48,1.84)
        lateral,back=sin(phi),-cos(phi)
        side=(-back,0.,lateral)
        if friar:
            origin=(.082*lateral,rng.uniform(.831,.853),.096+.082*back)
            drop=rng.uniform(.034,.063)
        elif fisher:
            origin=(.084*lateral,rng.uniform(.725,.764),-.012+.092*back)
            drop=rng.uniform(.119,.231)
        else:
            origin=(-.019+.097*lateral,rng.uniform(.754,.797),.081+.075*back)
            drop=rng.uniform(.08,.209)
        drift=rng.uniform(-.031,.006)
        width=rng.uniform(.0006,.0023) if friar else rng.uniform(.0013,.0045)
        colour=mul((.133,.056,.019) if friar else (.063,.031,.015) if fisher else (.169,.067,.017),rng.uniform(.26,1.18))
        curl=rng.uniform(0.,6.)
        def lock(t,s):
            rad=(.009 if friar else .027)*sin(t*pi*.6)+.003*sin(8*t+curl)
            q=add(origin,(lateral*rad,-drop*t,back*rad+drift*t))
            return point(add(q,mul(side,width*s*(1.-t*.963)+.006*sin(curl+t*6.1))))
        def trail(t):return min(1.,drop*4.4)*t**1.85*(.37 if friar else 1.)
        for k in range(7):
            u=k/7;v=(k+1)/7
            face(mat,[lock(u,-1),lock(u,1),lock(v,1),lock(v,-1)],mul(colour,.85+.15*cos(k+curl)),weights=[trail(u),trail(u),trail(v),trail(v)])

# Keep walking lanes open. At the close stalls attention is directed at the goods.
resident('dock_fisher',2.93,8.29,.032,1.816,58)
resident('dock_vendor',8.62,-2.974,.012,1.661,94)
resident('dock_friar',7.83,.35,.014,1.784,-82)
resident('dock_fisher',21.13,13.2,-.704,1.68,-107,1)
resident('dock_vendor',3.47,-12.34,.066,1.787,143,1)

# Hull bottoms are submerged. Port motion samples are in local metres.
exec((Path(__file__).resolve().parent/'skiffs.py').read_text(encoding='utf-8'))
for i,berth in enumerate([(-1.25,10.4,1.54,4.55,-4),(5.5,17.64,1.74,4.85,7),(15.1,6.31,1.63,4.73,93),(23.67,12.41,1.49,4.12,-6),(-16,6.1,1.53,4.28,89)]):
    clinker(i,*berth)
cable((.45,7.71,.26),(-1.06,8.64,-1.067),.17,.029)
cable((3.55,19.35,.27),(5.14,19.68,-1.058),.14,.033)
cable((16.8,4.27,.62),(17.16,6.33,-1.079),.21,.029)
# Wing stations are independent of the roosting bird model. The runtime
# articulates the shoulder and outer wing, banking into a steady circle.
def sea_bird(k):
    mat='Gull_'+str(k)
    def body(x,z,rx,ry,rz,col):
        def q(i,j):
            a=(i/8-.5)*pi
            b=2.*pi*j/12.
            return (x+rx*sin(a),ry*cos(a)*cos(b),z+rz*cos(a)*sin(b))
        for i in range(8):
            for j in range(12):
                face(mat,[q(i,j),q(i,j+1),q(i+1,j+1),q(i+1,j)],col)
    body(0,0,.203,.055,.061,(.83,.812,.76))
    body(.167,.036,.086,.051,.056,(.94,.917,.862))
    body(.248,.025,.054,.013,.012,(.704,.321,.058))
    for sign in (-1,1):
        def point(i,s):
            span=[.045,.2,.37,.548,.68,.733][i]
            lead=[.087,.131,.15,.082,-.046,-.131][i]
            chord=[.211,.205,.168,.143,.082,.009][i]
            return (lead-chord*s,span*sign,.011+.022*sin(s*pi)-.024*s)
        for i in range(5):
            for j in range(4):
                u=j*.25;v=u+.25
                p=[point(i,u),point(i+1,u),point(i+1,v),point(i,v)]
                c=(.048,.043,.039) if i==4 or (i==3 and j==3) else ((.811,.792,.744) if j==3 else (.56,.604,.642))
                face(mat,p if sign>0 else p[::-1],c)
        face(mat,[(-.125,0,.01),(-.32,0,-.015),(-.29,.125*sign,-.023),(-.129,.032*sign,.015)],(.803,.80,.784))
for bird in range(5):sea_bird(bird)

# Longshore cargo. The casks sit between the two wheel arches.
model('dock_handcart',4.26,2.966,.028,1.338,2.516,1.058,79.)
model('dock_mule',23.91,2.84,.01,1.541,3.54,1.954,81.)
for x,y,z,radius,ht in [(4.74,2.91,.695,.495,.596),(20.53,12.2,-.712,.574,.746),(17.097,3.63,.024,.72,1.047),(17.89,3.55,.013,.813,.974),(-13.16,-2.62,.02,.56,.81),(9.246,3.58,.013,.81,1.153),(27.1,3.35,.024,.782,1.058)]:
    model('dock_cask',x,y,z,radius,radius,ht,x*23.)
# Seabirds perch at irregular intervals, away from lanterns and the footway.
for x,y,z,s,bearing in [(3.55,16.44,.85,.304,33),(.45,19.35,.85,.392,238),(11.2,4.27,.929,.352,145),(22.4,4.27,.929,.408,57),(-11.2,4.27,.929,.333,239),(3.55,22.26,.85,.328,188),(20.24,17.42,.651,.378,38)]:
    model('dock_gull',x,y,z,.47*s,1.13*s,s,bearing)
# Palms grow in the spaces between storefronts and on the lee side of the ridge.
for x,y,z,h,a in [(-12.9,-2.41,-.49,6.11,-32.),(6.56,-1.23,-.49,5.63,-7.),(18.64,-1.14,-.48,8.48,157.),(23.05,-1.56,-.44,6.17,199.),(38.45,-2.6,-.61,10.98,15.),(41.8,-2.86,-.62,13.,-68.),(45.18,1.02,-.83,10.4,-128.),(49.68,3.3,-1.203,14.,88.),(48.,-9.,-.63,16.,128.),(50.,-.7,-.53,11.,17.),(54.,5.,4.7,10.,89.),(61.,6.15,10.7,10.7,17.),(55.94,43.32,7.65,7.25,159.),(57.7,49.,5.3,10.6,117.),(63.3,53.,6.7,13.1,-74.),(56.8,57.,6.01,11.49,-44.),(-28.,-3.,-.56,13.4,216.),(-32.,-1.,-.51,8.2,19.)]:
    if -15<x<25:
        shore_palm(x,y,h,int(x*10))
    else:
        h*=.86
        model('dock_palm',x,y,z,h*.619,h*.621,h,a)
    if -.7<z<0 and y<0:
        cylinder(x,y,-.021,.544,.236,'Rubble',(.55,.468,.382),19,.502)
        for k in range(5):
            model('fern_02',x+.31*cos(k*1.257),y+.31*sin(k*1.257),.168,.635,.547,.449,k*72)
# Scrub follows the upper silhouette of the arch with roots tucked down into
# the outcrops. Uneven gaps between clumps leave the sea opening visible.
cliff=random.Random(38403)
for xx,yy,zz,radius in [(64.,10.4,11.3,3.8),(63.4,14.,14.1,3.2),(64.8,17.1,16.3,3.9),
                        (67.,20.2,17.2,3.15),(66.,24.6,17.9,3.4),(65.7,27.,17.7,2.1),
                        (64.,32.6,15.1,3.3),(62.3,37.,13.7,3.6),(59.2,39.8,14.4,3.35),
                        (60.7,43.6,14.9,3.8),(58.7,47.9,14.,3.1),(60.,50.2,13.2,2.9)]:
    for k in range(7):
        scale=cliff.uniform(.61,1.3)*radius
        x=xx+cliff.uniform(-1.,1.)
        y=yy+cliff.uniform(-1.5,1.5)
        z=zz+cliff.uniform(-.94,.04)
        model('shrub_02',x,y,z,1.18*scale,scale,scale*.93,cliff.uniform(-180.,180.))
    for k in range(3):
        s=cliff.uniform(.45,.98)*radius
        model('fern_02',xx-1.,yy+cliff.uniform(-1.,1.),zz-.38,s,s*.83,s*.98,cliff.uniform(-180.,180.))
# Salt growth at the waterline breaks the silhouette of the piles.
for xx in [.45,3.55]:
    for k in range(7):
        yy=4.8+2.91*k
        for j in range(58):
            angle=cliff.uniform(0.,2*pi)
            rad=cliff.uniform(.009,.029)
            cylinder(xx+.149*cos(angle),yy+.149*sin(angle),cliff.uniform(-1.365,-.966),rad,rad*1.7,'Rubble',
                     mul((.674,.617,.453),cliff.uniform(.361,.97)),6,rad*.48)
# Bright salt and wet growth break the straight masonry at the tidal line.
for k in range(93):
    x=-38+1.132*k
    if .23<x<3.82:continue
    ht=.31+w(-.09,.18)
    box(x,4.596,-1.303,1.172,.019,ht,'Moss',(.193,.233,.124),w(-.26,.26))
    for j in range(3):
        q=x+w(-.44,.44)
        box(q,4.608,-1.162,w(.045,.31),.015,w(.082,.55),'Moss',(.202,.229,.147),w(-.47,.47))
