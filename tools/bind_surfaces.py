import unreal as u
from pathlib import Path
folder='/Game/Coast'
assets=u.EditorAssetLibrary
edit=u.MaterialEditingLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
def chest_paint():
    # Optional ArmorPaint exports stay separate from the CC0 source textures.
    import hashlib,json
    art=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Art'
    source=art/'Paint'/'Chest'
    manifest=source/'paint.json'
    if not manifest.is_file():return {}
    info=json.loads(manifest.read_text())
    def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
    if digest(art/'Models'/'hi_treasure_chest.glb')!=info['mesh']:raise ValueError('Chest mesh changed. Recheck UVs before importing paint.')
    result={}
    for channel,suffix in [('Diffuse','base'),('Normal','nor'),('Packed','orm')]:
        p=source/('Chest_'+suffix+'.png')
        value=digest(p)
        if value!=info['maps'][p.name]:raise ValueError('Paint files changed. Run tools/armorpaint.py stage again.')
        dest=folder+'/Paint/Chest/P_'+value[:16]
        if not assets.does_asset_exist(dest+'/'+p.stem):
            task=u.AssetImportTask()
            for key,v in dict(filename=str(p),destination_path=dest,destination_name=p.stem,automated=True,save=True,replace_existing=False).items():
                task.set_editor_property(key,v)
            tools.import_asset_tasks([task])
        tex=u.load_asset(dest+'/'+p.stem)
        if not isinstance(tex,u.Texture2D):raise RuntimeError('No texture after import '+p.name)
        tex.set_editor_property('srgb',channel=='Diffuse')
        tex.set_editor_property('compression_settings',{'Diffuse':u.TextureCompressionSettings.TC_DEFAULT,'Normal':u.TextureCompressionSettings.TC_NORMALMAP,'Packed':u.TextureCompressionSettings.TC_MASKS}[channel])
        if channel=='Normal':tex.set_editor_property('flip_green_channel',False)
        assert assets.save_loaded_asset(tex,False)
        result[channel]=tex
    return result
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
exec((root/'tools'/'breeze.py').read_text(encoding='utf-8'))
paint=chest_paint() or {key:painted_texture('Chest',suffix) for key,suffix in [('Diffuse','base'),('Normal','nor'),('Packed','orm')]}
canvas=wind_material('Sail')
foliage=wind_material('Leaves')
shrub=wind_material('Shrub')
def base(mask,rough_only=False):
    name='M_RoughProp' if rough_only else 'M_Botanical' if mask else 'M_Prop'
    if assets.does_asset_exist(folder+'/'+name):return u.load_asset(folder+'/'+name)
    m=tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    m.set_editor_property('two_sided',True)
    m.set_editor_property('used_with_instanced_static_meshes',True)
    if mask:m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
    def sample(param,file,kind,y):
        a=edit.create_material_expression(m,u.MaterialExpressionTextureSampleParameter2D,-620,y)
        a.set_editor_property('texture',u.load_asset(folder+'/'+file))
        a.set_editor_property('parameter_name',param)
        a.set_editor_property('sampler_type',getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+kind))
        return a
    diff=sample('Diffuse','Timber_D','COLOR',-390)
    normal=sample('Normal','Timber_N','NORMAL',-30)
    arm=sample('Packed','Timber_R','MASKS',330)
    channels=[(diff,'RGB','BASE_COLOR'),(normal,'RGB','NORMAL'),(arm,'R' if rough_only else 'G','ROUGHNESS')]
    if not rough_only:channels.extend([(arm,'B','METALLIC'),(arm,'R','AMBIENT_OCCLUSION')])
    for n,out,prop in channels:
        assert edit.connect_material_property(n,out,getattr(u.MaterialProperty,'MP_'+prop))
    if mask:edit.connect_material_property(diff,'A',u.MaterialProperty.MP_OPACITY_MASK)
    edit.recompile_material(m)
    assets.save_loaded_asset(m,False)
    return m
