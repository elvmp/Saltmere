"""Foliage along the lantern house, wild seagrape on the headland and courtyard planting."""
def salt_garden():
    roll=random.Random(43706)
    pick=roll.uniform
    def blade(base,tip,radius,tone,free=.75,fold=.38):
        # A cupped lamina with a central crease and a different reflection on each side.
        v=sub(tip,base)
        normal=unit(cross(v,(0.,1.,.51)))
        if length(normal)<.7:normal=(1.,0.,0.)
        down=unit(cross(v,normal))
        def leaf(s,k):
            width=radius*(sin(pi*s)**.67)*(1.08-.41*s)
            return add(add(base,mul(v,s)),add(mul(normal,k*width),mul(down,(fold*abs(k)-.36)*width)))
        for sign in (-1,1):
            t=mul(tone,1.08 if sign>0 else .81)
            for i in range(4):
                a=i*.25;b=a+.25
                pts=[leaf(a,0),leaf(b,0),leaf(b,sign),leaf(a,sign)]
                if i==0:pts=pts[:3]
                if i==3:pts=pts[:2]+[pts[-1]]
                weights=[a*free,b*free,(a if i==3 else b)*free,a*free][:len(pts)]
                face('Blossom',pts[::sign],t,weights=weights[::sign])
    def bloom(p,tint,angle):
        for j in range(3):
            a=angle+j*2.0944
            end=add(p,(.041*cos(a),.019+.013*sin(a*4),.048*sin(a)))
            blade(p,end,.023,mul(tint,pick(.61,1.)),.24,.61)
    def shoot(path,tint):
        cord(path,.009,(.116,.123,.032),'Oak',5)
        for k,o in enumerate(path[1:]):
            for side in (-1,1):
                a=k*2.39996+side*.7
                p=add(o,(side*pick(.051,.131),pick(.014,.104),pick(-.124,.068)))
                blade(o,p,pick(.029,.069),mul((.071,.197,.028),pick(.48,1.48)),.38)
                if roll.random()>.66 and k>len(path)*.23:
                    for m in range(3):bloom(add(o,(.045*cos(a+2*m),.071,.042*sin(a+2*m))),tint,a+2*m)
    for x,y,z,tint in [(-5.84,-2.015,4.41,(.74,.026,.13)),(-4.83,-2.05,4.29,(.69,.019,.083)),
                        (4.72,-2.041,4.32,(.93,.176,.064)),(5.83,-2.31,4.28,(.804,.043,.19)),
                        (2.36,-2.018,4.39,(.896,.369,.111))]:
        for j in range(10):
            w0=pick(-.3,.3);length0=pick(.38,1.42)
            shoot([(x+w0+.069*sin(i*.62+j)+w0*i*.097,y+.22*sin(min(1.,i*.28)*pi*.62)+.037*cos(i+j),
                    z+.146*sin(pi*i/13)-length0*i/13) for i in range(14)],tint)
    # Downward fans of wild broad leaves along mortar and at the bases of palms.
    for x,y,z,h in [(-6.19,-2.63,.02,.78),(-5.44,-3.04,.02,.91),(5.92,-3.05,.03,1.31),
                      (6.56,-1.23,.21,1.18),(7.35,-3.29,.03,.87),(18.64,-1.14,.21,1.17),
                      (-12.9,-2.41,.2,1.33),(-7.12,-3.23,.02,1.21),(23.05,-1.56,.21,1.16)]:
        for i in range(52):
            a=i*2.39996;u=i/52
            p=(x+.12*cos(a),y+.12*sin(a),z)
            radius=pick(.29,.64)*h*(.65+.54*u)
            tip=add(p,(cos(a)*radius,sin(a)*radius,h*(1.-u*.9)*pick(.61,1.21)))
            colour=mul((.055,.128,.028),pick(.46,1.04))
            blade(p,tip,h*pick(.033,.095),colour,.64,.65)
    # Locally seeded coastal pockets avoid repeating the same silhouette on the arch.
    for x,y,z,s in [(58.8,7.4,10.6,4.04),(59.3,12.4,13.2,3.8),(63.9,19.5,16.3,3.6),
                     (62.9,25.3,16.9,2.38),(61.,36.1,13.5,4.3),(56.4,41.9,11.9,4.6),
                     (57.4,50.2,10.8,6.6),(47.,-1.,2.,6.1),(46.,1.4,1.3,4.)]:
        model('dock_palm',x,y,z,s*.66,s*.65,s,pick(-168,168))
        for j in range(9):
            b=pick(.65,1.44)
            model('shrub_02',x+pick(-1.06,1.01),y+pick(-2.,2.),z-pick(.057,.74),b*1.6,b,b*1.21,pick(-180,180))
salt_garden()
