"""Shared helpers of the prop makers: small cloth solver, torn edges with loose threads, old dyed cloth textures, glb writer.
Metres, y up. Cloth lives on a grid: u to the right, v down; the front side looks along du x (-dv).
Material names tell the game what a surface is: cloth_* -> shaders/prop2.gdshader (two sides, cut-out in the blue channel of the occlusion/roughness map, weave), still_* -> leaf shader without wind, anything else -> prop.gdshader."""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..'))
from creatures.kit import *
from creatures.kit import _lib,_p,_f,_vn
from creatures.mesh2 import reduce_mesh,unwrap
import numba,struct
ROOT=os.path.abspath(os.path.join(HERE,'..','..')); OUT=os.path.join(ROOT,'game','assets','models'); PH=os.path.join(ROOT,'game','assets','ph','tex')
DYE=dict(madder=(112,40,31),mustard=(136,106,48),woad=(54,73,95),walnut=(74,52,36),linen=(150,134,104),green=(62,70,44),rose=(128,82,72),plum=(74,46,62),wool=(98,82,62),rust=(98,46,28),grey=(92,86,76))
DYE={k:A(v)/255 for k,v in DYE.items()}
# --------------------------------------------------------------------------------------------- solver
@numba.njit(cache=True,fastmath=True)
def _samp(F,lo,h,x,y,z):
    nx,ny,nz=F.shape; a=(x-lo[0])/h; b=(y-lo[1])/h; c=(z-lo[2])/h
    a=min(max(a,0.),nx-1.001); b=min(max(b,0.),ny-1.001); c=min(max(c,0.),nz-1.001); i=int(a); j=int(b); k=int(c); a-=i; b-=j; c-=k
    return ((F[i,j,k]*(1-c)+F[i,j,k+1]*c)*(1-b)+(F[i,j+1,k]*(1-c)+F[i,j+1,k+1]*c)*b)*(1-a)+((F[i+1,j,k]*(1-c)+F[i+1,j,k+1]*c)*(1-b)+(F[i+1,j+1,k]*(1-c)+F[i+1,j+1,k+1]*c)*b)*a
