"""Shared Unreal material functions for ArmorPaint finishes, leaves, sailcloth and hair."""
import hashlib
def painted_texture(tag,suffix):
    src=root/'Art'/'Finishes'/tag/(tag+'_'+suffix+'.png')
    dest=folder+'/Patina/F_'+hashlib.sha256(src.read_bytes()).hexdigest()[:16]
    path=dest+'/'+src.stem
    if not assets.does_asset_exist(path):
        task=u.AssetImportTask()
        for key,value in dict(filename=str(src),destination_path=dest,destination_name=src.stem,automated=True,save=True,replace_existing=False).items():
            task.set_editor_property(key,value)
        tools.import_asset_tasks([task])
    tex=u.load_asset(path)
    assert isinstance(tex,u.Texture2D),path
    tex.set_editor_property('srgb',suffix=='base')
    tex.set_editor_property('compression_settings',{'base':u.TextureCompressionSettings.TC_DEFAULT,'nor':u.TextureCompressionSettings.TC_NORMALMAP,'orm':u.TextureCompressionSettings.TC_MASKS}[suffix])
    if suffix=='nor':tex.set_editor_property('flip_green_channel',False)
    assert assets.save_loaded_asset(tex,False)
    u.log('ARMORPAINT '+src.name+' '+dest)
    return tex

