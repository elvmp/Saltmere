"""Street material in the import_port builder context. Same height field as coast.py."""
tc=node('TextureCoordinate',-1530,443)
def paving_map(label,kind,x,y):
    tex=u.load_asset(folder+'/'+label) if assets.does_asset_exist(folder+'/'+label) else add(root/'Art'/'Surfaces'/(label+'.jpg'),folder,label)[0]
    if kind=='MASKS':
        tex.set_editor_property('srgb',False)
        tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
        assets.save_loaded_asset(tex,False)
    return node('TextureSample',x,y,texture=tex,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+kind))
height=paving_map('Quay_H','MASKS',-1260,840)
silt=paving_map('Moss_D','COLOR',-880,1220)
stretch=custom('return mul(float2x2(.471,-.285,.285,.471),Q)+.143;',{'Q':tc},2,-1300,1230)
link(stretch,silt,'UVs')
# Wet mortar, patchy stains and standing water gather in the lower parts.
mask=custom("""
float2 p=Q*float2(1.43,2.1);
float field=0,amp=.51;
[unroll] for(int j=0;j<6;j++){
    float2 a=floor(p),f=frac(p); f=f*f*(3.-2.*f);
    float4 h=dot(a,float2(127.1,311.7))+float4(0.,127.1,311.7,438.8);
    h=frac(sin(h)*43758.5453);
    field+=amp*lerp(lerp(h.x,h.y,f.x),lerp(h.z,h.w,f.x),f.y);
    p=mul(float2x2(1.58,-1.29,1.29,1.58),p)+8.7; amp*=.49;
}
float verge=smoothstep(.72,1.48,abs(Q.y+.42));
float damp=field+.124*verge+.13*(.52-H.r);
float water=smoothstep(.671,.740,damp);
float wet=smoothstep(.29,.674,damp);
float dirt=saturate((.54-H.r)*1.8+.28*verge+.13*sin(3.1*Q.x+sin(7.6*Q.y)));
return float3(wet,water,dirt);
""",{'Q':tc,'H':height},3,-670,837)
colour=custom("""
float3 dry=D.rgb*(.946+.72*(S.rgb-.153));
float3 found=lerp(dry,dry*.48+S.rgb*float3(.14,.138,.093),W.b);
return found*lerp(1.04,.34,W.r);
""",{'D':final,'S':silt,'W':mask},3,-153,-276)
put(colour,'BASE_COLOR')
rough=custom('return lerp(saturate(.19+.72*R.r+.17*W.b-.345*W.r),.069,W.g);',{'R':samples[2],'W':mask},1,-155,464)
put(rough,'ROUGHNESS')
pave_normal=custom('return normalize(lerp(N.rgb,float3(0.,0.,1.),.958*W.g));',{'N':samples[1],'W':mask},3,-152,163)
put(pave_normal,'NORMAL')
