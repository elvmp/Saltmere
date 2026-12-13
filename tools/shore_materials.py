"""Scan-based waterfront materials and laid hemp for Unreal."""
from pathlib import Path
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
folder='/Game/Coast'
assets=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
edit=u.MaterialEditingLibrary
exec((root/'tools'/'breeze.py').read_text(encoding='utf-8'))
wind_material('Frond')

def node(kind,x,y,**attrs):
    n=edit.create_material_expression(mat,getattr(u,'MaterialExpression'+kind),x,y)
    for k,v in attrs.items():n.set_editor_property(k,v)
    return n
def put(n,p,k=''):
    assert edit.connect_material_property(n,k,getattr(u.MaterialProperty,'MP_'+p)),p
def prop(p,code,y,dim=1):
    out=node('Custom',-465,y,code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(dim)))
    args=[]
    for name in pins:
        arg=u.CustomInput();arg.set_editor_property('input_name',name);args.append(arg)
    out.set_editor_property('inputs',args)
    for name,(n,channel) in pins.items():assert edit.connect_material_expressions(n,channel,out,name)
    put(out,p)
def scan(tag,key,slot):
    name=tag+'_'+key
    dest=folder+'/Harbor'
    if not assets.does_asset_exist(dest+'/'+name):
        task=u.AssetImportTask()
        for k,v in dict(filename=str(root/'Art'/'Harbor'/(name+'.jpg')),destination_path=dest,destination_name=name,automated=True,save=True,replace_existing=False).items():task.set_editor_property(k,v)
        tools.import_asset_tasks([task])
    tex=u.load_asset(dest+'/'+name)
    tex.set_editor_property('srgb',key=='D')
    tex.set_editor_property('compression_settings',getattr(u.TextureCompressionSettings,{'D':'TC_DEFAULT','N':'TC_NORMALMAP','A':'TC_MASKS'}[key]))
    if key=='N':tex.set_editor_property('flip_green_channel',False)
    assert assets.save_loaded_asset(tex,False)
    ty=getattr(u.MaterialSamplerType,{'D':'SAMPLERTYPE_COLOR','N':'SAMPLERTYPE_NORMAL','A':'SAMPLERTYPE_MASKS'}[key])
    return node('TextureSample',-1270,-420+slot*335,texture=tex,sampler_type=ty)
for tag in ('Bark','Pile','Forged','Hawser','Endwood'):
    path=folder+'/M_'+tag
    mat=u.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset('M_'+tag,folder,u.Material,u.MaterialFactoryNew())
    edit.delete_all_material_expressions(mat)
    mat.set_editor_property('two_sided',True)
    vc=node('VertexColor',-1170,658)
    pins={'Tint':(vc,''),'Q':(node('TextureCoordinate',-1050,840),'')}
    if tag=='Hawser':
        # The mesh carries the three principal strands. This layer models
        # finer bundles laid in the reverse direction inside each strand.
        fibre="""
float s=Q.x;
float v=Q.y-s*1.55;
float wr=1.6*sin(s*36.+sin(v*18.85))+.51*sin(s*105.+v*25.13);
float lay=6.2831853*10.*v+wr;
float grit=sin(6.2831853*v*34.+wr*3.)*sin(s*137.+v*31.416);
float tufts=sin(6.2831853*v*17.+wr+.4*sin(109.*s));
float strand=.54+.23*cos(lay)+.12*grit+.13*tufts;
"""
        prop('BASE_COLOR',fibre+"""return Tint.rgb*(.423+.81*strand)*(.91+.1*sin(s*15.+.53*tufts));""",-365,3)
        prop('NORMAL',fibre+"""float h=.29*sin(lay)+.119*grit+.067*tufts;return normalize(float3(-.26*h,h,1.));""",50,3)
        put(node('Constant',-250,-92,r=.82),'ROUGHNESS')
        put(node('Constant',-250,218,r=.18),'SPECULAR')
    else:
        source='Pile' if tag=='Endwood' else tag
        d,n,a=[scan(source,key,j) for j,key in enumerate('DNA')]
        pins['Albedo']=(d,'RGB')
        pins['ARM']=(a,'RGB')
        put(a,'AMBIENT_OCCLUSION','R')
        if tag=='Forged':
            # Tarnished iron. Small exposed high points catch the sun.
            prop('BASE_COLOR',"""float oxide=saturate((.54-ARM.b)*1.6+(.96-ARM.r)*.7);
return Tint.rgb*lerp(Albedo*1.38,float3(.148,.046,.014),oxide);""",-421,3)
            prop('METALLIC','return saturate(ARM.b*.83);',345)
            prop('ROUGHNESS','return clamp(ARM.g*.83+.082,.32,.88);',-188)
            pins['MapN']=(n,'RGB')
            prop('NORMAL','return normalize(float3(MapN.xy*2.7,MapN.z));',65,3)
        elif tag=='Endwood':
            prop('BASE_COLOR',"""float2 uv=Q-float2(.504,.482);
float r=length(uv*float2(.92,1.08));
float p=r*332.+sin(26.*uv.y)+.65*sin(17.*uv.x)+2.4*Albedo.r;
float ring=smoothstep(.57,.98,sin(p));
return Tint.rgb*(.88+.67*Albedo.rgb)*(.86-.269*ring)*(.77+.24*ARM.r);""",-364,3)
            put(n,'NORMAL','RGB')
            prop('ROUGHNESS','return .45+.38*ARM.g;',-120)
        else:
            prop('BASE_COLOR','return Albedo*Tint.rgb*(.46+.54*ARM.r);' if tag=='Pile' else 'return Albedo*Tint.rgb*(.28+.72*ARM.r);',-344,3)
            prop('ROUGHNESS','return clamp(ARM.g*.8+.137,.35,.92);',-108)
            put(n,'NORMAL','RGB')
        put(node('Constant',-213,486,r=.33),'SPECULAR')
    edit.recompile_material(mat)
    assert assets.save_loaded_asset(mat,False)
    u.log('SHORE_READY '+tag)