@numba.njit(cache=True,fastmath=True)
def _run(X,V,w,E,L,K,n,dt,g,damp,F,lo,h,thick,mu,sd,gi,gj,wind,every):
    N=len(X); P=X.copy(); m=len(E); T=65536; head=np.empty(T,np.int64); nxt=np.empty(N,np.int64)
    for st in range(n):
        for i in range(N):
            if w[i]==0: P[i]=X[i]; continue
            for k in range(3): V[i,k]=(V[i,k]+(g[k]+wind[k]*(1+.6*math.sin(st*dt*2.3+X[i,0]*5+X[i,1]*3)))*dt)*damp; P[i,k]=X[i,k]; X[i,k]+=V[i,k]*dt
        rev=st%2
        for q in range(m):
            e=m-1-q if rev else q; a=E[e,0]; b=E[e,1]; d0=X[b,0]-X[a,0]; d1=X[b,1]-X[a,1]; d2=X[b,2]-X[a,2]; l=math.sqrt(d0*d0+d1*d1+d2*d2)+1e-12; s=w[a]+w[b]
            if s==0: continue
            c=(l-L[e])/(l*(s+K[e]/(dt*dt))); X[a,0]+=w[a]*c*d0; X[a,1]+=w[a]*c*d1; X[a,2]+=w[a]*c*d2; X[b,0]-=w[b]*c*d0; X[b,1]-=w[b]*c*d1; X[b,2]-=w[b]*c*d2
        if sd>0 and st%every==0:
            head[:]=-1; cs=sd
            for i in range(N): q=(int(math.floor(X[i,0]/cs))*73856093^int(math.floor(X[i,1]/cs))*19349663^int(math.floor(X[i,2]/cs))*83492791)%T; nxt[i]=head[q]; head[q]=i
            for i in range(N):
                a0=int(math.floor(X[i,0]/cs)); a1=int(math.floor(X[i,1]/cs)); a2=int(math.floor(X[i,2]/cs))
                for x in range(a0-1,a0+2):
                    for y in range(a1-1,a1+2):
                        for z in range(a2-1,a2+2):
                            j=head[(x*73856093^y*19349663^z*83492791)%T]
                            while j>=0:
                                if j>i and (gi[i]!=gi[j] or abs(gj[i]-gj[j])>2) and (abs(gi[i]-gi[j])+abs(gj[i]-gj[j]))>2:
                                    d0=X[j,0]-X[i,0]; d1=X[j,1]-X[i,1]; d2=X[j,2]-X[i,2]; l2=d0*d0+d1*d1+d2*d2
                                    if l2<sd*sd and l2>1e-14 and w[i]+w[j]>0:
                                        l=math.sqrt(l2); c=.35*(l-sd)/(l*(w[i]+w[j])); X[i,0]+=w[i]*c*d0; X[i,1]+=w[i]*c*d1; X[i,2]+=w[i]*c*d2; X[j,0]-=w[j]*c*d0; X[j,1]-=w[j]*c*d1; X[j,2]-=w[j]*c*d2
                                        for k in range(3): r=((X[i,k]-P[i,k])-(X[j,k]-P[j,k]))*.25; X[i,k]-=r*(w[i]>0); X[j,k]+=r*(w[j]>0)
                                j=nxt[j]
        for i in range(N):
            if w[i]==0: continue
            d=_samp(F,lo,h,X[i,0],X[i,1],X[i,2])-thick
            if d<0:
                e=h*.7; n0=_samp(F,lo,h,X[i,0]+e,X[i,1],X[i,2])-_samp(F,lo,h,X[i,0]-e,X[i,1],X[i,2]); n1=_samp(F,lo,h,X[i,0],X[i,1]+e,X[i,2])-_samp(F,lo,h,X[i,0],X[i,1]-e,X[i,2]); n2=_samp(F,lo,h,X[i,0],X[i,1],X[i,2]+e)-_samp(F,lo,h,X[i,0],X[i,1],X[i,2]-e); l=math.sqrt(n0*n0+n1*n1+n2*n2)+1e-12; n0/=l; n1/=l; n2/=l
                X[i,0]-=d*n0; X[i,1]-=d*n1; X[i,2]-=d*n2; t0=X[i,0]-P[i,0]; t1=X[i,1]-P[i,1]; t2=X[i,2]-P[i,2]; q=t0*n0+t1*n1+t2*n2; t0-=q*n0; t1-=q*n1; t2-=q*n2; l=math.sqrt(t0*t0+t1*t1+t2*t2)+1e-12; f=min(1.,mu*(-d+g[1]*g[1]*0+9.8*dt*dt*4)/l); X[i,0]-=t0*f; X[i,1]-=t1*f; X[i,2]-=t2*f
        for i in range(N):
            if w[i]>0:
                for k in range(3): V[i,k]=(X[i,k]-P[i,k])/dt
                l=math.sqrt(V[i,0]**2+V[i,1]**2+V[i,2]**2)
                if l>4.: V[i]*=4./l
