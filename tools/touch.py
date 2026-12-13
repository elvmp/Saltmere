"""Generate the close-focus shot at life size. Coordinates in centimetres."""
import math
from PIL import Image
from pathlib import Path
import numpy as np,json,struct
def read_glb(f):
 b=f.read_bytes();end=20+struct.unpack_from('<I',b,12)[0]
 d=json.loads(b[20:end]);p=d['meshes'][0]['primitives'][0]
 def data(ind):
  a=d['accessors'][ind];v=d['bufferViews'][a['bufferView']];o=end+8+v.get('byteOffset',0)+a.get('byteOffset',0)
  return np.frombuffer(b,dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],offset=o,count=a['count']*{'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]).reshape(a['count'],-1)
 pts,n,uv=[data(p['attributes'][k]) for k in ('POSITION','NORMAL','TEXCOORD_0')]
 faces=data(p['indices']).reshape(-1,3)
 return pts,n,uv,faces

root=Path(__file__).resolve().parents[1]
src=root/'Art'/'Macro'
output=root/'Content'/'Layout'/'botany.bin'
output.parent.mkdir(exist_ok=True,parents=True)
def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-10)
def write(dst,p,n,t,uv,c,idx):
    verts=np.zeros(len(p),dtype=[('frame','<f4',(11,)),('color','u1',(4,))])
    verts['frame']=np.concatenate((p,unit(n),unit(t),uv),axis=1)
    verts['color']=np.clip(np.round(c*255),0,255)
    assert np.isfinite(verts['frame']).all()
    dst.write(struct.pack('<ii',len(verts),idx.size))
    dst.write(verts.tobytes())
    dst.write(np.asarray(idx,dtype='<u4').tobytes())


def ease(v):
    v=np.clip(v,0.,1.)
    return v*v*(3.-2.*v)

def surface(out,points,uv,colors,sign=1,wrap=False):
    nr,nc=points.shape[:2]
    drow,dcol=np.gradient(points,axis=(0,1))
    if wrap:
        dcol[:,0]=dcol[:,-1]=.5*(points[:,1]-points[:,-2])
    n=unit(np.cross(dcol,drow))*sign
    i=np.arange(nr*nc).reshape(nr,nc)[:-1,:-1].ravel()
    triangles=np.stack((i,i+nc,i+1,i+1,i+nc,i+nc+1),axis=1).reshape(-1,3)
    if wrap:
        # The last vertex duplicates the seam. Close the tiny distal ring
        # on the first nc-1 points so grazing rays cannot leak into the pad.
        edge=np.arange(1,nc-2)
        cap=np.stack((edge*0,edge,edge+1),axis=1)
        triangles=np.concatenate([triangles,cap])
    if sign<0:triangles=triangles[:,::-1]
    write(out,points.reshape(-1,3),n.reshape(-1,3),dcol.reshape(-1,3),uv.reshape(-1,2),colors.reshape(-1,4),triangles)

def blade(out):
    u,v=np.meshgrid(np.linspace(.017,.486,247),np.linspace(.068,.896,341))
    x=(u-.091)*24.4
    y=(v-.564)*24.4
    height=np.asarray(Image.open(src/'Blade_Displacement.png'))/65535.
    H=height[np.int32(v*4095),np.int32(u*4095)]
    # Only the small patch in the pinch flattens. Leave relief in the veins.
    t=ease((np.hypot(x*.72,y)-.37)/1.62)
    stem=np.clip((v-.8)/.064,0.,1.)
    z=(.235+.22*t)*(H-height[int(.564*4095),int(.091*4095)])
    z+=t*(.021*y*y-.016*x*x+.014*x*y+.069*np.sin(.91*x+.89*y)+.07*np.cos(1.69*y-.44*x))
    z-=1.42*stem
    points=np.stack((x+.61*stem,y+4.5*stem,z),axis=-1)
    bend=np.exp(-((x/2.95)**2+(y/3.6)**2))
    bx,by=np.gradient(bend,x[0],y[:,0],axis=(1,0))
    c=np.stack((.502+bx*1.35,.502+by*1.35,np.zeros_like(x),bend),axis=-1)
    surface(out,points,np.stack((u,v),axis=-1),c)
    print("leaf height range at pinch",np.percentile(z[np.hypot(x,y)<.7],[0,20,80,100]))

