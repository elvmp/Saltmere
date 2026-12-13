"""Silhouette, joinery and individual tile courses for the harbor district."""
def tiled_roof(x,y,z,width,depth,rise,material,tint):
    # Channel pans and overlapping, tapered half-round covers. Each exposed
    # lower edge has thickness and a cast shadow. Generators use private seeds.
    pr=random.Random(round((x+231.8)*1000+271*y))
    pick=pr.uniform
    span=width+.8
    slope=math.hypot(depth*.5+.48,rise)
    n=max(3,round(span/.287))
    rows=max(2,round(slope/.361))
    spacing=span/n
    left=x-span*.5
    def pan(a,b,c,d,mat,col,lo,hi):
        face(mat,[a,b,c,d],col,[(lo,0),(hi,0),(hi,.235),(lo,.235)])
    for sign in (-1,1):
        up=(0.,-sign*(depth*.5+.48)/slope,rise/slope)
        normal=(0.,sign*up[2],abs(up[1]))
        start=(left,y+sign*(depth*.5+.48),z+.003)
        def point(u,v,h):
            return add(add(add(start,(u,0,0)),mul(up,v)),mul(normal,h))
        if sign==-1 and y<-16.:continue
        tile=material=='Tile'
        for j in range(rows):
            v0=slope*j/rows
            v1=slope*(j+1)/rows+.035
            for i in range(n):
                u=i*spacing
                jitter=pick(-.028,.018)
                end=v0+jitter
                off=pick(.02,.72)
                if tile:
                    col=mul((.955,.468,.219),pick(.49,1.08))
                    # Shallow, dished drainage channel below the cover.
                    l1=point(u,end,.047);m1=point(u+spacing*.5,end,.024);r1=point(u+spacing,end,.047)
                    l2=point(u,v1,.03);m2=point(u+spacing*.5,v1,.009);r2=point(u+spacing,v1,.03)
                    pan(l1,m1,m2,l2,'Render',col,off,off+.125)
                    pan(m1,r1,r2,m2,'Render',col,off+.125,off+.25)
                    # The end of a pantile is a small arch, not a square block.
                    a0=pick(.067,.082)
                    tile_tint=mul((.98,.411,.163),pick(.54,1.09))
                    def cap(t,a,inner=0.):
                        radius=a0-t*.012-inner
                        return point(u+radius*cos(a),end+(v1-end)*t,.049-.018*t+radius*sin(a))
                    segs=6 if y>-15 else 3
                    for k in range(segs):
                        a=pi*k/segs;b=pi*(k+1)/segs
                        pan(cap(0,a),cap(0,b),cap(1,b),cap(1,a),'Render',tile_tint,off+.12*a,off+.12*b)
                        if (j==0 or y>-15):
                            face('Rubble',[cap(0,a),cap(0,b),cap(0,b,.014),cap(0,a,.014)],mul(tile_tint,.85))
                else:
                    l=u+.003;rgt=u+spacing-.003
                    c=mul((.432,.489,.574),pick(.682,1.06))
                    p=[point(l,end,.048),point(rgt,end,.048),point(rgt,v1,.011),point(l,v1,.011)]
                    # Preserve fine stone grain without repeating a large stain per slate.
                    tex=[(off,j*.121),(off+.098,j*.121),(off+.098,(j+1)*.121),(off,(j+1)*.121)]
                    face('Render',p,c,tex)
                    face('Weathered',[p[0],p[1],point(rgt,end,.024),point(l,end,.024)],mul(c,.59))
                    face('Weathered',[p[1],p[2],point(rgt,v1,0),point(rgt,end,.024)],mul(c,.48))
        # Rafter tails, a shaped cornice and bronze gutter with turned brackets.
        if sign==1 and y>-16:
            edge=y+depth*.5+.48
            def gutter(i):
                a=pi*i/10
                return edge+.113+.104*cos(a),z-.041-.104*sin(a)
            for k in range(10):
                face('Iron',[(left,*gutter(k)),(left+span,*gutter(k)),(left+span,*gutter(k+1)),(left,*gutter(k+1))],(.151,.181,.144))
            for i in range(1,n,3):
                q=left+i*spacing
                cord([(q,*gutter(k)) for k in range(11)],.024,(.336,.229,.109),'Iron',6)
                beam((q,edge-.5,z-.53),(q,edge+.054,z-.147),.071,'Oak',BEAM)
            pipe_x=left+span-.69
            pipe=[(pipe_x,edge+.1,z-.08),(pipe_x,edge+.1,z-.36),(pipe_x,edge-.088,z-.55),
                  (pipe_x,edge-.223,z-.73),(pipe_x,edge-.223,.376),(pipe_x,edge-.137,.227),(pipe_x,edge+.031,.168)]
            cord(pipe,.097,(.136,.186,.157),'Iron',12)
            for k in range(1,int(z),2):cylinder(pipe_x,edge-.223,k,.061,.079,'Iron',(.41,.234,.118),12)
    # Segment the ridge instead of a single smooth bar.
    pieces=max(3,round(span/.51))
    for j in range(pieces):
        x0=left+j*span/pieces;x1=x0+span/pieces+.027
        def ridge(u,t):
            a=pi*t/9
            rr=.176-u*.025
            return (x0 if not u else x1,y+rr*cos(a),z+rise+.068+rr*sin(a))
        c=mul((.86,.332,.126) if material=='Tile' else (.53,.59,.63),pick(.75,1.12))
        for k in range(9):face('Render',[ridge(0,k),ridge(1,k),ridge(1,k+1),ridge(0,k+1)],c)
    # Chimney pots, cowl bands and a stepped brick cap.
    xx=x-width*.27
    for side in (-1,1):
        q=y-.65+side*.21
        cylinder(xx,q,z+rise+1.31,.148,.421,'Render',(.76,.285,.136),16,.116)
        for t in (1.36,1.625,1.697):
            cylinder(xx,q,z+rise+t,.144,.037,'Render',(.805,.354,.17),16)
        cylinder(xx,q,z+rise+1.737,.094,.003,'Plain',(.009,.007,.006),16)

