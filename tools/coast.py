"""Saltmere coastal district. Metric coordinates: X along quay, Y seaward, Z vertical."""
import math, struct, random, collections
from pathlib import Path
from PIL import Image
from math import sin,cos,pi,sqrt
r=random.Random(23199)
rand=r.uniform
sections=collections.defaultdict(lambda:[bytearray(),bytearray()])
models=collections.defaultdict(list)
lights=[]
WHITE=(1,1,1)
BEAM=(.41,.295,.185)
SLATE=(.53,.61,.66)
DARK=(.038,.059,.068)
GOLD=(.98,.52,.16)
OCHRE=(.74,.35,.15)
RED=(.53,.082,.043)
JADE=(.052,.286,.25)
LINEN=(.98,.84,.59)
tiles={'Quay':(2.,2.),'Oak':(2.4,2.4),'Masonry':(3.,3.),'Lime':(4.,4.),'Rubble':(2.9,2.9),'Weathered':(4.4,4.4),'Linen':(1.3,1.3),'Slate':(2.65,2.65),'Stone':(3.,3.),'Cliff':(9.,9.),'Timber':(2.1,2.1),'Pavers':(2.45,2.45),'Floor':(3.,3.),'Render':(3.,3.),'Tile':(2.9,2.9),'Moss':(5.,5.)}
def add(a,b):return (a[0]+b[0],a[1]+b[1],a[2]+b[2])
def sub(a,b):return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def mul(a,t):return (a[0]*t,a[1]*t,a[2]*t)
def length(a):return sqrt(sum(v*v for v in a))
def unit(a):return mul(a,1/max(length(a),.000001))
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def face(mat,points,col=WHITE,uv=None,weights=None):
    a,b,c=points[:3]
    right=sub(b,a);up=sub(points[-1],a)
    n=unit(cross(right,up))
    tx=unit(right)
    size=tiles.get(mat,(1,1))
    w,h=length(right)/size[0],length(up)/size[1]
    if uv is None:uv=[(0,h),(w,h),(w,0),(0,0)]
    data,indices=sections[mat]
    first=len(data)//48
    color=tuple(min(255,max(0,int(t*255))) for t in col)
    for j,(p,tc) in enumerate(zip(points,uv)):
        alpha=255 if weights is None else round(max(0.,min(weights[j],1.))*255.)
        data.extend(struct.pack('<11f4B',*p,*n,*tx,*tc,*color,alpha))
    indices.extend(struct.pack('<3I',first,first+2,first+1))
    if len(points)==4:indices.extend(struct.pack('<3I',first,first+3,first+2))
def prism(p,u,v,w,mat='Timber',col=WHITE):
    # u,v,w are half axes, with positive handedness.
    for a,b,c in [(u,v,w),(v,w,u),(w,u,v)]:
        for s in [-1,1]:
            m=add(p,mul(c,s));x=mul(a,s)
            face(mat,[sub(sub(m,x),b),sub(add(m,x),b),add(add(m,x),b),add(sub(m,x),b)],col)
def box(x,y,z,dx,dy,dz,mat='Timber',col=WHITE,angle=0):
    a=angle*pi/180
    prism((x,y,z),(dx*.5*cos(a),dx*.5*sin(a),0),(-dy*.5*sin(a),dy*.5*cos(a),0),(0,0,dz*.5),mat,col)
def beam(a,b,d,mat='Timber',col=BEAM):
    w=mul(sub(b,a),.5)
    u=mul(unit(cross(w,(0,0,1) if abs(unit(w)[2])<.95 else (1,0,0))),d*.5)
    v=mul(unit(cross(w,u)),d*.5)
    prism(mul(add(a,b),.5),u,v,w,mat,col)
def cylinder(x,y,z,radius,h,mat='Timber',col=WHITE,n=14,top=None):
    if top==None:top=radius
    def a(i,rad,d):return(x+cos(i*pi*2/n)*rad,y+sin(i*pi*2/n)*rad,z+d)
    for i in range(n):
        low=i*2*pi*radius/n/2;high=(i+1)*2*pi*radius/n/2
        face(mat,[a(i,radius,0),a(i+1,radius,0),a(i+1,top,h),a(i,top,h)],col,[(low,h/2),(high,h/2),(high,0),(low,0)])
        if top>.001:face(mat,[(x,y,z+h),a(i,top,h),a(i+1,top,h)],col)
def model(name,x,y,z,dx,dy,dz,yaw=0):
    models[name].append((x,y,z,dx,dy,dz,yaw))
def lamp(x,y,z,power=135,radius=3.8):
    model('wooden_lantern_01',x,y,z,.265,.25,.49,rand(-30,30))
    cylinder(x,y,z+.08,.075,.22,'Glow',(.99,.50,.14))
    if power:lights.append((x,y,z+.26,power,radius))
def cord(points,diameter,colour,material='Linen',sides=12):
    """Sweep a round line with three helical ridges. Distances are in metres."""
    data,indices=sections[material]
    distance=0.
    closed=length(sub(points[0],points[-1]))<1e-5
    axis=None
    for i,p in enumerate(points):
        if i:distance+=length(sub(p,points[i-1]))
        prev=points[i-1] if i else (points[-2] if closed else p)
        nxt=points[i+1] if i+1<len(points) else (points[1] if closed else p)
        tangent=unit(sub(nxt,prev))
        if axis is None:axis=(0,0,1) if abs(tangent[2])<.9 else (1,0,0)
        side=unit(cross(tangent,axis));axis=unit(cross(side,tangent))
        first=len(data)//48
        for j in range(sides+1):
            theta=2*pi*j/sides
            braid=3*theta-distance*2*pi/(diameter*1.63)
            twist=1 if material=='Linen' else 0
            outward=add(mul(axis,cos(theta)),mul(side,sin(theta)))
            pos=add(p,mul(outward,diameter*(.475+.04*cos(braid)*twist)))
            n=unit(add(outward,mul(cross(tangent,outward),.236*sin(braid)*twist)))
            shade=(.81+.18*cos(braid)*twist)*(.91+.078*sin(distance*4.2))
            rgb=tuple(int(255*v*shade) for v in colour)
            tc=(distance*6,j/sides) if twist else (distance*.454,.35+j/sides*.087)
            free=round(255*(i/(len(points)-1))**1.6) if material=='Frond' else 255
            data.extend(struct.pack('<11f4B',*pos,*n,*tangent,*tc,*rgb,free))
            if i and j:
                a=first+j;b=a-sides-1
                indices.extend(struct.pack('<6I',b-1,a,b,b-1,a-1,a))
def cable(a,b,slack=.3,thickness=.035):
    count=max(14,int(length(sub(b,a))*32))
    path=[]
    for i in range(count+1):
        t=i/count
        path.append(add(add(mul(a,1-t),mul(b,t)),(0,0,-sin(pi*t)*slack)))
    cord(path,thickness,(.62,.466,.293))
def rope_loop(x,y,z,radius,thick,side=0,color=(.62,.438,.25),material='Timber'):
    def pt(i):
        a=i*pi/18
        p=radius*cos(a)
        q=radius*sin(a)
        return (x+p,y+q,z) if not side else (x,y+p,z+q)
    cord([pt(i) for i in range(37)],thick,color,'Iron' if material=='Iron' else 'Linen')
