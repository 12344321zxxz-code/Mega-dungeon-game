"""Turn scanned trees of millions of triangles into light ones: trunk mesh + leaf cards cut from the scan itself ("billboard cloud").
python3 tools/prep_trees.py name object_index out_id cards height_or_0"""
import sys,json,os,struct,io,numpy as np
from PIL import Image
from scipy.cluster.vq import kmeans2
H=os.path.dirname(os.path.abspath(__file__)); PH=f'{H}/../game/assets/ph/mod'; OUT=f'{H}/../game/assets/models'; os.makedirs(OUT,exist_ok=True)
def load(name):
    d=f'{PH}/{name}'; g=json.load(open(f'{d}/{name}.gltf')); B=[np.fromfile(f'{d}/{b["uri"]}',np.uint8) for b in g['buffers']]
    CT={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8}; NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)
    def acc(i): a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); t=CT[a['componentType']]; n=NC[a['type']]; return B[v['buffer']][o:o+a['count']*n*np.dtype(t).itemsize].view(t).reshape(-1,n)
    ims={}
    def tex(m,key):
        m=g['materials'][m]; p=m.get('pbrMetallicRoughness',{}); t=p.get('baseColorTexture') if key=='c' else m.get('normalTexture')
        if t is None: return None
        u=g['images'][g['textures'][t['index']]['source']]['uri']
        if u not in ims: ims[u]=np.asarray(Image.open(f'{d}/{u}').convert('RGBA'),np.float32)/255.
        return ims[u]
    out=[]
    for me in g['meshes']: out.append([dict(P=acc(p['attributes']['POSITION']),U=acc(p['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in p['attributes'] else np.zeros((g['accessors'][p['attributes']['POSITION']]['count'],2),np.float32),F=acc(p['indices']).reshape(-1,3),mat=p['material'],name=g['materials'][p['material']]['name'],tex=tex(p['material'],'c')) for p in me['primitives']])
    return out
def samp(T,U): h,w=T.shape[:2]; return T[(np.floor(U[:,1]*h).astype(int))%h,(np.floor(U[:,0]*w).astype(int))%w]
def write_glb(path,prims,images):
    buf=bytearray(); views=[]; ac=[]
    def put(b,**k):
        while len(buf)%4: buf.append(0)
        views.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b),**k)); buf.extend(b); return len(views)-1
    def add(a,ct,t): a=np.ascontiguousarray(a); q=dict(bufferView=put(a.tobytes()),componentType=ct,count=len(a),type=t); 
    def ad(a,ct,t,mm=False):
        a=np.ascontiguousarray(a); q=dict(bufferView=put(a.tobytes()),componentType=ct,count=len(a),type=t)
        if mm: q['min']=a.min(0).tolist(); q['max']=a.max(0).tolist()
        ac.append(q); return len(ac)-1
    P=[]; mats=[]
    for i,p in enumerate(prims):
        at=dict(POSITION=ad(p['P'].astype(np.float32),5126,'VEC3',True),NORMAL=ad(p['N'].astype(np.float32),5126,'VEC3'),TEXCOORD_0=ad(p['U'].astype(np.float32),5126,'VEC2'))
        if 'C' in p: at['COLOR_0']=ad(p['C'].astype(np.float32),5126,'VEC4')
        P.append(dict(attributes=at,indices=ad(p['F'].astype(np.uint32).ravel(),5125,'SCALAR'),material=i)); m=dict(name=p['name'],pbrMetallicRoughness=dict(baseColorTexture=dict(index=p['img']),metallicFactor=0,roughnessFactor=.9)); 
        if p.get('cut'): m['alphaMode']='MASK'; m['doubleSided']=True
        mats.append(m)
    im=[]
    for a,fmt in images: o=io.BytesIO(); Image.fromarray(a).save(o,fmt); im.append(dict(bufferView=put(o.getvalue()),mimeType='image/png' if fmt=='PNG' else 'image/jpeg'))
    while len(buf)%4: buf.append(0)
    g=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name=os.path.basename(path)[:-4])],meshes=[dict(primitives=P)],materials=mats,textures=[dict(source=i) for i in range(len(im))],images=im,accessors=ac,bufferViews=views,buffers=[dict(byteLength=len(buf))])
    js=json.dumps(g).encode(); js+=b' '*(-len(js)%4); open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(buf))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(buf),0x004E4942)+bytes(buf))
