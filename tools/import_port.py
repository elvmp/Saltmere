from pathlib import Path
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
folder='/Game/Coast'
tools=u.AssetToolsHelpers.get_asset_tools()
assets=u.EditorAssetLibrary
edit=u.MaterialEditingLibrary
assets.make_directory(folder)
def add(path,dest,name):
    task=u.AssetImportTask()
    for k,v in dict(filename=str(path), destination_path=dest,destination_name=name, automated=True, save=True, replace_existing=False,async_=False).items():
        if k!='async_': task.set_editor_property(k,v)
    tools.import_asset_tasks([task])
    return [u.load_asset(p) for p in task.get_editor_property('imported_object_paths')]
def material(name):
    if assets.does_asset_exist(folder+'/'+name):return u.load_asset(folder+'/'+name)
    return tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
def node(t,x,y,**kwargs):
    n=edit.create_material_expression(mat,getattr(u,'MaterialExpression'+t),x,y)
    for k,v in kwargs.items():n.set_editor_property(k,v)
    return n
def put(a,prop,out=''):
    assert edit.connect_material_property(a,out,getattr(u.MaterialProperty,'MP_'+prop))
def link(a,b,slot,out=''):
    assert edit.connect_material_expressions(a,out,b,slot)
def mul(a,b,x,y,outa='',outb=''):
    n=node('Multiply',x,y)
    link(a,n,'A',outa);link(b,n,'B',outb)
    return n
def custom(code,pins,kind,x,y):
    n=node('Custom',x,y,code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(kind)))
    args=[]
    for pin,a in pins.items():
        inp=u.CustomInput();inp.set_editor_property('input_name',pin);args.append(inp)
    n.set_editor_property('inputs',args)
    for pin,a in pins.items():link(a,n,pin)
    return n
def save():
    edit.recompile_material(mat)
    assets.save_loaded_asset(mat,False)
    u.log('COAST_MAT '+mat.get_name())