class Cloth:
    """grid cloth wm x hm metres with spacing s. D(u,v) -> metres inside the cloth (>0) or outside; the solver only keeps what is inside"""
    def __init__(c,wm,hm,s,D,place,seed=0):
        c.wm,c.hm,c.s,c.D=wm,hm,s,D; c.nx=int(round(wm/s))+1; c.ny=int(round(hm/s))+1; u,v=np.meshgrid(np.linspace(0,wm,c.nx),np.linspace(0,hm,c.ny)); c.u,c.v=u,v; d=D(u.ravel(),v.ravel()).reshape(u.shape); c.live=d>-1.6*s
        X=place(u.ravel(),v.ravel()).astype(float); g=np.random.default_rng(seed); X+=g.normal(0,s*.03,X.shape); c.X=X.reshape(c.ny,c.nx,3); c.V=np.zeros_like(c.X); c.pin=np.zeros(u.shape,bool); c.extra=[]
    def pin_at(c,u,v,r): c.pin|=np.hypot(c.u-u,c.v-v)<r; return c
    def run(c,sec,sdf=None,box=None,bend=3e-4,shear=2e-6,stretch=2e-8,sub=16,g=(0,-9.8,0),damp=.9985,thick=.008,mu=.6,selfd=.75,wind=(0,0,0),res=.02,fold=None,shrink=1.):
        ix=np.full(c.live.shape,-1); ix[c.live]=np.arange(c.live.sum()); E,L,K=[],[],[]
        def add(di,dj,k,l):
            a=ix[max(0,-dj):c.ny-max(0,dj),max(0,-di):c.nx-max(0,di)]; b=ix[max(0,dj):c.ny+min(0,dj),max(0,di):c.nx+min(0,di)]
            if di>0 and dj<0: a=ix[-dj:,:c.nx-di]; b=ix[:c.ny+dj,di:]
            m=(a>=0)&(b>=0)
            if abs(di)==2 or abs(dj)==2:                    # no bending across a tear
                mid=ix[dj//2:c.ny-dj+dj//2,di//2:c.nx-di+di//2]; m&=mid>=0
            E.append(np.stack([a[m],b[m]],1)); n=m.sum(); L.append(np.full(n,l*c.s*shrink)); K.append(np.full(n,k))
        add(1,0,stretch,1); add(0,1,stretch,1); add(1,1,shear,2**.5); add(1,-1,shear,2**.5); add(2,0,bend,2); add(0,2,bend,2)
        for a,b,l,k in c.extra:                              # seams and ties: ((j,i),(j,i),length,softness)
            if ix[a]>=0 and ix[b]>=0: E.append(A([[ix[a],ix[b]]])); L.append(A([float(l)])); K.append(A([float(k)]))
        E=np.vstack(E).astype(np.int64); L=np.concatenate(L).astype(float); K=np.concatenate(K).astype(float); o=np.random.default_rng(1).permutation(len(E)); E,L,K=E[o],L[o],K[o]
        X=c.X[c.live].copy(); V=c.V[c.live].copy(); w=np.where(c.pin[c.live],0.,1.)
        if sdf is None: F=np.full((2,2,2),9.); lo=np.zeros(3); h=1.
        else:
            lo,hi=A(box[0],float),A(box[1],float); h=res; n=np.ceil((hi-lo)/h).astype(int)+1; q=np.stack(np.meshgrid(*[lo[k]+h*np.arange(n[k]) for k in range(3)],indexing='ij'),-1).reshape(-1,3); F=np.concatenate([sdf(z) for z in np.array_split(q,max(1,len(q)//400000))]).reshape(n).astype(float)
        dt=1/60/sub; jj,ii=np.nonzero(c.live); _run(X,V,w,E,L,K,int(sec*60*sub),dt,A(g,float),damp,F,lo,h,thick,mu,selfd*c.s,ii,jj,A(wind,float),4); c.X[c.live]=X; c.V[c.live]=V; return c
    def surface(c,up=2,tris=4000,smooth=1):
        """fine grid -> normals, fold depth; then the outline is cut out and the mesh thinned"""
        X=c.X.copy(); live=c.live.astype(float)
        for _ in range(3):                                   # dead cells next to live ones get a value so that the up-scaling is smooth
            m=cv2.blur(live,(3,3)); f=np.dstack([cv2.blur(X[...,k]*live,(3,3)) for k in range(3)])/np.maximum(m,1e-6)[...,None]; n=(live==0)&(m>1e-6); X[n]=f[n]; live[n]=1
        for _ in range(smooth): X=X*.5+.5*np.dstack([cv2.blur(X[...,k],(3,3),borderType=cv2.BORDER_REFLECT) for k in range(3)]) if False else X
        ny,nx=(c.ny-1)*up+1,(c.nx-1)*up+1; mx,my=np.meshgrid(np.arange(nx)/up,np.arange(ny)/up); Xf=np.dstack([cv2.remap(X[...,k].astype(np.float32),mx.astype(np.float32),my.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE) for k in range(3)]).astype(float)
        U=c.wm*mx/(c.nx-1); Vv=c.hm*my/(c.ny-1); du=np.gradient(Xf,axis=1); dv=np.gradient(Xf,axis=0); N=np.cross(du,-dv); N/=np.linalg.norm(N,axis=2)[...,None]+1e-12
        s=c.s/up; curv=np.zeros((ny,nx))
        for r,wt in ((2,.6),(5,1.)): b=np.dstack([cv2.GaussianBlur(Xf[...,k],(0,0),r) for k in range(3)]); curv+=wt*((Xf-b)*N).sum(2)/(r*s)
        c.f=dict(X=Xf,N=N,U=U,V=Vv,curv=curv,s=s)
        d=c.D(U.ravel(),Vv.ravel()).reshape(ny,nx); lf=cv2.resize(live.astype(np.uint8),(nx,ny),interpolation=cv2.INTER_NEAREST)>0; d=np.where(lf,d,-s)
        P,Nn,UV,F,B=clip_grid(Xf,N,U,Vv,d)
        W=1+2.*np.abs(np.interp(np.arange(1),[0],[0])); 
        F,_=reduce_mesh(P,F,Nn,tris); u_,inv=np.unique(F,return_inverse=True); o=np.full(len(P),-1); o[u_]=np.arange(len(u_)); c.P,c.N,c.UV,c.F=P[u_],Nn[u_],UV[u_],inv.reshape(-1,3); return c
    def field(c,q,S,h=None):
        """a fine-grid field as texture (S wide, h high)"""
        return cv2.resize(np.asarray(q,np.float32),(S,h or S),interpolation=cv2.INTER_CUBIC)
def clip_grid(X,N,U,V,d):
    ny,nx=d.shape; I=np.arange(ny*nx).reshape(ny,nx); a,b,c_,e=I[:-1,:-1].ravel(),I[:-1,1:].ravel(),I[1:,:-1].ravel(),I[1:,1:].ravel(); alt=((np.add.outer(np.arange(ny-1),np.arange(nx-1)))%2).ravel()==0
    T=np.vstack([np.stack([a,c_,b],1)[alt],np.stack([b,c_,e],1)[alt],np.stack([a,c_,e],1)[~alt],np.stack([a,e,b],1)[~alt]]); X=X.reshape(-1,3); N=N.reshape(-1,3); UV=np.stack([U.ravel(),V.ravel()],1); D=d.ravel().copy(); D[np.abs(D)<1e-5]=1e-5; at=np.hstack([X,N,UV]); g=D[T]>0; k=g.sum(1); F=[T[k==3]]; add=[]; memo={}; o=len(at)
    def cut(x,y):
        t=(x,y) if x<y else (y,x)
        if t not in memo: w=D[t[0]]/(D[t[0]]-D[t[1]]); memo[t]=o+len(add); add.append(at[t[0]]*(1-w)+at[t[1]]*w)
        return memo[t]
    nf=[]
    for f,m in zip(T[(k==1)|(k==2)],g[(k==1)|(k==2)]):
        one=m.sum()==1; j=int(np.where(m==one)[0][0]); p,q,r=f[j],f[(j+1)%3],f[(j+2)%3]; x,y=cut(p,q),cut(p,r)
        nf+=[[p,x,y]] if one else [[x,q,r],[x,r,y]]
    F=np.vstack(F+[A(nf,int).reshape(-1,3)]); at=np.vstack([at,A(add).reshape(-1,8)]); u,inv=np.unique(F,return_inverse=True); at=at[u]; F=inv.reshape(-1,3); n=at[:,3:6]/(np.linalg.norm(at[:,3:6],axis=1)[:,None]+1e-12); return at[:,:3],n,at[:,6:8],F,None
def border(F):
    e=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); k=np.sort(e,1); u,i,c=np.unique(k,axis=0,return_index=True,return_counts=True); return e[i[c==1]]
def loops(E):
    nx={}
    for a,b in E: nx.setdefault(a,[]).append(b)
    out=[]
    while nx:
        s=next(iter(nx)); L=[s]
        while L[-1] in nx:
            q=nx[L[-1]]; b=q.pop()
            if not q: del nx[L[-1]]
            L.append(b)
            if b==s: break
        out.append(L)
    return out
def fringe(P,N,UV,F,length=.035,droop=.5,seed=0,skip=None,keep=1.,span=.5,strip=(0,.905,1,1.),step=.03):
    """a strip of loose threads along every open edge. strip = its place in the texture (u0,v0,u1,v1), span = metres of edge per texture width. skip(p,uv)->bool: hemmed edges without threads"""
    g=np.random.default_rng(seed); p,n,u,f,fv=[],[],[],[],[]; o=0
    for L in loops(border(F)):
        L=A(L); q=P[L]; s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))])
        if s[-1]<.04: continue
        m=max(3,int(s[-1]/step)); t=np.linspace(0,s[-1],m+1); C=np.stack([np.interp(t,s,q[:,k]) for k in range(3)],1); Nn=np.stack([np.interp(t,s,N[L][:,k]) for k in range(3)],1); W=np.stack([np.interp(t,s,UV[L][:,k]) for k in range(2)],1); Tn=np.gradient(C,axis=0); out=np.cross(Tn,Nn); out/=np.linalg.norm(out,axis=1)[:,None]+1e-9
        d=out*(1-droop*.4)+A([0,-droop,0]); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; ln=length*(.55+.9*np.interp(t,np.linspace(0,s[-1],max(3,int(s[-1]/.09))),g.random(max(3,int(s[-1]/.09)))))
        off=g.random(); a=C-out*.004; b=C+d*ln[:,None]+Nn*(g.normal(0,.12,(m+1,1))*ln[:,None])
        for i in range(m):
            if (skip is not None and (skip(C[i],W[i]) or skip(C[i+1],W[i+1]))) or g.random()>keep: continue
            x0=(off+t[i]/span)%1.; x1=x0+(t[i+1]-t[i])/span
            if x1>1: x0-=x1-1; x1=1
            p+=[a[i],a[i+1],b[i],b[i+1]]; n+=[Nn[i],Nn[i+1]]*2; X=lambda x:strip[0]+(strip[2]-strip[0])*x; u+=[[X(x0),strip[1]],[X(x1),strip[1]],[X(x0),strip[3]],[X(x1),strip[3]]]; f+=[[o,o+2,o+1],[o+1,o+2,o+3]]; o+=4
    return (A(p),A(n),A(u),A(f)) if p else None
