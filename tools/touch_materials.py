"""Make the scanned lamina and multi-scale epidermis for the pinch study."""
from pathlib import Path
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
src=root/'Art'/'Macro'
folder='/Game/Coast'
assets=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
edit=u.MaterialEditingLibrary
def node(typ,x,y,**attrs):
    n=edit.create_material_expression(m,getattr(u,'MaterialExpression'+typ),x,y)
    for k,v in attrs.items():n.set_editor_property(k,v)
    return n
def put(n,p,k=''):
    assert edit.connect_material_property(n,k,getattr(u.MaterialProperty,'MP_'+p)),p
def tex(f,j,kind):
    dest=folder+'/Botany'
    if not assets.does_asset_exist(dest+'/'+f.stem):
        task=u.AssetImportTask()
        for k,v in dict(filename=str(f),destination_path=dest,destination_name=f.stem,automated=True,save=True,replace_existing=False).items():task.set_editor_property(k,v)
        tools.import_asset_tasks([task])
    t=u.load_asset(dest+'/'+f.stem)
    t.set_editor_property('srgb',kind=='COLOR')
    t.set_editor_property('compression_settings',getattr(u.TextureCompressionSettings,{'COLOR':'TC_DEFAULT','NORMAL':'TC_NORMALMAP','MASKS':'TC_MASKS'}[kind]))
    if kind=='NORMAL':t.set_editor_property('flip_green_channel',f.stem.endswith('GL'))
    t.set_editor_property('never_stream',True)
    assert assets.save_loaded_asset(t,False)
    return node('TextureSample',-1330,-530+j*337,texture=t,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+kind))
def prop(p,code,y,dim=1):
    out=node('Custom',-465,y,code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(dim)))
    args=[]
    for name in pins:
        arg=u.CustomInput();arg.set_editor_property('input_name',name);args.append(arg)
    out.set_editor_property('inputs',args)
    for name,(n,channel) in pins.items():assert edit.connect_material_expressions(n,channel,out,name)
    put(out,p)
