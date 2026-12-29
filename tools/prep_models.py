"""Rocks and props: join, thin out to a triangle budget, export as glb. Blender as a library."""
import bpy,os,sys,math,mathutils,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); PH=f'{H}/../game/assets/ph/mod'; OUT=f'{H}/../game/assets/models'
# name, object index (None = all joined), id, triangles
J=[('rock_face_01',None,'cliff_a',9000),('rock_face_02',None,'cliff_b',9000),('namaqualand_cliff_02',None,'cliff_c',14000),('coastal_cliff_02',None,'cliff_d',16000),('namaqualand_boulder_05',None,'boulder_a',2200),('namaqualand_boulders_01',0,'boulder_b',900),('namaqualand_boulders_01',1,'boulder_c',900)]
J+=[('rock_moss_set_01',i,f'rock_{"abcdef"[i]}',1400) for i in range(6)]+[('rock_moss_set_02',i,f'stone_{"abcdef"[i]}',800) for i in range(6)]
J+=[('stone_fire_pit',None,'firepit',3800),('dead_tree_trunk',None,'log_a',3000),('tree_stump_01',None,'stump',4000),('pine_roots',0,'roots_a',2500),('fern_02',0,'fern_a',1200),('fern_02',2,'fern_b',784)]
J+=[('grass_medium_01',i,f'grass_{i}',900) for i in range(4)]+[('grass_medium_02',i,f'dry_{i}',800) for i in range(3)]+[('weed_plant_02',i,f'weed_{i}',900) for i in range(3)]+[('nettle_plant',5 if False else 4,'nettle',1500),('shrub_03',0,'shrub_a',2300),('dry_branches_medium_01',1,'branch_a',1500),('dry_branches_medium_01',2,'branch_b',1800),('bark_debris_01',0,'bark_a',800)]
J+=[('antique_estoc',None,'sword',8246),('kite_shield',0,'shield_a',3144),('kite_shield',1,'shield_b',2108),('ornate_medieval_mace',None,'mace',5000),('wooden_lantern_01',None,'lantern',6000),('street_rat',None,'rat',5000),('wine_barrel_01',None,'barrel',5000),('wooden_bucket_01',None,'bucket',3500),('rusted_spade_01',None,'spade',3500),('picke_dirty_01',None,'pick',3500)]
J+=[('gothic_statue',None,'statue',16000),('large_castle_door',0,'door_l',4000),('large_castle_door',1,'door_r',4000),('treasure_chest',None,'chest',6000),('wooden_crate_01',None,'crate',4000),('brass_candleholders',0,'candle_a',2500),('brass_candleholders',1,'candle_b',4000),('brass_candleholders',2,'candle_c',5000),('wooden_candlestick',None,'candle_w',2000),('boulder_01',None,'boulder_d',3000),('rock_09',None,'boulder_e',2500),('rock_07',None,'boulder_f',2500)]+[('wooden_barrels_01',i,f'wreck_{i}',2500) for i in range(8)]
# 7.j: colour and life. 5th value = largest picture size
J+=[('ceramic_pot',None,'pot_a',2400,512,.62),('antique_ceramic_vase_01',None,'vase_a',2200,512),('jug_01',None,'jug_a',2000,512),('metal_jug',None,'jug_b',2000,512),('brass_pot_01',None,'brass_a',2400,512),('brass_pot_02',None,'brass_b',2200,512),('brass_goblets',0,'goblet',1500,512),('wooden_bowl_01',None,'bowl',1600,512),('wicker_basket_01',None,'basket',3000,1024),('wooden_axe_02',0,'axe_a',1600,512),('ornate_medieval_dagger',0,'dagger',1700,512),('wooden_stool_01',None,'stool',2200,512),('wooden_crate_02',None,'crate_b',2400,1024),('food_apple_01',None,'apple',500,512),('dead_tree_trunk_02',0,'log_b',3000,1024),('bull_head',None,'bullhead',3000,512),('large_iron_gate',2,'gate',7000,1024),('wooden_axe',0,'axe_b',1800,512),('handsaw_wood',0,'saw',1500,512)]
# the flowers and moss_a are made by tools/props/flowers.py
LEAFY=('fern_02','grass_medium_01','grass_medium_02','weed_plant_02','nettle_plant','shrub_03')
def cloudy(h,w,f,seed): # soft noise that tiles
    g=np.random.default_rng(seed); o=np.zeros((h,w)); y=np.fft.fftfreq(h)[:,None]*h; x=np.fft.fftfreq(w)[None]*w; r=np.hypot(x,y); a=np.fft.fft2(g.standard_normal((h,w)))*np.where(r>0,1/np.maximum(r,f)**1.7,0); o=np.fft.ifft2(a).real; return o/o.std()