masters=[base(False),base(True),base(False,True)]
def weathered(name,cloth):
    # Keep the source maps intact. Vary reflectance at fibre or wood-grain
    # scale in the shader. Skin gets a separate response from coarse clothing.
    m=u.load_asset(folder+'/'+name) if assets.does_asset_exist(folder+'/'+name) else tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    edit.delete_all_material_expressions(m)
    m.set_editor_property('two_sided',True)
    m.set_editor_property('used_with_instanced_static_meshes',True)
    m.set_editor_property('used_with_nanite',True)
    def expression(kind,x,y,**kwargs):
        n=edit.create_material_expression(m,getattr(u,'MaterialExpression'+kind),x,y)
        for k,v in kwargs.items():n.set_editor_property(k,v)
        return n
    def tex(param,suffix,kind,y):
        return expression('TextureSampleParameter2D',-990,y,parameter_name=param,
                          texture=u.load_asset(folder+'/Timber_'+suffix),
                          sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+kind))
    diff=tex('Diffuse','D','COLOR',-490)
    normal=tex('Normal','N','NORMAL',105)
    arm=tex('Packed','R','MASKS',446)
    uv=expression('TextureCoordinate',-1420,-57,u_tiling=12. if cloth else 5.,v_tiling=10. if cloth else 4.)
    grain=expression('TextureSample',-990,-117,texture=u.load_asset(folder+('/Linen_D' if cloth else '/Weathered_D')))
    assert edit.connect_material_expressions(uv,'',grain,'UVs')
    tint=expression('VectorParameter',-990,-701,parameter_name='Dye',default_value=u.LinearColor(1.,1.,1.,1.))
    pins={'Pigment':(diff,'RGB'),'DyeRGB':(tint,'RGB'),'Fibre':(grain,'RGB')}
    if cloth:
        pins['Head']=(expression('VertexColor',-1050,-899),'G')
    code="""float3 base=Pigment.rgb*DyeRGB.rgb;
float variation=saturate(dot(Fibre.rgb,float3(.26,.65,.09)));
"""
    code+=("""
float3 textile=base*lerp(.63,1.29,variation);
float skin=smoothstep(.04,.31,Pigment.r-Pigment.b*.72)*smoothstep(.05,.41,Head);
return lerp(textile,Pigment.rgb*float3(.97,.672,.493),skin);
""" if cloth else """
float wear=saturate(variation*2.7);
return lerp(base*float3(.38,.424,.469),base*.864+Fibre.rgb*.034,wear);
""")
    grading=expression('Custom',-425,-351,code=code,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
    inputs=[]
    for k in pins:
        arg=u.CustomInput();arg.set_editor_property('input_name',k);inputs.append(arg)
    grading.set_editor_property('inputs',inputs)
    for k,(n,channel) in pins.items():
        assert edit.connect_material_expressions(n,channel,grading,k)
    fabric=normal
    if cloth:
        detail=expression('TextureSample',-980,800,texture=u.load_asset(folder+'/Linen_N'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        assert edit.connect_material_expressions(uv,'',detail,'UVs')
        fabric=expression('Custom',-462,359,code='return normalize(float3(Form.xy + Yarn.xy*(.34-.31*Head),Form.z));',output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
        pins=[]
        for key in ('Form','Yarn','Head'):
            pin=u.CustomInput();pin.set_editor_property('input_name',key);pins.append(pin)
        fabric.set_editor_property('inputs',pins)
        for key,n,channel in [('Form',normal,'RGB'),('Yarn',detail,'RGB'),('Head',expression('VertexColor',-1010,1045),'G')]:
            assert edit.connect_material_expressions(n,channel,fabric,key)
    for t,out,prop in [(grading,'','BASE_COLOR'),(fabric,'' if cloth else 'RGB','NORMAL'),(arm,'G','ROUGHNESS'),(arm,'R','AMBIENT_OCCLUSION')]:
        assert edit.connect_material_property(t,out,getattr(u.MaterialProperty,'MP_'+prop))
    edit.recompile_material(m)
    assert assets.save_loaded_asset(m,False)
    return m
textile=weathered('M_PortCloth',True)
aged=weathered('M_PortWood',False)
dyes={'dock_friar':(.52,.263,.126),'dock_fisher':(.89,.834,.712),'dock_vendor':(.875,.807,.711),
      'dock_skiff':(.728,.812,.84),'dock_handcart':(.89,.823,.72),'dock_cask':(.886,.816,.768)}
glass_path = folder+'/M_LanternGlass'
if assets.does_asset_exist(glass_path):
    glass = u.load_asset(glass_path)
else:
    glass = tools.create_asset('M_LanternGlass',folder,u.Material,u.MaterialFactoryNew())
    glass.set_editor_property('used_with_instanced_static_meshes',True)
    glass.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    c=edit.create_material_expression(glass,u.MaterialExpressionConstant3Vector,-300,0)
    c.set_editor_property('constant',u.LinearColor(8.5,3.54,.72,1))
    assert edit.connect_material_property(c,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    edit.recompile_material(glass)
    assets.save_loaded_asset(glass,False)
# Explicit usage flags also work in a cooked build, where shaders cannot be created on demand.
for master in masters+[glass,u.load_asset(folder+'/M_Panes')]:
    master.set_editor_property('used_with_instanced_static_meshes',True)
    master.set_editor_property('used_with_nanite',True)
    edit.recompile_material(master)
    if not assets.save_loaded_asset(master,False):
        raise RuntimeError('Close any other cook or editor session before saving '+master.get_name())
for file in sorted((Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Content'/'Coast').glob('SM_*.uasset')):
    name=file.stem[3:]
    mesh=u.load_asset(folder+'/'+file.stem)
    paths=assets.list_assets(folder+'/Library/'+name)
    # Keep one material namespace per source resolution. The low and high
    # variants can coexist in the editor without sharing texture overrides.
    detail=name.startswith('hi_')
    suffix='_4k' if name in ('hi_treasure_chest','hi_namaqualand_boulder_03','hi_namaqualand_cliff_01','hi_boulder_01') else '_2k' if detail else '_1k'
    base_name=name[3:] if detail else name
    tex={p.split('.')[-1]:p for p in paths if '/Textures/' in p}
    for i,slot in enumerate(mesh.get_editor_property('static_materials')):
        key=slot.get_editor_property('material_interface').get_name().replace('MI_Coast_','')
        if detail:key=key.removeprefix('hi_')
        if key in ['wooden_lantern_01_glass','M_LanternGlass']:
            mesh.set_material(i,glass)
            continue
        if key=='Bar_Chair':key=name
        if key.endswith('_001'):key=key[:-4]
        if key in ['vintage_cabinet_01_glass','M_Panes']:
            mesh.set_material(i,u.load_asset(folder+'/M_Panes'))
            continue
        if key in ['wine_bottles_01_ftero_vinea_01','wine_bottles_01_ftero_vinea_02','wine_bottles_01_intertwine','wine_bottles_01_clearwater']:
            key=key.replace('bottles_01_','bottles_01_label_').replace('label_intertwine','label_intertwine_01').replace('label_clearwater','label_clearwater_crystals_01')
        if key+'_diff'+suffix not in tex:key=base_name
        settings={}
        rough_only=(key+'_rough'+suffix in tex and key+'_arm'+suffix not in tex)
        for param,ext in [('Diffuse','diff'),('Normal','nor_gl'),('Packed','arm')]:
            if rough_only and param=='Packed':ext='rough'
            path=tex.get(key+'_'+ext+suffix)
            if not path and name=='wooden_broom':path=tex.get(name+'_'+ext+'_1k')
            if not path and name=='wine_bottles_01' and param=='Normal':
                path=tex.get(name+'_paper_nor_gl_1k') or tex.get(name+'_nor_gl_1k')
            if not path:
                u.log_warning('UNBOUND '+name+' '+key+' '+param+' '+str(list(tex.keys())));continue
            t=u.load_asset(path)
            if param!='Diffuse':
                t.set_editor_property('srgb',False)
                t.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP if param=='Normal' else u.TextureCompressionSettings.TC_MASKS)
                if param=='Normal':t.set_editor_property('flip_green_channel',True)
                assets.save_loaded_asset(t,False)
            settings[param]=t
        if name=='hi_treasure_chest' and paint:settings.update(paint)
        if 'Diffuse' not in settings:continue
        parent=masters[2 if rough_only else int(any(k in key for k in ['leaves','twigs','branches','shrub','sails']))]
        if name in dyes:parent=textile if name in ('dock_friar','dock_fisher','dock_vendor') else aged
        if key.endswith('_sails'):parent=canvas
        if key.endswith('_leaves'):parent=foliage
        if key in ('fern_02','shrub_02'):parent=shrub
        label='MI_Coast_'+('hi_' if detail else '')+key
        inst=u.load_asset(folder+'/'+label) if assets.does_asset_exist(folder+'/'+label) else tools.create_asset(label,folder,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
        edit.set_material_instance_parent(inst,parent)
        if name in dyes:edit.set_material_instance_vector_parameter_value(inst,'Dye',u.LinearColor(*dyes[name],1.))
        for param,t in settings.items():edit.set_material_instance_texture_parameter_value(inst,param,t)
        edit.update_material_instance(inst)
        assets.save_loaded_asset(inst,False)
        mesh.set_material(i,inst)
    assets.save_loaded_asset(mesh,False)
    u.log('BOUND '+name)