def bush(x,y,z,s=1):model('shrub_02',x,y,z,s*1.14,s,s*rand(.75,1.26),rand(0,360))
def tree(x,y,z,s):model('fir_sapling',x,y,z-s*.18,s*.51,s*.52,s,rand(0,360))
def pot(x,y,z,h=.39):
    model('planter_pot_clay',x,y,z,h*1.14,h*1.14,h,rand(0,359))
    model('fern_02',x,y,z+h*.7,h*2.7,h*2.39,h*1.5,rand(0,360))
    if h>.35:model('fern_02',x,y,z+h*.8,h*2.2,h*2.,h*1.66,rand(0,360))
def cargo(x,y,z=0):
    model('wine_barrel_01',x,y,z,.74,.72,.92,rand(-50,50))
    if r.random()<.66:
        model('wooden_crate_02',x+.84,y+.43,z,.89,.49,.43,rand(-9,9))
        if r.random()<.44:model('wicker_basket_02',x+.8,y+.41,z+.439,.58,.45,.34,rand(-38,38))
    if r.random()<.55:model('wooden_bucket_01',x-.56,y+.42,z,.42,.43,.54,rand(-60,60))
def panel(x,y,z,w,h,paint,side=1,detail=True):
    box(x,y,z,w,.09,h,'Panes',(.016,.033,.039))
    for i in (-1,1):
        box(x+i*(w*.5+.045),y+.05*side,z,.09,.16,h+.12,'Timber',BEAM)
        box(x,y+.05*side,z+i*h*.5,w+.18,.18,.09,'Timber',BEAM)
        if detail:
            q=x+i*w*.79
            box(q,y,z,.45*w,.105,h,'Oak',paint)
            for t in [-.45,-.04,.45]:box(q,y+.07*side,z+h*t,.45*w,.061,.061,'Oak',paint)
            for j in range(10):
                box(q,y+.09,z+h*(j/12-.39),.37*w,.035,.038,'Timber',mul(paint,.72))
            for t in [-.39,.38]:box(q-i*.11,y+.125,z+h*t,.21*w,.041,.046,'Iron',(.125,.107,.079))
    box(x,y+.1*side,z-h*.54,w+.38,.39,.11,'Stone')
    box(x,y+.07*side,z,.046,.09,h,'Timber',LINEN)
    for t in [-.18,.18]:box(x,y+.07*side,z+t*h,w,.086,.041,'Oak',(.59,.51,.39))
    if r.random()<.11:box(x,y+.05*side,z,w*.94,.01,h*.9,'Glow',(.133,.046,.009))
exec((Path(__file__).resolve().parent/'architecture.py').read_text(encoding='utf-8'))
def roof(x,y,z,w,d,rise,col):
    mat=r.choice(['Tile','Tile','Tile','Slate','Slate'])
    if y>-16 or (y>-24 and abs(x)<32):tiled_roof(x,y,z,w,d,rise,mat,col)
    for sign in (-1,1):
        a,b=x-w*.5-.4,x+w*.5+.4
        edge=y+sign*(d*.5+.48)
        pts=[(a,edge,z),(b,edge,z),(b,y,z+rise),(a,y,z+rise)]
        face(mat,pts if sign<0 else [pts[1],pts[0],pts[3],pts[2]],col)
        beam((a,edge,z),(b,edge,z),.19)
        if y>-15:
            for j in range(12):
                xx=a+.16+(b-a-.32)*j/11
                beam((xx,edge,z-.1),(xx,edge-sign*.69,z-.21),.12,'Oak',BEAM)
            for j in range(5):
                beam((a,edge-sign*j*.104,z+j*.036),(b,edge-sign*j*.104,z+j*.036),.057,mat,col)
        if sign>0 and w<10.5 and r.random()<.53:
            for side in (-1,1):
                e=x+side*.82
                face('Lime',[(x,edge-1.42,z+2.18),(e,edge-1.42,z+1.52),(e,edge-1.42,z+.44),(x,edge-1.42,z+.44)],LINEN)
                face(mat,[(x,edge-1.27,z+2.23),(e,edge-1.27,z+1.55),(e,y,z+1.55),(x,y,z+2.23)],col)
                face('Timber',[(e,edge-1.42,z+1.52),(e,y,z+1.52),(e,y,z+.45),(e,edge-1.42,z+.45)],BEAM)
                beam((x,edge-1.24,z+2.23),(e,edge-1.24,z+1.55),.107)
            panel(x,edge-1.36,z+1.135,.69,.79,JADE,detail=False)
        for q in [a+.24,b-.24]:
            face('Render',[(q,y,z+rise-.02),(q,y-sign*d*.5,z-.04),(q,y+sign*d*.5,z-.04)],LINEN)
            beam((q,edge,z),(q,y,z+rise),.19)
    beam((x-w*.5-.43,y,z+rise),(x+w*.5+.43,y,z+rise),.20,'Tile',col)
    box(x-w*.27,y-.65,z+rise-.2,.65,.76,2.85,'Stone')
    box(x-w*.27,y-.65,z+rise+1.23,.8,.91,.20,'Stone',SLATE)
