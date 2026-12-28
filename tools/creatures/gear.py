"""Clothes, weapons and small things shared by the people of the dungeon. Everything old, used, repaired."""
from creatures.anim import *
def nrml(l): return np.clip(l/(l.mean()+1e-6),.45,1.7)
def rnd(p,f=14,s=0): return noise3(p*f+s)*.6+noise3(p*f*2.7+s+5)*.4
def leather(base_='#6b4a2e',dark='#2a1a0f',seed=0,patches=(),stitch=0.,hem=None,dirt='#2b2318',size=.30,gloss=.24):
    """patches=[(centre,(rx,ry),colour)]: sewn-on pieces with a line of stitches"""
    def f(p,n,k):
        t=photo(p,n,'leather_old',size); r=tint(t,mix(base_,dark,.35+.8*nz(p,7,seed)),.72); r=r*(1+.30*np.clip(k.cav,0,1)-.55*np.clip(-k.cav,0,1))[:,None]; g=np.full(len(p),gloss)+.10*nz(p,24,seed)
        for i,(c0,(a,b),co) in enumerate(patches):
            q=(p-A(c0)); u=unit(np.cross([0,1,0],unit(np.r_[c0[0],0,c0[2]]+1e-9))); x,y=q@u,q[:,1]; d=np.maximum(np.abs(x)/a,np.abs(y)/b)+.06*noise3(p*40+i); near=(np.linalg.norm(q,axis=1)<max(a,b)*1.9); m=near*step(1.03,.99,d); pc=tint(photo(p,n,('leather','cloth_sack','leather_old')[i%3],.16),co,.7); r=mix(r,pc,m); r=r*(1-.55*near*step(.05,.0,np.abs(d-1.02)))[:,None]
            along=np.where(np.abs(x)/a>np.abs(y)/b,y,x); st=near*step(.035,.015,np.abs(d-.90))*(np.sin(along*2*np.pi/.011)>.1); r=mix(r,'#b19c74',st*.85)
        r=mix(r,dirt,step(.05,.55,nz(p,6,seed+3)-.3*k.cav)*.55)
        if hem is not None: r=mix(r,dirt,step(hem+.16,hem,p[:,1])*.6)
        return r,np.clip(g,.05,.5)
    return f
def cloth(base_='#6a6250',dark='#2e281e',seed=0,tex='cloth_sack',size=.20,dirt='#2a2218',hem=None,stain=None,weave=.0016,hemh=.22,patches=()):
    def f(p,n,k):
        t=photo(p,n,tex,size); r=tint(t,mix(base_,dark,.30+.75*nz(p,6,seed)),.8); r=r*(1+.25*np.clip(k.cav,0,1)-.55*np.clip(-k.cav,0,1))[:,None]
        for i,(c0,(a,b),co) in enumerate(patches):
            q=(p-A(c0)); u=unit(np.cross([0,1,0],unit(np.r_[c0[0],0,c0[2]]+1e-9))); x,y=q@u,q[:,1]; d=np.maximum(np.abs(x)/a,np.abs(y)/b)+.06*noise3(p*40+i); near=(np.linalg.norm(q,axis=1)<max(a,b)*1.9); r=mix(r,tint(photo(p,n,'cloth_linen',.14),co,.7),near*step(1.03,.99,d)); along=np.where(np.abs(x)/a>np.abs(y)/b,y,x); r=mix(r,'#c0ae88',near*step(.035,.015,np.abs(d-.90))*(np.sin(along*2*np.pi/.011)>.1)*.8)
        r=mix(r,dirt,step(.0,.5,nz(p,5,seed+2)-.35*k.cav)*.55); r=mix(r,mix(base_,'#c8bda0',.45),step(.30,.55,nz(p,17,seed+6))*.25)
        if hem is not None: r=mix(r,dirt,step(hem+hemh,hem,p[:,1]+.04*nz(p,9,seed))*.75)
        if stain: r=mix(r,stain,step(.18,.42,nz(p,4.2,seed+11))*.6)
        return np.clip(r,0,1),.06+.03*nz(p,40,seed)
    return f