# --------------------------------------------------------------------------------------------- textures
def n2(u,v,f,seed=0,o=4): return fbm(np.stack([np.ravel(u)*f+seed*3.17,np.ravel(v)*f-seed*1.91,np.full(np.size(u),seed*7.7+.37)],1),o).reshape(np.shape(u))
def grid_uv(S,wm,hm,h=None): h=h or S; return np.meshgrid((np.arange(S)+.5)/S*wm,(np.arange(h)+.5)/h*hm)
def mx(a,b,t): t=np.clip(np.asarray(t,float),0,1)[...,None]; return A(a)*(1-t)+A(b)*t
def lumi(c): return (c@A([.3,.59,.11]))
def nmap(h,px,k=1.):
    """height in metres, px = metres per texel (x,y)"""
    gx=cv2.Sobel(h.astype(np.float32),cv2.CV_32F,1,0,ksize=3)/8/px[0]*k; gy=cv2.Sobel(h.astype(np.float32),cv2.CV_32F,0,1,ksize=3)/8/px[1]*k; n=np.dstack([-gx,gy,np.ones_like(gx)]); return n/np.linalg.norm(n,axis=2)[...,None]
def creases(u,v,f=9.,seed=0,ani=(1,.5)):
    a,b=u*ani[0]*f,v*ani[1]*f; w1=n2(u,v,f*.5,seed+3,2)*1.3; w2=n2(u,v,f*.5,seed+17,2)*1.3; q=np.stack([np.ravel(a+w1),np.ravel(b+w2),np.full(a.size,seed*3.3)],1); r=np.clip(1-np.abs(fbm(q,2))*2.7,0,1)**1.8; r2=np.clip(1-np.abs(fbm(q*2.4+9,2))*2.9,0,1)**2; return (r+.4*r2).reshape(u.shape)