def beacon(x,y,z):
    pick=random.Random(631).uniform
    brass=(.655,.392,.136)
    copper=(.077,.316,.242)
    black=(.066,.068,.054)
    mortar=(.355,.295,.221)
    def lathe(h,r,height,upper,mat,col,N=64):
        cylinder(x,y,z+h,r,height,mat,col,N,upper)
    def pt(r,a,h):return x+r*cos(a),y+r*sin(a),z+h
    def arc(r,a,b,h,n=36):
        return [pt(r,a+(b-a)*j/n,h) for j in range(n+1)]
    def mould(h,r,w,mat='Stone',c=LINEN):
        for dh,rr,hh,r2 in [(0,0,.25,.49),(.25,.49,.5,.5),(.75,.5,.25,0)]:
            lathe(h+dh*w,r+rr*w,hh*w,r+r2*w,mat,c)
    # A battered rubble footing, individual ashlar courses, dressed stone copings.
    lathe(-4,5.51,5.74,4.76,'Masonry',mortar)
    for k in range(10):
        h=-2.18+k*.392
        radius=4.83+(1.74-h)*.127
        n=34-k%3
        for j in range(n):
            a=2*pi*(j+.5*(k%2))/n;b=a+2*pi/n-.005
            r=radius+pick(-.022,.052)
            col=mul((.84,.77,.624),pick(.48,1.04))
            face('Stone',[pt(r,a,h),pt(r,b,h),pt(r-.046,b,h+.375),pt(r-.046,a,h+.375)],col)
    mould(1.59,4.776,.27)
    # Small seams and staggered patches break up the plaster in grazing light.
    def radius(h):return 3.34-.081*(h-1.)
    lathe(1.,radius(1)-.024,14.55,radius(15.55)-.024,'Weathered',(.88,.805,.693),88)
    for j in range(46):
        h=1.86+.298*j
        n=42 if j<25 else 36
        for k in range(n):
            a=(k+.5*(j%2))*2*pi/n;b=a+2*pi/n
            r0=radius(h)+pick(-.006,.018)
            r1=r0-.024
            col=mul((1.,.945,.794),pick(.78,1.029)*(.91+.086*sin(a*12)+.056*sin(a*6+h*.68)))
            mat='Weathered' if pick(0.,1.)<.026 else 'Render'
            v=h*.277;u=a*1.23
            face(mat,[pt(r0,a,h),pt(r0,b,h),pt(r1,b,h+.294),pt(r1,a,h+.294)],col,
                 [(u,-v),(u+.177,-v),(u+.177,-v-.081),(u,-v-.081)])
    for h in [1.907,2.14,6.019,10.193,14.636]:
        mould(h,radius(h)+.006,.21 if h<3 else .132,'Rubble',(.81,.758,.648))
    # Radial, recessed-looking slit windows with stone arch blocks and iron muntins.
    for a0 in [3.51,5.08,1.94,.37]:
        for level,h in enumerate([2.62,6.98,11.38]):
            a=a0+(level%2)*.31
            r=radius(h)
            w=.417
            def slab(d,off,up,thick,width,height,mat,col):
                loc=add(pt(r+d-.081*up,a,h+up),(-sin(a)*off,cos(a)*off,0))
                box(*loc,thick,width,height,mat,col,a*180/pi)
            slab(.069,0,.78,.118,w*2,1.53,'Panes',(.019,.032,.034))
            for s in (-1,1):
                for k in range(5):slab(.054,s*(w+.083),.161+.31*k,.351,.178,.296,'Rubble',LINEN)
            for k in range(11):
                start=k*pi/11;end=(k+.971)*pi/11
                def top(rad,t):return add(pt(r+.046,a,h+1.549+rad*sin(t)),(-rad*cos(t)*sin(a),rad*cos(t)*cos(a),0))
                face('Rubble',[top(rr,t) for rr,t in [(w,start),(.617,start),(.617,end),(w,end)]],LINEN)
                p,q=top(.617,start),top(.617,end)
                back=(-.321*cos(a),-.321*sin(a),0)
                face('Rubble',[p,q,add(q,back),add(p,back)],mul(LINEN,.763))
                face('Panes',[pt(r+.038,a,h+1.549),top(w,start),top(w,end)],DARK)
            slab(.174,0,.76,.065,.044,1.53,'Iron',brass)
            for l in [.477,.947,1.48]:slab(.173,0,l,.063,w*2,.048,'Iron',brass)
            slab(.14,0,.006,.42,1.36,.174,'Stone',WHITE)
    # Cantilevered gallery on individual stone corbels and iron brackets.
    for i in range(28):
        a=i*pi/14
        beam(pt(2.192,a,13.66),pt(2.96,a,15.28),.152,'Rubble',LINEN)
        beam(pt(2.24,a,14.87),pt(3.08,a,15.32),.157,'Stone',SLATE)
    lathe(15.06,2.46,.38,3.04,'Rubble',LINEN)
    lathe(15.44,3.26,.37,3.22,'Stone',WHITE)
    mould(15.77,3.26,.23,'Rubble')
    for i in range(38):
        a=i*pi/19
        px,py,pz=pt(3.09,a,15.96)
        cylinder(px,py,pz,.032,1.24,'Iron',black,8)
        cylinder(px,py,pz+1.205,.052,.109,'Iron',brass,9,.044)
        cylinder(px,py,pz,.082,.158,'Iron',black,9,.046)
    for h in (16.15,16.568,17.19):
        cord(arc(3.09,0,2*pi,h,76),.049 if h<17 else .077,black,'Iron',7)
    lathe(16.,2.057,.613,2.032,'Iron',(.101,.144,.123))
    mould(16.49,2.051,.146,'Iron',copper)
    # Faceted lamp room. Thin annular prisms leave gaps to see the sea behind.
    lathe(16.66,.431,1.95,.431,'Glow',(.71,.34,.074))
    for j in range(25):
        v=j/24
        r=.691+.45*sin(pi*v)**.57
        lathe(16.74+1.79*v,r,.059,r+.057,'Glow',(.245,.113,.031) if j%3 else (.48,.266,.073))
    for i in range(18):
        a=i*pi/9;b=(i+1)*pi/9
        beam(pt(1.975,a,16.62),pt(1.975,a,18.86),.069,'Iron',black)
        beam(pt(1.976,a,16.64),pt(1.976,b,18.83),.028,'Iron',black)
    for h in [16.73,17.687,18.71,18.868]:
        cord(arc(1.977,0,2*pi,h,36),.064,black,'Iron',8)
    # Standing-seam copper dome, lantern vent, finial and an iron weather vane.
    mould(18.779,2.412,.149,'Iron',copper)
    def crown(a,t):return pt(.211+2.18*cos(t*pi*.5),a,18.921+1.651*sin(t*pi*.5))
    for i in range(40):
        a=i*pi/20;b=(i+1)*pi/20
        c=mul(copper,pick(.54,.91))
        for j in range(11):
            v=j/11;q=(j+1)/11
            face('Iron',[crown(a,v),crown(b,v),crown(b,q),crown(a,q)],c)
        cord([crown(a,t/11) for t in range(12)],.045,black,'Iron',6)
    lathe(20.47,.38,.536,.32,'Iron',copper,26)
    for h in (20.581,20.72,20.855,20.982):lathe(h,.431,.073,.34,'Iron',black,26)
    lathe(21.046,.473,.353,.028,'Iron',copper,28)
    lathe(21.31,.043,1.53,.031,'Iron',brass,10)
    beam((x,y-.97,z+22.21),(x,y+.97,z+22.21),.046,'Iron',black)
    face('Iron',[(x,y+1.04,z+22.21),(x,y+.58,z+22.39),(x,y+.58,z+22.04)],brass)
    face('Iron',[(x,y-.51,z+22.21),(x,y-.93,z+22.486),(x,y-.95,z+21.96)],brass)
    for i in range(43):
        a=i*2*pi/43
        px,py,pz=pt(4.614,a,1.815)
        cylinder(px,py,pz,.039,1.076,'Iron',black,8)
    for h in [2.41,2.858]:cord(arc(4.614,0,2*pi,h,86),.064,black,'Iron',8)