def iron(base_='#77736c',rust='#6a3c20',amt=.45,seed=0,pit=.5):
    def f(p,n,k):
        k.metal=.0; h=nrml(lum(photo(p,n,'steel',.22))); q=mix(col(base_)*.55,base_,.5+.8*nz(p*[1,3,1],26,seed))*h[:,None]; w=nz(p,15,seed+1)+.45*nz(p,60,seed)-.45*np.clip(k.cav,-1,1); m=step(.42-amt,.72-amt,w); r=mix(q,tint(photo(p,n,'iron_rust',.16),mix(rust,'#2e1a10',.5+.9*nz(p,30,seed+4)),.6),m); r=mix(r,'#a9a59b',step(.35,.9,k.cav)*(1-m)*.5); k.metal=(1-m)*.45; return r,.42*(1-m)+.13*m
    return f
def wood(base_='#6b4d30',dark='#24170d',axis=(0,1,0),seed=0): return lambda p,n,k:(c_wood(p,n,base_,dark,axis,seed)*(1-.4*np.clip(-k.cav,0,1))[:,None],.16)
def crease(p,f=7,seed=0,st=(1,.45,1)):
    """soft broad creases, about -.5..1"""
    q=p*A(st)*f; q=q+.35*np.stack([noise3(p*f*.5+seed+o) for o in(3,17,31)],1); a=noise3(q+seed*3.1); b=noise3(q*2.1+seed+9); return (1-2.2*np.sqrt(a*a+.02))*.75+(1-2.4*np.sqrt(b*b+.02))*.25-.25
def ropep(p,n,k): return tint(photo(p,n,'rope',.06),'#7d6a48',.5)*(1-.35*np.clip(-k.cav,0,1))[:,None],.08
def b_weave(p,h=.0006,f=620): return .0008*nz(p,60)
def blade(o,d,side,st,flat=False):
    """st=[(along, width to one edge, width to the other edge, thickness, bow)]: diamond section, closed at both ends"""
    d,side=unit(d),unit(side); side=unit(side-d*(side@d)); nn=np.cross(d,side); V,F=[],[]
    for x,a,b,t,*w in st: c=A(o)+d*x+side*(w[0] if w else 0); m=(b-a)*.12; V+=[c+side*a,c+side*(a*.35)+nn*t,c+side*(-b*.35)+nn*t,c-side*b,c-side*(b*.35)-nn*t,c+side*(a*.35)-nn*t]
    n=6; k=len(st)
    for i in range(k-1):
        for j in range(n): q=[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j]; F+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
    for e,fl in ((0,1),(k-1,0)): F+=[[e*n,e*n+j,e*n+j+1][::-1 if fl else 1] for j in range(1,n-1)]
    V,F=A(V),A(F); T=V[F]; vol=np.einsum('ij,ij->i',T[:,0]-V.mean(0),np.cross(T[:,1]-V.mean(0),T[:,2]-V.mean(0))).sum(); return Mesh().add('x',V,F if vol>0 else F[:,::-1],np.zeros((len(V),2)))
def ringm(o,ax,r,w,n=14,k=6,sx=1.,front=(0,0,1),wob=0.):
    ax=unit(ax); u=unit(np.cross(ax,front)); v=np.cross(ax,u); return tube('x',[A(o)+(u*math.cos(t)*sx+v*math.sin(t))*r*(1+wob*math.sin(3*t)) for t in np.linspace(0,2*np.pi,n+1)],w,k,cap=False)