# All surface detail is evaluated in the undeformed blade UVs. The patch
# is 244 mm per UV unit. Damp frequencies below one projected pixel.
cells="""
float2 sheet=Q*244.;
float2 field=sheet*float2(17.2,18.75);
float pixel=max(length(ddx(field)),length(ddy(field)));
float resolve=1.-smoothstep(.24,.74,pixel);
float2 z=field;
z+=.185*sin(field.yx*float2(1.33,1.67)+.52*cos(field*.725));
z+=.057*cos(field.yx*4.77+sin(field*1.847))+.306*cos(field.yx*.419);
float2 center=floor(z), f=frac(z);
float d1=9.,d2=10.;
float2 local=0.,nextDir=0.;
float3 randoms=0.;
[unroll]for(int j=-1;j<=1;j++){
[unroll]for(int i=-1;i<=1;i++){
    float2 g=float2(i,j);
    float3 h=frac(float3((center+g).xyx)*float3(.1031,.1030,.0973));
    h+=dot(h,h.yxz+33.33);
    float3 r=frac((h.xxy+h.yzz)*h.zyx);
    float2 k=f-g-(.084+.832*r.xy);
    float dist=dot(k,k);
    if(dist<d1){d2=d1;nextDir=local;d1=dist;local=k;randoms=r;}
    else if(dist<d2){d2=dist;nextDir=k;}
}}
float2 dn=nextDir-local;
float inv=rsqrt(max(.002,dot(dn,dn)));
float separation=.5*(d2-d1)*inv;
float wall=1.-smoothstep(.0,.060+pixel*.41,separation);
float crest=exp2(-245.*(separation-.068)*(separation-.068));
float2 grain=(.215*local+(.19*crest-.083*wall)*dn*inv);
float fieldTone=.064*sin(sheet.x*5.2+cos(sheet.y*4.79))*.72*cos(sheet.y*5.67+sheet.x*1.7)
            +.019*sin(sheet.y*15.3+sheet.x*19.7+1.4*cos(sheet.x*6.9));
float vein=smoothstep(.70,1.26,Pigment.r/max(Pigment.g,.023));
float dry=smoothstep(.60,.95,randoms.y);
float2 tint=sheet*float2(5.77,6.21);
float4 flecks=frac(sin(float4(1.,1.,1.,1.)*dot(floor(tint),float2(93.7,311.52))+float4(0.,93.7,311.52,405.22))*921.73);
float2 smoothTint=smoothstep(.0,1.,frac(tint));
float wash=lerp(lerp(flecks.x,flecks.y,smoothTint.x),lerp(flecks.z,flecks.w,smoothTint.x),smoothTint.y)-.5;
fieldTone+=.117*wash;
float cell=1.+resolve*(.163*(randoms.y-.5)-.129*wall+.044*crest-.064*d1);
"""
# A pore has two curved lips, a dark opening and a shallow outer depression.
# Keep the axis independent of the pavement cell domain warp.
pores="""
float2 h=field*.569;
// Smooth displacement disrupts rows, without a change of position on bending.
h+=.331*sin(h.yx*.421+.32*cos(h*.338))+.091*sin(h.yx*1.417);
h=mul(float2x2(.878,-.479,.479,.878),h);
float2 unitBox=floor(h);
float3 hs=frac(unitBox.xyx*float3(.1031,.1030,.0973));
hs+=dot(hs,hs.yxz+33.33);
float3 rv=frac((hs.xxy+hs.yzz)*hs.zyx);
float2 off=frac(h)-(.214+.572*rv.xy);
float theta=6.283185*frac(rv.y+rv.z*12.3);
float2 axis=float2(cos(theta),sin(theta));
float2 across=float2(-axis.y,axis.x);
float2 p=float2(dot(off,axis),dot(off,across))/(.714+.341*frac(rv.y*5.3+rv.z*11.));
float gate=(1.-smoothstep(.676,.709,rv.z))*(1.-vein)*resolve;
float aperture=frac(rv.x*19.92+rv.y*2.83);
float w=.005+.044*aperture;
float aa=min(.044,.014+pixel*.22);
p.y+=.008*sin(p.x*19.+rv.y*7.2);
float lengthScale=p.x/.187;
float bow=sqrt(saturate(1.-lengthScale*lengthScale));
float belly=max(0.,1.-pow(abs(lengthScale),1.75));
float gap=abs(p.y)-(.007+w*belly);
float slit=gate*(1.-smoothstep(-aa,aa,gap))*(1.-smoothstep(.55,.817,abs(lengthScale)));
float contour=length(float2(lengthScale,p.y/.136));
float guard=gate*(1.-smoothstep(.76-aa,1.02+aa,contour));
float outer=gate*exp2(-68.*(contour-1.026)*(contour-1.026));
float indent=gate*exp2(-2100.*(gap-.009)*(gap-.009))*bow;
float2 slope=float2(lengthScale*.32,sign(p.y)*(abs(p.y)-.078*bow)*8.4);
float2 normalPore=.84*(axis*slope.x+across*slope.y)*guard-across*sign(p.y)*indent*.17;
"""
for key in ('Lamina','Pad','Reach','QuayDetail'):
    loc=folder+'/M_'+key
    m=u.load_asset(loc) if assets.does_asset_exist(loc) else tools.create_asset('M_'+key,folder,u.Material,u.MaterialFactoryNew())
    edit.delete_all_material_expressions(m)
    m.set_editor_property('two_sided',True)
    q=node('TextureCoordinate',-870,602)
    if key=='Lamina':
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
        d=tex(src/'Blade_Color.png',0,'COLOR')
        n=tex(src/'Blade_NormalDX.png',1,'NORMAL')
        a=tex(src/'Blade_Roughness.png',2,'MASKS')
        put(d,'OPACITY_MASK','A')
        shadow=node('VertexColor',-1210,402)
        pins={'Q':(q,''),'NearPad':(shadow,'B'),'Pigment':(d,'RGB'),'Nrm':(n,'RGB'),'Gloss':(a,'R')}
        prop('BASE_COLOR',cells+pores+"""
// The blue vertex channel is the local fraction of sky blocked by
// the moving pad. Attenuate the non-shadowing bounce in this small patch.
float3 filtered=float3(.264,1.003,.658);
float3 flesh=Pigment*filtered*(cell+fieldTone);
float3 lip=Pigment*float3(.347,1.094,.571)*(1.+.117*dry);
return lerp(flesh,lip,guard)*(1.-.472*NearPad)*(1.-.194*outer-.697*slit-.052*indent);""",-494,3)
        prop('NORMAL',cells+pores+"""
float2 slopeXY=grain*resolve*(1.-guard)+normalPore;
return normalize(float3(Nrm.xy*.665+slopeXY,Nrm.z+.18));""",32,3)
        prop('SUBSURFACE_COLOR',cells+pores+'return Pigment*float3(.235,.813,.352)*(1.-.64*NearPad)*(.64+.36*cell-.53*slit-.128*outer);',220,3)
        prop('ROUGHNESS',cells+pores+'return clamp(.237+.62*Gloss+.064*dry+.173*slit-.016*guard+.062*wall*resolve,.255,.67);',-252)
        prop('AMBIENT_OCCLUSION','return 1.-.72*NearPad;',430)
        prop('SPECULAR','return .297-.185*NearPad;',504)
    elif key=='Reach':
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_SUBSURFACE)
        hand=tex(src/'ReachColor.jpg',0,'COLOR')
        form=tex(src/'ReachNormalGL.jpg',1,'NORMAL')
        poresMap=tex(src/'Derma_NormalGL.png',2,'NORMAL')
        pigment=tex(src/'Derma_BaseColor.png',3,'COLOR')
        vc=node('VertexColor',-1210,133)
        tile=node('TextureCoordinate',-1770,130,u_tiling=4.41,v_tiling=4.41)
        for t in (poresMap,pigment):
            assert edit.connect_material_expressions(tile,'',t,'UVs')
        pins={'Hand':(hand,'RGB'),'Form':(form,'RGB'),'Skin':(pigment,'RGB'),'Folds':(poresMap,'RGB'),'Rest':(vc,'RGB'),'Part':(vc,'A')}
        dorsal="""
struct SkinField
{
    float4 rand4(float2 cellXY)
    {
        float4 p=frac((cellXY.x+float4(0,1,0,1))*.1031+(cellXY.y+float4(0,0,1,1))*.1193);
        float4 q=frac((cellXY.y+float4(0,0,1,1))*.1317+(cellXY.x+float4(0,1,0,1))*.0927);
        p+=q*(p+31.71);
        return frac(p*(p+q)*2.);
    }
    float n(float2 p)
    {
        float2 s=frac(p);
        s=s*s*(3.-2.*s);
        float4 v=rand4(floor(p));
        float2 z=lerp(v.xz,v.yw,s.x);
        return lerp(z.x,z.y,s.y)-.5;
    }
};
SkinField derm;
float hasHand=step(.51,Part);
float side=step(.124,Part-.75*hasHand);
float3 pos=Rest*lerp(float3(38.,12.,14.),float3(25.,12.,9.),hasHand)-lerp(float3(36.,6.,9.),float3(2.,6.,4.),hasHand);
float2 cm=pos.xy+pos.z*float2(.167,.319);
float2 mark=cm+float2(29.72,17.41)*side;
float stain=derm.n(mark*1.84)+.53*derm.n(mark*3.92+12.);
float fleck=derm.n(mark*11.03+stain);
float wrap=derm.n(mark*.704+.125*fleck);
float pore=derm.n(mark*32.1+stain);
float dorsal=smoothstep(.22,2.38,pos.z);
float2 across=pos.xy+float2(-.18*pos.z,.109*stain);
float splay=across.y*lerp(1.48,.91,smoothstep(3.,14.,across.x));
float digit=clamp(round((splay+.55)/1.9),-1.,2.);
float jointX=13.1-.27*digit-.45*digit*digit;
float2 d=float2(across.x-jointX,splay+.55-1.9*digit);
float bone=exp2(-.83*d.x*d.x-1.31*d.y*d.y);
float finger=exp2(-1.65*(d.x-4.23)*(d.x-4.23)-1.12*d.y*d.y);
float thumb=exp2(-.51*(across.x-12.31)*(across.x-12.31)-1.13*(across.y+4.)*(across.y+4.));
float flush=saturate(dorsal*(bone+.77*finger)+.73*thumb);
float tendon=d.y+.054*wrap+.062*stain;
float cord=exp2(-4.22*tendon*tendon)*smoothstep(3.,7.1,across.x)*(1.-smoothstep(11.4,14.,across.x))*dorsal;
float v=across.y+.98-.086*across.x+.327*sin(.822*across.x+side)+.089*stain;
float u=v-.523*(6.71-across.x)-.123*wrap;
float vein=max(exp2(-17.4*v*v),exp2(-26.*u*u)*smoothstep(.42,4.7,across.x)*(1.-smoothstep(6.6,6.9,across.x)));
vein*=dorsal*(1.-smoothstep(6.1,11.86,across.x));
float groove=sin(31.*d.x+1.93*d.y*d.y+1.12*stain+2.3*wrap);
float crease=flush*smoothstep(.53,1.,groove)*(.74+.47*fleck);
"""
        prop('BASE_COLOR',dorsal+"""
float3 flesh=float3(.266,.128,.09);
float3 tone=clamp(Hand,float3(.21,.054,.041),float3(.734,.423,.324))*float3(.526,.608,.639);
float3 mottling=clamp(Skin/float3(.63,.38,.29),.72,1.27);
float3 base=lerp(flesh,tone,.71*hasHand)*lerp(1.,mottling,.83);
base*=1.+.166*stain+.178*fleck+.162*pore+.151*wrap+.038*cord;
base*=1.+float3(.051,-.257,-.217)*flush-float3(.132,.061,.033)*vein;
base*=1.-.29*crease-.32*smoothstep(.28,.492,fleck+.216*stain);
// The bridge around the wrist receives less direct light than
// the smooth high points of the knuckles.
float freckle=derm.n(mark*5.36+.087*fleck)+.16*wrap+.13*stain;
base*=1.-float3(.259,.322,.371)*smoothstep(.324,.515,freckle);
return base*float3(.821,.849,.859);""",-235,3)
        prop('NORMAL',dorsal+"""
float2 slope=float2(.163*crease+.031*fleck,.17*tendon*cord+.041*vein*clamp(6.1*v,-1.,1.)+.028*pore);
return normalize(float3(clamp(Form.xy,-.31,.31)*hasHand*1.42+1.53*Folds.xy+slope,1.));""",93,3)
        prop('ROUGHNESS',dorsal+'return clamp(.539+.42*(Skin.g-.318)+.165*Folds.y+.144*stain-.037*flush,.408,.671);',-38)
        put(node('Constant3Vector',-338,172,constant=u.LinearColor(.148,.037,.021,1.)),'SUBSURFACE_COLOR')
        put(node('Constant',-341,238,r=.946),'OPACITY')
        put(node('Constant',-341,317,r=.235),'SPECULAR')
    elif key=='QuayDetail':
        vc=node('VertexColor',-1189,114)
        grit=tex(src/'Derma_NormalGL.png',0,'NORMAL')
        grain=tex(src/'Derma_BaseColor.png',1,'COLOR')
        pins={'U':(q,''),'Shade':(vc,'RGB'),'Kind':(vc,'A'),'Grain':(grain,'RGB'),'Grit':(grit,'RGB')}
        weave="""
float2 phase=U*float2(128.,202.);
float2 fade=1.-smoothstep(.18,.49,abs(ddx(phase))+abs(ddy(phase)));
float2 twill=sin(phase*6.283185)*fade*(1.-smoothstep(.1,.32,Kind));
float wriggle=sin(92.*U.x+6.*sin(U.y*8.2)+25.*Grain.r);
"""
        prop('BASE_COLOR',weave+'return Shade*clamp(1.+(Grain.g-.36)*1.78+.086*(twill.x+twill.y)+.08*wriggle,.49,1.37);',-260,3)
        prop('NORMAL',weave+'return normalize(float3(.14*twill+Grit.xy*(.74+.74*Kind),1.));',139,3)
        prop('ROUGHNESS','return saturate(.66-.258*exp2(-62.*(Kind-.47)*(Kind-.47))+.24*(Grain.r-.6));',-90)
    else:
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_SUBSURFACE)
        # One continuous unwrap per digit. The second sample crosses the first
        # at a different scale and angle. Keep the nail boundary in the mesh.
        def sample(which,kind,j,scale,turn=0.,offset=0.):
            t=tex(src/('Derma_'+which+'.png'),j,kind)
            import math
            c=math.cos(turn)*scale;s=math.sin(turn)*scale
            uv=node('Custom',-1980,j*210-500,code=f'return float2({c:.7f}*U.x-{s:.7f}*U.y,{s:.7f}*U.x+{c:.7f}*U.y)+{offset:.5f};',output_type=u.CustomMaterialOutputType.CMOT_FLOAT2)
            arg=u.CustomInput();arg.set_editor_property('input_name','U');uv.set_editor_property('inputs',[arg])
            assert edit.connect_material_expressions(q,'',uv,'U')
            assert edit.connect_material_expressions(uv,'',t,'UVs')
            return t
        col=sample('BaseColor','COLOR',0,.86)
        broad=sample('BaseColor','COLOR',1,.34,.45,.21)
        n=sample('NormalGL','NORMAL',2,1.)
        micro=sample('NormalGL','NORMAL',3,2.638,1.075,.32)
        gloss=sample('Roughness','MASKS',4,1.)
        cavity=sample('AO','MASKS',5,1.)
        vc=node('VertexColor',-1210,133)
        strain=node('TextureCoordinate',-870,838,coordinate_index=1)
        pins={'U':(q,''),'Tension':(strain,''),'Tone':(col,'RGB'),'Blush':(broad,'RGB'),'SkinP':(vc,''),'HandData':(vc,'A'),
              'Nrm':(n,'RGB'),'Fine':(micro,'RGB'),'Oil':(gloss,'R'),'Occl':(cavity,'R')}
        skin="""
float coverage=SkinP.r;
float fold=SkinP.g;
float3 natural=float3(.631,.38,.291);
float3 variation=clamp(Tone/natural,.73,1.22)-1.;
float3 warmth=clamp(Blush/natural,.75,1.25)-1.;
float spot=1.-saturate((.985-Occl)*2.);
float2 fineN=float2(.4757*Fine.x-.8795*Fine.y,.8795*Fine.x+.4757*Fine.y);
// The continuous coordinate across the finger, in mm, follows the slight
// fan of longitudinal ridges. Each band has irregular width and amplitude.
float2 mm=U*45.5;
float blanch=saturate(Tension.x);
float dragK=clamp(12.*Tension.y,-1.,1.);
float side=mm.x+.058*sin(.52*mm.y+.16*mm.x)+.022*cos(.67*mm.y-.41*mm.x)+.064*(Tone.r-.63);
float ridges=0.,nSlope=0.,microLine=0.;
float foot=max(abs(ddx(side)),abs(ddy(side)));
[unroll]for(int band=0;band<4;band++){
    float freq=6.19*exp2(float(band)*1.127);
    float coord=(side+.0061*band*sin(.97*mm.y+1.91*mm.x+band*.93))*freq+band*14.75;
    float x=frac(coord);
    float2 sampleIndex=floor(coord)+float2(0.,1.);
    float2 rnd=frac(sampleIndex*.1031);
    rnd*=rnd+33.33;
    rnd=frac(rnd*(rnd+rnd))-.5;
    float amount=1.-smoothstep(.42,.93,foot*freq);
    float y=lerp(rnd.x,rnd.y,x*x*(3.-2.*x));
    ridges+=amount*y/(1.+float(band)*.56);
    nSlope+=amount*(rnd.y-rnd.x)*(6.*x*(1.-x))*(.041-.002*band);
    microLine+=amount*smoothstep(.32,.51,y);
}
float streak=clamp(ridges,-1.,1.);
// The eponychium is a fine irregular layer on top of the plate. Keep a
// narrow contact shadow and a softer, translucent fringe on the skin side.
float grain=clamp(.24*fineN.y+.18*Nrm.x+1.3*variation.r+.22*streak,-.33,.33);
float nail=smoothstep(.314,.691,coverage+grain*.541+.027*fineN.x);
float edge=coverage+grain*.52;
float border=4.*coverage*(1.-coverage);
float seam=exp2(-86.*(edge-.407)*(edge-.407));
float dryFilm=exp2(-42.*(edge-.675)*(edge-.675));
float halfMoon=smoothstep(.029,.428,SkinP.b)*(1.-smoothstep(.48,.625,SkinP.b));
float distalBlush=exp2(-18.*(SkinP.b-.41)*(SkinP.b-.41))*smoothstep(.96,.995,coverage);
// The blue vertex channel also carries the lunula. Isolate the distal end.
float distal=1.-smoothstep(4.,6.,mm.y-(U.x<.193?25.571:8.5085));
dryFilm*=1.-.91*distal;
float growth=distal*smoothstep(.036,.987,SkinP.b+.122*grain);
distalBlush*=distal;
halfMoon*=1.-distal;
float haze=clamp(.65*warmth.r+.25*variation.r,-.21,.21);

// Anatomical coordinates, in millimetres, in the undeformed finger frame.
// Each digit has its own UV origin and radius. Contact is updated by the
// existing pad/leaf solver, never inferred from the camera or world position.
float digit=step(.5,HandData);
float load01=saturate((HandData*255.-136.*digit)/119.);
float station=max(.00001,mm.y-lerp(25.571,8.5085,digit));
float rad=lerp(7.18,9.44,digit);
float theta=(mm.x-lerp(4.0495,30.6215,digit))/(rad*(.13+.87*smoothstep(0.,1.49,station)));
float outer=cos(theta);
float jointMm=lerp(22.75,28.65,digit);
float jointBand=exp2(-.047*(station-jointMm)*(station-jointMm));
float nearTip=1.-smoothstep(8.,jointMm-2.,station);
float wrap=abs(atan2(sin(theta),cos(theta)));
float padSide=wrap+.083*sin(station*.68+digit)+.11*nearTip;
float pad=smoothstep(1.195,1.84,padSide+.12*dragK)*smoothstep(.66,2.49,station);
float lipArea=(1.-smoothstep(.37,1.08,wrap))*(1.-smoothstep(13.,18.,station));
float flushBase=saturate(.23+.58*exp(-pow(abs((station-5.8)/7.6),2.))+.18*jointBand+.11*sin(theta+.4));
float push=smoothstep(.04,.91,load01);
float rim=4.*push*(1.-push);
// Smooth value noise at independent scales. No texture tile or time oscillation.
struct SkinField
{
    float4 rand4(float2 cellXY)
    {
        float4 p=frac((cellXY.x+float4(0,1,0,1))*.1031+(cellXY.y+float4(0,0,1,1))*.1193);
        float4 q=frac((cellXY.y+float4(0,0,1,1))*.1317+(cellXY.x+float4(0,1,0,1))*.0927);
        p+=q*(p+31.71);
        return frac(p*(p+q)*2.);
    }
    float n(float2 p)
    {
        float2 s=frac(p);
        s=s*s*(3.-2.*s);
        float4 v=rand4(floor(p));
        float2 z=lerp(v.xz,v.yw,s.x);
        return lerp(z.x,z.y,s.y)-.5;
    }
};
SkinField derm;
float2 tissueXY=float2((theta+.08)*rad,station)+float2(28.4,71.3)*digit;
float2 turnXY=float2(.799*tissueXY.x-.601*tissueXY.y,.601*tissueXY.x+.799*tissueXY.y);
float warm=derm.n(turnXY*.38+12.37)+.61*derm.n(tissueXY*1.14-5.);
float softMark=derm.n(turnXY*2.83-19.32);
float oilPatch=derm.n(turnXY*.82+float2(3.2,12.58))+.42*derm.n(tissueXY*4.84);
float flushSkin=saturate(.134+.63*flushBase+.21*nearTip+.071*pad+.292*warm+.152*softMark-.073*oilPatch);
float foldTint=saturate(1.9*fold+.74*seam);

// Long fibres sit above a softly mottled, vascular bed. Terminate individual
// fibres, vary their shine across the crown, and interrupt them with wear.
float2 plateXY=float2(mm.x-lerp(4.0495,30.6215,digit),station);
float2 acrossPlate=plateXY*float2(6.7,.78)+float2(.21*sin(1.67*station),0.);
float fiber=derm.n(acrossPlate)*.71+.38*derm.n(acrossPlate*float2(2.6,1.51)+28.);
float hazePlate=derm.n(plateXY*.63+7.13)+.52*derm.n(turnXY*1.59);
float satin=derm.n(plateXY*float2(1.39,.74)+.35*hazePlate);
float flint=derm.n(turnXY*19.2)+.55*derm.n(tissueXY*37.);
float scuff=0.,abrasion=0.;
[unroll]for(int cut=0;cut<4;cut++){
    float2 dirK=cut==0?float2(.412,.911):cut==1?float2(-.936,.352):cut==2?float2(.628,-.778):float2(.86,.51);
    float2 localK=float2(dot(plateXY,dirK),dot(plateXY,float2(-dirK.y,dirK.x)));
    float2 tileK=float2(.78,1.92);
    float2 indexK=floor(localK/tileK);
    float4 seedK=derm.rand4(indexK+cut*11.74+36.);
    float2 pointK=(frac(localK/tileK)-.5)*tileK;
    float crossK=pointK.x-.5*(seedK.x-.5)+.19*pointK.y*(seedK.y-.5)+.0065*flint;
    float widthK=.006+.009*seedK.w+.34*foot;
    float fadeK=exp2(-pointK.y*pointK.y*(6.+43.*seedK.w))*smoothstep(.55,.925,seedK.z);
    float score=exp2(-1.39*crossK*crossK/(widthK*widthK))*fadeK;
    scuff+=score;
    abrasion+=score*crossK/widthK;
}
float chaff=smoothstep(.22,.48,flint*.52+fiber*.36+.44*satin);
float wear=(.24+.66*distal+.25*halfMoon);
float film=wear*(.76*chaff+.69*scuff);
float vascular=.45+.46*hazePlate+.115*softMark+.12*haze;
float halfWidth=lerp(5.2,6.83,digit);
float radialPlate=abs(plateXY.x/halfWidth);
float smile=station-.063*plateXY.x*plateXY.x-.177*hazePlate;
float pinkBand=exp2(-2.2*(smile-3.15)*(smile-3.15))*(1.-growth);
float underLoad=blanch*exp2(-.164*(station-5.17)*(station-5.17)-1.9*radialPlate*radialPlate);
float dryRim=saturate(.34+.68*satin+.48*flint+.62*softMark);
float foldEdge=exp2(-53.*(edge-.401)*(edge-.401));
float cuticleFilm=(1.-distal)*foldEdge*smoothstep(-.21,.19,satin+.42*flint);
float looseSkin=(1.-distal)*lipArea*saturate(fold*3.1+border)*smoothstep(.046,.45,.32*softMark+.53*flint+.75*fiber);
float ragged=(1.-distal)*lipArea*saturate(1.7*border+2.55*fold)*smoothstep(-.13,.53,satin+.42*flint+.28*fiber);

"""
        tissue=skin+"""

// A low arch on the index, and a tighter displaced loop with a recurving
// core on the thumb. Below the core, the two rails open towards the joint.
// The bend is expressed in rest space so changing contact stretches the
// spacing along with the mesh. No photographed person's print is copied.
float acrossPad=rad*atan2(-sin(theta),-cos(theta));
float2 archXY=float2(acrossPad,station);
float2 pPad=float2(acrossPad-lerp(2.15,3.38,digit),station-lerp(9.73,12.71,digit));
float tilt=lerp(.293,-.216,digit);
float2 headK=float2(cos(tilt),sin(tilt));
float2 spineK=float2(-headK.y,headK.x);
pPad=float2(dot(pPad,headK),dot(pPad,spineK));
float tail=smoothstep(-1.3,4.27,pPad.y);
pPad.x+=.39*sin(.55*pPad.y+digit)+.174*derm.n(archXY*.64)-.75*tail;
pPad.y+=.084*pPad.x+.461*sin(.67*pPad.x+digit)+.28*derm.n(archXY*.317+3.1);
pPad.y-=.769*tail*max(pPad.y,0.);
pPad*=float2(.954,1.022);
float radial=sqrt(dot(pPad,pPad)+.047);
float2 facing=pPad/radial;
float2 acrossLine=normalize(headK*facing.x+spineK*facing.y*(1.-.77*tail)+float2(.05,.022));
float2 alongLine=float2(-acrossLine.y,acrossLine.x);
float spacing=.438+.049*digit;
float wander=.215*derm.n(archXY*.816)+.077*derm.n(archXY*2.52)+.051*derm.n(archXY*4.86)+.023*derm.n(archXY*10.4);
float loopPhase=(radial+.086*pPad.x+.138*sin(.62*pPad.y+digit))/spacing+wander;
float continuity=1.;
[unroll]for(int branchId=0;branchId<13;branchId++){
    float4 r=derm.rand4(float2(branchId+43.,12.8+digit*11.74));
    float2 at=float2(1.7+r.x*11.25,2.4+r.y*14.35)+digit*float2(1.5,2.);
    float2 d=archXY-at;
    float2 z=float2(d.x+.37*d.y,d.y-.37*d.x);
    loopPhase+=atan2(z.y*.76+.0001,z.x+.0002)*.15915494*(r.z>.49?1.:-1.);
    continuity*=smoothstep(.067,.414,length(d));
}
float2 phasor=float2(ddx(loopPhase),ddy(loopPhase));
phasor-=round(phasor);
float vanish=1.-smoothstep(.17,.48,length(phasor));
float strength=pad*(1.-.84*smoothstep(jointMm-6.5,jointMm+.2,station))*vanish;
strength*=smoothstep(.22,.91,radial)*saturate(.89+.41*warm+.29*oilPatch+.17*softMark);
strength*=continuity*(1.-.42*jointBand);
float flakes=derm.n(tissueXY*13.4)+.74*derm.n(turnXY*24.6);
float ridgeIdx=floor(loopPhase+.5);
float crossR=loopPhase-ridgeIdx;
float localPhase=crossR+.023*flakes+.014*sin(3.2*station+1.9*acrossPad);
float wave=6.2831853*localPhase;
float interrupted=saturate(.841+.52*derm.n(archXY*float2(2.15,1.71)+11.)+.43*flakes);
float valley=saturate(.5-.5*cos(wave));
float gully=pow(valley,2.46+.96*oilPatch+.72*softMark);
float2 ridgeGrad=acrossLine*sin(wave)*(.022+.092*valley)*interrupted;
// Scatter pore mouths in a metric plane, independently of the loop map.
// Filter the candidates against ridge crests. Measuring along the distorted
// phase itself stretches the holes at the point where a loop turns back.
float2 porespace=float2(.8575*acrossPad-.5145*station,.5145*acrossPad+.8575*station)/.292;
float4 seeds=derm.rand4(floor(porespace)+.331+digit*23.4);
float2 poreP=(frac(porespace)-.5-.55*(seeds.xy-.5))*.292;
float poreR=length(poreP*float2(.948,1.097))/(.044+.029*seeds.z);
float hasPore=smoothstep(.096,.42,seeds.w)*(1.-smoothstep(.19,.385,abs(crossR)));
float pit=hasPore*exp2(-2.87*poreR*poreR);
float collar=hasPore*exp2(-12.*(poreR-.91)*(poreR-.91));
float2 away=float2(.8575*poreP.x+.5145*poreP.y,-.5145*poreP.x+.8575*poreP.y)/max(.018,length(poreP));
ridgeGrad+=away*(.071*collar-.282*pit);
float pores=pit*strength;
// Smaller furrows at the joint branch and fade. A second family of lines
// runs diagonally into the fold. Vary width, direction and length locally.
float creaseField=0.;
float2 furrowSlope=0.;
float zone=(1.-.84*pad)*smoothstep(.6,3.,station);
[unroll]for(int family=0;family<3;family++){
    float2 dir=family==0?float2(.13,.9915):(family==1?float2(-.792,.611):float2(.641,.768));
    float2 fiberAxis=float2(-dir.y,dir.x);
    float span=family==0?.79:(family==1?.516:.379);
    float2 st=float2(dot(tissueXY,dir),dot(tissueXY,fiberAxis));
    float curv=family==0?.014*tissueXY.x*tissueXY.x*(1.-digit):.0;
    float bandUV=(st.x+curv+.121*sin(1.37*st.y+family)+.135*derm.n(st*.79+family))/span;
    float sampleW=max(abs(ddx(bandUV)),abs(ddy(bandUV)));
    float id=floor(bandUV);
    float4 rnd=derm.rand4(float2(id+11.,family*51.+13.));
    float aLine=frac(bandUV)-.27-.46*rnd.x+.039*softMark;
    float lineW=(.029+.052*rnd.w)*(.84+.34*jointBand)+sampleW*.39;
    float gate=smoothstep(-.19,.32,derm.n(float2(st.y*.74,id*1.351)+family*19.))*(1.-smoothstep(.095,.33,sampleW));
    gate*=zone*(family==0?(.27+1.12*jointBand):.58)*(.52+.57*rnd.z);
    float groove=exp2(-aLine*aLine/(lineW*lineW))*gate;
    creaseField+=groove;
    furrowSlope-=dir*(.375*aLine/lineW)*groove;
}

"""
        prop('BASE_COLOR',tissue+"""
float3 flesh=lerp(float3(.529,.251,.178),float3(.587,.209,.154),flushSkin);
flesh*=clamp(1.+.885*variation+.97*warmth,.68,1.32)*lerp(1.,spot,.36);
flesh*=1.+float3(.027,-.062,-.083)*warm+.079*softMark+.034*oilPatch+.054*flakes;
flesh*=1.-float3(.092,.149,.161)*creaseField-.032*strength*gully*interrupted-.212*pores+.069*strength*collar;
flesh+=float3(.031,.018,.012)*lipArea*(.64+.59*softMark);
flesh=lerp(flesh,float3(.655,.354,.217)*(1.+.43*variation),push*.46);
flesh*=1.-float3(.018,.113,.091)*rim;
flesh*=1.-float3(.112,.129,.135)*push*pad;
flesh*=1.-digit*float3(.157,.162,.126)*(.72+.28*pad);
flesh*=1.+.054*softMark+.061*oilPatch+.042*flakes;
flesh*=(.921-.076*ragged)*(1.+.048*softMark+.062*flakes);
// Soften the warm rim of sunlight reaching the lower pad through the leaf.
flesh*=1.-digit*float3(.154,.135,.078)*(.32+.68*pad);
float3 bed=lerp(float3(.517,.217,.185),float3(.691,.351,.306),saturate(vascular+.145*fiber));
bed*=1.-float3(.06,.206,.216)*pinkBand;
bed=lerp(bed,float3(.741,.446,.379),.61*underLoad);
bed=lerp(bed,float3(.671,.497,.428),(.372+.11*satin)*halfMoon);
float3 tipTone=float3(.703,.578,.408)+float3(.068,.086,.093)*hazePlate;
float3 plate=lerp(bed,tipTone,growth*(.775+.117*satin+.06*fiber));
plate*=1.+.048*streak+.038*microLine+.062*fiber+.39*variation+.49*warmth+.038*flint-.08*radialPlate;
plate+=float3(.124,.109,.089)*film;
float3 skin=lerp(flesh,plate,nail);
skin*=1.-.599*fold;
skin*=1.-float3(.113,.184,.174)*cuticleFilm;
skin+=float3(.17,.14,.106)*looseSkin;
skin+=float3(.072,.063,.037)*ragged*dryRim;
skin*=1.-float3(.345,.456,.443)*seam*(.72+.48*dryRim+.31*fiber);
return skin+float3(.138,.104,.09)*dryFilm*clamp(.46+dryRim+streak+fineN.x,.09,1.59);""",-471,3)
        prop('NORMAL',tissue+"""
float relief=saturate(.89+.41*oilPatch+.16*softMark+.085*foldTint);
float2 grainN=lerp(1.281,.434,pad)*Nrm.xy+lerp(1.123,.797,pad)*fineN;
float2 flake=float2(flakes,derm.n(turnXY*18.31+47.))*(.057+.036*oilPatch);
float2 surface=(flake+relief*grainN+ridgeGrad*strength*1.175+1.29*furrowSlope)*(1.-.41*push);
surface+=strength*dragK*.032*alongLine+looseSkin*float2(.18,-.21);
float2 keratin=float2(1.15*nSlope+.062*fiber,.017*streak)+float2(.136,-.052)*abrasion+.013*Nrm.xy+.064*fineN;
keratin+=float2(.049*flint,.054*derm.n(plateXY*23.))*(.85+.22*distal+film);
return normalize(float3(lerp(surface,keratin,nail)+(border*.59+dryFilm*.32)*fineN,1.));""",128,3)
        prop('ROUGHNESS',tissue+"""
// The outer surface is continuous over the bed and free edge.
float hard=.364+.048*streak+.026*microLine+.061*fiber+.119*satin+.056*flint+.037*distal+.139*film+.101*dryFilm+.14*looseSkin;
float matte=.459+.114*digit+1.08*(Oil-.411)+.054*fold+.072*oilPatch+.031*softMark+.035*flakes;
matte+=.063*creaseField+.036*strength*gully+.084*pores-.036*pad-.032*push+.023*digit*pad;
return clamp(lerp(matte,hard,nail)+.097*border,.278,.663);""",-263)
        prop('SUBSURFACE_COLOR',skin+"""
float3 dermis=float3(.255,.049,.015);
float3 throughPlate=lerp(.47*dermis,float3(.085,.061,.045),growth);
float3 pulp=lerp(float3(.232,.055,.021),float3(.287,.059,.023),flushSkin);
pulp*=1.+.16*warm+.061*nearTip-.23*push-.19*digit;
return lerp(pulp,throughPlate,nail);""",322,3)
        prop('OPACITY',skin+'return lerp(clamp(.924-.043*nearTip-.015*pad+.021*push,.79,.94),.958,nail);',517)
        prop('SPECULAR',skin+'return lerp(.31-.168*digit,.428-.085*film-.038*dryFilm,nail);',-126)
    # In a headless asset pass the Windows cook compiles the saved graphs.
    if '-nullrhi' not in u.SystemLibrary.get_command_line().lower():
        edit.recompile_material(m)
    assert assets.save_loaded_asset(m,False)
    u.log('TOUCH_READY '+key)