def threads(S,h,seed=0,col_=None,dens=1.):
    """strip of loose threads: colour, alpha. root at the top"""
    g=np.random.default_rng(seed); K=3; H=h*K; W=S*K; al=np.zeros((H,W),np.uint8); im=np.zeros((H,W),np.float32); n=int(S/3.4*dens)
    cl=np.interp(np.arange(n)/n,np.linspace(0,1,24),g.random(24))
    for i in range(n):
        x=(i+g.random())/n*W; L=H*np.clip(g.uniform(.12,.62)*(.5+.9*cl[i])+(g.random()<.13)*g.uniform(.2,.5),.08,.99); t=np.linspace(0,1,12); c=g.normal(0,.22)*H; w=g.normal(0,.05)*H; X=x+c*t**1.7+w*np.sin(t*7+g.random()*6); Y=L*t; v=g.uniform(.55,1.15); th=g.choice([1,2,2,3])
        for a in range(11): p0=(int(X[a]),int(Y[a])); p1=(int(X[a+1]),int(Y[a+1])); ww=max(1,int(round(th*(1.25-t[a]*.5)))); cv2.line(im,p0,p1,float(v*(1-.25*t[a])),ww); cv2.line(al,p0,p1,255,ww)
    im[:int(.05*H)]=np.where(al[:int(.05*H)]>0,im[:int(.05*H)],.8); al[:int(.05*H)]=255; m=(al>0).astype(np.float32); b=cv2.GaussianBlur(im*m,(0,0),9)/(cv2.GaussianBlur(m,(0,0),9)+1e-3); im=np.where(m>0,im,b); im=cv2.resize(im,(S,h),interpolation=cv2.INTER_AREA); a=cv2.resize(m,(S,h),interpolation=cv2.INTER_AREA); return im,np.clip(a*1.5,0,1)