SLAB=9.
def main(name,oi,oid,K,height,trunk_tris=2600):
    rng=np.random.default_rng(1); O=load(name)[oi]; allP=np.vstack([p['P'] for p in O]); base=allP[:,1].min(); H0=allP[:,1].max()-base; S=(height/H0) if height else 1
    leaf=[];wood=[]
    for p in O:
        n=p['name'].lower(); a=p['tex'][...,3].min()<.5 if p['tex'] is not None else False
        (leaf if a or any(k in n for k in('leaf','leaves','needle','twig','foliage','branch')) else wood).append(p)
    leaf=[p for p in leaf if p['tex'] is not None]; wood=[p for p in wood if p['tex'] is not None]
    if not leaf: print('names',[p['name'] for p in O]); leaf=[O[-1]]; wood=O[:-1]
    print(oid,'leaf',[(p['name'],len(p['F'])) for p in leaf],'wood',[(p['name'],len(p['F'])) for p in wood],'H',round(H0,1))
    # sample the leaves as points
    pts=[];col=[]
    per=max(1,int(6e6/sum(len(p['F']) for p in leaf)))
    for p in leaf:
        F=p['F']; sel=np.arange(len(F)) if len(F)<3e6 else rng.choice(len(F),int(3e6),False); 
        for k in range(min(per,14)):
            r=rng.random((len(sel),2)); s=r.sum(1)>1; r[s]=1-r[s]; w=np.stack([1-r.sum(1),r[:,0],r[:,1]],1).astype(np.float32); f=F[sel]; q=(p['P'][f]*w[...,None]).sum(1); u=(p['U'][f]*w[...,None]).sum(1); c=samp(p['tex'],u); ok=c[:,3]>.4; pts.append(q[ok]); col.append(c[ok,:3])
    # thin twigs of the wood go into the cards as well
    X=np.vstack(pts); C=np.vstack(col); X=X-[0,base,0]
    sub=rng.choice(len(X),min(len(X),60000),False); cen=X[sub][rng.choice(len(sub),K,False)]; cen,_=kmeans2(X[sub].astype(np.float64),cen.astype(np.float64),iter=14,minit='matrix'); 
    from scipy.spatial import cKDTree
    lab=cKDTree(cen).query(X,workers=2)[1]; atlas=4096 if K>260 else 2048 if K>70 else 1024; n=int(np.ceil(np.sqrt(K*1.0))); cs=atlas//n; A=np.zeros((atlas,atlas,4),np.float32); V=[];N=[];U=[];Fc=[];Cc=[]; mid=np.array([0,H0*.5,0]); order=np.argsort(lab); st=np.searchsorted(lab[order],np.arange(K+1)); R=np.percentile(np.hypot(X[:,0],X[:,2]),97)
    for k in range(K):
        ii=order[st[k]:st[k+1]]
        if len(ii)<40: continue
        x=X[ii]; m=x.mean(0); q=x-m; w,v=np.linalg.eigh(np.cov(q[rng.choice(len(q),min(len(q),3000))].T)); ax,ay,nz=v[:,2],v[:,1],v[:,0]
        if np.dot(nz,m-mid*[0,1,0])<0: nz=-nz
        ay=np.cross(nz,ax); a=q@ax; b=q@ay; lo=[np.percentile(a,.6),np.percentile(b,.6)]; hi=[np.percentile(a,99.4),np.percentile(b,99.4)]; d=q@nz; pad=3; sz=max(hi[0]-lo[0],hi[1]-lo[1]); sc=(cs-2*pad)/sz
        i=np.round((a-lo[0])*sc).astype(int)+pad; j=np.round((b-lo[1])*sc).astype(int)+pad; ok=(i>=1)&(j>=1)&(i<cs-1)&(j<cs-1)&(np.abs(d)<SLAB); o=np.argsort(d[ok]); i=i[ok][o]; j=j[ok][o]; c=C[ii][ok][o]*(.72+.28*np.clip((d[ok][o]-d.min())/(np.ptp(d)+1e-6),0,1))[:,None]
        cell=np.zeros((cs,cs,4),np.float32); cell[j,i,:3]=c; cell[j,i,3]=1; gx,gy=(k%n)*cs,(k//n)*cs; A[gy:gy+cs,gx:gx+cs]=cell
        w1=(hi[0]-lo[0]); h1=(hi[1]-lo[1]); base_i=len(V); out=m-[0,m[1]*.55+H0*.18,0]; out=out/(np.linalg.norm(out)+1e-6); ao=np.clip(.35+.65*np.hypot(m[0],m[2])/(R*(1.02-m[1]/H0*.8)+.3),.35,1)
        for uu,vv in((0,0),(1,0),(1,1),(0,1)):
            V.append((m+ax*(lo[0]+w1*uu)+ay*(lo[1]+h1*vv))*S); nn=out*.75+nz*.25+(ax*(uu-.5)+ay*(vv-.5))*.5; N.append(nn/np.linalg.norm(nn)); U.append([(gx+pad+w1*uu*sc)/atlas,(gy+pad+h1*vv*sc)/atlas]); Cc.append([ao,m[1]/H0,rng.random(),1])
        Fc+=[[base_i,base_i+1,base_i+2],[base_i,base_i+2,base_i+3]]
    # spread colour under the holes so mip maps do not turn dark
    al=A[...,3]>0; rgb=A[...,:3].copy(); w=al.astype(np.float32); import cv2
    for s in (2,4,8,16,40):
        b=cv2.blur(rgb*w[...,None],(s*2+1,)*2); bw=cv2.blur(w,(s*2+1,)*2); f=(w==0)&(bw>1e-4); rgb[f]=b[f]/bw[f][:,None]; w=np.where(f,1,w)
    img=np.dstack([np.clip(rgb,0,1),al])*255; prims=[dict(P=np.array(V),N=np.array(N),U=np.array(U),F=np.array(Fc),C=np.array(Cc),name='leaf',img=0,cut=True)]; images=[(img.astype(np.uint8),'PNG')]
    if wood:
        import bpy
        for p in sorted(wood,key=lambda p:-len(p['F']))[:2]:
            bpy.ops.wm.read_factory_settings(use_empty=True); P=p['P']-[0,base,0]; F=p['F']
            if len(F)>4e5: # drop thin twigs first: islands of small extent are cheap to find by random thinning of far points
                r=np.hypot(P[:,0],P[:,2]); keep=(r<R*.62)[F].all(1); F=F[keep]
            u,inv=np.unique(F,return_inverse=True); P=P[u]; UV=p['U'][u]; F=inv.reshape(-1,3); me=bpy.data.meshes.new('w'); me.from_pydata(P.tolist(),[],F.tolist()); l=me.uv_layers.new(); l.data.foreach_set('uv',UV[F.ravel()].ravel()); ob=bpy.data.objects.new('w',me); bpy.context.collection.objects.link(ob); bpy.context.view_layer.objects.active=ob
            mo=ob.modifiers.new('m','WELD'); mo.merge_threshold=.0005; mo=ob.modifiers.new('d','DECIMATE'); mo.ratio=min(1,trunk_tris/len(F)); dg=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(dg).to_mesh(); e.calc_loop_triangles(); T=np.array([t.loops for t in e.loop_triangles]).ravel(); li=np.zeros(len(e.loops),int); e.loops.foreach_get('vertex_index',li); co=np.zeros(len(e.vertices)*3); e.vertices.foreach_get('co',co); co=co.reshape(-1,3); nn=np.zeros(len(e.vertices)*3); e.vertices.foreach_get('normal',nn); nn=nn.reshape(-1,3); uv=np.zeros(len(e.loops)*2); e.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); vi=li[T]
            prims.append(dict(P=co[vi]*S,N=nn[vi],U=uv[T],F=np.arange(len(T)).reshape(-1,3),C=np.stack([np.clip(.5+.5*co[vi][:,1]/H0,0,1),co[vi][:,1]/H0*0,np.zeros(len(vi)),np.ones(len(vi))],1),name='bark',img=len(images))); images.append(((p['tex'][...,:3]*255).astype(np.uint8),'JPEG')); break
    write_glb(f'{OUT}/{oid}.glb',prims,images); print(oid,'tris',sum(len(p['F']) for p in prims),os.path.getsize(f'{OUT}/{oid}.glb')//1024,'KB')
if __name__=='__main__': a=sys.argv; SLAB=float(a[6]) if len(a)>6 else 9.; main(a[1],int(a[2]),a[3],int(a[4]),float(a[5]),trunk_tris=int(a[7]) if len(a)>7 else 2600)
