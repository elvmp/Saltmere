from pathlib import Path
import requests, hashlib, concurrent.futures
folder=Path('Art/Surfaces')
folder.mkdir(exist_ok=True,parents=True)
materials={'Timber':'weathered_brown_planks','Pavers':'cobblestone_floor_05','Cliff':'cliff_side','Stone':'castle_wall_slates','Tile':'clay_roof_tiles_02','Render':'grey_plaster_02','Moss':'mossy_rock','Floor':'brown_planks_08',"Quay":"cobblestone_floor_08","Weathered":"worn_mossy_plasterwall","Masonry":"old_stone_wall_02","Linen":"rough_linen","Oak":"medieval_wood","Slate":"grey_roof_tiles_02","Lime":"plaster_stone_wall_01","Rubble":"medieval_blocks_03"}
def load(info):
    name,asset=info
    if all((folder/(name+"_"+k+".jpg")).exists() for k in "DNR"):return
    data=requests.get('https://api.polyhaven.com/files/'+asset,headers={'User-Agent':'SaltmerePrototype/1.0'},timeout=30).json()
    for channel,t in [('Diffuse','D'),('nor_dx','N'),('Rough','R')]:
        tex=data[channel]['2k' if name in ['Timber','Pavers','Stone','Cliff','Quay','Weathered','Masonry','Oak','Rubble','Lime'] else '1k']['jpg']
        path=folder/(name+'_'+t+'.jpg')
        if not path.exists():
            r=requests.get(tex['url'],timeout=60)
            r.raise_for_status()
            assert hashlib.md5(r.content).hexdigest()==tex['md5']
            data=r.content
            if name=='Linen' and t=='D':
                # The upstream JPEG includes workstation paths in EXIF and APP13.
                # Omit only those metadata blocks and retain the original compressed scan.
                keep=bytearray(data[:2])
                offset=2
                while data[offset]==255 and data[offset+1]!=218:
                    end=offset+2+int.from_bytes(data[offset+2:offset+4],'big')
                    assert offset+4<=end<=len(data)
                    if data[offset+1] not in (225,237):
                        keep.extend(data[offset:end])
                    offset=end
                data=bytes(keep)+data[offset:]
            path.write_bytes(data)
        print(path,flush=True)
with concurrent.futures.ThreadPoolExecutor(4) as pool:
    for t in pool.map(load,materials.items()):pass
if not (folder/'Quay_H.jpg').exists():
    info=requests.get('https://api.polyhaven.com/files/'+materials['Quay'],headers={'User-Agent':'SaltmerePrototype/1.0'},timeout=30).json()
    height=info['Displacement']['1k']['jpg']
    raw=requests.get(height['url'],timeout=60).content
    assert hashlib.md5(raw).hexdigest()==height['md5']
    (folder/'Quay_H.jpg').write_bytes(raw)