def skirt(c,name,top,bottom,off=.02,flare=.25,paint=None,tris=700,slit=None,folds=.010,nf=9,sub=1,thick=.004,bump=None,seed=0,bones=None,squash=(1,1),grid=(30,6)):
    """the hanging part of a tunic, jerkin or loincloth: falls from the widest place at height top. bottom(theta)->height of the hem (theta 0 = front, + = its left). slit(theta,y)->True where there is no cloth"""
    X=c._hum['X'][np.unique(c._hum['F'])]; oz=c.h('hips')[2]; H=c.H/1.75; nT,nY=grid; T=np.linspace(-np.pi,np.pi,nT+1); b=X[(X[:,1]<top+.02)&(X[:,1]>top-.20*H)&(np.abs(X[:,0])<.26*H)]; th=np.arctan2(b[:,0],b[:,2]-oz); rr=np.hypot(b[:,0],b[:,2]-oz); bt=X[np.abs(X[:,1]-top)<.02*H]; bt=bt[np.abs(bt[:,0])<.26*H]; t2=np.arctan2(bt[:,0],bt[:,2]-oz); r2=np.hypot(bt[:,0],bt[:,2]-oz)
    g=lambda th,rr:(lambda R:(R+np.roll(R[:-1],1)[np.r_[0:nT,0]]+np.roll(R[:-1],-1)[np.r_[0:nT,0]])/3)(A([max([r for a,r in zip(th,rr) if abs((a-t+np.pi)%(2*np.pi)-np.pi)<.3] or [.1*H]) for t in T])); Rm,Rt=g(th,rr),g(t2,r2); bt_=A([bottom(t) for t in T]); V,F=[],[]
    for j in range(nY+1):
        v=j/nY; y=top+(bt_-top)*v; dn=(top-y)/H; w=np.clip(dn/.09,0,1); w=w*w*(3-2*w); r=Rt*(1-w)+Rm*w+off*H+flare*np.maximum(0,dn-.05)*H; r=r+folds*H*np.clip(dn/.12,0,1)*(np.sin(T*nf+seed+2.2*np.sin(T*2+seed))+.5*np.sin(T*nf*1.7+seed*2)); r[-1]=r[0]; V.append(np.stack([np.sin(T)*r*squash[0],y,oz+np.cos(T)*r*squash[1]],1))
    V=np.vstack(V); n=nT+1
    for j in range(nY):
        for i in range(nT):
            a,b_,c_,d=j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i; m=V[[a,b_,c_,d]].mean(0)
            if slit is not None and slit(math.atan2(m[0],m[2]-oz),m[1]): continue
            F+=[[a,c_,b_],[a,d,c_]]
    F=A(F); N=_vn(V,F); T2=np.vstack([V,V-N*thick]); m=len(V); e=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); key=lambda q:np.round(V[q]*1e4).astype(np.int64); k1=set(map(lambda q:(tuple(key(q[0])),tuple(key(q[1]))),e)); bd=A([q for q in e if (tuple(key(q[1])),tuple(key(q[0]))) not in k1]); hem=np.vstack([np.stack([bd[:,1],bd[:,0],bd[:,0]+m],1),np.stack([bd[:,1],bd[:,0]+m,bd[:,1]+m],1)]); FF=np.vstack([F,hem,F[:,::-1]+m]); N2=np.vstack([N,-N])
    if len(FF)>tris*1.3: q=np.round(T2*1e5).astype(np.int64); _,i0,iv=np.unique(q,axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); FF=iv[FF]; T2,N2=T2[i0],N2[i0]; FF=FF[(FF[:,0]!=FF[:,1])&(FF[:,1]!=FF[:,2])&(FF[:,0]!=FF[:,2])]; FF,_=reduce_mesh(T2,FF,N2,tris,kn=.1); m=len(T2)//2+1
    us=np.unique(FF); mp=np.full(len(T2)+1,-1); mp[us]=np.arange(len(us)); P=T2[us]; W=np.zeros((len(P),len(c.bones))); x=P[:,0]; dn=(top-P[:,1])/H; lg=np.clip((dn-.04)/.20,0,1)*.80; s=np.clip(.5+x/(.10*H),0,1); W[:,c.bi['thigh_l']]=lg*s; W[:,c.bi['thigh_r']]=lg*(1-s); W[:,c.bi['hips']]=1-lg
    c.parts.append(dict(name=name,V=P,F=mp[FF],N=N2[us],WW=W,paint=paint,bones=None,focus=(),dens=1.,bump=bump,crease=100,flesh=False,p=6,rigid=None,jaw=False,shade=1.))