def old_cloth(u,v,dye,seed=0,fade=.5,dirt=.6,curv=None,ao=None,low=None,edge=None,stains=3,streak=.5,patch=None,wm=1.,hm=1.,dirtc=(.13,.10,.07),bleach=(.62,.56,.45)):
    """dyed cloth that was used for a long time. curv >0 = ridge of a fold, low 0..1 = near the wet ground, edge = metres to the nearest edge"""
    dye=A(DYE[dye] if isinstance(dye,str) else dye,float); g=np.random.default_rng(seed+50); a=n2(u,v,2.2/max(wm,.6),seed); b=n2(u,v,9,seed+1); c_=n2(u,v,34,seed+2,3); l=dye@A([.3,.59,.11])
    fad=np.clip(.42+.55*a+.22*b+(0 if curv is None else np.clip(curv,-1,1)*1.0),0,1)*fade; C=np.broadcast_to(dye,u.shape+(3,)).copy(); pale=dye*.55+(A(bleach)*.45*(l/.45)**.5+l*.12); C=mx(C,np.clip(pale,0,1),fad)
    C=C*(1+.09*b+.09*c_)[...,None]; yarn=n2(u*1.,v*.03,230,seed+5,2)*.10+n2(u*.03,v,230,seed+6,2)*.12; C=C*(1+yarn)[...,None]                   # uneven yarn: thin lines along and across
    if streak: C=C*(1-streak*.22*np.clip(n2(u,v*.12,26,seed+7,3)*2.2,0,1))[...,None]
    d=np.clip(.34+.75*n2(u,v,3.2,seed+8)+.45*n2(u,v,14,seed+9),0,1)*.6
    if curv is not None: d=d+np.clip(-curv,0,1)*.45
    if low is not None: d=d+low*(.75+.6*b)
    if edge is not None: d=d+np.exp(-np.clip(edge,0,1)/.035)*(.45+.6*b)
    C=mx(C,A(dirtc)*(.8+.5*l),np.clip(d,0,1)*dirt)
    for _ in range(stains):                                  # dried water: darker rim
        x,y,r=g.uniform(0,wm),g.uniform(0,hm),g.uniform(.06,.22)*max(.5,wm*.7); q=np.hypot(u-x,(v-y)*g.uniform(.6,1))/r+n2(u,v,7,seed+g.integers(99),4)*.75; C=C*(1-.10*np.clip(1-q,0,1)**.4-.17*np.exp(-((q-1)/.045)**2))[...,None]
    if ao is not None: C=C*(.55+.45*np.clip(ao,0,1))[...,None]
    C=C*.86; g_=lumi(C)[...,None]; C=g_+(C-g_)*.88; return np.clip(C,.012,1)
def holes(u,v,n,seed=0,wm=1.,hm=1.,r=(.003,.012),groups=4):
    """moth holes in groups: metres to the nearest hole edge (>0 = cloth)"""
    g=np.random.default_rng(seed+7); d=np.full(u.shape,9.); c=np.stack([g.uniform(.08,.92,groups)*wm,g.uniform(.08,.92,groups)*hm],1)
    for i in range(n): x,y=c[i%groups]+g.normal(0,.07,2); R=g.uniform(*r); th=np.arctan2(v-y,u-x); d=np.minimum(d,np.hypot(u-x,v-y)-R*(1+.28*np.sin(3*th+g.random()*6)+.16*np.sin(7*th+g.random()*6)))
    return d