exec((root/'tools'/'water.py').read_text())
exec((root/'tools'/'breeze.py').read_text(encoding='utf-8'))
finishes={'Lime','Weathered','Render','Timber','Oak'}
for name in ['Timber','Pavers','Cliff','Stone','Tile','Render','Moss','Floor','Plain','Glow','Sea','Estuary','Quay','Weathered','Masonry','Linen','Oak','Slate','Lime','Rubble','Panes','Iron','Ceramic']:
    if name not in finishes and name not in ('Linen','Quay') and assets.does_asset_exist(folder+'/M_'+name):continue
    mat=material('M_'+name)
    edit.delete_all_material_expressions(mat)
    mat.set_editor_property('two_sided',True)
    vc=node('VertexColor',-800,-400)
    if name=='Estuary':
        # Wind ripples in metres over broader opposing swells. The surface receives
        # real planar reflections of the hull and sea arch.
        uv=node('TextureCoordinate',-1050,-210)
        time=node('Time',-1050,50)
        pins={'Q':uv,'T':time}
        normal=custom("""float2 p=Q*.8; float k=T*.86;
float2 d=0;
float drift=sin(p.x*.61+p.y*.41+k*.38)+.48*cos(p.y*.82-k*.48);
for(int j=0;j<12;j++){
    float a=1.27*j+.625; float2 v=normalize(float2(cos(a),sin(a)*2.1));
    float r=2.3*pow(1.46,j);
    float phi=dot(p,v)*r+k*sqrt(r)*.89;
    float warp=sin(dot(p,v.yx)*r*.34+k*.93+drift)*1.13;
    d+=v*sin(phi+warp)*(.043-.0025*j);
}
return normalize(float3(d*(.94+.28*drift),1));""",pins,3,-550,0)
        put(normal,'NORMAL')
        offset=custom("return float3(0,0,4.4*sin(Q.x*1.52+T*.82+sin(Q.y*.68)) + 3.2*sin(Q.y*1.83-T*1.04)+1.85*sin(Q.x*.85+Q.y*2.35+T*1.42));",pins,3,-450,420)
        put(offset,'WORLD_POSITION_OFFSET')
        tint=custom("""float shoal=saturate(1.-(Q.y-5.)/20.)*.56+.1*(sin(Q.x*.31+Q.y*.47)+cos(Q.x*.46-Q.y*.4));
return lerp(float3(.004,.029,.037),float3(.017,.116,.103),saturate(shoal));""",pins,3,-320,-520)
        put(tint,'BASE_COLOR')
        put(node('Constant',-250,-370,r=.102),'ROUGHNESS')
        put(node('Constant',-250,-280,r=.36),'SPECULAR')
    elif name in ['Panes','Iron','Ceramic']:
        put(vc,'BASE_COLOR')
        put(node('Constant',-250,-320,r=dict(Panes=.10,Iron=.39,Ceramic=.24)[name]),'ROUGHNESS')
        put(node('Constant',-250,-220,r=dict(Panes=.38,Iron=.82,Ceramic=.04)[name]),'METALLIC')
    elif name=='Sea':
        uv=node('TextureCoordinate',-1050,-210)
        time=node('Time',-1050,50)
        pins={'Q':uv,'T':time}
        normal=custom("""float2 p=Q*1.25; float k=T*.86;
float2 d=0;
for(int j=0;j<7;j++){
float a=1.39*j+.7; float2 v=float2(cos(a),sin(a));
float r=4.2*pow(1.63,j);
d+=v*sin(dot(p,v)*r+k*(j+1)*.84+sin(dot(p,v.yx)*r*.58+k*.9)*1.3)*(.072-.006*j);
} return normalize(float3(d,1));""",pins,3,-550,0)
        put(normal,'NORMAL')
        offset=custom("return float3(0,0,4*sin(Q.x*1.6+T*.82+sin(Q.y*1.2)) + 2*sin(Q.y*3.1-T*1.42));",pins,3,-450,420)
        put(offset,'WORLD_POSITION_OFFSET')
        put(node('Constant3Vector',-320,-520,constant=u.LinearColor(.018,.155,.19,1)),'BASE_COLOR')
        put(node('Constant',-250,-370,r=.14),'ROUGHNESS')
        put(node('Constant',-250,-280,r=.36),'METALLIC')
    elif name in ['Glow','Plain']:
        if name=='Glow':
            mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
            put(mul(vc,node('Constant',-640,-125,r=6),-350,0),'EMISSIVE_COLOR')
        else:
            put(vc,'BASE_COLOR')
            put(node('Constant',-420,-280,r=.63),'ROUGHNESS')
    else:
        samples=[]
        for i,k in enumerate(['D','N','R']):
            n=name+'_'+k
            tex=u.load_asset(folder+'/'+n) if assets.does_asset_exist(folder+'/'+n) else add(root/'Art'/'Surfaces'/(n+'.jpg'),folder,n)[0]
            if k=='D' and name=='Linen':
                tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_DEFAULT)
                tex.set_editor_property('srgb',True)
                assets.save_loaded_asset(tex,False)
            if k!='D':
                tex.set_editor_property('srgb',False)
                tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP if k=='N' else u.TextureCompressionSettings.TC_MASKS)
                assets.save_loaded_asset(tex,False)
            if name in finishes and k!='N':tex=painted_texture(name,'base' if k=='D' else 'orm')
            samples.append(node('TextureSample',-880,340*i-230,texture=tex,sampler_type=getattr(u.MaterialSamplerType,['SAMPLERTYPE_COLOR','SAMPLERTYPE_NORMAL','SAMPLERTYPE_MASKS'][i])))
        final=mul(samples[0],vc,-390,-200,'RGB')
        if name=='Quay':
            exec((root/'tools'/'quay_material.py').read_text())
        else:
            if name in finishes:
                # Break up tiling with dampness at the foot of the wall and runoff streaks.
                weather=custom("""float3 p=PosCm*.01;
float s=p.x+p.y*.63;
float wav=.5+.24*sin(s*4.77+p.z*.38)+.12*sin(14.1*s+sin(p.z))+.132*sin(31.*s+p.z*.49);
float bleed=smoothstep(.57,.865,wav)*(.62+.31*sin(.47*p.z+8.*sin(.23*s)));
float tide=1.-smoothstep(.06,.68+.23*wav,p.z);
return Pigment*lerp(float3(1.035,1.016,1.),float3(.416,.493,.425),saturate(.48*bleed+.73*tide));""",
                               {'PosCm':node('WorldPosition',-610,-730),'Pigment':final},3,-158,-255)
                put(weather,'BASE_COLOR')
            else:put(final,'BASE_COLOR')
            put(mul(samples[2],node('Constant',-720,755,r=.82 if name=='Oak' else .95),-420,480,'G' if name in finishes else 'R'),'ROUGHNESS')
            put(samples[1],'NORMAL','RGB')
    save()
# The canvas shader uses the linen textures imported above.
for mode in ('Frond','Blossom','Canvas','Locks'):wind_material(mode)
for path in sorted((root/'Art'/'Models').glob('*.glb')):
    if assets.does_asset_exist(folder+'/SM_'+path.stem):continue
    dest=folder+'/Library/'+path.stem
    meshes=[u.load_asset(x) for x in assets.list_assets(dest) if x.split('.')[-1].startswith('SM_')] if assets.does_directory_exist(dest) else []
    if not meshes:meshes=[a for a in add(path,dest,path.stem) if isinstance(a,u.StaticMesh)]
    for mesh in meshes:
        u.log('COAST_MODEL '+path.stem+' '+mesh.get_path_name()+' '+str(mesh.get_bounds().box_extent))
        target=folder+'/SM_'+path.stem
        if not assets.does_asset_exist(target): assets.duplicate_asset(mesh.get_path_name(),target)
assets.save_directory(folder,only_if_is_dirty=True,recursive=True)