def _vn(X,F):
    n=np.zeros_like(X,float); fn=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]])
    for k in range(3): np.add.at(n,F[:,k],fn)
    q=np.round(X*1e4).astype(np.int64); _,i=np.unique(q,axis=0,return_inverse=True); i=i.ravel(); s=np.zeros((i.max()+1,3)); np.add.at(s,i,n); n=s[i]; return n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)
def belt(c,y,off=.012,h=.016,tilt=.0,thick=.004,n=28,name='belt',paint=None,rope=False,wob=.0,centre=None,dress_=True):
    """a strap or rope round the body at height y"""
    P=[]; o=c.h('hips') if centre is None else A(centre); from_=c._hum['X'][np.unique(c._hum['F'])]; band=from_[(np.abs(from_[:,1]-y)<.03)&(np.abs(from_[:,0])<.3*c.H/1.75)]
    th=np.arctan2(band[:,0],band[:,2]-o[2]); rr=np.hypot(band[:,0],band[:,2]-o[2]); T=np.linspace(0,2*np.pi,n,endpoint=False); R=A([max([r for a,r in zip(th,rr) if abs((a-t+np.pi)%(2*np.pi)-np.pi)<.22] or [.1]) for t in T]); R=(R+np.roll(R,1)+np.roll(R,-1))/3+off; pts=np.stack([np.sin(T)*R,y+tilt*np.sin(T)+wob*np.sin(T*5),o[2]+np.cos(T)*R],1)
    if rope: M=tube('x',list(pts)+[pts[0]],h/2,6,cap=False)
    else:
        M=Mesh(); u=pts/np.linalg.norm(pts*[1,0,1],axis=1)[:,None]*[1,0,1]; V=[]; F=[]
        for p,q in zip(pts,u): V+=[p-[0,h/2,0]+q*0,p-[0,h/2,0]+q*thick,p+[0,h/2,0]+q*thick,p+[0,h/2,0]]
        for i in range(n):
            j=(i+1)%n
            for a in range(4): b=(a+1)%4; F+=[[i*4+a,j*4+a,j*4+b],[i*4+a,j*4+b,i*4+b]]
        M.add('x',A(V),A(F),np.zeros((len(V),2)))
    c.mesh(name,M,paint or leather('#4a3220','#170e08',3),bones=['hips','spine'],p=3); return pts
def wraps(c,limb,a,b,turns=5,r=.0045,w=.020,off=.004,name=None,paint=None,seed=0,n=9):
    """strips of rag wound round an arm or shin: an overlapping spiral band"""
    B=c.h(limb); d=c.t(limb)-B; L=np.linalg.norm(d); d/=L; x=unit(np.cross(d,[0,0,1])); y=np.cross(d,x); surf=c.pts['surf']; g=np.random.default_rng(seed); N=int(turns*n); V=[]; F=[]
    for i in range(N+1):
        u=i/N; ang=u*2*np.pi*turns; dv=x*math.cos(ang)+y*math.sin(ang); m=B+d*L*(a+(b-a)*u)
        for e in (-1,1):
            q=m+d*e*w*.62; s=surf(q+dv*.05); rr=max(.012,(s-q)@dv)+off+(.0030 if e>0 else .0)+.0012*g.normal(); V+=[q+dv*rr]
        for e in (1,-1): q=m+d*e*w*.55; s=surf(q+dv*.05); V+=[q+dv*(max(.012,(s-q)@dv)-.004)]
    for i in range(N):
        for a_ in range(4): b_=(a_+1)%4; F+=[[i*4+a_,(i+1)*4+a_,(i+1)*4+b_],[i*4+a_,(i+1)*4+b_,i*4+b_]]
    V,F=A(V),A(F); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); mid=V[F].mean(1); ax=B+d*((mid-B)@d)[:,None]; out=((mid-ax)*fn).sum(1)[::8].sum(); F=F if out>0 else F[:,::-1]
    c.mesh(name or 'wrap_'+limb,Mesh().add('x',V,F,np.zeros((len(V),2))),paint or cloth('#7a6f58','#352c20',seed),bones=[limb],rigid=limb,bump=b_weave)
