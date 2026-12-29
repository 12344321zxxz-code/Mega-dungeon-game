"""Small clumps of flowers, moss and a twiggy bush from Poly Haven plants: single plants put together, thinned out, outline picture put into the colour picture. python3 tools/props/flowers.py [id ...]"""
from beds import *
import bpy
MOD=os.path.join(ROOT,'game','assets','ph','mod')
def plant(name,idx,tris,keep=1.,seed=0):
    """geometry of one plant of the set, on the floor, centred. keep<1: only so many of its loose pieces (leaves, petals)"""
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{MOD}/{name}/{name}.gltf'); ob=sorted([x for x in bpy.data.objects if x.type=='MESH'],key=lambda x:x.name)[idx]; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob; bpy.ops.object.transform_apply(location=False,rotation=True,scale=True); m=ob.data; n=sum(len(p.vertices)-2 for p in m.polygons)
    if n>tris*1.08: d=ob.modifiers.new('d','DECIMATE'); d.ratio=tris/n; bpy.ops.object.modifier_apply(modifier='d'); m=ob.data
    m.calc_loop_triangles(); L=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get('loops',L); vi=np.empty(len(m.loops),int); m.loops.foreach_get('vertex_index',vi); co=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',co); co=co.reshape(-1,3); uv=np.empty(len(m.loops)*2); m.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); nn=np.empty(len(m.loops)*3,np.float32); m.corner_normals.foreach_get('vector',nn); nn=nn.reshape(-1,3)
    P=co[vi[L]][:,[0,2,1]]*[1,1,-1]; N=nn[L][:,[0,2,1]]*[1,1,-1]; U=uv[L]*[1,-1]+[0,1]; P-=[(P[:,0].min()+P[:,0].max())/2,P[:,1].min(),(P[:,2].min()+P[:,2].max())/2]; k,first,inv=np.unique(np.round(np.hstack([P*1e4,U*4096]),0),axis=0,return_index=True,return_inverse=True); return P[first],N[first],U[first],inv.ravel().reshape(-1,3)
def clump(id,name,L,note,fix=None,S=1024,up=.55,k=1.):
    im=cv2.imread(f'{MOD}/{name}/textures/{name}_diff_1k.jpg')[...,::-1].astype(float)/255; al=cv2.imread(f'{MOD}/{name}/textures/{name}_alpha.png',cv2.IMREAD_GRAYSCALE).astype(np.float32)/255
    if fix: im=fix(im)
    m=(al>.5).astype(np.float32); den=cv2.GaussianBlur(m,(0,0),6)[...,None]+1e-4; im=np.where(m[...,None]>0,im,cv2.GaussianBlur(im*m[...,None],(0,0),6)/den); t=cv2.resize(np.dstack([im,al]),(S,S),interpolation=cv2.INTER_AREA); P,N,U,F=[],[],[],[]; o=0; C={}
    for i,(ix,tris,x,z,yaw,s) in enumerate(L):
        if (ix,tris) not in C: C[ix,tris]=plant(name,ix,tris)
        p,n,u,f=C[ix,tris]; R=ry(math.radians(yaw)); P.append(p@R.T*s+[x,0,z]); q=n@R.T; q=q*(np.where((q[:,1]<0)[:,None],-1,1)); N.append(q*(1-up)+A([0,up,0])); U.append(u); F.append(f+o); o+=len(p)
    P=np.vstack(P)*k; save(id,[surf('plant',P,np.vstack(N),np.vstack(U),np.vstack(F),b8(t),alpha=True)],note)
def blue(im):
    """rose periwinkle -> the blue-violet one that grows in European woods"""
    r,g,b=im[...,0],im[...,1],im[...,2]; k=np.clip((np.minimum(r,b)-g)*5,0,1); return mx(im,np.dstack([r*.50,g*1.05,b*.92]),k)
def soft(im): l=lumi(im)[...,None]; return l+(im-l)*.85
def ALLS():
    g=np.random.default_rng(3)
    yield 'fl_yellow',lambda:clump('fl_yellow','celandine_01',[(3,900,0,0,0,1.),(4,442,.14,.08,120,1.)],'lesser celandine: round leaves, small yellow flowers, 0.35 m',soft)
    yield 'fl_dande',lambda:clump('fl_dande','dandelion_01',[(1,1300,0,0,0,1.),(3,300,.15,.09,70,1.)],'dandelions, 0.3 m',soft)
    yield 'fl_blue',lambda:clump('fl_blue','periwinkle_plant',[(4,520,0,0,0,.8),(5,420,.09,.06,130,.85),(5,420,-.07,.07,20,.8)],'periwinkle, blue-violet, 0.25 m',lambda i:soft(blue(i)))
    yield 'fl_blue2',lambda:clump('fl_blue2','flower_heliophila',[(2,1500,0,0,0,1.)],'thin tall plant with pale flowers, 0.35 m',soft)
    yield 'fl_red',lambda:clump('fl_red','shrub_sorrel_01',[(0,353,0,0,0,2.),(1,414,.08,.04,80,2.),(10,148,-.04,.07,190,2.),(9,67,.03,-.06,20,2.2),(6,71,-.06,-.03,0,2.),(0,353,-.09,.0,200,1.7)],'wood sorrel with pink flowers, 0.25 m',soft)
    yield 'bush_c',lambda:clump('bush_c','wild_rooibos_bush',[(4,1193,0,0,0,1.6)],'thin brown-green bush, 0.5 m',soft)
    yield 'moss_a',lambda:clump('moss_a','moss_01',[(int(g.integers(0,12)),99,(.095+.03*math.sin(i*2.4*2))*math.sqrt(i/150)*math.cos(i*2.4),.09*math.sqrt(i/150)*math.sin(i*2.4),i*77,g.uniform(1.0,1.5)*(1.25-.5*i/150)) for i in range(150)],'cushion of moss, 0.25 m',soft,512)
if __name__=='__main__':
    for n,f in ALLS():
        if len(sys.argv)<2 or n in sys.argv[1:]: f()