def cottage(x,y,z,w=7,d=7,h=7,detail=True):
    col=r.choice([LINEN,(1,.91,.80),(.72,.86,.92),(.96,.72,.44),(.98,.68,.52)])
    trim=r.choice([JADE,(.082,.27,.39),RED,(.25,.32,.16)])
    base=r.choice(['Stone','Masonry','Rubble'])
    finish=r.choice(['Weathered','Lime','Render','Lime'])
    box(x,y-d*.5,z+1.47,w,d,3.04,base,(.74,.78,.72))
    box(x,y-d*.5,z+h*.5+1.48,w+.03,d+.03,h-2.96,finish,col)
    if detail:
        for i in [-1,1]:
            for j in range(int(h/.32)):
                box(x+i*(w*.5-.16),y+.07,z+.16+j*.32,.4 if j%2 else .65,.21,.303,'Rubble',mul(LINEN,rand(.63,.98)))
        box(x,y+.112,z+.154,w,.223,.348,base,(.43,.44,.47))
        for j in range(int(w/.43)):box(x-w/2+.24+j*.43,y+.22,z+3.03,.185,.326,.169,'Oak',BEAM)
        box(x,y+.13,z+h-.29,w,.325,.125,'Oak',BEAM)
    box(x,y-d*.5,z+3.16,w+.27,d+.21,.21,'Timber',BEAM)
    roof(x,y-d*.5,z+h,w,d,rand(1.6,2.6),r.choice([WHITE,WHITE,SLATE,(.76,.59,.56)]))
    for k in range(3):
        q=x+(k-1)*w*.31
        if k!=1:panel(q,y+.06,z+1.5,.9,1.38,trim,detail=detail)
        else:
            box(q,y+.065,z+1.18,1.27,.23,2.34,'Oak',BEAM)
            if detail:
                for j in range(7):
                    box(q-.54+j*.18,y+.19,z+1.17,.172,.042,2.31,'Oak',mul(trim,rand(.54,1.31)))
                for t in [.37,1.92]:
                    box(q,y+.215,z+t,1.18,.08,.114,'Oak',BEAM)
                    for i in (-1,1):
                        box(q+i*.455,y+.257,z+t,.273,.041,.069,'Iron',(.13,.135,.14))
                for i in range(13):
                    a=i*pi/13;b=(i+.94)*pi/13
                    face('Masonry',[(q+rr*cos(t),y+.238,z+2.32+.68*rr*sin(t)) for rr,t in [(.65,a),(.93,a),(.93,b),(.65,b)]],mul(LINEN,rand(.54,1.13)))
                box(q+.355,y+.235,z+1.24,.088,.11,.21,'Iron',GOLD)
                box(q,y+.38,z+.08,1.66,.61,.161,'Rubble')
            for t in [-1,1]:box(q+.69*t,y+.08,z+1.2,.15,.25,2.4,'Stone')
            box(q,y+.1,z+2.42,1.65,.3,.2,'Stone')
        for zz in [4.76,7.89,10.99]:
            if zz+.87<h:panel(q,y+.05,z+zz,1.01,1.5,trim,detail=detail)
    for s in [-1,1]:
        box(x+s*(w*.5-.1),y+.07,z+h*.5,.21,.23,h,'Timber',BEAM)
        if detail:
            for a in range(3):
                box(x+s*(w*.5+.02),y-1.6-a*2,z+4.8,.18,1.08,1.62,'Timber',trim)
    if detail:
        bw=w*r.choice([.42,.65,.79,.83])
        box(x,y+.63,z+3.59,bw,1.33,.16,'Timber',BEAM)
        for j in range(14):box(x+bw*(j/13-.50),y+1.23,z+4.04,.061,.061,.9,'Timber',trim)
        box(x,y+1.23,z+4.52,bw+.13,.09,.11,'Timber',BEAM)
        for s in [-1,1]:beam((x+s*bw*.4,y,z+2.54),(x+s*bw*.4,y+1.17,z+3.54),.15)
        for a in range(4):
            bx=x+rand(-2,2)
            pot(bx,y+1.02,z+3.66,rand(.21,.41))
            if a%2:
                for j in range(16):
                    t=rand(0,2*pi)
                    cylinder(bx+cos(t)*rand(.13,.5),y+rand(1.27,1.61),z+rand(3.96,4.21),rand(.019,.032),.032,'Plain',r.choice([(.83,.095,.34),(.65,.02,.057),(.98,.65,.36)]),6)
        pot(x+w*.32,y+.7,z,rand(.37,.71))
        if r.random()<.6:cargo(x-w*.32,y+.61,z)
        if r.random()<.68:
            hanging=x+r.choice([-1,1])*1.9
            beam((hanging,y,2.88),(hanging,y+1.21,2.88),.083)
            beam((hanging,y,2.28),(hanging,y+.67,2.88),.057)
            lamp(hanging,y+.89,2.31,50)
# The outer bay. Continuous displaced sea, with larger cells beyond the town.
def ocean(x0,y0,n,m,step):
    data,indices=sections['Tide']
    for i in range(n+1):
        for j in range(m+1):
            x=x0+i*step
            y=y0+j*step
            data.extend(struct.pack('<11f4B',x,y,-1.34,0,0,1,1,0,0,x,y,255,255,255,255))
            if i and j:
                p=i*(m+1)+j
                indices.extend(struct.pack('<6I',p-m-2,p,p-1,p-m-2,p-m-1,p))
ocean(-95,-12,880,680,.25)
for x0,y0,dx,dy in [(-3100,-3100,6200,3088),(-3100,158,6200,2942),(-3100,-12,3005,170),(125,-12,2975,170)]:
    face('Tide',[(x0,y0,-1.39),(x0+dx,y0,-1.39),(x0+dx,y0+dy,-1.39),(x0,y0+dy,-1.39)],WHITE,[(x0,y0),(x0+dx,y0),(x0+dx,y0+dy),(x0,y0+dy)])
# Quay, revetment and the long wooden landing.
box(10,-20,-2.16,119,49,4.14,'Masonry',(.64,.62,.56))
box(10,-24.76,-.065,119,39.46,.13,'Pavers',(.51,.52,.53))
# The paving mesh samples the displacement image on a continuous UV grid.
def quay():
    hm=Image.open(Path(__file__).resolve().parents[1]/'Art/Surfaces/Quay_H.jpg')
    pix=hm.load()
    data,indices=sections['Quay']
    nx,ny=2352,196
    stride=ny+1
    for i in range(nx+1):
        x=-49.+i*.05
        for j in range(ny+1):
            y=4.37-j*.05
            u=x/2.02+sin(.51*y+.27*x)*.034+.016*sin(x*1.61+y*2.9)
            v=-y/2.02+.027*sin(.39*x)+.016*cos(x*.62-y*2.73)
            g=pix[round(u*1024)%1024,round(v*1024)%1024]/255.
            h=(g-.62)*.056+.0061*sin(.7*x+.84*y)+.0044*cos(1.8*x-2.7*y)
            h-=.011*max(0.,1.-abs(y-2.116)*4.7)
            tone=(.47+.41*g)*min(1.,.51+max(0.,y+4)*.26)
            tone*=.91+.079*sin(x*1.41+.6*y)+.064*cos(y*2.7+.23*x)
            # Dark grit in the joints, two worn cart tracks and damp curb edges.
            track=abs(abs(y-.97+.22*sin(.29*x))- .78)
            edge=max(0.,min(1.,(abs(y-1.)-2.27)*1.14+.2*sin(4.53*x)+.12*sin(13*y-11*x)))
            grit=.058*sin(x*21+y*2.6)+.053*sin(y*31-x*17)
            tone*=1.+grit-.41*edge-.19*max(0.,1.-track*4.)-.24*max(0.,1.-1.4*g)
            tone*=1.-.19*max(0.,1.-abs(y-2.116)*3.1)
            c=min(249,max(0,int(tone*236)))
            data.extend(struct.pack('<11f4B',x,y,h,0,0,1,1,0,0,u,v,c,int(c*(1.+.024*edge)),int((c+4)*(1.-.17*edge)),255))
            if i and j:
                p=i*stride+j
                indices.extend(struct.pack('<6I',p-stride-1,p-1,p,p-stride-1,p,p-stride))
quay()
exec((Path(__file__).resolve().parent/'foreshore.py').read_text(encoding='utf-8'))
for i in range(-23,46):
    box(i*1.4,4.36,.018,1.38,.55,.18,'Stone',(.78,.74,.69),rand(-1,1))
    if i%4==0 and abs(i)>1:
        wharf_post(1.4*i,i)
for i in range(65):
    yy=4.5+.28*i
    box(2+rand(-.03,.03),yy,rand(-.049,-.038),rand(3.33,3.56),rand(.253,.274),.13,'Timber',mul((.85,.78,.681),rand(.53,.98)),rand(-.14,.14))
    for q in [.72,3.27]:cylinder(q,yy,.028,.021,.009,'Iron',(.12,.078,.043),8)
for i in range(7):
    for x in [.45,3.55]:
        y=4.8+2.91*i
        pier_post(x,y,i)
        cylinder(x,y,-1.61,.146,.72,'Oak',(.16,.18,.117))
        if i in [1,3,5]:
            rope_loop(x-.126 if x>2 else x+.126,y,.28,.105,.017,1,(.19,.133,.071),'Iron')
        if i<6:
            beam((x,y,-.273),(x,y+2.91,-.273),.216,'Timber',(.22,.15,.092))
            beam((x,y,-.94),(x,y+1.23,-.261),.151,'Timber',(.27,.21,.15))
            beam((x,y+2.91,-.94),(x,y+1.68,-.261),.151,'Timber',(.27,.21,.15))
        for level in [-.45,-1.03]:
            cylinder(x,y,level,.151,.087,'Iron',(.121,.094,.069),22)