def clay(c,base,dark,keep=0.,seed=1):
    """porcelain -> old fired clay. keep = how much of the painted pattern stays as brown brush work"""
    h,w=c.shape[:2]; n=cloudy(h,w,3,seed)*.10+cloudy(h,w,40,seed+1)*.05; pat=np.clip((c.max(2)-c.min(2))*2.2+(.55-c.mean(2))*.8,0,1); r=np.array(base)*(1+n)[...,None]; r=r*(1-np.clip(cloudy(h,w,5,seed+2)-.6,0,1)[...,None]*.35); return r*(1-pat[...,None]*keep)+np.array(dark)*pat[...,None]*keep
def no_letters(c):
    """takes the burnt-in initials off the crate lid: that part of the picture is painted over with the plain board beside it"""
    h,w=c.shape[:2]; c=c.copy(); y0,y1=int(h*.12),int(h*.30); o=(y1-y0)
    for x0,x1 in ((.015,.150),(.235,.375)): # Blender pictures start at the bottom
        a,b=int(w*x0),int(w*x1); src=c[y1:y1+o,a:b]; k=np.minimum(1,np.minimum(np.arange(o),np.arange(o)[::-1])/(o*.12))[:,None,None]*np.minimum(1,np.minimum(np.arange(b-a),np.arange(b-a)[::-1])/6)[None,:,None]; c[y0:y1,a:b]=c[y0:y1,a:b]*(1-k)+src[::-1]*k
    return c*np.array((.70,.66,.60))
def worn(c): # light new wood -> handled for years; iron stays as it is
    k=np.clip((c.max(2)-c.min(2))*6-.5,0,1)[...,None]; return c*(1-k)+c*np.array((.56,.47,.38))*(1+.10*cloudy(*c.shape[:2],6,4))[...,None]*k
FIX={'crate_b':no_letters,'vase_a':lambda c:clay(c,(.40,.26,.17),(.20,.115,.07),.42),'jug_a':lambda c:clay(c,(.35,.26,.17),(.2,.12,.08),.12,5),'jug_b':lambda c:c.mean(2)[...,None]*np.array((.50,.41,.31))*(1+.12*cloudy(*c.shape[:2],4,3))[...,None],'pot_a':lambda c:c*np.array((.80,.74,.64)),'goblet':lambda c:c*.75,'stool':lambda c:c*np.array((.62,.52,.42)),'apple':lambda c:c*np.array((.62,.60,.52))+.015,'axe_a':worn,'axe_b':worn,'saw':worn,'basket':lambda c:c*np.array((.80,.70,.55))}
ROUGH={'vase_a':.78,'jug_a':.62,'jug_b':.55,'stool':.75,'apple':.62}
def image_work(o,ob,big):
    for m in ob.data.materials:
        for nd in (m.node_tree.nodes if m and m.node_tree else []):
            if nd.type!='TEX_IMAGE' or not nd.image or nd.image.get('done'): continue
            im=nd.image; im['done']=1; w,h=im.size
            if max(w,h)>big: im.scale(w*big//max(w,h),h*big//max(w,h)); w,h=im.size
            col='_diff' in im.name; arm='_arm' in im.name or '_rough' in im.name
            if (col and o in FIX) or (arm and o in ROUGH):
                a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4)
                if col: a[...,:3]=np.clip(FIX[o](a[...,:3]),0,1)
                else: a[...,1]=np.clip(a[...,1]*.35+ROUGH[o]*.7,0,1); a[...,2]*=1. if o=='jug_b' else 0.
                im.pixels.foreach_set(a.ravel()); im.update()
            im.pack()
for n,i,o,t,*big in J:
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
    if big: image_work(o,ob,big[0])
    if len(big)>1: ob.data.transform(mathutils.Matrix.Scale(big[1],4))
    if i is not None: # to the origin, on the floor
        c=[v.co for v in ob.data.vertices]; mx=(min(v.x for v in c)+max(v.x for v in c))/2; my=(min(v.y for v in c)+max(v.y for v in c))/2; mz=min(v.z for v in c); ob.data.transform(mathutils.Matrix.Translation((-mx,-my,-mz)))
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f,use_selection=True,export_format='GLB',export_image_format='JPEG' if n not in LEAFY else 'AUTO',export_jpeg_quality=88,export_animations=False)
    print('OK',o,min(tr,t),[round(d,2) for d in ob.dimensions],os.path.getsize(f)//1024,'KB',flush=True)
