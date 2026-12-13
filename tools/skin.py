"""Import the CC0 portrait maps, then build a material for the market resident."""
from pathlib import Path
import sys
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'tools'))
from portrait import unpack_skin
from hashlib import sha256
dest='/Game/Coast'
edit=u.MaterialEditingLibrary
assets=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
staging=root/'build'/'portrait'
unpack_skin(staging)
m=u.load_asset(dest+'/M_Portrait') if assets.does_asset_exist(dest+'/M_Portrait') else tools.create_asset('M_Portrait',dest,u.Material,u.MaterialFactoryNew())
edit.delete_all_material_expressions(m)
m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_SUBSURFACE)
m.set_editor_property('two_sided',True)
def make(kind,x,y,**kwargs):
    n=edit.create_material_expression(m,getattr(u,'MaterialExpression'+kind),x,y)
    for k,v in kwargs.items():n.set_editor_property(k,v)
    return n
def put(n,p,k=''):
    assert edit.connect_material_property(n,k,getattr(u.MaterialProperty,'MP_'+p)),p
pins={}
for j,(key,label,ctype,sampler) in enumerate([('Pigment','Skin','TC_DEFAULT','COLOR'),('Normal','Pores','TC_NORMALMAP','NORMAL'),('Surface','Reflect','TC_MASKS','MASKS')]):
    f=staging/('Marin_'+key+'.jpg')
    directory=dest+'/Faces/Face_'+sha256(f.read_bytes()).hexdigest()[:16]
    loc=directory+'/'+f.stem
    if not assets.does_asset_exist(loc):
        task=u.AssetImportTask()
        for k,v in dict(filename=str(f),destination_path=directory,destination_name=f.stem,automated=True,save=True,replace_existing=False).items():task.set_editor_property(k,v)
        tools.import_asset_tasks([task])
    tex=u.load_asset(loc)
    tex.set_editor_property('srgb',j==0)
    tex.set_editor_property('compression_settings',getattr(u.TextureCompressionSettings,ctype))
    if j==1:tex.set_editor_property('flip_green_channel',True)
    assert assets.save_loaded_asset(tex,False)
    pins[label]=make('TextureSample',-1230,-580+368*j,texture=tex,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+sampler))
    u.log('MARIN_MAP '+loc)
def channel(prop,code,j,count=1):
    out=make('Custom',-602,-570+j*182,code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(count)))
    args=[]
    for name in pins:
        arg=u.CustomInput();arg.set_editor_property('input_name',name);args.append(arg)
    out.set_editor_property('inputs',args)
    for name,n in pins.items():assert edit.connect_material_expressions(n,'RGB',out,name)
    put(out,prop)
channel('BASE_COLOR','return Skin*float3(.92,1.,1.02);',0,3)
channel('SUBSURFACE_COLOR','return Skin*float3(.135,.078,.051);',1,3)
channel('ROUGHNESS','return clamp(.14+.292*Reflect.g+.10*(1.-smoothstep(.056,.18,Skin.r)),.245,.64);',2)
channel('OPACITY','return 1.-.052*smoothstep(.058,.21,Skin.r);',3)
put(pins['Pores'],'NORMAL','RGB')
put(pins['Reflect'],'AMBIENT_OCCLUSION','R')
put(make('Constant',-280,530,r=.372),'SPECULAR')
edit.recompile_material(m)
assert assets.save_loaded_asset(m,False)
u.log('MARIN_MATERIAL_READY')
