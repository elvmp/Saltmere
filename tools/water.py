"""Harbor surface in metres. Execute in the import_port material builder namespace."""
mat=material('M_Tide')
edit.delete_all_material_expressions(mat)
mat.set_editor_property('two_sided',True)
mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
uv=node('TextureCoordinate',-1600,-330)
clock=node('ScalarParameter',-1600,-110,parameter_name='SeaClock',default_value=0.)
one=node('VectorParameter',-1600,130,parameter_name='Ferry',default_value=u.LinearColor(-28.275,62.43,-.254,1.))
two=node('VectorParameter',-1600,410,parameter_name='OuterShip',default_value=u.LinearColor(14.87,172.44,.059,1.))
water_inputs={'Q':uv,'T':clock,'Ferry':one,'Outer':two}
# The vertex and pixel stages share the long-wave spectrum and the boat trajectories.
waves="""
float2 p=Q;
float3 motion=0;
float2 slope=0;
float shoal=1.-smoothstep(4.5,26.,p.y);
float structure=min(abs(p.y-4.52)+max(0.,abs(p.x-10.)-59.),100.);
float d=length(float2(abs(p.x-2.)-1.55,p.y-4.8-2.91*clamp(round((p.y-4.8)/2.91),0.,6.)))-.15;
float pier=length(float2(abs(p.x-21.)-1.,p.y-5.0-3.23*clamp(round((p.y-5.)/3.23),0.,4.)))-.13;
float piles=min(d,pier);
float surf=min(length((p-float2(62.,44.))*float2(1.,.84))-12.,length((p-float2(64.,4.))*float2(1.,1.24))-12.);
float shore=min(structure,abs(surf));
float shelter=lerp(1.,.54,shoal);
float ramp=1.-smoothstep(72.,86.,length(p-float2(8.,53.)));
float steep=0.;
float wake=0.;
float fixedHull=0.;
[unroll] for(int j=0;j<7;j++){
    float angle=-1.42+.86*sin(2.4*j)+.17*j;
    float2 dir=float2(cos(angle),sin(angle));
    float k=.51*pow(1.47,j);
    float2 refracted=float2(p.x,p.y-2.8*shoal);
    float phase=dot(dir,refracted)*k-sqrt(9.81*k)*T+4.384*j;
    float amp=.101*pow(.64,j)*shelter;
    float sn,cs;sincos(phase,sn,cs);
    motion.xy+=.46*dir*amp*cs;
    motion.z+=amp*sn;
    slope+=dir*amp*k*cs;
    steep+=sn*amp*k;
}
float q=p.y-4.52;
float rebound=exp(-.12*abs(q))*step(0.,q)*step(abs(p.x-10.),59.);
motion.z+=.044*cos(1.92*q-4.32*T+.45*sin(.71*p.x))*rebound;
slope.y-=.066*sin(1.92*q-4.32*T+.45*sin(.71*p.x))*rebound;
[unroll] for(int ship=0;ship<3;ship++){
    float3 boat=ship==0?float3(25.,35.,-.191986):(ship==1?Ferry.xyz:Outer.xyz);
    float2 v=float2(cos(boat.z),sin(boat.z));
    float2 delta=p-boat.xy;
    float2 right=float2(-v.y,v.x);
    float along=dot(delta,v),across=dot(delta,right);
    float halfShip=ship==0?10.4:(ship==1?8.1:6.42);
    float dist=length(float2(along*.229,across))-halfShip*.211;
    if(ship==0){
        fixedHull=1.-smoothstep(.0,.48,abs(dist));
        motion.z+=.032*exp(-abs(dist)*1.8)*sin(4.5*dist-2.84*T);
    }else{
        float behind=halfShip-along;
        float gate=smoothstep(.15,4.,behind)*(1.-smoothstep(12.,57.,behind));
        float wedge=abs(across)-.346*behind;
        float decay=exp(-abs(wedge)*.87)*gate;
        float trail=exp(-abs(across)*.53)*smoothstep(halfShip*1.72,halfShip*2.35,behind)*gate;
        float phi=4.8*wedge+T*.62;
        motion.z+=decay*.102*sin(phi)+trail*.052*sin(behind*3.23-T*2.);
        slope+=right*(.28*decay*cos(phi)*sign(across)+trail*.12*cos(behind*2.45-T));
        wake+=decay*.81+trail*.8;
    }
}
"""
heave=custom(waves+"""
return float3(motion.xy,motion.z)*100.*ramp;
""",water_inputs,3,-800,-580)
put(heave,'WORLD_POSITION_OFFSET')
surface=custom(waves+"""
float drift=sin(p.x*.61+p.y*.41+T*.38)+.48*cos(p.y*.82-T*.48);
float2 detail=0;
[unroll] for(int j=0;j<9;j++){
    float a=1.27*j+.625;
    float2 v=normalize(float2(cos(a),sin(a)*2.1));
    float r=5.3*pow(1.55,j);
    float phi=dot(p,v)*r-sqrt(r*9.81)*T*.57;
    detail+=v*sin(phi+sin(dot(p,v.yx)*r*.34+T*.94+drift)*1.13)*(.036-.0024*j);
}
float2 noisePos=p*3.+motion.xy+float2(.21*T,.48*T)+.51*drift;
float noise=0,mag=.56;
[unroll] for(int s=0;s<4;s++){
    float2 g=floor(noisePos),f=frac(noisePos);
    f=f*f*(3.-2.*f);
    float4 h=dot(g,float2(127.1,311.7))+float4(0.,127.1,311.7,438.8);
    h=frac(sin(h)*43758.5453);
    noise+=mag*lerp(lerp(h.x,h.y,f.x),lerp(h.z,h.w,f.x),f.y);
    noisePos=mul(float2x2(1.58,-1.29,1.29,1.58),noisePos)+8.7;mag*=.48;
}
float froth=1.-smoothstep(.038,.42+.41*noise+.15*sin(T*2.67+p.x),structure);
float breaking=(1.-smoothstep(0.,1.56,abs(surf+drift*.64+.52*sin(.65*T+p.y))))*smoothstep(.16,.71,noise);
float splash=1.-smoothstep(.0,.23+.24*noise,piles);
float ring=sin(21.*piles-4.2*T+noise*4.)*exp(-max(0.,piles)*1.59);
// Narrow pressure ripples rebound off the five moored boats. The local
// coordinates follow the same yaw and surge as the hulls in ACoastScene.
float skiff=0., crest=0.;
[unroll] for(int b=0;b<5;b++){
    float4 berth=b==0?float4(-1.25,10.4,1.54,4.55):
        (b==1?float4(5.5,17.64,1.74,4.85):
        (b==2?float4(15.1,6.31,1.63,4.73):
        (b==3?float4(23.67,12.41,1.49,4.12):float4(-16.,6.1,1.53,4.28))));
    float angle=(b==0?-4.:(b==1?7.:(b==2?93.:(b==3?-6.:89.))))+1.35*sin(.46*T+b);
    float2 n=float2(cos(radians(angle)),sin(radians(angle)));
    float2 t=float2(-n.y,n.x);
    float2 delta=p-berth.xy-float2(0.,.058*sin(.59*T+2.7*b));
    float2 local=float2(dot(n,delta),dot(t,delta))/berth.zw;
    float gap=(length(local)-.394)*berth.z;
    float influence=exp(-max(0.,gap)*3.95)*smoothstep(-.104,.063,gap);
    float phase=gap*23.4-5.8*T+1.68*noise+2.*local.y;
    slope+=normalize(n*local.x+t*local.y*.38+.00001)*influence*.195*cos(phase);
    skiff+=influence;
    crest+=influence*smoothstep(.04,1.,sin(phase))*.44;
}
float energy=saturate(wake+froth*.86+breaking*.83+splash+fixedHull*.53+.21*ring+skiff*.29+crest);
float foam=smoothstep(.68,1.37,noise+energy)*saturate(energy*1.34);
slope+=detail*(.86+.25*drift+energy)+.083*ring+foam*(noise-.56);
return float4(normalize(float3(-slope,1.)),foam);
""",water_inputs,4,-820,80)
n=node('ComponentMask',-540,-145,r=True,g=True,b=True,a=False)
link(surface,n,'')
put(n,'NORMAL')
foam=node('ComponentMask',-560,330,r=False,g=False,b=False,a=True)
link(surface,foam,'')
tint=custom("""
float wash=.11*(sin(Q.x*.31+Q.y*.47)+cos(Q.x*.46-Q.y*.4));
float light=.59*(1.-smoothstep(4.,24.,Q.y))+.21*sin(.23*Q.x-.61*Q.y)+wash;
float3 base=lerp(float3(.003,.023,.039),float3(.014,.108,.099),saturate(light+.2));
return lerp(base,float3(.63,.75,.73),W*.91);
""",{'Q':uv,'W':foam},3,-303,195)
put(tint,'BASE_COLOR')
rr=custom("return .093+.60*W;",{'W':foam},1,-250,480)
put(rr,'ROUGHNESS')
put(node('Constant',-250,-280,r=.36),'SPECULAR')
# Evaluate the hull in its own moving frame. WorldPosition includes actual
# vertex displacement, so this also works between wave-grid vertices.
poses={'WP':node('WorldPosition',-2250,780),'T':clock}
for i in range(5):
    poses['D'+str(i)]=node('VectorParameter',-2250,1020+167*i,parameter_name='Dinghy'+str(i),default_value=u.LinearColor(-1.772,0.,0.,1.))