def contour(t,rows):
    """Cubic Hermite interpolation in sqrt(distance) rounds the very end.
    The columns are full breadth, dorsal surface and volar surface in mm.
    Limit the slopes at extrema so the pad and the folds never overshoot.
    """
    samples=np.array(rows,dtype=float)
    x=np.sqrt(samples[:,0])
    y=samples[:,1:]
    slopes=np.diff(y,axis=0)/np.diff(x)[:,None]
    left,right=slopes[:-1],slopes[1:]
    mid=np.divide(2.*left*right,left+right,out=np.zeros_like(left),where=left*right>0)
    m=np.vstack((slopes[0],mid,slopes[-1]))
    a=np.sqrt(t)
    i=np.clip(np.searchsorted(x,a)-1,0,len(x)-2)
    dx=x[i+1]-x[i]
    f=((a-x[i])/dx)[:,None]
    out=y[i]+(y[i+1]-y[i])*ease(f)
    out+=f*(1.-f)*dx[:,None]*((1.-f)*m[i]-f*m[i+1])
    return (out[:,k,None] for k in range(3))


# Stations traced along each distal axis in Touch.glb. Rounded and adjusted
# near the nail margin, fingertip and joint for an adult hand in a light grip.
# The pad extends farthest behind the tip, the plate stays close to a plane.
INDEX=[
 (0,0,2.38,2.38),(.42,4.22,4.16,.22),(1.3,7.54,4.87,-1.38),
 (2.5,9.95,5.08,-2.87),(4.5,11.82,5.27,-4.42),(6.8,12.92,5.52,-5.49),
 (9.5,13.72,5.73,-6.08),(12.4,14.23,5.83,-6.32),(15.5,14.6,6.18,-6.32),
 (18.7,14.82,6.72,-6.20),(21.2,15.11,7.28,-6.14),(23.4,15.34,7.67,-5.97),
 (25.1,15.18,7.65,-6.26),(29.2,15.25,7.31,-7.42),(34,15.82,7.49,-7.94),
 (40,16.08,7.81,-7.82),(47,16.93,8.74,-7.35),(52,17.3,8.58,-7.54),(68,17.48,8.81,-8.7)]
THUMB=[
 (0,0,2.0,2.),(.55,5.73,4.36,-.9),(1.68,9.45,5.85,-3.39),
 (3.3,12.77,6.36,-5.4),(5.7,15.61,6.78,-7.12),(8.2,17.64,7.04,-8.34),
 (11.4,19.1,7.29,-9.31),(14.6,19.69,7.51,-9.76),(17.9,19.66,8.12,-9.68),
 (21.5,19.26,8.44,-9.31),(25.2,18.86,8.96,-8.63),(28.7,19.25,9.37,-7.7),
 (31.7,19.28,9.14,-8.05),(35.2,19.16,8.81,-8.53),(43,20.18,8.9,-9.37),
 (51,21.08,9.9,-10.07),(68,23.14,10.1,-11.25)]