def b8(x): return (np.clip(x,0,1)*255+.5).astype(np.uint8)
def pack_cloth(C,h,px,ao,rough,alpha,fs=.095,thread_col=None,seed=0,S=None,nk=1.,fr_dens=1.):
    """main picture on top, thread strip below. returns colour, normal, occlusion/roughness/cut-out"""
    H,W=C.shape[:2]; T=int(round(H/(1-fs)))-H; n=nmap(h,px,nk); im,al=threads(W,T,seed,dens=fr_dens); tc=A(thread_col) if thread_col is not None else C.reshape(-1,3).mean(0); tile=(tc*1.05)[None,None]*im[...,None]*(1+.18*n2(*grid_uv(W,1,.1,T),14,seed))[...,None]
    C=np.vstack([C,np.clip(tile,0,1)]); n=np.vstack([n,np.broadcast_to(A([0,0,1.]),(T,W,3))]); o=np.vstack([np.dstack([np.broadcast_to(ao,(H,W)),np.broadcast_to(rough,(H,W)),np.broadcast_to(alpha,(H,W))]),np.dstack([np.full((T,W),.85),np.full((T,W),.95),al])])
    f=lambda q:cv2.resize(q.astype(np.float32),(S or W,S or W),interpolation=cv2.INTER_AREA); n=f(n); n/=np.linalg.norm(n,axis=2)[...,None]; return b8(f(C)),b8(n*.5+.5),b8(f(o))
# --------------------------------------------------------------------------------------------- light and files
def occl(P,N,T,R=.35,rays=64,bias=.004):
    """how much sky a point sees, T = triangles (n,3,3) that hide it"""
    out=np.empty(len(P),np.float32); T=_f(T.reshape(-1,9)); _lib().ao(_p(T),len(T),_p(_f(P)),_p(_f(N)),len(P),rays,ctypes.c_float(R),ctypes.c_float(bias),_p(out)); return out
