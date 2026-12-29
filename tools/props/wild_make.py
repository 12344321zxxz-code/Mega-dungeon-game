"""Models of the west canyon's nature: water, waterfall, limestone basins of the hot spring, wet and glittering rock, plants, small animals, the centipede.
python3 tools/props/wild_make.py   -> game/assets/models/wild_*.glb, game/assets/creatures/wild_centipede.glb. Needs the rock volume of terrain.py (SAVE=1): /home/claude/work/V.npy
Run it again whenever the rock was built again: the water follows the rock."""
import numpy as np,json,struct,os,sys,math
from scipy import ndimage as ND
H=os.path.dirname(os.path.abspath(__file__)); G=f'{H}/../../game/assets'; L=f'{G}/level'
V=np.load(os.environ.get('VOX','/home/claude/work/V.npy'),mmap_mode='r'); X0,Y0,Z0,R=-44,-8,-46,.4
rng=np.random.default_rng(7)
# ---------------------------------------------------------------- the rock
_b=[int((v-o)/R) for v,o in ((-7.5,Y0),(-6,Z0),(8,X0))]; SUB=np.array(V[_b[0]:_b[0]+130,_b[1]:_b[1]+240,_b[2]:_b[2]+372]).astype(np.float32)
def sol(p): p=np.atleast_2d(p).astype(float); return ND.map_coordinates(SUB,[(p[:,1]-Y0)/R-_b[0],(p[:,2]-Z0)/R-_b[1],(p[:,0]-X0)/R-_b[2]],order=1,mode='nearest')
def floor(x,z,y,md=8.):
    """height of the first rock below y"""
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float)); s=x.shape; o=np.full(x.size,np.nan); X,Z=x.ravel(),z.ravel()
    for t in np.arange(0,md,.05):
        k=np.isnan(o); 
        if not k.any(): break
        i=np.flatnonzero(k); h=sol(np.stack([X[i],np.full(len(i),y-t),Z[i]],1))<=0; o[i[h]]=y-t
    return o.reshape(s)
# ---------------------------------------------------------------- small glb writer. prims: name -> dict(P,N,C(0..1 rgba),UV,F)
def nrm(P,F):
    n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); N=np.zeros_like(P)
    for k in range(3): np.add.at(N,F[:,k],n)
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
def glb(path,meshes,nodes=None,anims=()):
    b=bytearray(); bv=[]; ac=[]; ms=[]
    def acc(a,ct,ty,norm=False,mm=False,target=None):
        while len(b)%4: b.append(0)
        o=len(b); b.extend(a.tobytes()); bv.append(dict(buffer=0,byteOffset=o,byteLength=a.nbytes,**({'target':target} if target else {}))); d=dict(bufferView=len(bv)-1,componentType=ct,count=len(a),type=ty)
        if norm: d['normalized']=True
        if mm: d['min']=np.atleast_1d(a.min(0)).tolist(); d['max']=np.atleast_1d(a.max(0)).tolist()
        ac.append(d); return len(ac)-1
    for n,m in meshes.items():
        P=np.asarray(m['P'],np.float32); F=np.asarray(m['F'],np.uint32); N=np.asarray(m.get('N') if m.get('N') is not None else nrm(P.astype(float),F),np.float32); C=np.asarray(m.get('C') if m.get('C') is not None else np.ones((len(P),4)),float); UV=np.asarray(m.get('UV') if m.get('UV') is not None else np.zeros((len(P),2)),np.float32)
        a=dict(POSITION=acc(P,5126,'VEC3',mm=True,target=34962),NORMAL=acc(N,5126,'VEC3',target=34962),TEXCOORD_0=acc(UV,5126,'VEC2',target=34962),COLOR_0=acc((np.clip(C,0,1)*255+.5).astype(np.uint8),5121,'VEC4',True,target=34962))
        ms.append(dict(name=n,primitives=[dict(attributes=a,indices=acc(F.ravel(),5125,'SCALAR',target=34963),material=0)]))
    nd=nodes or [dict(name=m['name'],mesh=i) for i,m in enumerate(ms)]; root=[i for i in range(len(nd)) if not any(i in q.get('children',[]) for q in nd)]; an=[]
    for name,ch in anims:
        A=dict(name=name,samplers=[],channels=[])
        for node,path_,t,v in ch: A['samplers'].append(dict(input=acc(np.asarray(t,np.float32),5126,'SCALAR',mm=True),output=acc(np.asarray(v,np.float32),5126,'VEC4' if path_=='rotation' else 'VEC3'),interpolation='LINEAR')); A['channels'].append(dict(sampler=len(A['samplers'])-1,target=dict(node=node,path=path_)))
        an.append(A)
    j=dict(asset=dict(version='2.0',generator='wild_make'),scene=0,scenes=[dict(nodes=root)],nodes=nd,meshes=ms,materials=[dict(name='wild',pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.6))],accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(b))])
    if an: j['animations']=an
    s=json.dumps(j).encode(); s+=b' '*(-len(s)%4); b+=b'\0'*(-len(b)%4); open(path,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(s)+len(b))+struct.pack('<I4s',len(s),b'JSON')+s+struct.pack('<I4s',len(b),b'BIN\0')+bytes(b)); print(os.path.basename(path),{n:len(m['F']) for n,m in meshes.items()})
def grid(nx,ny,keep=None,flip=False):
    """triangles of a grid of nx*ny points stored row by row"""
    i,j=np.meshgrid(np.arange(nx-1),np.arange(ny-1)); a=(j*nx+i).ravel(); q=np.stack([a,a+nx,a+1,a+1,a+nx,a+nx+1],1); 
    if keep is not None: k=keep.ravel(); q=q[k[a]|k[a+1]|k[a+nx]|k[a+nx+1]]
    F=q.reshape(-1,3); return F[:,::-1] if flip else F
def pack(P,F,*att):
    u,inv=np.unique(F,return_inverse=True); return (P[u],inv.reshape(-1,3),*[a[u] for a in att])
def join(l):
    o=0; D=dict(P=[],F=[],C=[],UV=[],N=[])
    for m in l:
        P=np.asarray(m['P'],float); F=np.asarray(m['F']); D['P'].append(P); D['F'].append(F+o); D['C'].append(m['C']); D['UV'].append(m.get('UV',np.zeros((len(P),2)))); D['N'].append(m['N'] if m.get('N') is not None else nrm(P,F)); o+=len(P)
    return {k:np.concatenate(v) for k,v in D.items()}
def noise(P,f,seed=0): p=np.asarray(P,float)*f+seed*7.3; return np.sin(p[...,0]*1.7+np.sin(p[...,1]*2.3+p[...,2]*.7)*1.2)*.5+np.sin(p[...,1]*2.9+p[...,2]*2.1+np.sin(p[...,0]*3.1))*.3+np.sin(p[...,2]*5.3+p[...,0]*4.7)*.2
out={}
# ---------------------------------------------------------------- the pool: a flat sheet that knows how deep it is
WL=-.24; FALL=np.array([67.2,21.2])
def pool():
    s=.35; xs=np.arange(54.5,80.5,s); zs=np.arange(18.,33.5,s); X,Z=np.meshgrid(xs,zs); f=floor(X,Z,2.,10.); air=sol(np.stack([X.ravel(),np.full(X.size,WL),Z.ravel()],1)).reshape(X.shape)
    f=np.where(np.isnan(f),2.,f); d=WL-f; ok=(d>-.12)&(air>-1.2); lab,n=ND.label(ok); ok=lab==lab[int((24-18)/s),int((67-54.5)/s)]
    fd=np.clip(np.hypot(X-FALL[0],(Z-FALL[1])*1.15)/9,0,1); al=np.clip(noise(np.stack([X,0*X,Z],-1),.55,3)*.8+.45-fd*0-np.clip(d-.9,0,3)*.35,0,1)
    P=np.stack([X,np.full(X.shape,WL),Z],-1).reshape(-1,3); C=np.stack([np.clip(d/6,0,1),fd,al,np.ones(X.shape)],-1).reshape(-1,4); F=grid(len(xs),len(zs),ok); P,F,C=pack(P,F,C); out['pool']=dict(P=P,F=F,C=C,N=np.tile([0,1.,0],(len(P),1)))
    global DEP; DEP=(xs,zs,d)