def wind_graph(m,mode):
    def node(t,x,y,**kwargs):
        a=edit.create_material_expression(m,getattr(u,'MaterialExpression'+t),x,y)
        for k,v in kwargs.items():a.set_editor_property(k,v)
        return a
    def connect(from_node,pin,out=''):
        assert edit.connect_material_property(from_node,out,getattr(u.MaterialProperty,'MP_'+pin))
    def shader(code,values,x,y,scalar=False):
        output=u.CustomMaterialOutputType.CMOT_FLOAT1 if scalar else u.CustomMaterialOutputType.CMOT_FLOAT3
        a=node('Custom',x,y,code=code,output_type=output)
        pins=[]
        for key in values:
            pin=u.CustomInput();pin.set_editor_property('input_name',key);pins.append(pin)
        a.set_editor_property('inputs',pins)
        for key,(n,p) in values.items():assert edit.connect_material_expressions(n,p,a,key)
        return a
    def sample(name,kind,y,default=None):
        return node('TextureSampleParameter2D',-990,y,parameter_name=name,texture=u.load_asset(folder+'/'+default),
                    sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+kind))
    m.set_editor_property('two_sided',True)
    is_asset=mode in ('Sail','Leaves','Shrub')
    if is_asset:
        m.set_editor_property('used_with_instanced_static_meshes',True)
        m.set_editor_property('used_with_nanite',True)
        diff=sample('Diffuse','COLOR',-500,'Timber_D')
        norm=sample('Normal','NORMAL',-220,'Timber_N')
        packed=sample('Packed','MASKS',75,'Timber_R')
        if mode!='Shrub':
            m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
            connect(diff,'OPACITY_MASK','A')
        connect(norm,'NORMAL','RGB')
        connect(packed,'AMBIENT_OCCLUSION','R')
        connect(packed,'ROUGHNESS','G')
        colour=diff
    else:
        vc=node('VertexColor',-1090,-40)
        colour=vc
        if mode=='Canvas':
            diff=sample('Weft','COLOR',-590,'Linen_D')
            colour=node('Multiply',-800,-370)
            assert edit.connect_material_expressions(diff,'RGB',colour,'A')
            assert edit.connect_material_expressions(vc,'',colour,'B')
            connect(sample('Warp','NORMAL',-150,'Linen_N'),'NORMAL','RGB')
        connect(node('Constant',-280,88,r=.47 if mode=='Locks' else .78 if mode=='Canvas' else .59),'ROUGHNESS')
    cpin='RGB' if is_asset else ''
    if mode=='Locks':
        connect(colour,'BASE_COLOR',cpin)
        connect(node('Constant',-340,-75,r=.38),'SPECULAR')
        return
    if mode=='Frond':
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
        # UV.x spans the pinna and UV.y follows it from the central rib.
        pins={'Leaf':(vc,''),'Q':(node('TextureCoordinate',-1110,-390),'')}
        green=shader("""float a=abs(Q.x-.5)*2.;
float rib=1.-smoothstep(.0,.085,a);
float vein=.5+.5*sin(Q.x*162.+3.7*Q.y+1.6*sin(Q.x*33.));
float margin=smoothstep(.87,.99,a)*(.45+.45*sin(Q.y*63.+Q.x*13.));
float dry=smoothstep(.86,1.,Q.y+.024*sin(Q.x*22.));
float3 blade=Leaf.rgb*(.82+.13*vein+.25*rib);
return lerp(blade,float3(.154,.085,.025),saturate(dry*.81+margin*.36));""",pins,-540,-545)
        connect(green,'BASE_COLOR')
        connect(shader('return Leaf.rgb*float3(.56,.49,.31);',{'Leaf':(green,'')},-326,-267),'SUBSURFACE_COLOR')
        connect(node('Constant',-264,-90,r=.23),'SPECULAR')
    elif mode in ('Leaves','Shrub','Blossom'):
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
        green=shader("""float glaze=0.5+0.5*sin(P.x*.018+P.y*.012+P.z*.002);
return Albedo*lerp(float3(.674,.788,.738),float3(1.3,1.18,.79),glaze);""",{'Albedo':(colour,cpin),'P':(node('WorldPosition',-935,490),'')},-482,-465)
        connect(green,'BASE_COLOR')
        connect(shader('return min(Leaf*.72,float3(.48,.58,.29));',{'Leaf':(green,'')},-354,-255),'SUBSURFACE_COLOR')
    else:
        connect(colour,'BASE_COLOR',cpin)
    pins={'P':(node('WorldPosition',-1200,883),''),'ClockS':(node('ScalarParameter',-1170,1081,parameter_name='GustTime',default_value=4.25),'')}
    code="""float3 wind=float3(.827,-.562,0.);
float3 w=P*.01;
float phase=ClockS-dot(w,wind)*.165;
float gust=.58+.25*sin(1.72*phase)+.16*sin(3.41*phase+.7);
float flutter=sin(7.5*phase+2.6*w.z+.91*w.y);
"""
    if mode=='Sail':
        pins['LocalP']=(node('LocalPosition',-1200,1220),'')
        # Measured boundaries of the five unfurled sails in the CC0 ship's rest pose.
        # The three bundles tied to the yards and the luff stay in place.
        code+="""
float3 q=LocalP*.01;
float height=q.z;
float station=abs(q.y);
float3 limits=station<4.?float3(14.172,20.668,4.409):
    station<10.74 && height<13.35?float3(9.865,13.243,4.052):
    height<14.8?float3(11.345,14.548,3.90):
    height<20.33?float3(15.298,20.254,3.64):float3(20.401,24.015,3.10);
float span=saturate(abs(q.x)/limits.z);
float down=saturate((limits.y-height)/(limits.y-limits.x));
float area=smoothstep(.03,.24,down)*(1.-smoothstep(.76,1.,span));
if(station>13. || (station>7. && station<9.5 && height>15. && height<20.)) area=0.;
float fold=sin(3.4*q.x+down*4.8-phase*4.49);
float crest=sin(2.57*phase-3.85*down+q.x*.44);
float belly=sin(3.14159*down);
return area*(wind*(gust*(7.+25.*belly+8.*crest+6.*fold)+down*flutter*4.5)+float3(0,0,(3.4*fold+2.5*flutter)*down*gust));"""
    elif is_asset:
        pins['LocalP']=(node('LocalPosition',-1100,1320),'')
        code+="""
float hold=smoothstep(.0,.32,LocalP.z*.01);
float wave=sin(3.15*phase+w.z*1.3);
return hold*(wind*(.55+.45*wave)*gust*3.1+float3(0,0,.92*flutter*gust));"""
    else:
        pins['FreeW']=(vc,'A')
        if mode=='Canvas':
            code+="""
float fold=sin(4.5*w.x-phase*4.21);
return FreeW*gust*(wind*(5.2+2.45*flutter)+float3(0,0,3.66*fold+1.6*flutter));"""
        else:
            code+="""
float arc=sin(2.17*phase+1.13*w.z+.51*w.x);
return FreeW*gust*(wind*(15.8+6.6*arc+1.65*flutter)+float3(0,0,4.6*arc+2.03*flutter));"""
            if mode=='Blossom':code=code.replace('FreeW*gust','FreeW*.29*gust')
    connect(shader(code,pins,-505,841),'WORLD_POSITION_OFFSET')

def wind_material(mode):
    label=folder+'/M_'+mode
    m=u.load_asset(label) if assets.does_asset_exist(label) else tools.create_asset('M_'+mode,folder,u.Material,u.MaterialFactoryNew())
    edit.delete_all_material_expressions(m)
    wind_graph(m,mode)
    edit.recompile_material(m)
    assert assets.save_loaded_asset(m,False)
    u.log('WIND_MATERIAL '+mode)
    return m