for xx in [.49,1.22,2.77,3.51]:
    box(xx,13.43,-.188,.192,18.33,.183,'Timber',(.29,.215,.149))
for x,y in [(3.12,6.1),(.98,14.7),(2.77,21.82),(-4.75,2.77),(7.81,2.82),(-7.23,3.54)]:
    for k in range(11):
        rope_loop(x+.052*sin(k*.28),y+.036*cos(k*.78),.052+.032*(k//3),.241-.04*(k%3),.036)
    cable((x+.16,y,.13),(x+.29,y+.24,.057),.027,.035)
for i in [0,6]:lamp(.45,4.8+i*2.91,.85,190)
# Sea marks, quay fenders and hardware.
box(10,4.52,-1.23,119,.14,.56,'Masonry',(.143,.193,.18))
for j in range(-9,12):
    xx=j*5.6
    if abs(xx)<2:continue
    for q in [xx-.24,xx+.24]:
        box(q,4.602,-.73,.195,.221,1.52,'Oak',(.236,.171,.124))
        for z in [-.24,-.78]:box(q,4.733,z,.233,.082,.09,'Iron',(.163,.088,.041))
    cable((xx-.24,4.47,-.08),(xx+.24,4.47,-.08),.61,.06)
for j in range(4):model('modular_wooden_pier',21,6.12+j*3.48,-3.93,2.49,3.52,4.27)
for x in [-18,-4,7,13,28,34]:cargo(x,3.1)
for x in [-21,-13,15,37]:
    model('wooden_barrels_01',x,3.25,.018,3.54,1.7,.95,rand(-4,5))
model('treasure_chest',-5.07,3.33,.02,1.04,.571,.678,-34)
model('wooden_crate_02',-6.121,3.643,.021,.817,.489,.432,8)
model('wooden_lantern_01',-6.074,3.605,.462,.254,.258,.491,-15)
lights.append((-5.968,3.415,.796,563.,2.87))
for sign in (-1,1):
    q=-6.121+sign*.293
    dy=sign*.041
    box(q,3.643+dy,.464,.033,.49,.024,'Iron',(.167,.112,.071),8)
    for r0 in (-1,1):
        cx,cy=q-r0*.034,3.643+dy+r0*.239
        box(cx,cy,.231,.033,.023,.432,'Iron',(.167,.112,.071),8)
        cylinder(cx,cy,.477,.014,.006,'Iron',(.49,.29,.118),12)
# A mooring line tails down to the sailing vessel.
for x in [20.24,21.76]:
    cylinder(x,17.42,-1.89,.114,2.54,'Oak',BEAM,20)
    cylinder(x,17.42,.55,.124,.091,'Iron',(.18,.15,.13),20)
    for k in range(5):cylinder(x,17.42,.259+k*.051,.148,.047,'Timber',LINEN,24)
cable((3.55,22.26,.65),(17.22,35.86,1.48),1.28,.045)
cable((20.24,17.42,.39),(25.3,34.4,1.06),1.08,.048)
model('ship_pinnace',25,35,-4.72,29.3,7.05,23.5,-11)
model('ship_pinnace',-28,62,-4.75,23.,5.6,18.9,-28)
model('ship_pinnace',103,117,-4.75,31,7.39,25.3,60)
# Quayside inn. It has a real opening, posts, counter, sconces and a second floor.
def inn():
    box(0,-9,0,12,10,.12,'Floor')
    for s in (-1,1):
        box(s*6,-9,2.1,.38,10,4.2,'Rubble')
        box(s*3.68,-4,.56,4.65,.32,1.12,'Stone')
        box(s*3.68,-4,3.54,4.65,.32,1.14,'Render',LINEN)
        for a in [1.4,3.68,5.92]:box(a*s,-4,2,.22,.38,4.,'Timber',BEAM)
        for a in [2.4,5.1]:
            box(a*s,-4,2,.091,.15,1.84,'Timber',BEAM)
            box(a*s,-4.24,1.16,2.21,.5,.13,'Timber',BEAM)
        lamp(s*1.52,-3.69,1.76,230)
    box(0,-14,2.1,12,.46,4.2,'Masonry')
    box(0,-9,5.89,12,10,3.5,'Render',(.95,.83,.66))
    for j in range(5):panel((j-2)*2.34,-3.94,5.93,1.08,1.58,JADE)
    roof(0,-9,7.61,12,10,3.4,WHITE)
    for i in range(-2,3):
        box(2.64*i,-9,3.89,.32,10,.38,'Timber',BEAM)
    for j in [3.1,4.1]:
        box(0,-4,j,12.41,.63,.24,'Timber',BEAM)
    box(0,-9,4.103,12,10,.2,'Timber')
    # Solid bar with a contrasting foot rail and thick oak top.
    box(1,-11.28,.6,7.4,.83,1.16,'Floor',BEAM)
    for j in range(5):box(1,-11.8+.26*j,1.22,7.65,.257,.13,'Oak',mul(LINEN,rand(.69,1.)))
    for j in [.18,.28,1.01,1.116]:
        box(1,-10.813,j,7.4,.15,.051,'Oak',BEAM)
    for i in range(6):
        xx=-2.21+i*1.28
        box(xx,-10.845,.62,1.05,.085,.58,'Oak',(.32,.23,.14))
        for k in [-1,1]:
            box(xx+k*.537,-10.78,.62,.04,.055,.61,'Oak')
            box(xx,-10.78,.62+.29*k,1.08,.055,.04,'Oak')
    for i in range(12):
        box(-2.51+i*.64,-10.835,.63,.068,.07,1.08,'Timber',BEAM)
    for j in [.22,1.06]:beam((-2.66,-10.7,j),(4.68,-10.7,j),.043,'Iron',(.59,.296,.091))
    for x in [-2.4,1.22,4.42]:
        lamp(x,-11.2,1.31,425)
        model('wooden_bowl_01',x-.22,-10.95,1.296,.32,.32,.115)
    for x in [-1.6,-.4,1.97,3.24]:
        model('bar_chair_round_01',x,-10.25,.06,.55,.55,.76,rand(-18,20))
    # A divided oak back-bar with labelled glassware, brass and pitchers.
    for xx in [-3.34,-1.03,1.28,3.59]:
        box(xx,-13.47,1.953,.13,.61,2.66,'Oak',BEAM)
    box(.125,-13.45,3.33,7.34,.71,.18,'Oak',BEAM)
    box(.125,-13.45,3.22,7.2,.64,.085,'Oak')
    for j in [1.01,1.61,2.21,2.81]:
        box(.125,-13.45,j,7.,.53,.094,'Oak',BEAM)
        box(.125,-13.18,j,7.08,.084,.085,'Oak',(.68,.53,.355))
        for k in range(3):
            xx=-2.18+k*2.31
            for b in [-.63,.02,.66]:
                if r.random()<.54:
                    model('wine_bottles_01',xx+b,-13.35,j+.048,.54,.128,rand(.268,.398),rand(-6,6))
                elif r.random()<.71:
                    item=r.choice(['brass_pot_01','ceramic_vase_03','jug_01'])
                    model(item,xx+b,-13.43,j+.048,.24,.221,rand(.21,.41),rand(-40,80))
    model('vintage_cabinet_01',-4.62,-13.23,.062,2.04,.78,2.38,0)
    model('wooden_cutting_board',-.57,-11.17,1.293,.69,.36,.055,-8)
    model('wooden_spoon',-.1,-11.16,1.296,.276,.082,.026,33)
    model('jug_01',.46,-11.23,1.298,.313,.208,.28,23)
    model('wine_bottles_01',2.45,-11.53,1.29,.87,.13,.455,0)
    model('brass_pot_01',3.31,-11.3,1.29,.353,.36,.31,12)
    model('food_apple_01',-.74,-11.21,1.347,.109,.106,.102,113)
    model('lemon',-.52,-11.16,1.347,.083,.086,.091,37)
    for x,y in [(-3.9,-6.76),(3.8,-7.45),(-4.4,-10.54)]:
        model('round_wooden_table_01',x,y,.06,1.57,1.57,.93)
        lamp(x,y,1.,525)
        model('jug_01',x-.26,y+.075,1.,.26,.182,.238,42)
        for j in range(3):
            a=2*pi*j/3
            model('bar_chair_round_01',x+cos(a),y+sin(a),.06,.48,.48,.63,rand(0,89))
            model('wooden_bowl_01',x+.49*cos(a),y+.49*sin(a),1,.25,.25,.11)
    for xx in [-5.6,-2.52,0,2.52,5.6]:
        box(xx,-13.68,1.98,.22,.33,3.98,'Timber',BEAM)
        beam((xx,-13.72,2.6),(xx,-12.56,3.9),.18)
    for yy in [-6,-9,-12]:
        box(5.74,yy,1.94,.27,.25,3.9,'Timber',BEAM)
        beam((5.71,yy,2.44),(4.33,yy,3.83),.2)
    for yy in [-5.82,-8.78,-12.83]:
        box(-5.72,yy,1.94,.27,.25,3.9,'Timber',BEAM)
    for xx in [5,4.1]:
        model('wine_barrel_01',xx,-12.9,.06,.82,.83,1.04)
    for xx in (5.24,4.65):
        model('wooden_crate_01',xx,-12.71,1.10,.61,.51,.46)
    for s in [-1,1]:
        for yy in [-6,-9,-12]:
            beam((s*5.61,yy,2.54),(s*4.43,yy,3.92),.137,'Oak',BEAM)
    for x in [-3.6,.6,4.6]:
        cable((x,-8,3.92),(x,-8,2.85),.04,.026)
        lamp(x,-8,2.41,3850,5.5)
    for x in [-4.78,4.8]:
        cargo(x,-3.36);pot(x-.86,-3.24,.014,.61)
    for x in [-5.6,-1.7,1.7,5.6]:
        beam((x,-4,2.55),(x,-2.61,3.42),.12)
        beam((x,-4,3.49),(x,-2.50,3.49),.12)
    box(0,-3.15,3.56,12.35,1.78,.11,'Timber',BEAM)
    gallery()
    beam((1.33,-3.65,3.14),(1.33,-2.04,3.14),.12)
    box(1.33,-2.63,2.68,.12,1.04,.64,'Floor',BEAM)
    # The inn's hanging brass lantern crest in an iron frame.
    for s in [-1,1]:
        q=1.33+s*.075
        rope_loop(q,-2.63,2.68,.243,.027,1,(.78,.44,.155),'Iron')
        for side in [-1,1]:
            box(q,-2.63+side*.452,2.68,.037,.048,.591,'Iron',(.43,.279,.082))
            box(q,-2.63,2.68+side*.294,.037,.94,.037,'Iron',(.43,.279,.082))
        for y in [-2.982,-2.278]:
            beam((q,y,2.953),(q,y,3.14),.025,'Iron')
        box(q+s*.014,-2.63,2.68,.024,.195,.245,'Glow',(.53,.216,.047))
        for dz in [-.138,.138]:box(q+s*.032,-2.63,2.68+dz,.032,.279,.041,'Iron',GOLD)
    # Oak dresser against the east wall, within sight of the bar.
    for yy in [-11.56,-9.41]:
        box(5.58,yy,1.21,.38,.115,2.34,'Oak',BEAM)
    for z in [.41,.99,1.58,2.16]:
        box(5.57,-10.48,z,.43,2.23,.093,'Oak',BEAM)
        for k in range(4):
            q=-11.29+.516*k
            if (k+round(z*2))%3==0:
                model('brass_pot_01',5.51,q,z+.047,.31,.29,.26,90)
            elif k%2:
                for j in range(3):model('wooden_bowl_01',5.5,q,z+.048+.052*j,.291,.302,.143,0)
            else:model('jug_01',5.55,q,z+.047,.19,.28,.241,90)
    for j in range(3):
        model('wine_barrel_01',-5.22,-9.17-j*.83,.067,.78,.76,.98,0)
    for yy in [-6.25,-8.63,-11.05]:
        cable((-5.52,yy,2.05),(-5.52,yy,3.43),.01,.026)
        lamp(-5.52,yy,1.92,410)
inn()
model('standing_chalkboard_01',-2.2,-2.48,.01,.77,.56,1.18,13)
pot(-3.15,-3.27,.02,.5)
model('wooden_broom',3.12,-3.53,.017,.54,.224,1.49,31)
model('wooden_ladder',-12.31,-3.73,.02,1.34,.81,2.3,0)
for x in [-42,-33,-24,-15,10.8,20.2,29.3,38.5,47.9,57,66]:
    cottage(x,rand(-5.3,-4.36),0,rand(7.37,8.84),rand(7.56,9.9),r.choice([6.46,7.87,9.64,10.43,12.32]))
for depth in range(1,5):
    y=-13.-depth*10.4;z=depth**1.13*3.87
    box(4,y+.34,z/2-2,129,12,z+3.99,'Cliff')
    for j in range(-5,7):
        x=j*9.98+rand(-.8,.8)
        if r.random()>.19:cottage(x,y+rand(2,5.3),z,rand(6.3,8.96),8,rand(6.5,10.1),False)
        tree(x+4,y+4.4,z-.23,rand(6,14))
        if j%2==0:model('jacaranda_tree',x-3,y+rand(.4,6),z-.71,7,7,9,rand(0,360))
for x in [-20,-7,7.35,25.25,44]:
    # Keep close leaves attached to real branches rather than using a distant LOD.
    cylinder(x,-3.32,-.06,.225,3.06,'Oak',(.36,.304,.223),16,.138)
    for j in range(11):
        a=j*2.4
        yy=-3.29+1.93*sin(a)
        xx=x+1.86*cos(a)
        ez=4.82+.61*cos(a*3.3)
        beam((x,-3.32,2.34+j*.047),(xx,yy,ez),.143,'Oak',(.37,.295,.171))
        bush(xx,yy,ez-.68,2.29)
        bush(xx-.55*cos(a),yy-.55*sin(a),ez-.73,1.71)
    for j in range(3):pot(x+rand(-1,1),-2.91,.013,rand(.36,.58))
# Cloth awnings, lines made from individual rope segments, baskets and produce.
def market(x,y,c):
    for i in [-1,1]:
        for j in [-1,1]:
            beam((x+i*1.83,y+j*.87,0),(x+i*1.83,y+j*.87,2.92-j*.21),.09)
        beam((x+i*1.83,y-.9,3.12),(x+i*1.83,y+1.18,2.67),.099)
    for j in [-1,1]:beam((x-1.91,y+j*.87,2.86-j*.21),(x+1.91,y+j*.87,2.86-j*.21),.101)
    colors=r.random()
    for i in range(120):
        a,b=x-2+i/30,x-2+(i+1)/30
        def cover(q,t):
            f=(q-x)*pi
            sag=.21*cos(f*.25)+.108*sin(t*pi)+.029*cos(f*5+t)+.012*sin(f*14)
            return (q,y-1.17+t*2.39,3.24-.57*t-sag)
        col=mul(c if (colors<.38 or (i//12)%2) else LINEN,.95+.05*cos(i*pi/6))
        for j in range(8):
            lo=j/8;hi=lo+.125
            def lift(t):return .36*sin(t*pi)+.14*t
            face('Canvas',[cover(a,lo),cover(b,lo),cover(b,hi),cover(a,hi)],col,[(i*.03,lo*2),((i+1)*.03,lo*2),((i+1)*.03,hi*2),(i*.03,hi*2)],[lift(lo),lift(lo),lift(hi),lift(hi)])
        def hem(q):
            return add(cover(q,1),(.021*sin(q*9),.056*cos(q*12),-.186-.06*sin(2.5*pi*(q-x))**2))
        face('Canvas',[cover(a,1),cover(b,1),hem(b),hem(a)],col,[(i*.03,0),((i+1)*.03,0),((i+1)*.03,.185),(i*.03,.185)],[.14,.14,1.,1.])
        beam(hem(a),hem(b),.011,'Canvas',mul(LINEN,.85))
    box(x,y,.9,3.7,1.32,.14,'Oak')
    box(x,y+.614,.82,3.7,.095,.15,'Oak',BEAM)
    for k in range(4):box(x,y-.51+.32*k,.986,3.7,.305,.028,'Oak',mul(LINEN,rand(.68,1.)))
    for k in [-1,1]:
        beam((x+k*1.83,y+.87,2.52),(x+k*1.37,y+.87,2.71),.06)
        beam((x+k*1.83,y+.87,2.56),(x+k*1.83,y+.87,1.99),.011,'Iron')
    for i in range(5):
        cx=x-1.4+i*.7
        model('wooden_crate_01',cx,y,0,.68,.94,.87,rand(-4,4))
        if (x==15.4 or x==-16) and i not in (0,4):
            model(r.choice(['jug_01','ceramic_vase_03','brass_pot_01']),cx,y+.25,1.015,.29,.26,rand(.27,.53),rand(-60,60))
            model('wooden_bowl_01',cx-.1,y-.16,1.015,.32,.32,.125,12)
            continue
        model('wicker_basket_01',cx,y+.19,1.015,.64,.59,.22,rand(-15,15))
        fruit=['food_apple_01','food_pomegranate_01','lemon'][(i+int(x))%3]
        for k in range(21):
            a=2*pi*k/(10 if k<10 else 7 if k<17 else 4)+.47
            rad=.218 if k<10 else .137 if k<17 else .067
            xx=cx+rad*cos(a);yy=y+.19+rad*sin(a)
            fz=(1.143 if k<10 else 1.214 if k<17 else 1.292)+rand(-.018,.016)
            s=rand(.086,.126)
            model(fruit,xx+.012*sin(3*k),yy+.012*cos(4*k),fz-.017,s,s*rand(.81,.98),s*rand(.82,1.26),rand(0,359))
        model('wicker_basket_02',cx,y-.384,1.013,.55,.31,.255,rand(-12,10))
    if x in (9.3,-8.1):
        pot(x+1.91,y+.96,.012,.39)
        model('wicker_basket_02',x+1.16,y+1,.014,.58,.52,.45,21)
        model('wooden_crate_02',x-1.18,y+1,.013,.88,.53,.44,2)
    lamp(x+1.61,y+.66,1.98,60)
for x,col in [(-16,JADE),(-8.1,OCHRE),(9.3,RED),(15.4,JADE),(28,OCHRE),(34,RED)]:
    market(x,-1.8,mul(col,.72))
for x in (11,30,-15):
    lamp_standard(x)
    cable((x,3.73,4.13),(x+4,-4.3,6.24),.83,.032)
    for i in range(1,11):
        t=i/11;k=x+4*t;y=3.73-8.03*t;z=4.13+2.11*t-sin(pi*t)*.83
        pts=[(k-.124,y+.25,z),(k+.12,y-.25,z),(k+.13,y+.075,z-.51)]
        face('Linen',pts,[OCHRE,LINEN,JADE,RED][i%4])
    lamp(x,3.73,4.3,0)
# Scanned headlands. Stagger outcrops in depth, turn their broken faces to the bay.
def rock(x,y,z,scale,heading=0,rough=False):
    a=rand(.81,1.22)*scale
    b=rand(.65,1.02)*scale
    c=rand(.45,.83)*scale
    model('boulder_01' if rough else 'namaqualand_boulder_03',x,y,z,a,b,c,heading)
def ledge(x,y,z,w,h,ang=0):
    model('namaqualand_cliff_01',x,y,z,w*.65,w,h,ang)
# Distant massing stays below the atmosphere and the projecting rock scans.
for i in range(4):
    model('coastal_cliff_02',-91,-32+i*13,-4,18,37,18+i*2,-17)
    model('coast_rocks_02',-79,-21+i*14,-2.16,22,18,1.81,-18)
for i in range(22):
    x=-157+14*i
    model('coastal_cliff_04',x,rand(-116,-91),-12,rand(80,131),rand(43,60),rand(42,72),rand(-23,25))
    model('namaqualand_cliff_01',x,rand(-84,-63),-4,rand(32,75),rand(26,41),rand(25,49),rand(-31,33))
for x,y,d in [(-107,95,24),(-131,44,43),(174,158,26),(137,110,15),(-113,134,17)]:
    for j in range(8):
        ledge(x+rand(-23,23),y+rand(-15,15),-7,rand(23,38),rand(10,d+9),rand(-60,59))
for side in [-1,1]:
    for j in range(12):
        y=-82+j*7.7
        x=side*rand(59,76)
        ledge(x,y,-5,rand(22,38),rand(13,22),rand(-28,28))
        for k in range(2):
            rock(x-side*9,y+rand(-6,6),-4,rand(11,21),rand(-120,120),True)
for j in range(26):
    x=rand(-54,63)
    model('jacaranda_tree',x,rand(-53,-33),rand(10,14),rand(8,15),rand(9,14),rand(12,21),rand(-75,80))
for j in range(48):
    tree(rand(-61,56),rand(-52,-43),rand(12,15),rand(9,18))
# A continuous arch core behind the scans. Rounded ledges extend past the joins.
def arch():
    count=72
    rings=[]
    for i in range(count+1):
        a=pi*i/count
        row=[]
        for j in range(24):
            b=j*pi/12
            erode=.59*sin(a*22+cos(b*3))+.31*sin(a*33+2*b)+.13*sin(11*b+53*a)
            rad=15.3+(4.36+.7*cos(a*3+1))*sin(b)+erode
            xx=69+(6.6+erode)*cos(b)+.84*sin(a*4)
            yy=24+rad*cos(a)
            zz=-3.3+rad*sin(a)*1.1+.44*cos(5*a+2*b)
            row.append((xx,yy,zz))
        rings.append(row)
    for i in range(count):
        for j in range(24):
            p,q=rings[i],rings[i+1]
            u=i*.103;v=j*.186
            pts=[p[j-1],q[j-1],q[j],p[j]]
            face('Cliff',pts,(.35,.39,.39),[(u,v),(u+.103,v),(u+.103,v+.186),(u,v+.186)])
    for i in range(6,68,2):
        x,y,z=rings[i][11]
        rock(x+1.4,y,z-2.33,rand(5.4,8.25),rand(0,175),i%4==0)
    for i in range(11,63,3):
        x,y,z=rings[i][9]
        ledge(x,y,z-4.1,rand(5,9),rand(4.4,6.6),rand(-50,44))
        if i%2==0:bush(x-.19,y,z-.13,rand(1.7,3.22))
    for j in range(8):
        x,y,z=rings[28+j*2][6]
        model('coast_land_rocks_03',x,y,z-1.65,7,5,rand(1.9,3.),rand(-38,38))
arch()
for x,y in [(66,6),(72,41),(62,43),(65,49),(67,-4),(59,0),(66,57),(68,64)]:
    ledge(x,y,-4.,rand(15,21),rand(17.5,22),rand(-28,30))
    for j in range(4):
        rock(x+rand(-8,-3),y+rand(-3,4),rand(-4,4),rand(9,15),rand(-85,92),j%2)
for i in range(18):
    a=2*pi*i/18
    xx,yy=65+6*cos(a),43+4*sin(a)
    rock(xx,yy,rand(8.7,10.4),rand(8,11),rand(-60,59),i%3)
    if i%2:bush(xx,yy,rand(13.45,14.53),rand(2.4,4))
for j in range(26):
    x,y=rand(46,58),rand(38.5,60)
    model('coast_land_rocks_03',x,y,rand(-3,-1.91),rand(7,14),rand(6,10),rand(2,4),rand(-38,38))
for j in range(17):
    rock(rand(52,59),rand(36,55),rand(-3,-1.74),rand(4,9),rand(-60,60),True)
for j in range(6):ledge(58,-46+j*9,-3,rand(16,28),rand(13,20),rand(-36,50))
for j in range(17):rock(rand(-58,-42),rand(-22,5),-2,rand(4,12),rand(-90,90))
x,y,z=64,39,16.3
beacon(x,y,z)
for j in range(9):tree(x+rand(-1,6),y+rand(4,10),rand(9,12),rand(6,8))
for i in range(34):
    xx=rand(-45,-31)
    yy=rand(-4,3.8)
    tree(xx,yy,-1,rand(6,13))
    bush(xx,yy,-.38,rand(2,6))
for x,y,z,w,d,h,yaw in models['jacaranda_tree']:
    close=(z<1)
    for j in range(14 if close else 5):
        a=j*2.4
        xx=x+cos(a)*w*rand(.12,.35)
        yy=y+sin(a)*d*rand(.12,.35)
        zz=z+h*rand(.39,.66)
        if close:
            beam((x,y,z+h*.26),(xx,yy,zz+1),.115,'Timber',BEAM)
        bush(xx,yy,zz,w*rand(.43,.64))
for x,y,z,w,d,h,yaw in models['fir_sapling']:
    if (abs(x)<80 and -53<y<70) or r.random()<.31:
        model('shrub_02',x,y,z+h*.14,w*1.35,d*1.35,h*.82,yaw)
        if abs(x)<80 and -56<y<73:
            model('shrub_02',x,y,z+h*.32,w,d,h*.64,yaw+132)

# Salt-tolerant vegetation clings to breaks in the rock, with no change to the silhouettes.
for i in range(54):
    a=2*pi*i/54
    x=62+4.5*cos(a)
    y=42+6.6*sin(a)
    bush(x,y,11.31+sin(2.84*a),rand(2.7,4.71))
for i in range(58):
    x=rand(-54,56)
    bush(x,rand(-38,-26),rand(7,11),rand(4,8))
for i in range(38):
    y=rand(-34,4)
    bush(rand(45,50),y,rand(2,7),rand(4,7))
# The narrowing strait behind the arch. A lower, broken line of shoals beyond.
for x,y,s in [(176,73,23),(181,84,17),(197,36,19),(221,27,27),(249,19,29),
              (110,208,19),(85,218,14),(-67,233,27),(-72,189,19)]:
    for j in range(4):
        model('namaqualand_cliff_01',x+rand(-9,9),y+rand(-9,9),-5,
              s*rand(.79,1.34),s*rand(1.05,1.76),s*rand(.42,1.02),rand(-77,77))
    for j in range(5):
        rock(x+rand(-22,22),y+rand(-20,20),-3.1,rand(6,14),rand(-64,67),j%2)
model('ship_pinnace',129.5,46.6,-3.36,17.6,4.2,13.87,-61)
model('ship_pinnace',17,175,-3.55,18.3,4.3,15.,16)
for i in range(15):
    model('coast_land_rocks_03',rand(54,63),rand(35,52),-2.22,rand(6,13),rand(5,9),rand(1.24,2.38),rand(0,177))
# A hillside belfry and louvred arched openings above the fish market.
cx,cy=16.4,-26.3
box(cx,cy,14.,4.46,4.46,24.,'Lime',(.94,.82,.59))
for side in [-1,1]:
    for j in range(3):
        q=cx+(j-1)*1.13
        box(q,cy+side*2.235,24,.76,.14,2.51,'Oak',(.075,.067,.053))
        box(cx+side*2.235,cy+(j-1)*1.13,24,.14,.76,2.51,'Oak',(.075,.067,.053))
        for k in range(13):
            box(q,cy+side*2.33,22.86+k*.18,.73,.11,.078,'Oak',BEAM)
            box(cx+side*2.33,cy+(j-1)*1.13,22.86+k*.18,.11,.73,.078,'Oak',BEAM)
    for k in range(4):
        xx=cx+side*2.251
        box(xx,cy-1.67+1.11*k,24,.2,.17,3.54,'Rubble',LINEN)
        box(cx-1.67+1.11*k,cy+side*2.251,24,.17,.2,3.54,'Rubble',LINEN)
for z in [19.25,22.31,25.79,26.06]:
    box(cx,cy,z,4.97,4.97,.28,'Rubble',LINEN)
for i in range(4):
    a=pi*.25+i*pi*.5
    b=a+pi*.5
    face('Slate',[(cx+3.82*cos(a),cy+3.82*sin(a),26.21),(cx+3.82*cos(b),cy+3.82*sin(b),26.21),(cx,cy,31.42)],(.48,.52,.59))
cylinder(cx,cy,31.03,.07,2.1,'Iron',GOLD)
# Trees break the far roofline where the harbour backs into the cliffs.
for j in range(34):
    xx=rand(-54,51); yy=rand(-56,-46)
    model('shrub_02',xx,yy,rand(15,21),rand(7,12),rand(7,12),rand(9,17),rand(0,360))
# Quayside wear has its own seed. Adding details here won't move any buildings.
wear=random.Random(243801)
w=wear.uniform
# A hand-knotted net is drying from the pier rail. Two crossing families of
# threads share the same drape, with a dark weighted foot and faded cork floats.
def fishing_net(start,end):
    def net(u,v):
        y=start+u*(end-start)
        edge=.685-.23*sin(pi*u)
        return (3.578+.29*sin(v*1.7)+.043*sin(23*u+v*2)*v,y,
                edge-v*(1.17+.077*sin(16*u)+.07*sin(8*u)))
    for sign in [-1,1]:
        for i in range(-14,38):
            curve=[]
            for j in range(27):
                v=j/26;u=(i+sign*13*v)/36
                if 0<=u<=1:curve.append(net(u,v))
            if len(curve)>1:cord(curve,.006,(.245,.203,.128),'Plain',5)
    cord([net(i/48,1) for i in range(49)],.026,(.223,.169,.103))
    for j in range(11):
        x,y,z=net((.5+j)/11,0)
        cylinder(x,y,z-.076,.052,.113,'Timber',(.76,.38,.16) if j%3==0 else (.81,.697,.47),10,.045)
        cylinder(x,y,z-.052,.054,.021,'Iron',(.19,.132,.095),10)
for i in [1,4]:
    fishing_net(4.8+i*2.91,4.8+(i+1)*2.91)
# Faded iron steps down the near face of the jetty.
for y in [12.4,12.88]:
    for z in [-.22,-.86]:
        beam((3.47,y,z),(3.932,y,z),.065,'Iron',(.137,.101,.064))
    tube=[(3.92,y,-1.69)]+[(3.76+.16*cos(pi*i/16),y,.37+.16*sin(pi*i/16)) for i in range(17)]+[(3.6,y,-.15)]
    cord(tube,.058,(.155,.132,.115),'Iron')
for k in range(6):
    z=.085-.275*k
    beam((3.92,12.38,z),(3.92,12.9,z),.057,'Iron',(.256,.19,.127))
# Irregular drifts of fallen leaves, grit and small weeds collect in the verge.
for cx in [-19,-11,-7.75,-4.,6.85,13,16,27,34]:
    for cy in [-.61,3.54]:
        for j in range(46):
            x=cx+wear.gauss(0,.92);y=cy+wear.gauss(0,.31)
            a=w(0,2*pi);rad=w(.019,.071)
            z=.009+w(-.006,.012)
            p=(x,y,z);long=(cos(a)*rad,sin(a)*rad,.003);wide=(-sin(a)*rad*.39,cos(a)*rad*.39,-.008)
            c=wear.choice([(.37,.205,.048),(.289,.217,.108),(.222,.173,.087),(.214,.245,.089)])
            for sign in [-1,1]:
                face('Linen',[sub(p,long),sub(p,mul(wide,sign)),add(p,long)],mul(c,w(.53,1.)))
        for j in range(12):
            x=cx+w(-1.6,1.6);y=cy+w(-.21,.21)
            rr=w(.011,.041)
            cylinder(x,y,-.013,rr,.01+rr*.55,'Rubble',mul(LINEN,w(.23,.61)),6,rr*.46)
    for j in range(10):
        x=cx+w(-1.,1.);y=4.07+w(-.03,.026)
        for k in range(16):
            a=w(0,2*pi);dx=w(.021,.102)*cos(a);dy=w(.021,.082)*sin(a)
            face('Linen',[(x-.009,y-.003,-.02),(x+.009,y+.003,-.02),(x+dx,y+dy,w(.04,.205))],(.14,.155,.037))
# Fresh citrus in a cooper's bucket beside a crate at the edge of the street.
model('wooden_bucket_01',-5.22,2.566,.013,.412,.397,.462,-28)
for j in range(12):
    a=2*pi*j/7
    rad=.128 if j<7 else .064
    model('food_apple_01',-5.22+cos(a)*rad,2.566+sin(a)*rad,.271+(j//7)*.061,.113,.098,.104,j*51)
model('wicker_basket_02',-7.15,3.03,.018,.625,.43,.341,-27)
model('wine_bottles_01',-7.185,3.093,.064,.242,.212,.375,19)
model('wooden_broom',-8.94,-.87,-.02,.58,.25,1.524,15)
# Break up the band of bare rock above the tide line, with small ledges
# and scrub rooted in the clefts. Preserve the old silhouettes and sightlines.
for cx,cy,z in [(57,8,7.1),(60,1,13.4),(62,15,12.7),(61,21,14.3),(62,32,13.3),(60,40,12.6),(59,48,13.1),(59,52,10.6),(60,63,8.3)]:
    model('namaqualand_boulder_03',cx,cy,z-2.85,5.75,6.21,3.46,w(-28,28))
    for j in range(7):
        scale=w(1.11,3.13)
        model('shrub_02',cx+w(-1.2,1.32),cy+w(-2.01,2.),z-w(.59,1.16),scale*1.34,scale,scale*.93,w(-180,180))
for cx,cy in [(58,4),(56,10),(58,39),(52,46),(54,53)]:
    for j in range(6):
        size=w(1.4,5.2)
        model('coast_rocks_02',cx+w(-3,3),cy+w(-4.,4.),-1.79,size*1.15,size,w(.74,2.6),w(-180,180))
# Evergreen foliage rises above the ledges and breaks the horizontal ridge.
for xx,yy,zz in [(53,1,7.7),(55,6,9.3),(59,12,10.3),(63,21,12.4),(62,29,12.9),(60,35,12.6),(59,42,12),(55,51,9.7),(54,58,8.2)]:
    for j in range(3):
        scale=w(4.3,7.7)
        model('jacaranda_tree',xx+w(-1.6,2.1),yy+w(-2.2,2.2),zz-w(1.3,3.7),scale*.96,scale*.86,scale,w(-180,180))
# Drainage channels use short runs of mismatched stone, with occasional iron grates.
for j in range(128):
    x=-22.5+.548*j
    if j%19==7:
        box(x,2.116,.007,.53,.215,.041,'Iron',(.039,.039,.037))
        for g in range(11):
            box(x-.241+g*.0482,2.116,.033,.019,.212,.021,'Iron',(.132,.103,.071))
        for side in (-1,1):
            box(x,2.116+side*.109,.029,.531,.036,.031,'Iron',(.105,.092,.073))
    else:
        box(x,2.116,.003,.538,.222,.036,'Stone',mul((.499,.464,.416),w(.55,1.05)),w(-.38,.38))
exec((Path(__file__).resolve().parent/'residents.py').read_text(encoding='utf-8'))
exec((Path(__file__).resolve().parent/'greenery.py').read_text(encoding='utf-8'))
folder=Path(__file__).resolve().parents[1]/'Content'/'Layout'
folder.mkdir(exist_ok=True,parents=True)
with (folder/'coast.bin').open('wb') as out:
    wr=out.write
    wr(struct.pack('<ii',35027,len(sections)))
    for name,(pts,idx) in sections.items():
        wr(struct.pack('<48siii',name.encode(),len(pts)//48,len(idx)//4,0));wr(pts);wr(idx)
    wr(struct.pack('<i',len(models)))
    for name,locations in models.items():
        if (folder.parents[1]/'Art'/'Models'/('hi_'+name+'.glb')).is_file():name='hi_'+name
        wr(struct.pack('<48si',name.encode(),len(locations)))
        for v in locations:wr(struct.pack('<7f',*v))
    wr(struct.pack('<i',len(lights)))
    for light in lights:wr(struct.pack('<5f',*light))
print('Layout',len(sections),'surfaces',sum(len(i) for i in models.values()),'instances',sum(len(idx)//12 for _,idx in sections.values()),'triangles')
