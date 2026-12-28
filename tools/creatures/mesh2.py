"""Mesh helpers added for the Godot game: polygon reduction that keeps skin weights and texture seams, and a chart unwrapper + bitmap packer (replaces xatlas)."""
import numpy as np, math, heapq, cv2
from creatures._carve import _njit
def _red_py(V,F,T,W,N,lock,target,kn):
    """half-edge collapse: a vertex only ever moves onto a neighbour, so weights, normals and texture points stay exact. lock 0 free, 1 on a border (may slide along it), 2 never moves"""
    nv=len(V); nf=len(F); Q=np.zeros((nv,10)); al=np.ones(nf,np.bool_); head=np.full(nv,-1); tail=np.full(nv,-1); nxt=np.full(nf*3,-1); ver=np.zeros(nv,np.int64); mark=np.full(nv,-1); st=0
    for f in range(nf):
        a,b,c=V[F[f,0]],V[F[f,1]],V[F[f,2]]; n=np.cross(b-a,c-a); l=math.sqrt(n[0]**2+n[1]**2+n[2]**2)
        if l>0: n=n/l
        d=-(n[0]*a[0]+n[1]*a[1]+n[2]*a[2])
        for k in range(3):
            v=F[f,k]; w=l; q=Q[v]; q[0]+=w*n[0]*n[0];q[1]+=w*n[0]*n[1];q[2]+=w*n[0]*n[2];q[3]+=w*n[0]*d;q[4]+=w*n[1]*n[1];q[5]+=w*n[1]*n[2];q[6]+=w*n[1]*d;q[7]+=w*n[2]*n[2];q[8]+=w*n[2]*d;q[9]+=w*d*d
            i=3*f+k
            if head[v]<0: head[v]=i
            else: nxt[tail[v]]=i
            tail[v]=i
    for f in range(nf):                                   # borders are held by an upright plane, so hems keep their line
        for k in range(3):
            a,b=F[f,k],F[f,(k+1)%3]
            if lock[a]==1 and lock[b]==1:
                e=V[b]-V[a]; n=np.cross(e,N[a]+N[b]); l=math.sqrt(n[0]**2+n[1]**2+n[2]**2)
                if l>0:
                    n=n/l; d=-(n[0]*V[a,0]+n[1]*V[a,1]+n[2]*V[a,2]); w=(e*e).sum()*1.
                    for v in (a,b): q=Q[v]; q[0]+=w*n[0]*n[0];q[1]+=w*n[0]*n[1];q[2]+=w*n[0]*n[2];q[3]+=w*n[0]*d;q[4]+=w*n[1]*n[1];q[5]+=w*n[1]*n[2];q[6]+=w*n[1]*d;q[7]+=w*n[2]*n[2];q[8]+=w*n[2]*d;q[9]+=w*d*d
    def cost(v,u):
        q=Q[v]; x,y,z=V[u,0],V[u,1],V[u,2]; e=q[0]*x*x+2*q[1]*x*y+2*q[2]*x*z+2*q[3]*x+q[4]*y*y+2*q[5]*y*z+2*q[6]*y+q[7]*z*z+2*q[8]*z+q[9]
        L=(V[u,0]-V[v,0])**2+(V[u,1]-V[v,1])**2+(V[u,2]-V[v,2])**2; dn=1-(N[u,0]*N[v,0]+N[u,1]*N[v,1]+N[u,2]*N[v,2]); return (max(e,0.)+L*L*(.02+kn*dn))*max(W[u],W[v])**2
    H=[(0.,0,0,0,0)]; H.pop()
    for f in range(nf):
        for k in range(3):
            u,v=F[f,k],F[f,(k+1)%3]
            if lock[v]<2: H.append((cost(v,u),v,u,0,0))
            if lock[u]<2: H.append((cost(u,v),u,v,0,0))
    heapq.heapify(H); cur=nf
    while cur>target and len(H):
        c,v,u,a_,b_=heapq.heappop(H)
        if ver[v]!=a_ or ver[u]!=b_: continue
        st+=1; i=head[u]; nb=0
        while i>=0:
            f=i//3
            if al[f]:
                for k in range(3): mark[F[f,k]]=st
            i=nxt[i]
        i=head[v]; com=0; sh=0; tu=-1; bad=False
        while i>=0:
            f=i//3
            if al[f]:
                has=False
                for k in range(3):
                    if F[f,k]==u: has=True; tu=T[f,k]
                if has: sh+=1
                for k in range(3):
                    t=F[f,k]
                    if t!=u and t!=v and mark[t]==st: mark[t]=-1; com+=1
            i=nxt[i]
        if sh==0 or com!=sh or sh>2: continue
        if lock[v]==1 and (sh!=1 or lock[u]==0): continue
        if lock[v]==0 and sh!=2: continue
        i=head[v]
        while i>=0 and not bad:
            f=i//3
            if al[f] and F[f,0]!=u and F[f,1]!=u and F[f,2]!=u:
                P=np.zeros((3,3)); O=np.zeros((3,3))
                for k in range(3):
                    t=F[f,k]; O[k]=V[t]; P[k]=V[u] if t==v else V[t]
                n=np.cross(P[1]-P[0],P[2]-P[0]); m=np.cross(O[1]-O[0],O[2]-O[0]); ln=math.sqrt((n*n).sum()); lm=math.sqrt((m*m).sum()); lg=max(((P[1]-P[0])**2).sum(),((P[2]-P[0])**2).sum(),((P[2]-P[1])**2).sum())
                if (n*m).sum()<.35*ln*lm or ln<.05*lg: bad=True
                for k in range(3):
                    t=F[f,k]; w=u if t==v else t
                    if (n*N[w]).sum()<.05*ln: bad=True
            i=nxt[i]
        if bad: continue
        Q[u]+=Q[v]; ver[u]+=1; ver[v]=-1; i=head[v]
        while i>=0:
            f=i//3
            if al[f]:
                if F[f,0]==u or F[f,1]==u or F[f,2]==u: al[f]=False; cur-=1
                else: F[f,i%3]=u; T[f,i%3]=tu
            i=nxt[i]
        nxt[tail[u]]=head[v]; tail[u]=tail[v]; st+=1; i=head[u]
        while i>=0:
            f=i//3
            if al[f]:
                for k in range(3):
                    t=F[f,k]
                    if t!=u and mark[t]!=st:
                        mark[t]=st
                        if lock[t]<2: heapq.heappush(H,(cost(t,u),t,u,ver[t],ver[u]))
                        if lock[u]<2: heapq.heappush(H,(cost(u,t),u,t,ver[u],ver[t]))
            i=nxt[i]
    return F[al],T[al]
