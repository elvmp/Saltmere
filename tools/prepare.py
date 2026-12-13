# Blender 5, run in background. Originals remain untouched.
import bpy, pathlib, sys
from mathutils import Vector
root=pathlib.Path(__file__).resolve().parents[1]
dst=root/'Art'/'Models'
dst.mkdir(exist_ok=True,parents=True)
for path in sorted((root/'build'/'library').glob('*/*.gltf'))+sorted((root/'build'/'originals').glob('*/*.gltf')):
    name=path.stem
    high=path.parent.parent.name=='originals'
    label=('hi_' if high else '')+name
    if name in ['pine_tree_01']:continue
    dest=dst/(label+'.glb')
    if dest.exists():continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path))
    sel=[o for o in bpy.context.scene.objects if o.type=='MESH']
    if name=='modular_wooden_pier':sel=[o for o in sel if 'section_01' in o.name]
    if name=='shrub_02':sel=sel[:1]
    if name=='fir_sapling':sel=sel[:1]
    if name in ['fern_02','food_apple_01','lemon','food_pomegranate_01']:sel=sorted(sel,key=lambda o:len(o.data.polygons),reverse=True)[:1]
    bpy.ops.object.select_all(action='DESELECT')
    for o in sel:o.select_set(True)
    obj=bpy.context.view_layer.objects.active=sel[0]
    if len(sel)>1:bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    if name in ['coastal_cliff_02','coast_rocks_02','fir_sapling','jacaranda_tree','shrub_02'] and len(obj.data.polygons)>14500:
        mod=obj.modifiers.new(name="Demo LOD",type='DECIMATE')
        mod.ratio=min(1.,(32000 if 'tree' in name else 10800)/len(obj.data.polygons))
        bpy.ops.object.modifier_apply(modifier=mod.name)
    if not high and name not in ['jacaranda_tree','fir_sapling','shrub_02']:
        limit=4200 if name in ['food_apple_01','lemon','food_pomegranate_01'] else (50000 if 'cliff' in name or 'boulder' in name or 'rocks' in name else 28000)
        if len(obj.data.polygons)>limit*1.15:
            mod=obj.modifiers.new(name="Coast",type='DECIMATE')
            mod.ratio=limit/len(obj.data.polygons)
            bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.context.view_layer.update()
    corners=[Vector(v) for v in obj.bound_box]
    center=(corners[0]+corners[6])/2
    center.z=min(p.z for p in corners)
    obj.location=-center
    bpy.ops.object.transform_apply(location=True,rotation=False,scale=False)
    obj.name=obj.data.name=label
    print('MODEL',label,tuple(round(t,3) for t in obj.dimensions),len(obj.data.polygons),flush=True)
    bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',use_selection=True,export_yup=True,export_tangents=True,export_animations=False)