def digit(out,thumb,span):
    # The angle is measured about the bone from the centre of the nail.
    # Rotate the pad, plate, creases and folds together into opposition.
    rows=THUMB if thumb else INDEX
    sign=-1. if thumb else 1.
    unit_scale=span/(1.782 if thumb else 1.508)
    end=21.4 if thumb else 16.9
    stations=np.r_[np.linspace(.00001,1.52,40,endpoint=False),
                   np.linspace(1.52,end,215,endpoint=False),
                   np.linspace(end,33.8,85,endpoint=False),np.linspace(33.8,66.,31)]
    width,top,under=contour(stations,rows)
    a,t=np.meshgrid(np.linspace(-math.pi-.55,math.pi-.55,241),stations)
    a-=.48*np.sin(a)
    sa,ca=np.sin(a),np.cos(a)
    phase=3.93 if thumb else .74
    # Slightly fuller lateral walls, with an off-centre, broad volar pad.
    side=.5*width*sa*(1.-.065*ca)
    centre=.5*(top+under)
    half=.5*(top-under)
    high=centre+half*ca*(1.+(.136+.093*ca)*sa*sa)
    high+=.11*sa*ca*ease(t/4.5)
    # Lay the nail out in the dorsal plane. Its edges end within the side
    # walls. The tip is trimmed fairly straight while the base is rounder.
    half_plate=6.49 if thumb else 4.95
    u=(.82*side+.18*(.5*width*a))/half_plate
    u+=.021*np.sin(.31*t+phase)-.023
    u+=np.sign(a)*np.maximum(0.,.68-ca)*2.65
    begin=1.67 if thumb else 1.62
    finish=16.34 if thumb else 14.18
    u*=1.-.032*(t-begin)/(finish-begin)
    first=begin+.89*u*u+.097*u+.045*np.sin(8.*u+phase)+.014*np.cos(21.*u-1.)
    last=finish-.97*u*u+.119*np.sin(4.6*u+phase)+.035*np.cos(13.1*u+phase)
    v=2.*(t-first)/np.maximum(1.,last-first)-1.
    v+=.005*np.sin(19.*u+phase)+.003*np.cos(37.8*u-.5*v)
    exponent=3.73-1.11*ease((v+.7)/1.46)
    d=(np.abs(u)**exponent+np.abs(v)**exponent)**(1./exponent)
    # Uneven nail margins and a tapered proximal fold. The border is one
    # surface. A change in the nail bed must never change its height.
    lateral=ease((np.abs(u)-.43)/.56)
    margin=ease((v+1.10)/.32)
    d+=(.0047*np.sin(17.3*u-11.4*v+phase)+.0029*np.sin(29.*v+9.1*u)
        +.0019*np.cos(44.2*u+32.8*v))*(.48+.38*margin+.53*lateral)
    shoulder=ease((v-.43)/.54)
    nail=ease((1.018+.004*np.sin(15.*u+7.*v)-d)/(.064+.023*shoulder))
    root=ease((v+.99)/.26)
    # A thin proximal nail fold merges gradually into fuller side walls.
    flank=ease((np.abs(u)-.43)/.53)
    broad=.116+.050*flank+.017*np.sin(7.*u+3.1*v)
    lip=np.exp(-((d-1.121)/broad)**2)*root*(.77+.22*flank+.169*np.cos(6.*u+4.4*v))
    lip*=1.+.118*np.sin(13.*v+3.8*u)+.056*np.sin(19.*u+v)
    groove=np.exp(-((d-1.005)/(.032+.008*shoulder+.007*np.sin(9.*v+11.*u)))**2)
    fray=.017*np.sin(11.05*u+phase)+.006*np.sin(39.1*u-.7)+.009*np.cos(17.2*u)
    # Free edge and lunula describe what is seen through the plate.
    # Neither mask participates in displacement, tangents or normals.
    free=ease((-v-.785-.048*u*u+.93*fray+.023*u)/.096)
    moon=ease((.531-np.hypot(.717*u+.021,1.09*(v-1.226))+.48*fray)/.184)
    groove*=.54+.46*root
    # The crown is continuous through the white margin. Stronger curvature
    # transversely than longitudinally, with slight lateral asymmetry.
    arch=np.maximum(0.,1.-u*u)*np.maximum(0.,1.-v*v)
    rise=(.031+(.223+.032*u-.038*v)*arch)*nail+(.226+.077*shoulder)*lip-.071*groove
    rise+=.062*shoulder*np.exp(-((d-1.023)/.057)**2)*(.73+.32*np.cos(29.*u-2.1*v))
    rise+=nail*(.006*np.sin(12.*u+.28*v)+.004*np.cos(24.3*u-.49*v+phase))
    rise+=lip*(.007*np.sin(53.*u+11.*v+phase)+.008*np.cos(39.*v-13.*u))
    # Separate extensor creases over the knuckle and paired flexion folds
    # beneath it. The joint turns the axis more gently towards the palm.
    joint=28.65 if thumb else 22.75
    crease=np.zeros_like(t)
    for k,(at,depth,radius) in enumerate(((-5.41,.28,.14),(-3.39,.38,.195),(-2.16,.57,.17),
             (-.91,.73,.208),(.12,.75,.22),(1.24,.67,.15),(2.7,.32,.13),(4.5,.17,.22))):
        across=a+.33*math.cos(3.2*k)
        r=t-joint-at+.97*across**2+.23*np.cos(4*across+.82*k)+.11*np.sin(10.21*across+k)
        crease+=depth*np.exp(-(r/radius)**2-1.11*across**2)
    # End the dorsal wrinkles before the pad, keeping the wrap seam closed.
    crease*=ease((ca+.58)/.72)
    for delta,depth in ((-.62,.56),(.74,.32),(-1.85,.21)):
        q=t-joint-delta+1.29*sa*sa-.56*sa+.31*delta*sa+.19*np.sin(6.*sa+delta)
        weight=ease((-ca-.04+.21*delta*sa)/.82)*(.86+.14*np.sin(5.3*sa-delta))
        crease+=depth*np.exp(-(q/(.34+.076*sa))**2)*weight
    relief=rise-.263*crease
    high+=relief*ca
    side+=relief*sa
    roll=-.52 if thumb else -.283
    y=side*math.cos(roll)+high*math.sin(roll)
    z=high*math.cos(roll)-side*math.sin(roll)
    pitch=.29 if thumb else .311
    yaw=-.256 if thumb else .102
    hinge=ease((t-joint+4.4)/8.8)
    angle=pitch-(.067 if thumb else .092)*hinge
    # Integrate the centre line before placing the orthogonal sections.
    def arc(f):
        return np.cumsum(np.r_[0.,np.diff(stations)*.5*(f[1:,0]+f[:-1,0])])[:,None]
    along=arc(np.cos(angle))-z*np.sin(angle)
    high=arc(np.sin(angle))+z*np.cos(angle)
    x=-along*math.cos(yaw)+y*math.sin(yaw)
    side=along*math.sin(yaw)+y*math.cos(yaw)
    # Centre the pinch on the pulp under the plate, away from the seam.
    pick=np.argmin(high)
    x=(x-x.flat[pick])*.1*unit_scale+(-.084 if thumb else -.123)
    y=(side-side.flat[pick])*.1*unit_scale+(-.125 if thumb else .042)
    z=sign*((high-high.flat[pick])*.1*unit_scale+.014)
    # Keep growth lines aligned with the plate. Across the curved tip
    # contract the texture in proportion to the local circumference.
    unwrap=a*(9.44 if thumb else 7.18)
    unwrap*=1.-.87*(1.-ease(t/1.49))
    uv=np.stack((unwrap/45.5+(.673 if thumb else .089),t/45.5+(.187 if thumb else .562)),axis=-1)
    flush=.23+.58*np.exp(-((t-5.8)/7.6)**2)+.18*np.exp(-((t-joint)/3.3)**2)+.11*np.sin(a+.4)
    fold=.58*groove+.42*crease+.108*lip
    colors=np.stack((nail,fold,free+.48*moon,flush+.14*lip),axis=-1)
    points=np.stack((x,y,z),axis=-1)
    surface(out,points,uv,colors,sign,True)
    print('thumb' if thumb else 'index','contact station (mm)',round(t.flat[pick],3),
          'contact',points.reshape(-1,3)[pick],'tip',points[0,0])

with output.open('wb') as out:
    out.write(struct.pack('<i',97152))
    blade(out)
    hand=read_glb(src/'Touch.glb')[0]
    index=hand[(hand[:,0]>.009)&(hand[:,0]<.19)&(abs(hand[:,1]-.783)<.034)]
    thumb=hand[(hand[:,0]>.245)&(abs(hand[:,1]-.263)<.026)]
    for is_thumb,section in enumerate((index,thumb)):
        digit(out,is_thumb,float(np.ptp(section[:,0]))*10.45)
print('Contact study',output.stat().st_size,'bytes')

from reach import bake_reach
bake_reach(root,read_glb,write,unit)
