"""Rocks and props: join, thin out to a triangle budget, export as glb. Blender as a library."""
import bpy,os,sys
H=os.path.dirname(os.path.abspath(__file__)); PH=f'{H}/../game/assets/ph/mod'; OUT=f'{H}/../game/assets/models'
# name, object index (None = all joined), id, triangles
J=[('rock_face_01',None,'cliff_a',9000),('rock_face_02',None,'cliff_b',9000),('namaqualand_cliff_02',None,'cliff_c',14000),('coastal_cliff_02',None,'cliff_d',16000),('namaqualand_boulder_05',None,'boulder_a',2200),('namaqualand_boulders_01',0,'boulder_b',900),('namaqualand_boulders_01',1,'boulder_c',900)]
J+=[('rock_moss_set_01',i,f'rock_{"abcdef"[i]}',1400) for i in range(6)]+[('rock_moss_set_02',i,f'stone_{"abcdef"[i]}',800) for i in range(6)]
J+=[('stone_fire_pit',None,'firepit',3800),('dead_tree_trunk',None,'log_a',3000),('tree_stump_01',None,'stump',4000),('pine_roots',0,'roots_a',2500),('fern_02',0,'fern_a',1200),('fern_02',2,'fern_b',784)]
J+=[('grass_medium_01',i,f'grass_{i}',900) for i in range(4)]+[('grass_medium_02',i,f'dry_{i}',800) for i in range(3)]+[('weed_plant_02',i,f'weed_{i}',900) for i in range(3)]+[('nettle_plant',5 if False else 4,'nettle',1500),('shrub_03',0,'shrub_a',2300),('dry_branches_medium_01',1,'branch_a',1500),('dry_branches_medium_01',2,'branch_b',1800),('bark_debris_01',0,'bark_a',800)]
J+=[('antique_estoc',None,'sword',8246),('kite_shield',0,'shield_a',3144),('kite_shield',1,'shield_b',2108),('ornate_medieval_mace',None,'mace',5000),('wooden_lantern_01',None,'lantern',6000),('street_rat',None,'rat',5000),('wine_barrel_01',None,'barrel',5000),('wooden_bucket_01',None,'bucket',3500),('rusted_spade_01',None,'spade',3500),('picke_dirty_01',None,'pick',3500)]
J+=[('gothic_statue',None,'statue',16000),('large_castle_door',0,'door_l',4000),('large_castle_door',1,'door_r',4000),('treasure_chest',None,'chest',6000),('wooden_crate_01',None,'crate',4000),('brass_candleholders',0,'candle_a',2500),('brass_candleholders',1,'candle_b',4000),('brass_candleholders',2,'candle_c',5000),('wooden_candlestick',None,'candle_w',2000),('boulder_01',None,'boulder_d',3000),('rock_09',None,'boulder_e',2500),('rock_07',None,'boulder_f',2500)]+[('wooden_barrels_01',i,f'wreck_{i}',2500) for i in range(8)]
for n,i,o,t in J:
    f=f'{OUT}/{o}.glb'
    if os.path.exists(f) and '-f' not in sys.argv: continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: bpy.ops.import_scene.gltf(filepath=f'{PH}/{n}/{n}.gltf')
    except Exception as e: print('FAIL',n,str(e)[:100]); continue
    obs=sorted([x for x in bpy.data.objects if x.type=='MESH'],key=lambda x:x.name)
    if i is not None:
        if i>=len(obs): print('no index',n,i,len(obs)); continue
        for x in obs:
            if x is not obs[i]: bpy.data.objects.remove(x)
        obs=[obs[i]]; 
    for x in list(bpy.data.objects):
        if x.type=='MESH': x.select_set(True); 
    bpy.context.view_layer.objects.active=obs[0]
    if len(obs)>1: bpy.ops.object.join()
    ob=bpy.context.view_layer.objects.active; bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    tr=sum(len(p.vertices)-2 for p in ob.data.polygons)
    if tr>t*1.1: m=ob.modifiers.new('d','DECIMATE'); m.ratio=t/tr; bpy.ops.object.modifier_apply(modifier='d')
    if i is not None: # to the origin, on the floor
        import mathutils; c=[v.co for v in ob.data.vertices]; mx=(min(v.x for v in c)+max(v.x for v in c))/2; my=(min(v.y for v in c)+max(v.y for v in c))/2; mz=min(v.z for v in c); ob.data.transform(mathutils.Matrix.Translation((-mx,-my,-mz)))
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f,use_selection=True,export_format='GLB',export_image_format='JPEG' if n not in('fern_02','grass_medium_01','grass_medium_02','weed_plant_02','nettle_plant','shrub_03') else 'AUTO',export_jpeg_quality=88,export_animations=False)
    print('OK',o,min(tr,t),[round(d,2) for d in ob.dimensions],os.path.getsize(f)//1024,'KB',flush=True)
