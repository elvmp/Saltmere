"""Hand-built clinker dinghies. Metres, starboard +X and bow +Y.
Executed in coast.py, which owns the material buffers and vector helpers.
"""

def clinker(index,x,y,beam_m,loa,angle):
    global sections
    saved=sections
    sections=collections.defaultdict(lambda:[bytearray(),bytearray()])
    try:
        # The local origin is the underside of the keel. Keel rocker and
        # sheer are independent, with a square transom and a raked stem.
        pick=random.Random(8261+index).uniform
        paint=[(.079,.356,.282),(.51,.134,.067),(.09,.218,.36),(.415,.26,.092),(.135,.29,.206)][index]
        cream=(.966,.767,.477)
        oak=(.826,.555,.313)
        tar=(.075,.054,.043)
        brass=(.723,.422,.116)
        def hull(t,v,s=1,extra=0.):
            width=(.5*beam_m)*(1.-.53*t*t-.47*t**3 if t>=0. else 1.-.575*t*t)
            breadth=(.071+.929*math.sin(v*pi*.5)**.59)
            xx=s*(.033+width*breadth+extra)
            yy=(t*.5*loa)*(1.-(.106 if t>0 else .024)*(1.-v))
            zz=.071+(.13+.041*t)*t*t+(.726+.026*t+.028*t*t)*v
            return xx,yy,zz
        # Each strake has a proper lap edge, a dark joint and a separate
        # inner face. UVs follow the run of the board along the hull.
        n=52
        for s in (-1,1):
            for i in range(10):
                a=i/10;b=(i+1)/10
                choice=(.221,.149,.106) if i<4 else (oak if i<7 else (cream if i==8 else paint))
                patina=mul(choice,pick(.74,1.))
                # Sample the heart of a single horizontal board, keeping
                # grain continuous around the bow without crossing grooves.
                off=(.021,.18,.333,.423,.556,.71,.83,.937)[(i+index)%8]
                for k in range(n):
                    t0=2*k/n-1;t1=2*(k+1)/n-1
                    def strip(v1,e1,v2,e2,colour,inside=False):
                        points=[hull(t0,v1,s,e1),hull(t1,v1,s,e1),hull(t1,v2,s,e2),hull(t0,v2,s,e2)]
                        u1=k*loa/(n*2.7)+i*.35;u2=(k+1)*loa/(n*2.7)+i*.35
                        tex=[(u1,off),(u2,off),(u2,off+.028),(u1,off+.028)]
                        if (s<0)!=inside:points.reverse();tex.reverse()
                        face('Timber',points,colour,tex)
                    strip(a,.017,b,.002,mul(patina,1.52))
                    strip(a,-.008,a,.017,tar)
                    strip(a,-.017,b,-.017,mul(oak,pick(.91,1.16)),True)
            for v,thick,c,offset in [(1.,.092,oak,.008),(.983,.044,cream,.041),(.718,.028,tar,.019),(.087,.043,tar,.016)]:
                cord([hull(2*k/n-1,v,s,offset) for k in range(n+1)],thick,c,'Timber',10)
            for j in range(13):
                t=-.935+j*.15
                cord([hull(t,k/14,s,-.048) for k in range(15)],.067,mul(oak,pick(.51,.94)),'Timber',8)
                for row in (5,6,7,8,9):
                    a=hull(t,(row+.21)/10,s,.016)
                    cord([a,add(a,(s*.009,0,0))],.018,brass,'Iron',7)
        # Stem, boarded stern, keel and footboards.
        for j in range(7):
            a=j/7;b=(j+1)/7
            p=[hull(-1,a,-1),hull(-1,a,1),hull(-1,b,1),hull(-1,b,-1)]
            face('Timber',p,paint if j==6 else mul(oak,pick(.49,.94)))
            beam(p[0],p[1],.017,'Timber',tar)
        beam(hull(-1,1,-1),hull(-1,1,1),.093,'Timber',oak)
        cord([(0.,)+hull(1,k/18)[1:] for k in range(19)]+[(0,.5*loa+.019,1.106)],.125,oak,'Oak',14)
        cord([(0.,)+hull(2*k/n-1,0)[1:] for k in range(n+1)],.135,tar,'Timber',10)
        for k in range(-2,3):
            box(k*.131,0,.291,.122,loa*(.729-.051*abs(k)),.045,'Timber',mul(oak,pick(.57,.91)))
        # Seat risers, planked thwarts and paired oarlocks.
        for t in [-.715,-.181,.383,.772]:
            dx=hull(t,.776)[0]-.028
            for q in (-1,1):
                box(0,t*loa*.5+q*.067,.644+.047*t*t,dx*2,.128,.045,'Oak',mul(oak,pick(.67,.926)))
                beam((q*(dx-.026),.5*loa*t,.532),(q*(dx-.223),.5*loa*t,.628),.06,'Timber',tar)
                cylinder(q*(dx-.101),.5*loa*t,.667+.047*t*t,.011,.006,'Iron',brass,10)
        for s in [-1,1]:
            for t in [-.36,.26]:
                px,py,pz=hull(t,1,s)
                cylinder(px,py,pz,.032,.094,'Iron',tar,10)
                cord([(px,py+.058*math.cos(j*pi/10),pz+.134-.062*math.sin(j*pi/10)) for j in range(11)],.019,brass,'Iron',7)
        # Two turned wooden oars laid across the thwarts. A leather
        # collar, palm grip and a spoon-shaped blade distinguish each part.
        for j in range(2):
            def shaft(v):
                return (-.37+.141*j+v*.39,(v-.48)*loa*.68,.737+.013*j+v*.025)
            cord([shaft(v*.05) for v in range(21)],.052,cream,'Timber',12)
            cord([shaft(.028),shaft(.109)],.067,oak,'Timber',12)
            cord([shaft(.32),shaft(.427)],.068,tar,'Timber',12)
            for k in range(7):
                low=.777+k*.032;high=low+.032
                def blade(u,edge):
                    w=.026+.075*sin(((u-.777)/.224)**1.39*pi*.83)**.79
                    return add(shaft(u),(edge*w,0.,-.017*abs(edge)))
                for a,b in [(-1,0),(0,1)]:
                    face('Timber',[blade(low,a),blade(low,b),blade(high,b),blade(high,a)],paint if k==5 else cream)
        for j in range(9):
            rope_loop(.159,-.677,.34+.024*(j//3),.207-.033*(j%3),.029,color=(.79,.624,.39))
        cord([(.345,-.65,.381),(.312,-.933,.355),(.194,-1.104,.346),(-.156,-1.22,.342)],.03,(.78,.6,.35))
        # Two small cork fenders on worn line hang from the gunwales.
        for sign,t in ((-1,-.509),(1,.261)):
            px,py,pz=hull(t,1,sign,.088)
            cord([(px-sign*.123,py,pz-.062),(px-sign*.082,py,pz+.066),(px,py,pz+.036),(px,py,pz-.143)],.018,cream)
            for k in range(8):
                r1=.055+.024*sin(k*pi/8)
                r2=.055+.024*sin((k+1)*pi/8)
                cylinder(px,py,pz-.329+.028*k,r1,.029,'Timber',cream if k not in [1,6] else tar,14,r2)
        assert set(sections)=={'Oak','Timber','Iron','Linen'}
        for name,part in sections.items():saved['Skiff_'+str(index)+'_'+name]=part
    finally:
        sections=saved
    model('Berths',x,y,-1.772,beam_m,loa,.993,angle)
