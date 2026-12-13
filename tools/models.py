from pathlib import Path
import requests, hashlib, concurrent.futures, json, time
models='ship_pinnace wine_barrel_01 wooden_crate_01 wicker_basket_01 wooden_lantern_01 wooden_bucket_01 coast_rocks_02 coastal_cliff_02 fir_sapling jacaranda_tree shrub_02 wooden_bowl_01 round_wooden_table_01 bar_chair_round_01 modular_wooden_pier coast_land_rocks_03 coastal_cliff_04 namaqualand_boulder_03 namaqualand_cliff_01 boulder_01 wine_bottles_01 jug_01 brass_pot_01 ceramic_vase_03 food_apple_01 lemon food_pomegranate_01 wooden_cutting_board wooden_spoon vintage_cabinet_01 wooden_ladder wooden_crate_02 wooden_barrels_01 wicker_basket_02 wooden_broom planter_pot_clay fern_02 standing_chalkboard_01 treasure_chest'.split()
def geturl(url):
    for attempt in range(3):
        try:
            r=requests.get(url,timeout=80,headers={'User-Agent':'SaltmerePrototype/1.0'})
            r.raise_for_status()
            return r
        except requests.RequestException:
            if attempt==2:raise
            time.sleep(2)
def fetch(info):
    path,entry=info
    if not path.exists():
        path.parent.mkdir(parents=True,exist_ok=True)
        data=geturl(entry['url']).content
        assert hashlib.md5(data).hexdigest()==entry['md5']
        path.write_bytes(data)
def load(model):
    try:
        folder=Path('build/library')/model
        folder.mkdir(exist_ok=True,parents=True)
        if (folder/(model+'.gltf')).exists():return
        data=geturl('https://api.polyhaven.com/files/'+model).json()
        entry=data['gltf']['1k']['gltf']
        for k,v in entry.get('include',{}).items():
            assert (folder/k).resolve().is_relative_to(folder.resolve())
            fetch((folder/k,v))
        fetch((folder/(model+'.gltf'),entry))
        print('READY',model,flush=True)
    except Exception as e: print('ERROR',model,str(e)[:150],flush=True)
with concurrent.futures.ThreadPoolExecutor(5) as pool:
    for t in pool.map(load,models):pass
