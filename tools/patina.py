"""Bake editable salt-air finishes through ArmorPaint's command line and Unreal exporter."""
from pathlib import Path
import subprocess,os,json,sys
from PIL import Image,ImageStat
ROOT=Path(__file__).resolve().parents[1]
KIT=ROOT/'PaintKit'/'Waterfront'
AP=Path(os.environ.get('ARMORPAINT',ROOT/'build/armory/paint/build/out/ArmorPaint.exe')).resolve()
# This code runs in the material editor's GPU shader node. Use periodic lattice
# noise so the mineral and end-grain breakup can cross the edge of a UV tile.
GRAIN="""
float2 uv=tex_coord;
float low=0.0;
float detail=0.0;
float amp=0.52;
float2 period=FREQ;
for (int j = 0; j < 7; j = j + 1) {
    float2 pt=uv*period;
    float2 g=floor(pt);
    float2 t=frac(pt);
    t=t*t*(3.0-2.0*t);
    float2 i=frac(g/period)*period;
    float2 k=frac((g+float2(1.0,1.0))/period)*period;
    float a=frac(sin(dot(i,float2(17.31,73.91)))*3911.17);
    float b=frac(sin(dot(float2(k.x,i.y),float2(17.31,73.91)))*3911.17);
    float c=frac(sin(dot(float2(i.x,k.y),float2(17.31,73.91)))*3911.17);
    float d=frac(sin(dot(k,float2(17.31,73.91)))*3911.17);
    float h=lerp(lerp(a,b,t.x),lerp(c,d,t.x),t.y);
    low=low+h*amp;
    detail=detail+(h-0.5)*0.13;
    period=period*2.0;
    amp=amp*0.49;
}
float grey=dot(scan,float3(0.27,0.59,0.14));
float rough=finish.r;
"""
WALL="""
float chip=low+detail*0.55+(0.53-grey)*0.52;
float loss=smoothstep(0.634,0.745,chip);
float crust=smoothstep(0.62,0.68,chip)*(1.0-loss);
float grime=smoothstep(0.35,0.72,low+0.36*detail);
float3 lime=scan*(1.076-0.247*grime+0.082*detail);
float3 earth=scan*float3(0.795,0.699,0.609)*(0.98+detail);
output.color=lerp(lime,earth,loss)+crust*float3(0.094,0.089,0.072);
output.grit=clamp(rough*0.75+0.17+loss*0.082,0.35,0.98);
"""
WOOD="""
float rub=smoothstep(0.47,0.71,low+detail*0.62+grey*0.12);
float cut=smoothstep(0.57,0.73,low+detail*0.4+0.41*(0.39-grey));
float3 stain=scan*float3(0.91,0.872,0.839);
float3 bare=scan*float3(1.13,1.08,1.028)+float3(0.071,0.072,0.068);
output.color=lerp(stain,bare,rub)*(1.0-cut*0.4+detail*0.112);
output.grit=clamp(rough*0.78+0.061+rub*0.115+cut*0.15,0.25,0.94);
"""
CHEST="""
float metal=smoothstep(0.32,0.76,finish.b);
float iron=smoothstep(0.46,0.72,low+0.7*detail+0.18*(1.0-finish.r))*metal;
float wax=smoothstep(0.51,0.79,low+0.55*detail+grey*0.17)*(1.0-metal);
float salt=smoothstep(0.72,0.86,low+detail+0.22*(1.0-finish.r));
float3 oiled=scan*float3(0.97,0.91,0.86)*(1.0+0.15*detail);
float3 worn=lerp(oiled,scan*1.065+float3(0.04,0.053,0.047),wax);
output.color=lerp(worn,float3(0.34,0.209,0.115)+scan*0.28,iron)+salt*float3(0.16,0.184,0.18);
output.grit=clamp(finish.g+iron*0.25-wax*0.12+salt*0.18,0.19,0.97);
output.occ=finish.r;
output.metallic=finish.b*(1.0-0.81*iron);
"""
def run(args):
    opts={}
    if os.name=='nt':
        s=subprocess.STARTUPINFO()
        s.dwFlags|=subprocess.STARTF_USESHOWWINDOW
        s.wShowWindow=0
        opts={'startupinfo':s,'creationflags':subprocess.CREATE_NO_WINDOW}
    p=subprocess.run([str(AP),'--background',*map(str,args)],cwd=AP.parent,timeout=155,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,**opts)
    print(p.stdout.decode(errors='replace')[-600:],flush=True)
    p.check_returncode()
    if b'Invalid script' in p.stdout or b'error' in p.stdout.lower() or b'compilation failed' in p.stdout:raise ValueError('ArmorPaint script failure')