_RED=[None]
def reduce_mesh(V,F,N,target,T=None,W=None,kn=.35):
    """returns F,T (vertex numbers unchanged). T = texture index per corner: seams are kept"""
    if len(F)<=target: return F,T
    if _RED[0] is None: _RED[0]=_njit(_red_py) or _red_py
    T0=F if T is None else T; lock=np.zeros(len(V),np.int64); e=np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); u,c=np.unique(e,axis=0,return_counts=True); lock[u[c==1].ravel()]=1; lock[u[c>2].ravel()]=2
    if T is not None:
        q=np.unique(np.stack([F.ravel(),T.ravel()],1),axis=0); v,c=np.unique(q[:,0],return_counts=True); lock[v[c>1]]=2
    a,b=_RED[0](V.astype(float).copy(),F.astype(np.int64).copy(),T0.astype(np.int64).copy(),np.ones(len(V)) if W is None else np.asarray(W,float),np.asarray(N,float).copy(),lock,int(target),float(kn)); return a,(None if T is None else b)
# ------------------------------------------------------------------------------------------------ unwrap
def charts(P,F,maxdot=.60):
    """groups faces that look the same way. returns chart number per face and the direction of each"""
    pid=np.unique(np.round(P*2e4).astype(np.int64),axis=0,return_inverse=True)[1].ravel(); G=pid[F]; fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); ar=np.linalg.norm(fn,axis=1)+1e-15; n=fn/ar[:,None]; nf=len(F)
    e=np.vstack([G[:,[0,1]],G[:,[1,2]],G[:,[2,0]]]); fi=np.tile(np.arange(nf),3); k=np.sort(e,1); o=np.lexsort((k[:,1],k[:,0])); k,fi=k[o],fi[o]; same=(k[1:]==k[:-1]).all(1); nb=[[] for _ in range(nf)]
    for i in np.where(same)[0]: nb[fi[i]].append(fi[i+1]); nb[fi[i+1]].append(fi[i])
    ch=np.full(nf,-1); D=[]; Ar=[]
    for s in np.argsort(-ar):
        if ch[s]>=0: continue
        c=len(D); a=fn[s].copy(); d=n[s]; ch[s]=c; H=[(0.,s)]; tot=ar[s]
        while H:
            _,f=heapq.heappop(H)
            for g in nb[f]:
                if ch[g]>=0 or n[g]@d<maxdot: continue
                ch[g]=c; a+=fn[g]; tot+=ar[g]; d=a/(np.linalg.norm(a)+1e-15); heapq.heappush(H,(-(n[g]@d),g))
        D.append(d); Ar.append(tot)
    med=sum(Ar)/max(1,len(Ar))                      # crumbs join a neighbour
    for _ in range(3):
        for f in range(nf):
            if Ar[ch[f]]<med*.12:
                b=[g for g in nb[f] if ch[g]!=ch[f] and n[f]@D[ch[g]]>.12]
                if b: g=max(b,key=lambda g:Ar[ch[g]]); Ar[ch[f]]-=ar[f]; ch[f]=ch[g]; Ar[ch[g]]+=ar[f]
    for f in range(nf):
        D[ch[f]]=D[ch[f]]
    u,ch=np.unique(ch,return_inverse=True); return ch.ravel(),[D[i] for i in u]
