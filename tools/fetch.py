"""Download the CC0 Poly Haven files listed below into game/assets/ph. Safe to run again: it skips what is there."""
import json,os,urllib.request as U,concurrent.futures as C,sys
R=os.path.join(os.path.dirname(__file__),'..','game','assets','ph'); H={'User-Agent':'mega-dungeon-game/1.0'}
TEX={ # name: resolution
 'rock_face_03':'2k','marble_cliff_04':'2k','worn_rock_natural_01':'2k','quarry_wall_02':'2k',
 'castle_wall_slates':'2k','castle_wall_varriation':'2k','rough_block_wall':'2k','medieval_blocks_03':'2k','large_sandstone_blocks_01':'2k',
 'rock_tile_floor':'2k','monastery_stone_floor':'2k','cobblestone_floor_08':'1k','old_wood_floor':'1k','weathered_brown_planks':'1k','medieval_wood':'1k','rust_coarse_01':'1k','rusty_metal_02':'1k',
 'sparse_grass':'2k','leafy_grass':'2k','withered_grass':'1k','rocky_trail':'2k','forrest_ground_01':'2k','forest_ground_04':'1k','brown_mud_leaves_01':'1k','dirt_floor':'1k','rock_boulder_dry':'2k','rock_08':'2k','dark_rock_02':'2k','dark_rock':'2k','lichen_rock':'2k','worn_mossy_plasterwall':'2k','mossy_rock':'2k','grey_stone_path':'2k','forest_ground_06':'2k','medieval_wall_02':'2k','gravel_floor_02':'1k',
 # 7.j: leaves, cloth, old paint
 'forest_leaves_02':'1k','forest_leaves_03':'1k','leaves_forest_ground':'1k','dry_decay_leaves':'1k','hessian_230':'1k','rough_linen':'1k','brown_leather':'1k','wool_boucle':'1k','old_mosaic_floor':'2k','red_plaster_weathered':'1k','blue_plaster_weathered':'1k','thatch_roof_angled':'1k'}
MOD={k:'1k' for k in '''rock_face_01 rock_face_02 coastal_cliff_02 namaqualand_boulder_05 namaqualand_boulders_01 rock_moss_set_01 rock_moss_set_02 namaqualand_cliff_02 stone_fire_pit
 pine_tree_01 fir_tree_01 fir_sapling_medium pine_sapling_medium island_tree_01 tree_small_02 shrub_01 shrub_03 shrub_04 searsia_lucida fern_02 grass_medium_01 grass_medium_02 grass_bermuda_01 weed_plant_02 nettle_plant dead_tree_trunk tree_stump_01 dry_branches_medium_01 bark_debris_01 pine_roots
 antique_estoc kite_shield ornate_medieval_mace wooden_lantern_01 street_rat wine_barrel_01 wooden_bucket_01 rusted_spade_01 picke_dirty_01 gothic_statue large_castle_door treasure_chest wooden_crate_01 brass_candleholders wooden_candlestick boulder_01 rock_09 rock_07 root_cluster_02 wooden_barrels_01 wooden_ladder
 ceramic_pot antique_ceramic_vase_01 jug_01 metal_jug brass_pot_01 brass_pot_02 brass_goblets wooden_bowl_01 wicker_basket_01 wooden_axe_02 ornate_medieval_dagger wooden_stool_01 wooden_crate_02 food_apple_01 dead_tree_trunk_02 bull_head large_iron_gate wooden_axe handsaw_wood moss_01 celandine_01 dandelion_01 periwinkle_plant flower_heliophila shrub_sorrel_01 wild_rooibos_bush'''.split()}
CUT='celandine_01 dandelion_01 periwinkle_plant flower_heliophila shrub_sorrel_01 wild_rooibos_bush moss_01'.split() # plants whose outline comes as a separate picture (see tools/props/flowers.py)
def get(u,f):
    if os.path.exists(f): return
    os.makedirs(os.path.dirname(f),exist_ok=True)
    for i in range(3):
        try: d=U.urlopen(U.Request(u,headers=H),timeout=90).read(); open(f+'.t','wb').write(d); os.replace(f+'.t',f); return
        except Exception as e: err=e
    print('FAIL',u,err)
def info(n): return json.load(U.urlopen(U.Request('https://api.polyhaven.com/files/'+n,headers=H),timeout=60))
def jobs():
    for n,r in TEX.items():
        if os.path.exists(f'{R}/tex/{n}_ok'): continue
        d=info(n)
        for k,s in (('Diffuse','diff'),('nor_gl','nor'),('arm','arm'),('Displacement','disp')):
            if k in d: q=d[k].get(r) or d[k]['1k']; e='jpg' if 'jpg' in q else 'png'; yield q[e]['url'],f'{R}/tex/{n}_{s}.{e}'
            else: print('no',n,k)
    for n,r in MOD.items():
        try: g=info(n)['gltf'][r]['gltf']
        except Exception as e: print('no model',n,e); continue
        yield g['url'],f'{R}/mod/{n}/{n}.gltf'
        for p,q in g['include'].items(): yield q['url'],f'{R}/mod/{n}/{p}'
        if n in CUT: q=info(n); q=q.get('Alpha') or q['opacity']; yield q['1k']['png']['url'],f'{R}/mod/{n}/textures/{n}_alpha.png'
J=list(jobs()); print(len(J),'files')
with C.ThreadPoolExecutor(8) as ex: list(ex.map(lambda a:get(*a),J))

for h in ('overcast_soil_puresky','kloppenheim_06_puresky','kloofendal_48d_partly_cloudy_puresky','autumn_field_puresky'):
    get(info(h)['hdri']['2k']['hdr']['url'],f'{R}/sky/{h}.hdr')