def depth(x,z): xs,zs,d=DEP; return ND.map_coordinates(d,[[(z-zs[0])/.35],[(x-xs[0])/.35]],order=1,mode='nearest')[0]
# ---------------------------------------------------------------- the fall: leaps, hits a ledge, breaks, leaps again; the last leap goes free into the pool
HITS=[]
def leap(x_of,w_of,n,y0,v0,last,seed,layers,z0=None):
    """one stream. x_of(y), w_of(y): middle and half width; v0: speed over the edge; last: height of the ledge from which it falls free with a strong jump"""
    ys=np.arange(y0,WL-.03,-.12); us=np.linspace(-1,1,n); cx,wid=x_of(ys),w_of(ys); XX=cx[:,None]+us[None]*wid[:,None]; zz=np.arange(26.5,9,-.06); r=np.random.default_rng(seed); raw=np.zeros_like(XX)
    for i,y in enumerate(ys): q=sol(np.stack([np.tile(XX[i],len(zz)),np.full(n*len(zz),y),np.repeat(zz,n)],1)).reshape(len(zz),n)<=0; raw[i]=np.where(q.any(0),zz[q.argmax(0)],9)
    base=ND.gaussian_filter(raw,(1.5,2.)); Z=np.zeros_like(raw); hit=np.zeros_like(raw); air=np.zeros_like(raw); kick=r.uniform(.9,1.9,40); jump=False
    z=base[0]+.05; vz=np.full(n,v0); vy=np.full(n,.35); nh=np.zeros(n,int); big=np.zeros(n,bool)
    for i in range(len(ys)):
        dt=(-vy+np.sqrt(vy*vy+2*9.8*.12))/9.8; vy=vy+9.8*dt; z=z+vz*dt; h=z<base[i]+.045; z=np.where(h,base[i]+.045,z); g=h&(vy>2.2); edge=(ys[i]<last)&~big&(h|(z-base[i]<.35))
        vz=np.where(g,kick[np.minimum(nh,39)]*(1+.10*us),vz); vy=np.where(g,vy*.22,vy); hit[i]=g; nh=nh+g; slide=h&~g; vy=np.where(slide,np.minimum(vy,2.3),vy); vz=np.where(slide,.35,vz)
        vz=np.where(edge,2.25+.1*us,vz); vy=np.where(edge,.5,vy); hit[i]=np.maximum(hit[i],edge*.8); big|=edge; Z[i]=z; air[i]=np.clip((z-base[i]-.08)/.5,0,1)
    k=np.flatnonzero(hit[:,n//2]>.5); HITS.extend([[round(float(cx[a]),2),round(float(ys[a]),2),round(float(Z[a,n//2]),2),round(float(wid[a]),2)] for a in k]); hk=np.clip(ND.gaussian_filter(np.concatenate([hit,np.zeros((8,n))]),(3.2,.8))[:-8]*7+np.exp(-(ys-WL)/.7)[:,None],0,1); Z=ND.gaussian_filter(Z,(.7,1.1)); M=[]
    for l in range(layers):
        off,ws,du=((.0,1.,0.),(.10,.80,3.7),(.24,.55,8.1))[l]; X=cx[:,None]+us[None]*(wid*ws)[:,None]; q=np.stack([np.interp(X[i],XX[i],Z[i]) for i in range(len(ys))])+off*(.4+air)+.07*noise(np.stack([X*2.3,np.tile(ys[:,None],n)*.6,X*0+l+seed],-1),1.,l)*(.3+air); v=np.cumsum(np.hypot(np.gradient(q,axis=0),.12),0); P=np.stack([X,np.tile(ys[:,None],n),q],-1).reshape(-1,3)
        C=np.stack([hk,air,np.full(X.shape,l/2),np.tile(1-np.abs(us)**3,(len(ys),1))*np.clip((y0-ys)/.5,0,1)[:,None]],-1).reshape(-1,4); M.append(dict(P=P,F=grid(n,len(ys)),C=C,UV=np.stack([X+du,v],-1).reshape(-1,2)))
    return M,np.stack([ys,Z[:,n//2],wid,cx],1)
def fall():
    y=lambda *a:(lambda t:np.interp(-t,[-q for q in a[::2]],a[1::2]))
    m,line=leap(y(24,67.25,19,67.35,12,67.05,5,67.2,-.3,67.2),y(24,.72,21,.62,14,.95,9,1.10,-.3,1.55),17,23.5,1.5,10.4,3,3); a,_=leap(y(24,66.7,17,66.1,10,65.6,-.3,65.5),y(24,.10,17,.22,-.3,.34),7,17.5,.9,-9,5,2); b,_=leap(y(24,68,20,68.2,12,69.0,-.3,69.3),y(24,.10,17,.20,-.3,.30),7,20.5,1.2,-9,8,2)
    for l_ in a+b: l_['C'][:,3]*=.60
    q=join(m+a+b); 
    if nrm(q['P'],q['F'])[:,2].mean()<0: q['F']=q['F'][:,::-1]
    q['N']=nrm(q['P'],q['F']); out['fall']=q; np.save('/home/claude/work/wild/fall.npy',line); global FALL; FALL=np.array([67.2,round(float(line[-1,1]),2)]); print('fall lands at z',FALL[1],'hits',HITS)
# ---------------------------------------------------------------- hot spring: basins of limestone that the water built itself
TER=[(69.5,4.9,3.0,24.06),(66.55,8.75,1.02,23.88),(66.75,11.25,.80,23.68)]      # x z radius water height
def ring_r(a,i): r=TER[i][2]; q=np.stack([np.cos(a)*r,0*a+i*3.1,np.sin(a)*r],-1); return r*(1+.09*noise(q,.75,i))+.07*noise(q,2.6,i+2)+.03*np.abs(np.sin(a*r*4.2+i))
def ring_d(X,Z,i): x,z,r,_=TER[i]; return ring_r(np.arctan2(Z-z,X-x),i)-np.hypot(X-x,Z-z)
PATH=np.array([(67.8,7.1),(66.6,8.7),(66.75,11.2),(67.1,13.0),(67.22,14.3)]); WIDE=(1.05,.62,.50); LIPS=((67.68,7.28),(66.63,9.77),(66.86,12.05))
def basins():
    g=np.arange(64,75.1,.2),np.arange(0,15.1,.2); X,Z=np.meshgrid(*g); f=floor(X,Z,25.4,5.); bad=np.isnan(f)|(f>24.0); ix=ND.distance_transform_edt(bad,return_distances=False,return_indices=True); f=ND.gaussian_filter(np.where(bad,f[tuple(ix)],f),1.2)
    fs=lambda x,z:ND.map_coordinates(f,[(np.asarray(z,float)-0)/.2,(np.asarray(x,float)-64)/.2],order=1,mode='nearest')
    def rim(x,z,i): l=LIPS[i]; return TER[i][3]+.018+.020*noise(np.stack([x,0*x,z],-1),1.9,i+5)-.060*np.exp(-((x-l[0])**2+(z-l[1])**2)/(.36 if i==0 else .24)**2)
    def outer(x,z,i,t):                                                  # comes down in three uneven steps, each with its own small lip
        top=rim(x,z,i); p_=np.stack([x,0*x,z],-1); s_=np.clip((t-.10)/.90,0,1); w_=np.clip(s_+.10*noise(p_,1.7,i+1)*np.sin(np.pi*s_),0,1)*3; k_=np.floor(w_); f_=w_-k_; st=np.clip((k_+np.clip((f_-.42)/.58,0,1)**.7)/3,0,1); return top*(1-st)+(np.minimum(fs(x,z),top)-.09)*st+.020*np.exp(-((f_-.36)/.10)**2)*(w_<2.9)*(s_>0)-.012*noise(p_,5.,3)*np.sin(np.pi*t)**.5
    def bed(x,z):
        d=np.full(np.shape(x),9.)
        for a,b in zip(PATH[:-1],PATH[1:]): q=b-a; u=np.clip(((x-a[0])*q[0]+(z-a[1])*q[1])/(q@q),0,1); d=np.minimum(d,np.hypot(x-a[0]-u*q[0],z-a[1]-u*q[1]))
        k=np.clip(1-(d/(.95+.14*noise(np.stack([x,0*x,z],-1),1.3,2)))**4,0,1); return fs(x,z)-.07+.105*k+.010*noise(np.stack([x,0*x,z],-1),6,4)*k,k
    def surf(x,z):                                                       # what the running water lies on
        h=bed(x,z)[0]
        for i in range(3): e=ring_d(x,z,i); t=np.clip(-e/WIDE[i],0,1); h=np.maximum(h,np.where(e>.03,TER[i][3]-.012,np.where(t<1,outer(x,z,i,t),-99)))
        return h
    M=[];Hc=[]
    for i,(x,z,r,w) in enumerate(TER):
        for na,coarse in((220 if i==0 else 120,0),(44,1)):
            a=np.arange(na)*2*np.pi/na; R_=ring_r(a,i); es=[('in',q) for q in((1.,.7,.45,.28,.18,.11,.06,.025) if not coarse else (1.,.3,.05))]+[('e',.02),('e',-.012)]+[('out',q) for q in(np.linspace(.02,1,30) if not coarse else (.12,.45,.75,1.))]; P=[];C=[]
            for k,q in es:
                e=R_*q if k=='in' else np.full(na,q) if k=='e' else -q*WIDE[i]*np.ones(na); rho=R_-e; X,Z=x+rho*np.cos(a),z+rho*np.sin(a); L_=LIPS[i]; lip=np.exp(-((X-L_[0])**2+(Z-L_[1])**2)/.45**2)
                if k=='in': d=np.clip((e-.02)/(.42 if i==0 else .22),0,1); Y=rim(X,Z,i)*(1-d**.5)+(fs(X,Z)+.045)*d**.5; al=.45*(1-d); we=np.ones(na); ao=.72+.28*(1-d)
                elif k=='e': Y=rim(X,Z,i); al=np.full(na,.30); we=np.full(na,.45)+lip*.5; ao=np.ones(na)
                else: Y=outer(X,Z,i,np.full(na,q)); al=np.full(na,.10+.75*q**1.5)+.3*lip; we=.25+.45*lip+.30*q; ao=np.full(na,1-.42*q)
                P.append(np.stack([X,Y,Z],1)); C.append(np.stack([np.clip(we,0,1),np.clip(al+.10*noise(P[-1],2.7,9),0,1),ao,np.ones(na)],1))
            P=np.concatenate(P); C=np.concatenate(C); F=[]
            for k in range(len(es)-1):
                j=np.arange(na); j2=(j+1)%na; F+=[np.stack([k*na+j,(k+1)*na+j2,(k+1)*na+j],1),np.stack([k*na+j,k*na+j2,(k+1)*na+j2],1)]
            F=np.concatenate(F); F=F if nrm(P,F)[:,1].mean()>0 else F[:,::-1]; (Hc if coarse else M).append(dict(P=P,F=F,C=C))
    t=np.linspace(0,1,70); u=np.linspace(0,1,len(PATH)); cx,cz=np.interp(t,u,PATH[:,0]),np.interp(t,u,PATH[:,1]); cx,cz=ND.gaussian_filter1d(cx,2,mode='nearest'),ND.gaussian_filter1d(cz,2,mode='nearest'); dx,dz=np.gradient(cx),np.gradient(cz); ln=np.hypot(dx,dz); q=np.linspace(-1.15,1.15,17); X=cx[:,None]-(dz/ln)[:,None]*q; Z=cz[:,None]+(dx/ln)[:,None]*q; Y,k=bed(X,Z)
    P=np.stack([X,Y,Z],-1).reshape(-1,3); F=grid(17,70); F=F if nrm(P,F)[:,1].mean()>0 else F[:,::-1]; M.append(dict(P=P,F=F,C=np.stack([k*.9,.35+.4*(1-np.abs(q)[None])*k,.75+.25*k,k*0+1],-1).reshape(-1,4)))
    out['basin']=join(M); out['basin_hit']=join(Hc); W=[]
    for i,(x,z,r,w) in enumerate(TER):
        g=np.arange(-r*1.2,r*1.2+.1,.16); A,B=np.meshgrid(x+g,z+g); e=ring_d(A,B,i); C=np.stack([np.clip((w-fs(A,B))*np.clip(e/.5,0,1)/6,0,1),np.clip(np.hypot(A-x,B-z)/3.2,0,1),0*A,np.ones_like(A)],-1).reshape(-1,4); P=np.stack([A,np.full(A.shape,w),B],-1).reshape(-1,3); F=grid(len(g),len(g),e>-.0); P,F,C=pack(P,F,C); W.append(dict(P=P,F=F,C=C,N=np.tile([0,1.,0],(len(P),1))))
    out['hot']=join(W); M=[]
    for pts,w0,w1 in (([(68.0,6.85),(67.68,7.28),(67.05,8.1)],.36,.40),([(66.6,9.4),(66.63,9.77),(66.7,10.6)],.26,.34),([(66.8,11.7),(66.86,12.05),(67.1,13.1),(67.22,14.0),(67.24,14.4)],.28,.62)):
        pts=np.array(pts); L_=np.append(0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))); t=np.linspace(0,1,int(L_[-1]/.045)); cx,cz=np.interp(t*L_[-1],L_,pts[:,0]),np.interp(t*L_[-1],L_,pts[:,1]); dx,dz=np.gradient(cx),np.gradient(cz); ln=np.hypot(dx,dz); q=np.linspace(-1,1,11); w=w0+(w1-w0)*t
        X=cx[:,None]-(dz/ln)[:,None]*q*w[:,None]; Zz=cz[:,None]+(dx/ln)[:,None]*q*w[:,None]; Y=surf(X,Zz)+.020; C=np.stack([X*0+.15,X*0,X*0,np.tile(1-np.abs(q)**3,(len(t),1))*np.clip(np.minimum(t/.15,(1-t)/.08),0,1)[:,None]],-1).reshape(-1,4)
        v=np.cumsum(np.hypot(np.gradient(Y,axis=0),ln[:,None]),0); P=np.stack([X,Y,Zz],-1).reshape(-1,3); F=grid(11,len(t)); F=F if nrm(P,F)[:,1].mean()>0 else F[:,::-1]; M.append(dict(P=P,F=F,C=C,UV=np.stack([X,v],-1).reshape(-1,2)))
    out['stream']=join(M)
# ---------------------------------------------------------------- a skin on the real rock: wet beside the fall, gypsum in W7
def skin(box,off,mask,file='terrain'):
    raw=open(f'{L}/{file}.bin','rb').read(); Pn=[];Nn=[];Fn=[];o_=0
    for m in json.load(open(f'{L}/{file}.json')):
        if any(m['hi'][k]<box[k] or m['lo'][k]>box[k+3] for k in range(3)): continue
        o,nv,ni=m['o'],m['nv'],m['ni']; P=np.frombuffer(raw,np.float32,nv*3,o).reshape(-1,3); N=np.frombuffer(raw,np.float32,nv*3,o+nv*12).reshape(-1,3); F=np.frombuffer(raw,np.uint32,ni,o+nv*24).reshape(-1,3); c=P[F].mean(1); F=F[((c>np.array(box[:3]))&(c<np.array(box[3:]))).all(1)]
        if len(F): P,F,N=pack(P,F,N); Pn.append(P);Nn.append(N);Fn.append(F+o_);o_+=len(P)
    P,N,F=np.concatenate(Pn).astype(float),np.concatenate(Nn).astype(float),np.concatenate(Fn); a=mask(P,N); keep=(a[F]>.02).any(1); P,F,N,a=pack(P,F[keep],N,a); C=np.stack([a]*4,1); return dict(P=P+N*off,F=F,N=N,C=C)
def skins():
    fa=np.load('/home/claude/work/wild/fall.npy')[::-1]
    def wet(P,N): y=P[:,1]; cx=np.interp(y,fa[:,0],fa[:,3]); w=np.interp(y,fa[:,0],fa[:,2])+.55+.9*np.clip(noise(P,.7,1)+.3,0,1); return np.clip((w+.55-np.abs(P[:,0]-cx))/.7,0,1)*np.clip((25.2-y)/.8,0,1)*(P[:,2]>12.2)
    out['wet']=skin((62,-3,11.5,73,25.5,24),.035,wet); out['wet_far']=skin((62,-3,11.5,73,25.5,24),.06,wet,'terrain_far')
    def gyp(P,N): return np.clip(1.25-np.abs(P[:,1]-11.3)/2.2,0,1)*np.clip(1-np.abs(N[:,1])*1.1+.25,0,1)*np.clip((21.6-P[:,0])/1.2,0,1)
    out['gypsum']=skin((13.8,9.2,56.5,22.,14.2,64.),.022,gyp)
PAINT=dict(arch=(16.6,73.2,11.25,88,3.5,2.8),hunt=(16.6,73.2,11.0,134,2.5,1.66),dance=(16.6,73.2,11.15,182,2.4,1.8),hands=(16.6,73.2,11.0,42,1.7,1.0))
def paint_skins():
    for k,(cx,cz,y,ang,w,h) in PAINT.items():
        a=math.radians(ang); d=np.array([math.cos(a),0,math.sin(a)]); t=np.arange(0,12,.04); p=np.array([cx,y,cz])+d*t[(sol(np.array([cx,y,cz])+t[:,None]*d)<=0).argmax()]; s=np.cross(d,[0,1.,0])
        def m(P,N): q=P-p; u,v=q@s,q[:,1]; return np.clip(1.35-np.maximum(np.abs(u)/(w/2+.25),np.abs(v)/(h/2+.18))**3,0,1)*(np.abs(q@d)<2.2)*(N@d<.25)
        b=2.6; out['paint_'+k]=skin((p[0]-b,9.0,p[2]-b,p[0]+b,14.5,p[2]+b),.018,m); PANEL[k]=[*[round(float(q),3) for q in p],*[round(float(q),4) for q in s],w,h]
PANEL={}
# ---------------------------------------------------------------- plants. colour = COLOR rgb, a = how much it moves
def blade(base,yaw,h,lean,w,col,seg=5,droop=0.):
    t=np.linspace(0,1,seg); d=np.array([math.cos(yaw),0,math.sin(yaw)]); s=np.array([-d[2],0,d[0]]); c=np.array(base)+np.outer(t,[0,h,0])+np.outer(t**2*lean,d)-np.outer(np.clip(t-.6,0,1)**2*droop*6*h,[0,1,0]); ww=w*(1-t**2.2)+.0008; P=np.concatenate([c-s*ww[:,None],c+s*ww[:,None]]); F=[]
    for i in range(seg-1): F+=[(i,i+1,seg+i),(seg+i,i+1,seg+i+1)]
    sh=(.45+.75*t)[:,None]; cc=np.concatenate([np.clip(np.array(col)*sh,0,1)]*2); return dict(P=P,F=np.array(F),C=np.concatenate([cc,np.tile(t,2)[:,None]],1),N=np.tile((d*.5+[0,.8,0]),(2*seg,1)),UV=np.stack([np.repeat([0,1],seg),np.tile(t,2)],1))
def tube(p,r,col,n=6,a=0.):
    p=np.array(p,float); r=np.broadcast_to(r,len(p)); an=np.arange(n)*2*math.pi/n; d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); u=np.cross(d,[.3,.1,1.]); u/=np.linalg.norm(u,axis=1,keepdims=True); v=np.cross(d,u); n_=u[:,None]*np.cos(an)[None,:,None]+v[:,None]*np.sin(an)[None,:,None]; P=(p[:,None]+n_*r[:,None,None]).reshape(-1,3); F=[]
    for i in range(len(p)-1):
        for k in range(n): a_,b_=i*n+k,i*n+(k+1)%n; F+=[(a_,a_+n,b_),(b_,a_+n,b_+n)]
    return dict(P=P,F=np.array(F)[:,::-1],N=n_.reshape(-1,3),C=np.tile([*col,a],(len(P),1)))
def plants():
    for v in range(2):
        l=[]
        for i in range(26): a=rng.uniform(0,6.28); q=rng.uniform(0,.28)**.8; l.append(blade((q*math.cos(a),0,q*math.sin(a)),rng.uniform(0,6.28),rng.uniform(.8,1.9),rng.uniform(.05,.42),rng.uniform(.009,.017),np.array([.20,.27,.085])*rng.uniform(.65,1.25)+np.array([.10,.06,0])*rng.random()**2,6,rng.choice([0,.0,.12])))
        for i in range(4):
            a=rng.uniform(0,6.28); q=rng.uniform(.03,.22); h=rng.uniform(1.25,1.75); b=np.array([q*math.cos(a),0,q*math.sin(a)]); le=np.array([math.cos(a),0,math.sin(a)])*rng.uniform(.02,.16); f=lambda t:b+np.array([0,h*t,0])+le*t*t
            m=tube([f(t) for t in np.linspace(0,1.12,6)],[.006,.006,.005,.004,.003,.001],(.26,.27,.12),4); m['C'][:,3]=np.repeat(np.linspace(0,1.1,6),4); l.append(m); m=tube([f(t) for t in np.linspace(.84,1.0,6)],[.004,.017,.019,.019,.016,.003],(.20,.105,.045),6); m['C'][:,3]=.95; l.append(m)
        out[f'reed_{"ab"[v]}']=join(l)
    for v in range(3):                                                              # lily pads: groups of round leaves with a notch, slightly bent up at the edge
        l=[]
        for i in range(6 if v<2 else 4):
            r=rng.uniform(.13,.27); a=rng.uniform(0,6.28); q=.12+i*.115; c=np.array([q*math.cos(i*2.4+v),.012+.004*i,q*math.sin(i*2.4+v)]); n=22; t=a+np.linspace(.16,6.12,n); rr=r*(1+.03*np.sin(t*7)); P=np.concatenate([[c+[0,-.004,0]],c+np.stack([np.cos(t)*rr*.55,np.full(n,0.),np.sin(t)*rr*.55],1),c+np.stack([np.cos(t)*rr,.012+.010*np.sin(t*3+i),np.sin(t)*rr],1)]); F=[(0,1+k+1,1+k) for k in range(n-1)]
            for k in range(n-1): F+=[(1+k,2+k,1+n+k),(2+k,2+n+k,1+n+k)]
            g=np.array([.13,.235,.065])*rng.uniform(.75,1.2)+np.array([.16,.02,-.01])*(rng.random()<.22)*rng.uniform(.4,1); C=np.concatenate([[g*1.5],np.tile(g,(n,1))*(1+.18*np.sin(t*9))[:,None],np.tile(g*.72+[.035,.0,.0],(n,1))]); l.append(dict(P=P,F=np.array(F),C=np.concatenate([np.clip(C,0,1),np.zeros((len(P),1))],1),N=np.tile([0,1.,0],(len(P),1))))
        if v==2:                                                                    # a flower
            for k in range(16):
                a=k*2.4; el=.35+.9*(k/16); L_=.085*(1-.25*k/16); d=np.array([math.cos(a)*math.cos(el),math.sin(el),math.sin(a)*math.cos(el)]); s=np.array([-math.sin(a),0,math.cos(a)])*.020; b=np.array([.02,.03,.02]); P=np.array([b,b+d*L_*.55-s,b+d*L_*.55+s,b+d*L_]); l.append(dict(P=P,F=np.array([(0,2,1),(1,2,3)]),C=np.concatenate([np.array([[.70,.55,.40],[.86,.80,.78],[.86,.80,.78],[.93,.84,.84]]),np.zeros((4,1))],1),N=np.tile(d*.4+[0,.8,0],(4,1))))
        out[f'lily_{"abc"[v]}']=join(l)
# ---------------------------------------------------------------- small animals. C.a = wing (moves with the shader)
def small():
    b=tube([(0,0,-.17),(0,.01,-.12),(0,.01,0),(0,.0,.12),(0,-.005,.20)],[.008,.030,.040,.022,.004],(.035,.035,.045),6); t=dict(P=np.array([(0,0,.12),(-.05,0,.27),(.05,0,.27)],float),F=np.array([(0,1,2)]),C=np.tile([.035,.035,.045,0],(3,1)),N=np.tile([0,1.,0],(3,1))); l=[b,t]
    for s in(-1,1): P=np.array([(0,.01,-.08),(0,.01,.07),(.20*s,.01,-.11),(.19*s,.01,.04),(.42*s,.01,-.02),(.40*s,.01,.03)],float); l.append(dict(P=P,F=np.array([(0,1,2),(2,1,3),(2,3,4),(4,3,5)]),C=np.concatenate([np.tile([.045,.045,.055],(6,1)),np.array([0,0,.5,.5,1,1])[:,None]],1),N=np.tile([0,1.,0],(6,1))))
    out['bird']=join(l); l=[tube([(0,0,-.012),(0,0,.0),(0,0,.014)],[.0008,.0018,.0008],(.05,.04,.03),4)]
    for s in(-1,1):
        P=np.array([(0,0,-.006),(.012*s,0,-.022),(.030*s,0,-.020),(.028*s,0,-.002),(.022*s,0,.012),(.008*s,0,.016),(0,0,.006)]); w=np.abs(P[:,0])/.03; l.append(dict(P=P,F=np.array([(0,i,i+1) for i in range(1,6)]),C=np.concatenate([np.where((w>.85)[:,None],[.09,.05,.03],[.80,.42,.10]),w[:,None]],1),N=np.tile([0,1.,0],(7,1))))
    out['fly']=join(l)
    # a fish seen from above: only a dark long shape
    n=9; t=np.linspace(0,1,n); w=.055*np.sin(np.clip(t*1.12,0,1)*math.pi)**.8*(1-.35*t)+.002; w[-1]=.045; P=np.concatenate([np.stack([-w,0*t,t*.42],1),np.stack([w,0*t,t*.42],1)]); F=[]
    for i in range(n-1): F+=[(i,i+1,n+i),(n+i,i+1,n+i+1)]
    out['fish']=dict(P=P,F=np.array(F),C=np.concatenate([np.tile([.035,.045,.03],(2*n,1)),np.tile(t,2)[:,None]],1),N=np.tile([0,1.,0],(2*n,1)))
    q=np.array([(-.5,0,-.5),(.5,0,-.5),(.5,.12,.5),(-.5,.12,.5),(0,-.08,0)],float); out['leaf']=dict(P=q*.06,F=np.array([(0,4,1),(1,4,2),(2,4,3),(3,4,0)]),UV=q[:,[0,2]]+.5,C=np.ones((5,4)))
    # gypsum: bunches of flat blades
    l=[]
    for i in range(13):
        a=rng.uniform(0,6.28); el=rng.uniform(.25,1.5); L_=rng.uniform(.07,.26); w=L_*rng.uniform(.10,.20); d=np.array([math.cos(a)*math.cos(el),math.sin(el),math.sin(a)*math.cos(el)]); u=np.cross(d,rng.normal(size=3)); u/=np.linalg.norm(u); v=np.cross(d,u); b0=rng.normal(0,.03,3)*[1,0,1]; P=[]
        for h_,s_ in((0,.8),(.82,1.),(1.,.05)): P+=[b0+d*L_*h_+u*w*s_*x_+v*w*.32*s_*y_ for x_,y_ in((1,0),(.3,1),(-.7,.8),(-1,0),(-.3,-1),(.7,-.8))]
        F=[]
        for k in range(2):
            for j in range(6): a_,b_=k*6+j,k*6+(j+1)%6; F+=[(a_,b_,a_+6),(b_,b_+6,a_+6)]
        P=np.array(P); F=np.array(F); Pf=P[F].reshape(-1,3); Ff=np.arange(len(Pf)).reshape(-1,3); Nf=nrm(Pf,Ff); m=Pf.mean(0)
        if ((Pf-m)*Nf).sum()<0: Ff=Ff[:,::-1]; Nf=-Nf
        l.append(dict(P=Pf,F=Ff,N=Nf,C=np.ones((len(Pf),4))))
    out['crystal']=join(l)
# ---------------------------------------------------------------- giant centipede: a chain of plates; the animation bends the chain
def centipede():
    N_=16; sp=.072; col=lambda i:(.23,.075,.03) if i%2 else (.18,.055,.025); ms={}
    def plate(i,head=False):
        w=.052*(1 if 1<i<12 else .85 if i<=1 else 1-.07*(i-11)); t=np.linspace(-1,1,9); prof=np.sqrt(np.clip(1-t*t,0,1)); zz=np.linspace(-.5,.5,5); P=[];F=[]
        for a in zz: k=1-.35*(2*a)**4; P+=[(x*w*k,(.012+.030*y)*k,a*sp*1.18) for x,y in zip(t,prof)]
        P=np.array(P); F=grid(9,5,flip=True); 
        if nrm(P,F)[:,1].mean()<0: F=F[:,::-1]
        l=[dict(P=P,F=F,C=np.tile([*col(i),1.],(len(P),1)))]; P2=P*[1,-.35,1]; l.append(dict(P=P2,F=F[:,::-1],C=np.tile([.34,.20,.09,1.],(len(P),1)))); return join(l)
    def leg(s,i): L_=.105 if i<14 else .16; return tube([(0,.004,0),(s*.04,.030,.0),(s*.085,.018,.012+.01*(i-8)/8),(s*L_,-.022,.02+.03*(i-8)/8)],[.0065,.006,.0045,.0012],(.62,.36,.10),5,1.)
    nodes=[dict(name='root',children=[1])]; ID={}
    def add(name,mesh,parent,tr): ms[name]=mesh; nodes.append(dict(name=name,mesh=len(ms)-1,translation=[float(v) for v in tr],children=[])); k=len(nodes)-1; (nodes[parent].setdefault('children',[]).append(k) if k not in nodes[parent].get('children',[]) else 0); return k
    # chain starts at the head (+z is forward) and runs back
    head=join([plate(1),dict(tube([(-.018,.02,.03),(-.05,.05,.12),(-.09,.045,.22)],[.004,.003,.001],(.55,.30,.08),4,1.)),dict(tube([(.018,.02,.03),(.05,.05,.12),(.09,.045,.22)],[.004,.003,.001],(.55,.30,.08),4,1.)),dict(tube([(-.035,.008,.03),(-.045,.004,.062),(-.012,-.002,.085)],[.010,.008,.002],(.10,.03,.015),6,1.)),dict(tube([(.035,.008,.03),(.045,.004,.062),(.012,-.002,.085)],[.010,.008,.002],(.10,.03,.015),6,1.))]); head['C'][:,:3]*=[1.35,1.0,.9]
    seg=[]; k=add('head',head,0,(0,.045,.50)); seg.append(k); lg=[]; pa=k
    for i in range(1,N_): pa=add(f's{i}',plate(i),pa,(0,0,-sp)); seg.append(pa); lg.append((add(f'l{i}',leg(-1,i),pa,(-.04,0,0)),add(f'r{i}',leg(1,i),pa,(.04,0,0)),i))
    nodes=[{a:b for a,b in n.items() if not(a=='children' and not b)} for n in nodes]
    def qy(a): return np.stack([0*a,np.sin(a/2),0*a,np.cos(a/2)],1)
    def qx(a): return np.stack([np.sin(a/2),0*a,0*a,np.cos(a/2)],1)
    def qyz(a,b,s): cy,sy,cz,sz=np.cos(a/2),np.sin(a/2),np.cos(b*s/2),np.sin(b*s/2); return np.stack([sy*sz,sy*cz,cy*sz,cy*cz],1)
    def clip(name,dur,amp,wave,legs,rear=None,curl=0.,cyc=1,dead=False):
        t=np.linspace(0,dur,max(9,int(dur*20)+1)); u=t/dur; ch=[]
        for j,k in enumerate(seg):
            if j==0:
                r=np.zeros_like(t) if rear is None else rear(u); ch.append((k,'rotation',t,qx(-r))); ch.append((k,'translation',t,np.stack([amp*.12*np.sin(u*6.283*cyc),.045+np.clip(r,0,2)*.20,np.full(len(t),.50)+0*t],1))); continue
            y=amp*np.cos(u*6.283*cyc-j*wave)*(1 if j else 0)+curl*np.clip(u*2.2,0,1)*(1 if not dead else np.clip(u*2,0,1))
            if rear is not None and j<=4: r=rear(u)*.36; cy,sy,cx,sx=np.cos(y/2),np.sin(y/2),np.cos(r/2),np.sin(r/2); ch.append((k,'rotation',t,np.stack([cy*sx,sy*cx,-sy*sx,cy*cx],1)))
            else: ch.append((k,'rotation',t,qy(y)))
        for a,b,i in lg:
            p=u*6.283*legs-i*.75; f=.45*np.sin(p); up=.35*np.clip(np.cos(p),0,1); 
            if dead: f=0*t; up=1.25*np.clip(u*1.6,0,1)
            ch.append((a,'rotation',t,qyz(f,up,-1))); ch.append((b,'rotation',t,qyz(-f,up,1)))
        return (name,ch),dict(dur=dur,loop=name in('idle','walk','run'),hit=None,speed=0.)
    st=lambda a,b:lambda u:a*np.exp(-((u-b)/.16)**2); A=[];ix={}
    for n,d,kw in (('idle',2.4,dict(amp=.10,wave=.75,legs=1)),('walk',.9,dict(amp=.17,wave=.8,legs=3)),('run',.6,dict(amp=.22,wave=.8,legs=3)),('atk1',.9,dict(amp=.10,wave=.7,legs=2,rear=st(1.0,.35))),('atk2',.9,dict(amp=.16,wave=.7,legs=2,rear=st(.8,.40))),('hit_l',.4,dict(amp=.35,wave=1.2,legs=2)),('hit_r',.4,dict(amp=-.35,wave=1.2,legs=2)),('stagger',1.1,dict(amp=.35,wave=1.1,legs=4,curl=.12)),('die',1.3,dict(amp=.05,wave=.6,legs=0,curl=.33,dead=True))):
        a,i=clip(n,d,**kw); A.append(a); ix[n]=i
    ix['atk1']['hit']=.42; ix['atk2']['hit']=.46; ix['walk']['speed']=.9; ix['run']['speed']=2.0; glb(f'{G}/creatures/wild_centipede.glb',ms,nodes,A); json.dump(dict(height=.16,radius=.22,clips=ix),open(f'{G}/creatures/wild_centipede.json','w'))
# ---------------------------------------------------------------- where things stand: the height is looked up in the rock, so it stays right when the rock is built again
# id x z near_height yaw pitch roll scale lift solid far
PROPS=dict(
 pool=[('rock_c',62.4,30.9,2,30,0,0,.5,-.12,1,60),('rock_a',72.9,30.6,2,110,0,0,.42,-.10,1,60),('stone_b',63.1,31.4,2,10,0,0,1.1,-.05,0,40),('log_a',74.6,28.9,2,-28,4,0,1.25,-.30,0,60)]+[(f'fern_{"ab"[i%2]}',x,z,2,i*77,0,0,sc,-.02,0,40) for i,(x,z,sc) in enumerate([(57.6,24.6,1.9),(57.9,25.4,1.5),(76.9,26.2,1.8),(77.4,25.1,2.1),(76.4,27.4,1.4),(59.0,30.9,1.7),(59.8,31.6,1.3),(71.4,32.1,1.6),(56.9,23.6,2.0),(78.0,24.4,1.7)])],
 w5=[(f'fern_{"ab"[i%2]}',x,z,25.2,i*67,0,0,sc,-.03,0,34) for i,(x,z,sc) in enumerate([(64.6,8.7,1.7),(64.9,9.1,1.4),(72.2,8.6,1.8),(71.6,9.4,1.4),(73.0,7.9,1.5),(66.0,10.6,1.2),(70.9,11.5,1.3),(71.9,2.4,1.0),(66.6,2.5,1.1)])]+[('moss_a',66.2,8.6,25.2,0,0,0,2.2,-.02,0,20),('stone_c',64.0,6.2,25.2,40,0,0,.9,-.04,0,26),('stone_e',73.6,3.6,25.2,10,0,0,1.1,-.04,0,26),('goblet',72.9,6.5,25.2,20,0,82,1,.05,0,16),('bucket',73.3,6.9,25.2,10,0,78,1,.16,0,26)],
 ruin=[('spade',49.95,52.6,1.2,30,-14,6,1.35,.42,0,30),('furniture_stack',54.0,49.9,1.2,70,0,0,1.1,-.05,0,40),('stone_a',49.6,53.1,1.2,0,0,0,.5,-.02,0,26),('stone_d',50.3,53.2,1.2,70,0,0,.42,-.02,0,26),('wreck_3',52.6,54.2,1.2,20,0,0,1,0,0,30),('leaves_flat',51.7,51.5,1.2,10,0,0,1.3,.015,0,26),('leaves_flat',53.6,52.6,1.2,120,0,0,1.2,.015,0,26),('bucket',50.7,52.2,1.2,0,0,84,1,.15,0,26)],
 w6=[('drift_a',28.0,65.9,10.4,128,0,0,1.1,-.02,0,26),('drift_b',33.9,67.6,10.4,215,0,0,1.15,-.02,0,26),('drift_c',34.5,64.6,10.4,250,0,0,1.0,-.02,0,26),('leaves_flat',28.9,65.4,10.4,0,0,0,1.1,.012,0,22),('leaves_flat',33.4,64.9,10.4,90,0,0,1.1,.012,0,22),('leaves_flat',34.6,62.3,10.4,200,0,0,1.0,.012,0,22),('leaves_flat',28.3,62.6,10.4,30,0,0,.9,.012,0,22),('chest',34.0,66.6,10.4,-125,0,0,1,0,1,30),('ribs',28.9,64.6,10.4,40,0,0,.9,0,0,24),('bone_a',29.0,63.0,10.4,70,0,0,.7,.02,0,20),('bone_b',31.7,62.4,10.4,140,0,0,.7,.02,0,20),('skull',32.1,65.0,10.4,200,0,30,.95,0,0,22),('sack_b',33.2,67.5,10.4,30,0,0,1,0,0,24),('rat',30.0,65.4,10.4,80,0,0,1,0,0,18)],
 w7=[('basket',19.2,62.3,11,20,0,0,1.15,.0,0,20),('pick',18.9,62.6,11,65,90,0,1,.05,0,22),('candle_w',19.6,62.0,11,0,0,0,1,0,0,18)],
 w8=[('leaves_flat',15.2,70.2,11,0,0,0,1.2,.012,0,22),('leaves_flat',19.4,75.7,11,60,0,0,1.0,.012,0,22),('branch_a',19.9,76.6,11,30,0,0,1,.02,0,24),('branch_b',13.4,70.4,11,120,0,0,1,.02,0,24),('drift_c',12.6,71.7,11,95,0,0,.8,-.02,0,22),('stone_a',15.7,75.9,11,0,0,0,.30,0,0,20),('stone_b',16.2,76.3,11,50,0,0,.32,0,0,20),('stone_c',16.9,76.3,11,90,0,0,.30,0,0,20),('stone_d',17.4,75.9,11,10,0,0,.33,0,0,20),('bowl',16.55,75.9,11,0,0,0,.8,.01,0,18)],
 w9=[('bed_c',33.3,78.6,11,140,0,0,1.05,.0,0,24),('bed_b',30.3,79.2,11,75,0,0,1.0,.0,0,24),('bed_a',28.7,76.6,11,10,0,0,.95,.0,0,24),('firepit',31.4,76.9,11,20,0,0,.9,0,0,26),('shield_b',35.9,73.9,11,-80,-68,0,1,.30,0,24),('shield_a',35.7,72.7,11,-60,-70,0,1,.30,0,24),('sword',35.6,75.1,11,-90,14,0,1,.0,0,24),('mace',35.3,75.7,11,-90,16,0,1,.0,0,24),('axe_a',35.0,76.3,11,-70,14,0,1,.0,0,24),('sword',33.9,77.2,11,35,90,0,1,.03,0,24),('ribs',29.0,78.6,11,0,0,0,.8,0,0,22),('bones_b',32.4,74.9,11,60,0,0,1,0,0,22),('jug_a',30.4,77.7,11,40,0,80,1,.07,0,18),('stool',32.6,76.5,11,0,0,88,1,.18,0,22)],
 w4=[('carcass',58.0,82.6,19.2,30,0,0,1.1,0,0,30),('deer_skull',62.6,82.0,19.2,-140,0,0,1,0,0,26),('ribs',62.9,85.4,19.2,60,0,0,1,0,0,26),('bone_a',60.9,81.4,19.2,20,0,0,.9,.02,0,22),('bone_b',59.2,85.3,19.2,100,0,0,.9,.02,0,22),('bone_a',63.6,80.2,19.2,80,0,0,.8,.02,0,22),('bone_a',57.4,85.2,19.2,150,0,0,.9,.02,0,22),('rushes',57.8,86.7,19.2,0,0,0,1.1,0,0,26),('rushes',60.6,87.6,19.2,70,0,0,1.0,0,0,26),('boulder_c',57.2,88.4,19.2,20,0,0,.55,-.1,1,34),('rock_b',58.9,88.9,19.2,100,0,0,.5,-.1,1,34)],
 camp=[('bedroll_b',42.6,77.5,36,95,0,0,1,.0,0,30),('firepit',44.3,78.0,35,0,0,0,.75,0,0,30),('sack_a',43.1,78.7,35.5,20,0,0,.8,0,0,30),('arrows',45.1,78.6,34.5,10,0,0,.8,.02,0,24),('bench',44.4,78.9,35,0,0,0,.9,0,0,30),('boulder_b',38.1,78.0,37.5,30,0,0,1.0,-.35,1,60),('boulder_e',37.3,77.2,37.5,140,0,0,.9,-.3,1,60),('rock_d',38.6,79.5,37.0,60,10,0,.9,-.3,1,60),('log_a',38.7,77.3,37,80,14,0,1.1,.35,1,60),('stone_c',39.9,77.0,36,0,0,0,.9,-.05,0,30),('stone_e',39.6,78.6,36,90,0,0,1.0,-.05,0,30)],
 trail=[('stone_a',49.4,63.7,3,0,0,0,.5,-.04,0,30),('stone_c',45.3,62.3,6,40,0,0,.45,-.04,0,30),('stone_d',41.2,60.7,8,80,0,0,.5,-.04,0,30),('stone_f',43.4,64.0,12.5,20,0,0,.42,-.04,0,30),('stone_b',52.9,69.5,15,20,0,0,.45,-.04,0,30),('weed_1',47.0,67.6,13,0,0,0,2.4,0,0,26),('shrub_a',36.2,61.2,10.5,0,0,0,2.2,0,0,26),('bush_c',54.6,71.9,16,0,0,0,1.6,0,0,30),('rag_c',36.6,57.6,9.9,0,0,0,1,1.3,0,26)])
# ---------------------------------------------------------------- floor of the canyon: puddles in the real hollows of the path, more grass where it is bald, litter and bushes in groups
def ground():
    import cv2
    gi=json.load(open(f'{L}/gi.json')); gm=cv2.imread(f'{L}/ground_mask.png')[...,::-1]/255.; path=lambda x,z:gm[np.clip(((np.asarray(z)-gi['lo'][2])*4).astype(int),0,gm.shape[0]-1),np.clip(((np.asarray(x)-gi['lo'][0])*4).astype(int),0,gm.shape[1]-1),0]
    ED=np.fromfile(f'{L}/edge.bin',np.float32).reshape(460,700); ed=lambda x,z:ED[((np.asarray(z)-Z0)/R).astype(int),((np.asarray(x)-X0)/R).astype(int)]
    BL=((150,22,175,71),(119.7,26.8,135.2,41.8),(119.8,57.2,135.2,72),(98.8,57.5,111.2,67.7),(92.6,23.5,111.3,36.3),(46.5,46,57.8,57)); free=lambda x,z,p=.3:np.all([~((x>a-p)&(x<c+p)&(z>b-p)&(z<d+p)) for a,b,c,d in BL],0)&(((x-67.45)/11.8)**2+((z-22.2)/10.2)**2>1)
    M=[]
    for x0,z0 in ((144,47.2),(136.5,48.6),(125.5,46.4),(113,47.0),(101.5,47.6),(90.5,45.8),(80,44.8),(66,43.6),(50.5,45.4),(37.5,45.4),(72.2,39.5)):
        g=np.arange(-3.4,3.41,.2); X,Z=np.meshgrid(x0+g,z0+g); f=floor(X,Z,1.6,3); f=np.where(np.isnan(f),1.6,f); f=ND.gaussian_filter(f,.6)-.018*noise(np.stack([X,0*X,Z],-1),1.3,5); c=(np.hypot(X-x0,Z-z0)<2.0)&(path(X,Z)>.25)
        if not c.any(): continue
        k=np.where(c,f,9).argmin(); a,b=np.unravel_index(k,f.shape); best=None
        for up in np.arange(.010,.12,.004):
            lab,_=ND.label((f<f[a,b]+up)&(np.hypot((X-X[a,b])/1.5,Z-Z[a,b])<1.25)); m=lab==lab[a,b]
            if m.sum()*.04>4.2 and best is not None: break
            best=(up,m)
        if best is None: continue
        up,m=best; y=f[a,b]+up; edge=ND.distance_transform_edt(m)*.2; big=ND.binary_dilation(m,iterations=2); d=np.where(m,np.minimum(y-f+.015,edge*.25),0); C=np.stack([np.clip(d*9/6,0,1),np.ones_like(X),0*X,np.ones_like(X)],-1).reshape(-1,4); P=np.stack([X,np.full(X.shape,y+.012),Z],-1).reshape(-1,3); F=grid(len(g),len(g),m); P,F,C=pack(P,F,C); M.append(dict(P=P,F=F,C=C,N=np.tile([0,1.,0],(len(P),1))))
    out['puddles']=join(M); print('puddles',len(M))
    # grass
    G0=np.fromfile(f'{L}/grass.bin',np.float32).reshape(-1,6); H0,_,_=np.histogram2d(G0[:,0],G0[:,2],bins=[np.arange(20,161,1.),np.arange(10,91,1.)]); H0=ND.gaussian_filter(H0,1.2); n=60000; X,Z=rng.uniform(29,152,n),rng.uniform(20,77,n); cl=np.clip(noise(np.stack([X,0*X,Z],-1),.31,6)*1.3+.62,0,1); have=H0[(X-20).astype(int),(Z-10).astype(int)]; e=ed(X,Z); k=(rng.random(n)<np.clip((13*cl-have)/11,0,1)*np.clip((.42-path(X,Z))*5,0,1)*np.clip((-e-.8)/2,0,1))&free(X,Z)&(np.hypot((X-76)/12.5,(Z-60)/12.5)>1); X,Z,cl=X[k],Z[k],cl[k]; Y=floor(X,Z,1.6,4); k=~np.isnan(Y); X,Z,Y,cl=X[k],Z[k],Y[k],cl[k]
    np.stack([X,Y-.02,Z,rng.uniform(.45,.75,len(X))+.45*cl,np.clip(rng.normal(.20,.12,len(X))+.15*(1-cl),0,1),rng.uniform(0,6.28,len(X))],1).astype(np.float32).tofile(f'{G}/models/wild_grass.bin'); print('more grass',len(X))
    # bushes: a few groups with a reason: foot of a wall, a tree, the edge of the wood
    gr=((146.5,36.5,1),(141,57.5,0),(117.5,54.5,1),(116.5,31.5,0),(113.5,57,0),(95.5,57.5,1),(88.5,34.5,0),(64.5,49.5,1),(57.5,34,0),(44.5,55.5,1),(36.5,37.5,0),(33.5,51.5,1),(136.5,38.5,0),(118,37.8,1)); o={}
    for x0,z0,big in gr:
        for ids,k,sp,lo,hi in ((('bush_a','bush_b'),2+big,1.1,.6,1.05),(('fern_a','fern_b'),4,1.7,.8,1.5),(('nettle','shrub_a','weed_1'),4,1.9,1.7,2.9),(('leaves_flat',),2,1.8,.8,1.25)):
            for _ in range(k):
                x,z=x0+rng.normal(0,sp*.7),z0+rng.normal(0,sp*.6)
                if path(x,z)>.3 or ed(x,z)>-.7 or not free(np.array([x]),np.array([z]))[0]: continue
                y=float(floor(x,z,1.6,4)); math.isnan(y) or o.setdefault(ids[rng.integers(len(ids))],[]).append([round(x,2),round(y-(.03 if ids[0]!='leaves_flat' else -.012),3),round(z,2),int(rng.integers(360)),round(float(rng.uniform(lo,hi)),2)])
    json.dump(o,open(f'{G}/models/wild_bushes.json','w'),separators=(',',':')); print('bushes',{k:len(v) for k,v in o.items()})
    # litter: the leaf picture of the ground, with more leaves at walls, bushes and along the path
    LM=cv2.imdecode(np.fromfile(f'{L}/leaf.bin',np.uint8),0).astype(np.float32)/255; bh,bw=LM.shape; gx,gz=np.meshgrid(-10+(np.arange(bw)+.5)/8,-12+(np.arange(bh)+.5)/8)
    for x0,z0,r_,k in [(x,z,1.9,.62) for x,z,_ in gr]+[(149,43.6,2.2,.6),(147,50.4,1.8,.5),(131,44.2,2.6,.55),(121,50.2,2.4,.55),(108,45,2.0,.5),(97,50.5,2.6,.6),(86,48.8,2.8,.7),(70,46.6,2.0,.5),(60,42.2,1.7,.5),(43,43.4,1.8,.5),(138,46.8,1.5,.42),(116,48.6,1.6,.45)]: LM=np.maximum(LM,k*np.exp(-(((gx-x0)/1.25)**2+(gz-z0)**2)/(r_*r_)))
    cv2.imwrite('/tmp/wild_leaf.png',(LM*255).astype(np.uint8)); open(f'{G}/models/wild_leaf.bin','wb').write(open('/tmp/wild_leaf.png','rb').read())
def anchors():
    A={}; V3=lambda x,z,y:[round(x,2),round(float(floor(x,z,y)),2),round(z,2)]
    for n,x,z,y in (('spider',30.3,64.1,10.5),('w6coins',28.7,65.7,10.4),('w4cub',58.3,88.0,19.2),('w4a',61.2,82.4,19.2),('w4b',58.6,85.6,19.2),('w4c',61.8,86.2,19.2),('w4d',57.4,83.6,19.2),('bell',60.9,87.2,19.2),('cent1',29.6,78.0,11),('cent2',34.6,72.6,11),('brigN',47.4,30.0,2),('brigT',37.4,58.9,10.5),('brigV',42.0,77.75,36),('ruin',50.6,50.4,1.2),('horn',41.9,77.7,36),('carveA',74.0,51.9,2),('carveB',75.75,65.6,2),('dome',67.4,22.9,0),('brass',69.5,4.9,25.4),('gyp1',16.8,62.0,10.5),('gyp2',19.1,59.3,10.5),('gyp3',15.6,58.9,11),('peb',45.6,78.1,34),('tr1',66.2,31.9,2),('tr2',72.0,31.2,2),('tr3',61.3,31.4,2),('tr4',59.6,82.2,19.2),('tr5',61.7,78.6,19.2)): A[n]=V3(x,z,y)
    def ceil(x,z,y):
        t=np.arange(0,8,.05); v=sol(np.stack([np.full(len(t),x),y+t,np.full(len(t),z)],1))<=0; return round(float(y+t[v.argmax()]),2)
    A['spider_top']=[30.3,ceil(30.3,64.1,10.5),64.1]
    def wall(cx,cz,y,ang,up=0.):
        a=math.radians(ang); d=np.array([math.cos(a),up,math.sin(a)]); d/=np.linalg.norm(d); t=np.arange(0,14,.04); v=sol(np.array([cx,y,cz])+t[:,None]*d)<=0; p=np.array([cx,y,cz])+d*t[v.argmax()]; return [*[round(float(q),2) for q in p],*[round(float(-q),3) for q in d]]
    A['p_arch']=wall(16.6,73.2,11.15,88); A['p_hunt']=wall(16.6,73.2,11.1,132); A['p_dance']=wall(16.6,73.2,11.2,182); A['p_hands']=wall(16.6,73.2,11.0,45); A['p_hands2']=wall(16.6,73.2,10.9,226)
    cr=[]
    for i,g_ in enumerate((205,232,262,288,318,150,120,95,60,180)): w=wall(17.7,60.4,9.75,g_); q=[w[0]+w[3]*.16,w[2]+w[5]*.16]; f=float(floor(q[0],q[1],10.6)); (math.isnan(f) or f>10.) or cr.append([round(q[0],2),round(f,2),round(q[1],2),w[3],w[4],w[5]])
    A['crystal']=cr; return A
def places():
    o={}
    for k,l in PROPS.items():
        o[k]=[]
        for id_,x,z,y,yaw,pi_,ro,sc,up,so,far in l:
            f=float(floor(x,z,y)); 
            if math.isnan(f) or f<y-4: print('no floor for',k,id_,x,z,f)
            if k=='w5' and f>24.0: continue
            o[k].append([id_,x,round(f+up,3),z,yaw,pi_,ro,sc,bool(so),far])
    sys.path.insert(0,f'{H}/../level'); from layout import TRAIL,TRAIL2,RAMPS; o['anchors']=anchors(); o['anchors']['panel']=PANEL; o['anchors']['fall_z']=float(FALL[1]); o['anchors']['hits']=HITS; o['anchors']['ways']=[[[round(float(x),2),round(float(h),2),round(float(z),2)] for x,z,h in w] for w in(TRAIL,TRAIL2,RAMPS[2])]; json.dump(o,open(f'{G}/models/wild_places.json','w'),separators=(',',':')); print('anchors',o['anchors'])
if __name__=='__main__':
    fall(); pool(); basins(); skins(); paint_skins(); plants(); small(); ground()
    w=lambda *n:{k:out[k] for k in n}
    glb(f'{G}/models/wild_water.glb',w('pool','fall','hot','stream','wet','wet_far','puddles')); glb(f'{G}/models/wild_rock.glb',w('basin','basin_hit','gypsum','crystal',*[k for k in out if k.startswith('paint_')])); glb(f'{G}/models/wild_life.glb',w('reed_a','reed_b','lily_a','lily_b','lily_c','bird','fly','fish','leaf')); centipede()
    # places for reeds and lily pads: depth of the water decides
    pl=dict(reed=[],lily=[]); 
    REED=((57.6,25.2,1.5),(59.6,29.0,1.3),(62.6,31.0,.9),(70.6,31.2,.8),(74.0,29.9,1.3),(77.3,26.4,1.3),(78.0,24.4,.9))
    for i in range(20000):
        c=REED[rng.integers(len(REED))]; x,z=c[0]+rng.normal(0,c[2]*.62),c[1]+rng.normal(0,c[2]*.55); d=depth(x,z)
        if len(pl['reed'])<130 and -.06<d<.70 and all(math.hypot(x-q[0],z-q[2])>.27 for q in pl['reed']): pl['reed'].append([round(x,2),round(float(floor(x,z,1.5))-.03,2),round(z,2),round(rng.uniform(0,360)),round(rng.uniform(.65,1.15),2),int(rng.integers(2))])
        x,z=rng.uniform(57,78.5),rng.uniform(22,31.5); d=depth(x,z)
        if len(pl['lily'])<56 and .35<d<2.4 and noise(np.array([x,0,z]),.5,4)>-.02 and math.hypot(x-67.2,z-21.2)>4.6 and all(math.hypot(x-q[0],z-q[2])>.85 for q in pl['lily']): pl['lily'].append([round(x,2),WL+.006,round(z,2),round(rng.uniform(0,360)),round(rng.uniform(1.1,1.9),2),int(rng.choice([0,1,2],p=[.36,.36,.28]))])
    json.dump(pl,open(f'{G}/models/wild_plants.json','w'),separators=(',',':')); print('reeds',len(pl['reed']),'lilies',len(pl['lily']),pl['reed'][:2])
    places()