def pouch(c,o,out=(1,0,0),s=.05,bone='hips',paint=None,name='pouch'):
    o=A(o,float); z=unit(out); f=lambda p:(lambda q:smin(smin(ell(q,(0,-.75*s,.32*s),(.62*s,.62*s,.42*s)),ell(q,(0,-.12*s,.25*s),(.30*s,.16*s,.22*s)),.25*s),ell(q,(0,.08*s,.25*s),(.44*s,.10*s,.32*s)),.10*s)+.0022*noise3(p*60))(np.stack([(p-o)@unit(np.cross([0,1,0],z)),p[:,1]-o[1],(p-o)@z],1))
    c.part(name,f,o-1.6*s,o+1.6*s,s*.11,420,paint or leather('#5c4028','#20140b',5),rigid=bone,flesh=False,bump=lambda p:.0012*nz(p,60)); c.mesh(name+'_tie',ringm(o+z*s*.25-A([0,.01*s,0]),(0,1,0),.33*s,.055*s,12,5),ropep,rigid=bone)
def tuft(c,pts,dirs,L,w,colf,row=1,seed=0,curl=.35,nrm=None,seg=3,wd=None):
    """hair or fur: one bent card per point. colf(p)->rgb. dirs = where the hair grows"""
    from creatures.glb import cards
    g=np.random.default_rng(seed); n=len(pts); pts=A(pts,float); dirs=dirs/np.linalg.norm(dirs,axis=1)[:,None]; L=np.broadcast_to(L,(n,)); w=np.broadcast_to(w,(n,)); N=nrm if nrm is not None else c.pts['N'](pts); W0=None
    if wd is None:
        from scipy.spatial import cKDTree; bv=np.unique(c._hum['F']); tr=cKDTree(c._hum['X'][bv]); wd=c._hum['W'][bv[tr.query(pts)[1]]]
    if wd.shape[1]<len(c.bones): wd=np.pad(wd,((0,0),(0,len(c.bones)-wd.shape[1])))
    s=np.cross(dirs,N); s/=np.linalg.norm(s,axis=1)[:,None]+1e-9; a=g.normal(0,.35,n); s=s*np.cos(a)[:,None]+N*np.sin(a)[:,None]; P,U,F,NN,C=[],[],[],[],[]; cl=colf(pts); cl=cl*(1+.18*g.normal(size=n))[:,None]; q=g.integers(0,4,n); fl=g.random(n)<.5
    for i in range(seg+1):
        t=i/seg; m=pts+dirs*(L*t)[:,None]+(-N*(curl*L*t*t)[:,None])+A([0,-1,0])*(curl*.5*L*t*t)[:,None]-dirs*(.12*L)[:,None]*(i==0); ww=w*(1-.12*t)
        for e in (-1,1): P.append(m+s*(ww*.5*e)[:,None]); x=np.where(fl,e,-e); U.append(np.stack([(q+.5+.48*x)/4,np.full(n,(row+.01+.98*t)/2)],1)); NN.append(N); C.append(cl*(.62+.42*t))
    for i in range(seg): a0,a1,b0,b1=[np.arange(n)+n*(2*i+j) for j in range(4)]; F+=[np.stack([a0,a1,b1],1),np.stack([a0,b1,b0],1)]
    cards(c,np.vstack(P),np.vstack(NN),np.vstack(U),np.vstack(F),np.vstack(C),np.tile(wd,(2*seg+2,1)))
