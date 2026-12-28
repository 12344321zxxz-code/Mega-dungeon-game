"""Creature -> .glb for Godot, straight from the kit (no .json step): skin with colour, normal, occlusion/roughness/metal and glow maps, a second see-through surface for fur, hair and rags (c.cards), all clips.
Also keeps game/assets/creatures/index.json up to date."""
import struct,json,os,cv2,numpy as np
from creatures.anim import *
OUT=os.path.abspath(os.path.join(HERE,'..','..','game','assets','creatures'))
def cards(c,P,N,U,F,C,W,shade=None):
    """adds strands: points, normals, uv in the card texture (see cardtex), faces, colour per vertex (0..1), weights (n,bones)"""
    q=getattr(c,'cards',None) or dict(P=np.zeros((0,3)),N=np.zeros((0,3)),U=np.zeros((0,2)),F=np.zeros((0,3),int),C=np.zeros((0,3)),W=np.zeros((0,len(c.bones))))
    c.cards=dict(P=np.vstack([q['P'],P]),N=np.vstack([q['N'],N]),U=np.vstack([q['U'],U]),F=np.vstack([q['F'],F+len(q['P'])]),C=np.vstack([q['C'],C]),W=np.vstack([q['W'],W]))
@lru_cache(1)
def cardtex(S=512):
    """4 columns x 2 rows of hair tufts, root at the top (v=0). Row 0 fine dense fur, row 1 long loose hair. grey = light and dark strands, alpha = shape"""
    f=os.path.join(CACHE,'cardtex2.png')
    if os.path.exists(f): return cv2.imread(f,cv2.IMREAD_UNCHANGED)
    K=4; im=np.zeros((S*K,S*K),np.float32); al=np.zeros((S*K,S*K),np.uint8); g=np.random.default_rng(4); cw=S*K//4; ch=S*K//2; order=[]
    for r in range(2):
        for q in range(4):
            n=(120,52)[r]
            for i in range(n):
                x0=(.5+.40*g.uniform(-1,1))*cw; L=ch*g.uniform(.55,.97)*(1-.35*abs(x0/cw-.5)*2); bend=g.normal(0,.10 if r==0 else .16)*cw+(x0-cw/2)*g.uniform(-.55,.25); w=g.uniform(3.0,5.5)*(1.0 if r==0 else .9); to=.5+.5*g.random(); t=np.linspace(0,1,14); wx=g.uniform(-.03,.03)*cw
                x=x0+bend*t**1.8+wx*np.sin(t*5); y=L*t; j=q*cw; pts=np.stack([np.clip(x,6,cw-6)+j,y+r*ch],1)
                for a in range(13):
                    ww=max(1,int(round(w*(1-t[a])**.6*2))); v=float(to*(.55+.45*t[a])); p0,p1=tuple(int(z) for z in pts[a]),tuple(int(z) for z in pts[a+1]); cv2.line(im,p0,p1,v,ww,cv2.LINE_8); cv2.line(al,p0,p1,255,ww,cv2.LINE_8)
    m=(al>0).astype(np.float32); den=cv2.GaussianBlur(m,(0,0),14)+1e-3; fill=cv2.GaussianBlur(im*m,(0,0),14)/den; im=np.where(m>0,im,fill); im=cv2.resize(im,(S,S),interpolation=cv2.INTER_AREA); a=cv2.resize(m*255,(S,S),interpolation=cv2.INTER_AREA); a=np.clip(a*1.25,0,255); g_=np.clip(im*255,0,255); o=np.dstack([g_,g_,g_,a]).astype(np.uint8); cv2.imwrite(f,o); return o