def tri_box(lo,hi): m=box('x',hi[0]-lo[0],hi[1]-lo[1],hi[2]-lo[2]).move((lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2); v,f,_=m.parts['x']; return v[f]
def surf(name,P,N,U,F,C,M=None,O=None,col=None,alpha=False,q=(90,92,90)): return dict(name=name,P=P,N=N,U=U,F=F,C=C,M=M,O=O,col=col,alpha=alpha,q=q)
def two(P,N,U,F,t=.003):
    """front and back sheet, t apart"""
    return np.vstack([P+N*t/2,P-N*t/2]),np.vstack([N,-N]),np.vstack([U,U]),np.vstack([F,F[:,::-1]+len(P)])
def save(id,surfs,note='',origin='floor centre',quiet=False):
    buf=bytearray(); views=[]; acc=[]; imgs=[]; texs={}; mats=[]; prims=[]
    def pad():
        while len(buf)%4: buf.append(0)
    def add(a,ty,ct,t,tg=None,mm=False):
        a=np.ascontiguousarray(a,ty); pad(); v=dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes)
        if tg: v['target']=tg
        buf.extend(a.tobytes()); views.append(v); q=dict(bufferView=len(views)-1,componentType=ct,count=len(a) if a.ndim>1 else a.size,type=t)
        if mm: q['min']=a.min(0).tolist(); q['max']=a.max(0).tolist()
        acc.append(q); return len(acc)-1
    def img(im,q,nm,png=False):
        if id_(im) in texs: return texs[id_(im)]
        bgr=im[...,[2,1,0]+([3] if im.shape[2]==4 else [])]; png=png or im.shape[2]==4; ok,b=cv2.imencode('.png',bgr,[cv2.IMWRITE_PNG_COMPRESSION,9]) if png else cv2.imencode('.jpg',bgr,[cv2.IMWRITE_JPEG_QUALITY,q,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); pad(); b=b.tobytes(); views.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b))); buf.extend(b); imgs.append(dict(name=nm,bufferView=len(views)-1,mimeType='image/png' if png else 'image/jpeg')); texs[id_(im)]=len(imgs)-1; return len(imgs)-1
    id_=lambda a:(a.__array_interface__['data'][0],a.shape)
    T=0; lo=np.full(3,9e9); hi=-lo
    for k,s in enumerate(surfs):
        m=dict(name=s['name'],doubleSided=bool(s['alpha'] or s['name'].startswith('cloth')),pbrMetallicRoughness=dict(baseColorTexture=dict(index=img(s['C'],s['q'][0],f'{k}_diff')),metallicFactor=1 if s['O'] is not None else 0,roughnessFactor=1))
        if s['O'] is not None: i=img(s['O'],s['q'][2],f'{k}_arm'); m['pbrMetallicRoughness']['metallicRoughnessTexture']=dict(index=i); m['occlusionTexture']=dict(index=i)
        if s['M'] is not None: m['normalTexture']=dict(index=img(s['M'],s['q'][1],f'{k}_nor_gl'))
        if s['alpha']: m['alphaMode']='MASK'; m['alphaCutoff']=.4
        mats.append(m); P=s['P']; a=dict(POSITION=add(P,np.float32,5126,'VEC3',34962,True),NORMAL=add(s['N']/(np.linalg.norm(s['N'],axis=1)[:,None]+1e-12),np.float32,5126,'VEC3',34962),TEXCOORD_0=add(s['U'],np.float32,5126,'VEC2',34962))
        if s['col'] is not None: c=s['col']; a['COLOR_0']=add(np.hstack([c,np.ones((len(c),1))]) if c.shape[1]==3 else c,np.float32,5126,'VEC4',34962)
        prims.append(dict(attributes=a,indices=add(np.asarray(s['F'],np.uint32).ravel(),np.uint32,5125,'SCALAR',34963),material=k)); T+=len(s['F']); lo=np.minimum(lo,P.min(0)); hi=np.maximum(hi,P.max(0))
    pad(); js=dict(asset=dict(version='2.0',generator='mega-dungeon props'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name=id,mesh=0)],meshes=[dict(name=id,primitives=prims)],materials=mats,textures=[dict(source=i,sampler=0) for i in range(len(imgs))],samplers=[dict(magFilter=9729,minFilter=9987)],images=imgs,accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(buf))])
    j=json.dumps(js,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); f=os.path.join(OUT,id+'.glb'); open(f,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(buf))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(buf),b'BIN\0')+bytes(buf))
    info(id,(hi-lo).round(2).tolist(),note,origin,T); print(f'{id}: {T} tris, size {(hi-lo).round(2)}, {os.path.getsize(f)//1024} KB',flush=True)
def info(id,size,note,origin,tris):
    f=os.path.join(OUT,'props.json'); d=json.load(open(f)) if os.path.exists(f) else {}; d[id]=dict(size=size,note=note,origin=origin,tris=tris); open(f,'w').write('{\n'+',\n'.join(f' {json.dumps(k)}: {json.dumps(v)}' for k,v in sorted(d.items()))+'\n}\n')
def cloth_cols(n,wm,hm,wind=0.): c=np.zeros((n,3)); c[:,0]=wind; c[:,1]=wm/4; c[:,2]=hm/4; return c
def solid(id,build,H=.5,tex=512,name='solid'):
    """anything sculpted with the creature kit: build(c) adds parts to it. H = how big it counts for fine detail. returns a surface"""
    c=Creature(id,id,'prop',tex=tex); c.H=H; c.bone('root',None,(0,0,0),(0,.1,0)); build(c); c.build(); nx=(c.M[...,0].astype(np.float32)/255-.5)*2; ny=-(c.M[...,1].astype(np.float32)/255-.5)*2; n=np.dstack([nx,ny,np.sqrt(np.clip(1-nx*nx-ny*ny,.05,1))]); n/=np.linalg.norm(n,axis=2)[...,None]; ro=np.clip(1-.82*(c.M[...,2]/255.)**.9,.08,1)
    return surf(name,c.P,c.N,c.U,c.F,c.C[...,:3].copy(),b8(n*.5+.5),np.dstack([c.O[...,0],b8(ro),c.O[...,1]]))
def turn(s,R=None,t=(0,0,0),k=1.): 
    R=np.eye(3) if R is None else R; s=dict(s); s['P']=s['P']*k@R.T+A(t,float); s['N']=s['N']@R.T; return s
