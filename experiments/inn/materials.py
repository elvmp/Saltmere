"""Run in the Unreal Python commandlet to generate the two native materials."""
from pathlib import Path
import unreal as u
root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
folder = '/Game/Harbor'
tools = u.AssetToolsHelpers.get_asset_tools()
assets = u.EditorAssetLibrary
edit = u.MaterialEditingLibrary
assets.make_directory(folder)
if not assets.does_asset_exist(folder+'/T_Lantern'):
    task = u.AssetImportTask()
    for key, value in dict(filename=str(root/'public'/'inn.png'), destination_path=folder,
                           destination_name='T_Lantern', automated=True, save=True, replace_existing=False).items():
        task.set_editor_property(key, value)
    tools.import_asset_tasks([task])
    tex = u.load_asset(task.get_editor_property('imported_object_paths')[0])
    if tex.get_name() != 'T_Lantern':
        assets.rename_asset(tex.get_path_name(),folder+'/T_Lantern')
tex = u.load_asset(folder+'/T_Lantern')
assert tex

def material(name):
    if assets.does_asset_exist(folder+'/'+name):
        return u.load_asset(folder+'/'+name)
    return tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())

def build(name):
    mat=material(name)
    edit.delete_all_material_expressions(mat)
    def node(t,x,y,**kwargs):
        n = edit.create_material_expression(mat,getattr(u,'MaterialExpression'+t),x,y)
        for k,v in kwargs.items():
            n.set_editor_property(k,v)
        return n
    def connect(a,b,input_name):
        assert edit.connect_material_expressions(a,'',b,input_name)
    if name == 'M_Inn':
        mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        source = node('TextureSample',-520,0,texture=tex)
        assert edit.connect_material_property(source,'RGB',u.MaterialProperty.MP_EMISSIVE_COLOR)
    else:
        color = node('VectorParameter',-600,0,parameter_name='Color',default_value=u.LinearColor(0.23,0.12,0.06,1))
        uv=node('TextureCoordinate',-1050,250,u_tiling=5.0,v_tiling=71.0)
        # Repeated wavy grain aligned to each plank.
        grain=node('Custom',-770,240,code='float x=Q.x; float y=Q.y+0.36*sin(x*2.7+sin(Q.y*.27))+0.18*sin(x*3.2+Q.y*.12); return .82+.11*sin(y)+.07*sin(3.9*y)+.06*sin(y*13.0);',output_type=u.CustomMaterialOutputType.CMOT_FLOAT1)
        inp=u.CustomInput()
        inp.set_editor_property('input_name','Q')
        grain.set_editor_property('inputs',[inp])
        connect(uv,grain,'Q')
        mul=node('Multiply',-280,0)
        connect(color,mul,'A')
        connect(grain,mul,'B')
        assert edit.connect_material_property(mul,'',u.MaterialProperty.MP_BASE_COLOR)
    edit.recompile_material(mat)
    assets.save_loaded_asset(mat,False)
    u.log('SALTMERE_ASSET '+name)
for name in ['M_Inn','M_Wood']:
    build(name)