mask=custom("""
float3 w=WP.xyz*.01;
if(w.y<3.1 || w.y>21. || w.x < -19. || w.x>26.) return 1.;
[unroll] for(int b=0;b<5;b++){
    float4 berth=b==0?float4(-1.25,10.4,1.54,4.55):
        (b==1?float4(5.5,17.64,1.74,4.85):
        (b==2?float4(15.1,6.31,1.63,4.73):
        (b==3?float4(23.67,12.41,1.49,4.12):float4(-16.,6.1,1.53,4.28))));
    float2 delta=w.xy-berth.xy-float2(0.,.058*sin(.59*T+2.7*b));
    if(dot(delta,delta)>8.)continue;
    float3 q=b==0?D0.rgb:(b==1?D1.rgb:(b==2?D2.rgb:(b==3?D3.rgb:D4.rgb)));
    float angle=(b==0?-4.:(b==1?7.:(b==2?93.:(b==3?-6.:89.))))+1.35*sin(.46*T+b);
    float2 n=float2(cos(radians(angle)),sin(radians(angle)));
    float2 r=float2(dot(n,delta),dot(float2(-n.y,n.x),delta));
    float dz=w.z-q.x;
    float2 local=r*sqrt(saturate(1.-q.yz*q.yz))+q.yz*dz;
    float h=dz*sqrt(saturate(1.-dot(q.yz,q.yz)))-dot(r,q.yz);
    float u=2.*local.y/berth.w,v=.51;
    [unroll] for(int s=0;s<2;s++){
        v=saturate((h-.071-(.13+.041*u)*u*u)/(.726+.026*u+.028*u*u));
        u=2.*local.y/berth.w/(1.-(u>0.?.106:.024)*(1.-v));
    }
    float halfWidth=.5*berth.z*(1.-(u>0.?.53+.47*u:.575)*u*u);
    float edge=.039+halfWidth*(.071+.929*pow(sin(v*1.57079633),.59));
    if(abs(u)<1.001&&abs(local.x)<edge)return 0.;
}
return 1.;
""",poses,1,-1520,970)
put(mask,'OPACITY_MASK')
save()