def render(tag):
    is_chest=tag=='Chest'
    is_wood=tag in ('Oak','Timber')
    body=CHEST if is_chest else WOOD if is_wood else WALL
    rate={'Oak':(9,47),'Timber':(6,33),'Render':(9,7),'Lime':(13,11),'Weathered':(22,16),'Chest':(32,32)}[tag]
    shader=GRAIN.replace('FREQ','float2(%d.0,%d.0)'%rate)+body
    # Kong treats a minus next to a number as the sign of a literal.
    shader=shader.replace('-',' - ')
    if is_chest:
        model=ROOT/'PaintKit/Chest/Chest.obj'
        src=[model.parent/('Source_'+name+'.jpg') for name in ('Base','ORM','NormalGL')]
    else:
        model=ROOT/'tools/Swatch.obj'
        src=[ROOT/'Art/Surfaces'/(tag+'_'+name+'.jpg') for name in ('D','R','N')]
    dest=KIT/tag
    dest.mkdir(exist_ok=True,parents=True)
    file=dest/(tag+'.arm')
    quote=lambda p:json.dumps(str(p))
    script=['void main(){']+['script_import_asset('+quote(p)+',0);' for p in src]
    script+=['script_material_create("'+tag+' - '+('Oxidation and wax' if is_chest else 'Bleached grain' if is_wood else 'Mineral bloom')+'");',
             'ui_node_t *sh=script_material_create_node_at("SHADER_GPU",-550.0,30.0);',
             'ui_node_t *sink=script_material_get_node("OUTPUT_MATERIAL_PBR");',
             'script_material_set_text(sh,0,'+quote(shader)+');',
             'script_material_add_input(sh,"RGBA","Scan");script_material_add_input(sh,"RGBA","Finish");',
             'script_material_add_output(sh,"VALUE","Grit");']
    for i in range(3):
        script+=['ui_node_t *t%d=script_material_create_node_at("TEX_IMAGE",-980.0,%d.0);'%(i,i*315),
                 'script_material_set_button(t%d,0,%d.0);'%(i,i)]
        if i<2:script+=['script_material_connect(t%d,0,sh,%d);'%(i,i)]
    if not is_chest:script+=['script_material_set_button(t2,1,3.0);']
    if is_chest:script+=['script_material_add_output(sh,"VALUE","Occ");script_material_add_output(sh,"VALUE","Metallic");',
                          'script_material_connect(sh,2,sink,2);script_material_connect(sh,3,sink,4);']
    script+=['script_material_connect(sh,0,sink,0);script_material_connect(sh,1,sink,3);script_material_connect(t2,0,sink,5);',
             'script_material_update();slot_layer_t *coat=script_layer_new_fill();',
             'script_layer_set_name(coat,"'+tag+' - salt air");',
             'project_filepath_set('+quote(file)+');project_save(0);','}']
    cmd=dest/'paint.c'
    cmd.write_text('\n'.join(script),encoding='utf-8')
    stamp=lambda f:f.stat().st_mtime_ns if f.is_file() else -1
    old=stamp(file)
    run([model,'--script',cmd])
    assert stamp(file)>old,file
    out=dest/'Export'
    out.mkdir(exist_ok=True)
    made=[out/(tag+'_'+name+'.png') for name in ('base','orm','nor')]
    before=list(map(stamp,made))
    run([file,'--export-textures','png','unreal',out])
    assert all(stamp(p)>v for p,v in zip(made,before))
    for p in made:
        with Image.open(p) as im:
            stats=ImageStat.Stat(im)
            print(p.name,im.size,list(map(round,stats.mean)),list(map(round,stats.stddev)),flush=True)
            assert max(stats.stddev[:3])>1.3,'Flat finish'
    print('Painted',file,flush=True)
if __name__=='__main__':
    for name in sys.argv[1:]:render(name)