def glb(c,dst=None,radius=None,index=True,groups=None,glass=(),cam=None):
    """cam=(x,y,z): moves that point to the origin and turns the model to look along -Z (first-person arms)"""
    MF=A([1.,1,1]) if cam is None else A([-1.,1,-1]); C0=np.zeros(3) if cam is None else A(cam,float); X_=lambda p:(p-C0)*MF; N_=lambda n:n*MF; Rf_=lambda R:R*np.outer(MF,MF)
    c_=c; dst=dst or os.path.join(OUT,c.id+'.glb'); buf=bytearray(); views=[]; acc=[]
    def pad():
        while len(buf)%4: buf.append(0)
    def add(a,ty,ct,t,target=None,mm=False):
        a=np.ascontiguousarray(a,ty); pad(); v=dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes)
        if target: v['target']=target
        buf.extend(a.tobytes()); views.append(v); q=dict(bufferView=len(views)-1,componentType=ct,count=len(a),type=t)
        if mm: q['min']=np.atleast_1d(a.min(0)).tolist(); q['max']=np.atleast_1d(a.max(0)).tolist()
        acc.append(q); return len(acc)-1
    def img(rgb,jpg=None):
        bgr=rgb[...,[2,1,0]] if rgb.shape[2]==3 else rgb[...,[2,1,0,3]]; ok,b=cv2.imencode('.jpg',bgr,[cv2.IMWRITE_JPEG_QUALITY,jpg,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]) if jpg else cv2.imencode('.png',bgr); pad(); by=b.tobytes(); views.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(by),)); buf.extend(by); return dict(bufferView=len(views)-1,mimeType='image/jpeg' if jpg else 'image/png')
    nx=(c.M[...,0].astype(np.float32)/255-.5)*2; ny=-(c.M[...,1].astype(np.float32)/255-.5)*2; nz_=np.sqrt(np.clip(1-nx*nx-ny*ny,.05,1)); nm=np.dstack([nx,ny,nz_]); nm/=np.linalg.norm(nm,axis=2,keepdims=True); nm=((nm*.5+.5)*255+.5).astype(np.uint8)
    gl=c.M[...,2].astype(np.float32)/255; ro=np.clip(1-.82*gl**.9,.08,1); orm=np.dstack([c.O[...,0],(ro*255).astype(np.uint8),c.O[...,1]]); images=[img(c.C[...,:3],94),img(nm,95),img(orm,92)]
    mat=dict(name='skin',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=2),metallicFactor=1,roughnessFactor=1),normalTexture=dict(index=1,scale=1.),occlusionTexture=dict(index=2)); mats=[mat]
    if c.emis>.02: e=c.C[...,3:].astype(np.float32)/255; images.append(img(np.clip(c.C[...,:3]*e,0,255).astype(np.uint8),94)); mat['emissiveTexture']=dict(index=len(images)-1); mat['emissiveFactor']=[1,1,1]
    def prim(P,N,U,F,IX,W,m,col=None):
        a=dict(POSITION=add(P,np.float32,5126,'VEC3',34962,True),NORMAL=add(N,np.float32,5126,'VEC3',34962),TEXCOORD_0=add(U,np.float32,5126,'VEC2',34962),JOINTS_0=add(IX,np.uint8,5121,'VEC4',34962),WEIGHTS_0=add(W/W.sum(1,keepdims=True),np.float32,5126,'VEC4',34962))
        if col is not None: a['COLOR_0']=add(np.hstack([np.clip(col,0,1)**2.2,np.ones((len(col),1))]),np.float32,5126,'VEC4',34962)
        return dict(attributes=a,indices=add(np.ascontiguousarray(F,np.uint32).ravel(),np.uint32,5125,'SCALAR',34963),material=m)
    q=getattr(c,'cards',None); nt=len(c.F)
    def cut(F): u,i=np.unique(F,return_inverse=True); return u,i.reshape(-1,3)
    if groups:                                           # one mesh node per group: {node name:[part names]}; parts named in glass get a see-through material
        nmp=[p['name'] for p in c.parts]; MS=[]
        for g,ns in groups.items():
            ps=[]
            for gl_ in (0,1):
                k=np.isin(c.partrng,[i for i,n in enumerate(nmp) if n in ns and (n in glass)==bool(gl_)])
                if not k.any(): continue
                if gl_ and len(mats)<2: mats.append(dict(name='glass',alphaMode='BLEND',doubleSided=False,pbrMetallicRoughness=dict(baseColorFactor=[1.,.72,.38,.20],metallicFactor=0,roughnessFactor=.12),emissiveFactor=[.30,.13,.03]))
                u,f=cut(c.F[k]); ps.append(prim(X_(c.P[u]),N_(c.N[u]),c.U[u],f,c.IX[u],c.W[u],gl_))
            MS.append(dict(name=g,primitives=ps))
    else:
        prims=[prim(X_(c.P),N_(c.N),c.U,c.F,c.IX,c.W,0)]
        if q is not None and len(q['F']):
            t=cardtex(); images.append(img(t)); mats.append(dict(name='fur',alphaMode='MASK',alphaCutoff=.45,doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture=dict(index=len(images)-1),metallicFactor=0,roughnessFactor=.92)))
            ix=np.argsort(-q['W'],1)[:,:4]; w=np.take_along_axis(q['W'],ix,1); prims.append(prim(X_(q['P']),N_(q['N']),q['U'],q['F'],ix,w,1,q['C'])); nt+=len(q['F'])
        MS=[dict(name=c.id,primitives=prims)]
    B=c.bones; nodes=[]
    for b in B: nodes.append(dict(name=b['n'],translation=(X_(b['h'])-(X_(c.B(b['p'])['h']) if b['p'] else 0)).tolist()))
    for i,b in enumerate(B):
        if b['p']: nodes[c.bi[b['p']]].setdefault('children',[]).append(i)
    ib=np.tile(np.eye(4,dtype=np.float32),(len(B),1,1))
    for i,b in enumerate(B): ib[i,3,:3]=-X_(b['h'])
    skin_=dict(joints=list(range(len(B))),inverseBindMatrices=add(ib.reshape(-1,16),np.float32,5126,'MAT4'),skeleton=0); roots=[i for i,b in enumerate(B) if not b['p']]
    for i_,m_ in enumerate(MS): nodes.append(dict(name=m_['name']+'_mesh' if m_['name'] in c.bi else m_['name'],mesh=i_,skin=0)); roots.append(len(nodes)-1)
    an=[]; meta={}
    usedR=[b['n'] for b in B if any(np.abs(quat(p.R.get(b['n'],I3))-[0,0,0,1]).max()>1e-3 for k in c.clips for p in k['fr'])]; usedT=[b['n'] for b in B if any(np.abs(p.T.get(b['n'],np.zeros(3))).max()>1e-4 for k in c.clips for p in k['fr'])]      # every clip sets every bone that any clip moves, so nothing is left over from the clip before (a hair off the rest pose, because Godot's importer throws away tracks that equal it)
    for k in c.clips:
        ch,sm,tc=[],[],{}
        def tk(n):
            if n not in tc: tc[n]=add(np.linspace(0,k['dur'],n) if n>1 else np.zeros(1),np.float32,5126,'SCALAR',None,True)
            return tc[n]
        for i,b in enumerate(B):
            Q=A([quat(Rf_(p.R.get(b['n'],I3))) for p in k['fr']])
            for j in range(1,len(Q)):
                if Q[j]@Q[j-1]<0: Q[j]*=-1
            if b['n'] in usedR: one=np.ptp(Q,axis=0).max()<5e-4; Q=Q+[.0012,0,0,0] if np.abs(Q-[0,0,0,1]).max()<1e-3 else Q; Q=Q[:1] if one else Q; sm.append(dict(input=tk(len(Q)),output=add(Q/np.linalg.norm(Q,axis=1,keepdims=True),np.float32,5126,'VEC4'),interpolation='LINEAR')); ch.append(dict(sampler=len(sm)-1,target=dict(node=i,path='rotation')))
            T=A([p.T.get(b['n'],np.zeros(3))*MF for p in k['fr']])
            if b['n'] in usedT: T=T[:1] if np.ptp(T,axis=0).max()<1e-5 else T; T=T+[0,2e-4,0] if np.abs(T).max()<1e-4 else T; sm.append(dict(input=tk(len(T)),output=add(T+A(nodes[i]['translation']),np.float32,5126,'VEC3'),interpolation='LINEAR')); ch.append(dict(sampler=len(sm)-1,target=dict(node=i,path='translation')))
        an.append(dict(name=k['name']+('-loop' if k['loop'] else ''),channels=ch,samplers=sm)); meta[k['name']]=dict(dur=round(k['dur'],3),loop=bool(k['loop']),speed=round(float(k['speed']),3),hit=k['ev'].get('hit'),**({'events':k['ev']} if len(k['ev'])-('hit' in k['ev']) else {}))
    pad(); g=dict(asset=dict(version='2.0',generator='creature kit'),scene=0,scenes=[dict(nodes=roots)],nodes=nodes,meshes=MS,skins=[skin_],materials=mats,textures=[dict(source=i,sampler=0) for i in range(len(images))],samplers=[dict(magFilter=9729,minFilter=9987)],images=images,animations=an,accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(buf))])
    js=json.dumps(g,separators=(',',':')).encode(); js+=b' '*(-len(js)%4); os.makedirs(os.path.dirname(dst),exist_ok=True); open(dst+'.tmp','wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(buf))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(buf),0x004E4942)+bytes(buf)); os.replace(dst+'.tmp',dst)
    if index:
        f=os.path.join(OUT,'index.json'); I=json.load(open(f)) if os.path.exists(f) else {}; I[c.id]=dict(clips=meta,height=round(float(c.P[:,1].max()),3),radius=round(float(radius or getattr(c,'radius',.3)),3),tris=nt); open(f+'.tmp','w').write(json.dumps(I,indent=1,sort_keys=True)); os.replace(f+'.tmp',f)
    return dst,nt,len(c.F)