def _a2(q,f): a,b=q[f[:,1]]-q[f[:,0]],q[f[:,2]]-q[f[:,0]]; return np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]).sum()/2
def unwrap(parts,S,used=None,pad=3):
    """parts=[(P,F,density per face)], used = bool image (S,S) of texels already taken. Packs all charts into the free texels as large as they go.
    returns [(old vertex index, faces, uv 0..1)] per part, texels per metre"""
    C=[]
    for i,(P,F,dens) in enumerate(parts):
        ch,D=charts(P,F)
        for c,d in enumerate(D):
            f=F[ch==c]; vm,inv=np.unique(f,return_inverse=True); ff=inv.reshape(-1,3); a=np.cross(d,[0,1,0] if abs(d[1])<.9 else [1,0,0]); a/=np.linalg.norm(a); b=np.cross(d,a); q=np.stack([P[vm]@a,-(P[vm]@b)],1)*dens
            (_,_),(w,h),an=cv2.minAreaRect((q*1000).astype(np.float32)); t=math.radians(an); R=np.array([[math.cos(t),math.sin(t)],[-math.sin(t),math.cos(t)]]); q=q@R.T; q-=q.min(0)
            if q[:,0].max()<q[:,1].max(): q=np.stack([q[:,1],q[:,0].max()-q[:,0]],1)
            C.append([i,vm,ff,q])
    g=8; n=S//g; occ0=np.zeros((n,n),np.uint8)
    if used is not None: occ0=(cv2.dilate(used.astype(np.uint8),np.ones((pad*2+1,)*2,np.uint8)).reshape(n,g,n,g).max((1,3))>0).astype(np.uint8)
    free=(occ0==0).sum()*g*g; area=sum(_a2(q,f) for _,_,f,q in C); tpu=math.sqrt(free/area)*.93; order=sorted(range(len(C)),key=lambda j:-np.prod(C[j][3].max(0))-C[j][3].max()**2*.3)
    for it in range(40):
        occ=occ0.copy(); pos={}; ok=True
        for j in order:
            _,_,f,q=C[j]; Q=q*tpu+pad; w,h=np.ceil((Q.max(0)+pad)/g).astype(int); 
            if w>n or h>n: ok=False; break
            m=np.zeros((h*g,w*g),np.uint8); T=np.round(Q[f]*16).astype(np.int32)
            for t in T: cv2.fillConvexPoly(m,t,1,shift=4)
            m=cv2.dilate(m,np.ones((pad*2+1,)*2,np.uint8)).reshape(h,g,w,g).max((1,3)); best=None
            for r in (0,1):
                mm=np.rot90(m).copy() if r else m
                if mm.shape[0]>n or mm.shape[1]>n: continue
                o=cv2.matchTemplate(occ.astype(np.float32),mm.astype(np.float32),cv2.TM_CCORR); ys,xs=np.where(o<.5)
                if len(ys): k=np.argmin(ys*1.0+xs*.6+(mm.shape[0]*.3)); s=ys[k]+xs[k]*.6; best=(s,r,ys[k],xs[k],mm) if best is None or s<best[0] else best
            if best is None: ok=False; break
            _,r,y,x,mm=best; occ[y:y+mm.shape[0],x:x+mm.shape[1]]|=mm; uv=np.stack([Q[:,1],w*g-Q[:,0]],1) if r else Q; pos[j]=(uv+[x*g,y*g])/S
        if ok: break
        tpu*=.955
    out=[]
    for i in range(len(parts)):
        vm,ff,uv,o=[],[],[],0
        for j,(p,v,f,q) in enumerate(C):
            if p==i: vm.append(v); ff.append(f+o); uv.append(pos[j]); o+=len(v)
        out.append((np.concatenate(vm),np.vstack(ff),np.vstack(uv)))
    return out,tpu,len(C)