def gallery():
    pick=random.Random(22241).uniform
    # Deep bracketed gallery with mortised rails and turned balusters.
    y=-2.36
    oak=(.423,.254,.123)
    blue=(.123,.332,.269)
    brass=(.53,.333,.106)
    for k in range(52):
        x=-6.029+k*.236
        box(x,-3.15,3.623,.231,1.764,.057,'Timber',mul(oak,pick(.78,1.29)))
    for z,w,h,c in [(3.49,.162,.225,oak),(3.588,.193,.054,LINEN),(3.708,.135,.113,blue),(4.495,.102,.086,blue),(4.593,.159,.094,oak)]:
        box(0,y,z,12.244,w,h,'Timber',c)
        for s in (-1,1):box(s*6.045,-3.193,z,w,1.69,h,'Timber',c)
    def spindle(x,y):
        stations=[(3.77,.035),(3.846,.038),(3.887,.052),(3.923,.034),(4.001,.051),(4.067,.046),(4.175,.025),(4.274,.019),(4.338,.042),(4.386,.029),(4.47,.038)]
        for (z,r),(z1,r1) in zip(stations,stations[1:]):
            cylinder(x,y,z,r,z1-z,'Oak',blue,8,r1)
    for i in range(-4,5):
        x=i*1.506
        box(x,y,4.104,.126,.136,.996,'Oak',blue)
        for z,sz in [(3.852,.162),(4.433,.158),(4.677,.202)]:
            box(x,y,z,sz,sz,.052,'Timber',oak)
        cylinder(x,y,4.703,.079,.123,'Iron',brass,12,.016)
        if i<4:
            for j in range(1,8):spindle(x+j*1.506/8,y)
    for s in (-1,1):
        for j in range(1,9):spindle(s*6.045,y-j*.171)
    # A row of geraniums, trailing stems and hand-forged planter straps.
    for xx in [-4.78,-2.36,2.52,4.66]:
        box(xx,-2.154,4.188,1.13,.293,.251,'Oak',(.552,.278,.154))
        for q in (-.43,.43):
            box(xx+q,-2.,4.18,.047,.029,.26,'Iron',brass)
            beam((xx+q,-2.023,4.063),(xx+q,-2.34,4.063),.04,'Iron',DARK)
            beam((xx+q,-2.023,4.297),(xx+q,-2.34,4.52),.035,'Iron',DARK)
        for i in range(5):
            dx=xx-.43+.227*i
            model('fern_02',dx,-2.176,4.242,.48,.53,pick(.289,.487),pick(-48,93))
            base=pick(.38,.84)
            path=[(dx+.079*sin(q*.8),-1.947+.082*cos(q*.963),4.384-q*.093*base) for q in range(12)]
            cord(path,.011,(.155,.187,.047),'Timber',5)
            for k,p in enumerate(path):
                for sign in (-1,1):
                    edge=add(p,(.073*sign,.051,-.079))
                    mid=add(p,(.08*sign,.037,.005))
                    face('Linen',[p,mid,edge,add(p,(.015*sign,0,-.068))],(.141,.284,.037))
            for j in range(6):
                tx,ty,tz=dx+pick(-.09,.098),pick(-2.234,-1.944),pick(4.361,4.566)
                beam((dx,-2.129,4.268),(tx,ty,tz),.007,'Oak',(.182,.231,.034))
                for k in range(5):
                    a=k*2*pi/5
                    cylinder(tx+.018*cos(a),ty+.018*sin(a),tz,.022,.021,'Plain',(.686,.046,.017) if xx<0 else (.924,.407,.193),6,.013)
    # Two scrolls on the hanging tavern sign.
    for sign in [-1,1]:
        path=[]
        for j in range(46):
            a=1.68*pi*j/45
            r=.118*(1.-.85*j/45)
            path.append((1.33,-2.63+sign*(.227+r*cos(a)),3.278+r*sin(a)))
        cord(path,.023,brass,'Iron',7)
        px=1.33+.106*sign
        for offset in [-.076,.076]:
            beam((px,-2.63+offset,2.56),(px,-2.63+offset,2.799),.017,'Iron',DARK)
        for q in [-1,1]:beam((px,-2.63+q*.134,2.819),(px,-2.63,2.898),.027,'Iron',brass)
        beam((px,-2.746,2.68),(px,-2.514,2.68),.018,'Iron',DARK)
