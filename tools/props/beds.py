"""Goblin beds, bedrolls, rags, sacks, clothes, robe, cobwebs. python3 tools/props/beds.py [id ...]"""
from cloths import *
from pl import _vn
from creatures.gear import wood,leather,iron,ropep
from scipy.interpolate import griddata
class HF:
    """height field: collision for cloth that lies on something, and the something itself as a mesh"""
    def __init__(s,lo,hi,res,f): s.lo,s.hi,s.r=lo,hi,res; s.x=np.arange(lo[0],hi[0]+res/2,res); s.z=np.arange(lo[1],hi[1]+res/2,res); X,Z=np.meshgrid(s.x,s.z); s.X,s.Z=X,Z; s.H=f(X,Z)
    def at(s,x,z):
        i=(np.ravel(x)-s.lo[0])/s.r; j=(np.ravel(z)-s.lo[1])/s.r; H=s.H; i=np.clip(i,0,H.shape[1]-1.001); j=np.clip(j,0,H.shape[0]-1.001); a=i.astype(int); b=j.astype(int); f,g=i-a,j-b
        return (H[b,a]*(1-f)+H[b,a+1]*f)*(1-g)+(H[b+1,a]*(1-f)+H[b+1,a+1]*f)*g
    def sdf(s,p): return (p[:,1]-s.at(p[:,0],p[:,2]))*.85
    def over(s,X,extra=.006):
        """new field that also has the points X (a cloth) on top of it"""
        q=HF.__new__(HF); q.__dict__.update(s.__dict__); q.H=s.H.copy(); i=np.clip(np.round((X[:,0]-s.lo[0])/s.r).astype(int),0,len(s.x)-1); j=np.clip(np.round((X[:,2]-s.lo[1])/s.r).astype(int),0,len(s.z)-1); h=np.full(s.H.shape,-9.,np.float32); np.maximum.at(h,(j,i),X[:,1]+extra); h=np.where(h<0,cv2.dilate(h,np.ones((3,3))),h); q.H=np.maximum(s.H,h); return q
def strokes(S,n,ang,length,width,cols,seed=0,H=None,bend=.25,ss=2,sort=None):
    """a picture made of many short strands. ang(x,y)->angle, cols(x,y,g)->rgb; x,y 0..1. returns colour, height 0..1"""
    H=H or S; g=np.random.default_rng(seed); W,h=S*ss,H*ss; im=np.zeros((h,W,3),np.float32); ht=np.zeros((h,W),np.float32); xy=g.random((n,2)); a=ang(xy[:,0],xy[:,1])+g.normal(0,.16,n); L=length*g.uniform(.6,1.4,n)*W; B=g.normal(0,bend,n); C=cols(xy[:,0],xy[:,1],g); w=np.maximum(1,np.round(width*W*g.uniform(.6,1.4,n))).astype(int); z=np.arange(n)/n
    for i in range(n):
        p=A([xy[i,0]*W,xy[i,1]*h]); t=np.linspace(0,1,5); d=a[i]+B[i]*t; q=p+np.cumsum(np.stack([np.cos(d),np.sin(d)],1)*L[i]/5,0); q=np.vstack([p,q]).astype(np.int32)
        for off in ((0,0),(W,0),(-W,0),(0,h),(0,-h)) if (q.min()<0 or q[:,0].max()>=W or q[:,1].max()>=h) else ((0,0),): r=(q+off).reshape(-1,1,2); cv2.polylines(im,[r],False,tuple(float(x) for x in C[i]),int(w[i])); cv2.polylines(ht,[r],False,float(.25+.75*z[i]),int(w[i]))
        q2=q[:3].reshape(-1,1,2); cv2.polylines(im,[q2],False,tuple(float(x) for x in C[i]*.62),max(1,int(w[i])))
    return cv2.resize(im,(S,H),interpolation=cv2.INTER_AREA).astype(float),cv2.resize(ht,(S,H),interpolation=cv2.INTER_AREA).astype(float)
STRAW=[A(c)/255*.80 for c in ((122,106,74),(100,84,56),(142,126,90),(82,66,44),(112,102,76),(64,52,36))]
def straw_cols(x,y,g,dark=1.): k=g.integers(0,6,len(x)); return A(STRAW)[k]*g.uniform(.65,1.15,(len(x),1))*dark
@lru_cache(4)
def straw_tex(S=768,seed=1,dark=.66):
    """tile of dry grass, 0.5 m"""
    im,h=strokes(S,5200,lambda x,y:np.random.default_rng(seed+9).uniform(0,2*np.pi,len(x)),.16,.0042,lambda x,y,g:straw_cols(x,y,g,dark),seed); lo=cv2.GaussianBlur(np.tile(h,(3,3)),(0,0),7)[S:2*S,S:2*S]; cav=np.clip((h-lo)*2+.75,0.12,1.1); im=im*cav[...,None]; n=nmap(h*.006,(.5/S,.5/S),.8); o=np.dstack([np.clip(.25+.75*cav,0,1),np.full(h.shape,.9),np.zeros(h.shape)]); return b8(im),b8(n*.5+.5),b8(o)
@lru_cache(4)
def tuft_tex(seed=3,S=256,dark=.95):
    """alpha: 2 x 2 loose tufts of dry grass, root in the middle of the lower edge"""
    ss=4; W=S*2*ss; im=np.zeros((W,W,3),np.float32); al=np.zeros((W,W),np.uint8); g=np.random.default_rng(seed); c=S*ss
    for q in range(4):
        ox,oy=(q%2)*c,(q//2)*c; n=(26,34,20,40)[q]
        for i in range(n):
            a=g.uniform(-1.15,1.15) if q<2 else g.normal(0,.5); L=c*g.uniform(.45,.94); t=np.linspace(0,1,9); d=a+g.normal(0,.5)*t**2; p=np.stack([c*(.5+g.normal(0,.09))+np.cumsum(np.sin(d))*L/9,c*.985-np.cumsum(np.cos(d))*L/9],1); p=np.clip(p,8,c-8)+[ox,oy]; col_=straw_cols(np.zeros(1),0,g,dark)[0]; r=p.astype(np.int32).reshape(-1,1,2); wd=int(g.integers(3,8)); cv2.polylines(im,[r],False,tuple(map(float,col_)),wd); cv2.polylines(al,[r],False,255,wd)
    m=(al>0).astype(np.float32); b=cv2.GaussianBlur(im*m[...,None],(0,0),16)/(cv2.GaussianBlur(m,(0,0),16)[...,None]+1e-3); im=np.where(m[...,None]>0,im,b); f=lambda x:cv2.resize(x,(S*2,S*2),interpolation=cv2.INTER_AREA); return b8(np.dstack([f(im),np.clip(f(m)*1.6,0,1)]))
def tufts(pts,nrm,size,seed=0,lay=.7):
    """cards of loose dry grass at pts, leaning outwards along nrm (flat)"""
    g=np.random.default_rng(seed); P,N,U,F,C=[],[],[],[],[]
    for p,n in zip(pts,nrm):
        s=size*g.uniform(.7,1.3); th=lay+g.normal(0,.18); d=unit(A([n[0],0,n[2]])+g.normal(0,.25,3)*[1,0,1]); up=d*math.sin(th)+A([0,math.cos(th),0]); sd=unit(np.cross(up,A([0,1.,0])))*(1 if g.random()<.5 else -1); q=g.integers(0,4); u0,v0=(q%2)*.5,(q//2)*.5; a=A(p)-sd*s/2; b=A(p)+sd*s/2; mid=up*s*.55; tip=up*s+A([0,-s*.25*th,0])
        o=len(P); P+=[a,b,a+mid,b+mid,a+tip,b+tip]; N+=[unit(A([0,1.,0])+d*.4)]*6; U+=[[u0,v0+.5],[u0+.5,v0+.5],[u0,v0+.25],[u0+.5,v0+.25],[u0,v0],[u0+.5,v0]]; F+=[[o,o+1,o+3],[o,o+3,o+2],[o+2,o+3,o+5],[o+2,o+5,o+4]]; C+=[[.6,0,g.random()]]*2+[[1,0,.5]]*4
    P=A(P); P[:,1]=np.maximum(P[:,1],.004); return surf('still_straw',P,A(N),A(U),A(F),tuft_tex(),alpha=True,col=A(C))
def hf_mesh(hf,tris,tex=None,tile=.5,cut=.006,name='solid'):
    ny,nx=hf.H.shape; X=np.dstack([hf.X,hf.H,hf.Z]); gx=np.gradient(hf.H,hf.r,axis=1); gz=np.gradient(hf.H,hf.r,axis=0); N=np.dstack([-gx,np.ones_like(gx),-gz]); N/=np.linalg.norm(N,axis=2)[...,None]; P,Nn,UV,F,_=clip_grid(X,N,hf.X/tile,hf.Z/tile,hf.H-cut); P[:,1]=np.where(P[:,1]<cut*1.2,-.004,P[:,1]); F,_=reduce_mesh(P,F,Nn,tris); u,i=np.unique(F,return_inverse=True); P,Nn,UV,F=P[u],Nn[u],UV[u],i.reshape(-1,3); t=tex or straw_tex(); return surf(name,P,Nn,UV,F,*t)
# --------------------------------------------------------------------------------------------- hide
def hide_shape(wm,hm,seed):
    """outline of a skinned animal: neck at the top, four legs, a bit of tail"""
    g=np.random.default_rng(seed); j=lambda s:g.normal(0,s); L=[((-.02+j(.02),.06),.30),((-.36,.10+j(.03)),.10),((.36,.13+j(.03)),.10),((-.40,.92+j(.02)),.11),((.40,.90+j(.02)),.11),((j(.03),1.01),.06)]
    def D(u,v):
        x=(u/wm-.5)*2; y=v/hm; q=np.stack([x*wm/2,y*hm,np.zeros_like(x)],-1).reshape(-1,3); sc=wm/2; d=-chain(q,[(0,.10*hm,0),(0,.30*hm,0),(0,.60*hm,0),(0,.86*hm,0)],[.40*sc,.70*sc,.74*sc,.62*sc],.05).reshape(np.shape(u))
        for (a,b),r in L: e=-(np.hypot((x-a*2)*sc,(y-b)*hm)-r*sc*1.15); s=-chain(q,[(a*2*sc,b*hm,0),(a*sc*.8,(b*.75+.125)*hm,0)],[r*sc,r*sc*1.7],.03).reshape(np.shape(u)); d=np.maximum(d,s)
        return d+.022*n2(u,v,5,seed+2)+.012*n2(u,v,17,seed+3)
    return D
def fur(S,wm,hm,D,kind,seed):
    """fur seen from above: colour, height. strands run away from the backbone and to the tail"""
    pal=dict(goat=((176,164,140),(58,46,38),(122,100,74)),deer=((116,78,46),(70,44,27),(176,146,104)),boar=((66,54,44),(34,28,24),(104,86,64)))[kind]; pal=[A(c)/255 for c in pal]
    def pat(x,y):
        u,v=x*wm,y*hm; a=n2(u,v,4.2,seed+4); sp=np.abs(x-.5)*2; 
        if kind=='goat': t=step(-.02,.07,a+.10-.5*np.exp(-(sp/.25)**2)*.4); c=pal[1][None]*(1-t[:,None])+pal[0][None]*t[:,None]; c=c*(1-.25*step(.1,.3,n2(u,v,9,seed+5)))[:,None]
        elif kind=='deer': t=np.exp(-(sp/.16)**2)*.8; c=pal[0][None]*(1-t[:,None])+pal[1][None]*t[:,None]; q=step(.72,1.02,sp+.5*a); c=c*(1-q[:,None])+pal[2][None]*q[:,None]; f1,_,i=worley(np.stack([u*15,v*15,np.full(len(u),seed+.5)],1)); s=(f1<.24)*(i>.35)*(sp<.7)*(sp>.14); c=np.where(s[:,None],pal[2]*1.05,c)
        else: t=np.clip(.35+1.5*a+.5*np.exp(-(sp/.2)**2),0,1); c=pal[0][None]*(1-t[:,None])+pal[1][None]*t[:,None]; q=step(.2,.45,n2(u,v,7,seed+6)); c=c*(1-.5*q[:,None])+pal[2][None]*.5*q[:,None]
        return c
    def cols(x,y,g): return pat(x,y)*g.uniform(.62,1.25,(len(x),1))*(1-.28*step(.0,.4,n2(x*wm,y*hm,6,seed+8)))[:,None]
    def ang(x,y): u,v=x*wm,y*hm; s=np.sign(x-.5); w=np.abs(x-.5)*2; return np.pi/2-s*np.clip(w*2.2,0,1)*1.05+.55*n2(u,v,6,seed+7)+.35*n2(u,v,16,seed+17)
    im,h=strokes(S,62000,ang,.026/wm,.0009/wm,cols,seed,ss=2,bend=.35); return im,h,pat,ang
def hide_surface(hf,kind,seed,wm=.86,hm=1.36,yaw=0.,c0=(0,0),tris=1500,box=None):
    D=hide_shape(wm,hm,seed); R=ry(math.radians(yaw))
    def place(u,v): p=np.stack([(u-wm/2)*.94,np.zeros(len(u)),(v-hm/2)*.94],1)@R.T; x,z=p[:,0]+c0[0],p[:,2]+c0[1]; return np.stack([x,hf.at(x,z)+.05+.02*np.sin(u*9+seed)*np.cos(v*8),z],1)
    c=Cloth(wm,hm,.022,D,place,seed); bx=box or ((hf.lo[0],-.06,hf.lo[1]),(hf.hi[0],.5,hf.hi[1])); c.run(2.6,hf.sdf,bx,bend=4e-6,damp=.99,mu=.75,thick=.008,selfd=.6); c.V[:]=0; c.run(.5,hf.sdf,bx,bend=4e-6,damp=.96,mu=.9,thick=.008,selfd=.6); c.surface(2,tris)
    S=1024; fs=.095; h_=int(round(S*(1-fs))); im,ht,pat,ang=fur(S,wm,hm,D,kind,seed); im=cv2.resize(im,(S,h_),interpolation=cv2.INTER_AREA); ht=cv2.resize(ht,(S,h_),interpolation=cv2.INTER_AREA); u,v=grid_uv(S,wm,hm,h_); R_=lambda q:cv2.resize(np.asarray(q,np.float32),(S,h_)); f=c.f; P,N=f['X'][::2,::2].reshape(-1,3),f['N'][::2,::2].reshape(-1,3); ao=np.clip(R_(cv2.GaussianBlur(occl(P,N,c.P[c.F],.25,48,.006).reshape(f['U'][::2,::2].shape),(0,0),.8)),0,1); curv=np.clip(R_(f['curv'])*2,-1,1); d=D(u,v)
    lo=cv2.GaussianBlur(ht,(0,0),5); C=im*np.clip(.72+(ht-lo)*1.7,.3,1.25)[...,None]*(.62+.38*ao)[...,None]; bald=np.clip((n2(u,v,3.5,seed+11)-.17)*7,0,1)*np.clip(.6+n2(u,v,20,seed+12)*2,0,1); C=mx(C,A([.30,.215,.145])*(1+.2*n2(u,v,40,seed+13))[...,None],bald*.75)             # skin shows where it is worn through
    C=mx(C,A([.13,.10,.07]),np.clip(.32*n2(u,v,5,seed+14)*2+.5*np.exp(-np.clip(d,0,1)/.03)+np.clip(-curv,0,1)*.4,0,1)*.6); hh=ht*.0022*(1-bald*.7)+.0025*creases(u,v,8,seed)
    g=np.random.default_rng(seed); T=S-h_; ew=np.mean(pat(A([.05,.95,.1,.9]),A([.3,.5,.7,.9])),0); K=3; al=np.zeros((T*K,S*K),np.uint8); fi=np.zeros((T*K,S*K),np.float32)      # tufts of hair along the edge instead of threads
    for i in range(1000): x=g.random()*S*K; L=T*K*g.uniform(.15,.95)*(.6+.4*math.sin(x*.02)**2); t=np.linspace(0,1,6); px=x+g.normal(0,.28)*T*K*t**1.6+(-.25)*T*K*t; r=np.stack([px,L*t],1).astype(np.int32).reshape(-1,1,2); w=int(g.integers(3,6)); cv2.polylines(fi,[r],False,float(g.uniform(.5,1.2)),w); cv2.polylines(al,[r],False,255,w)
    ds=lambda q:cv2.resize(q.astype(np.float32),(S,T),interpolation=cv2.INTER_AREA); a_=ds((al>0)*1.); fi=ds(fi)/np.maximum(a_,.05); fr=ew[None,None]*fi[...,None]*.55; n=nmap(hh,(wm/S,hm/h_),1.); C_=b8(np.vstack([C,fr])); M_=b8(np.vstack([n*.5+.5,np.broadcast_to(A([.5,.5,1.]),(T,S,3))])); O_=b8(np.vstack([np.dstack([.25+.75*ao*np.clip(.7+(ht-lo),0,1),np.full(ao.shape,.88),np.ones(ao.shape)]),np.dstack([np.full((T,S),.8),np.full((T,S),.9),np.clip(a_*1.5,0,1)])]))
    U=np.stack([c.UV[:,0]/wm,c.UV[:,1]/hm*(1-fs)],1); q=fringe(c.P,c.N,c.UV,c.F,.026,.55,seed,strip=(0,1-fs+.002,1,1),span=.55); q[0][:,1]=np.maximum(q[0][:,1],.004); P2,N2,U2,F2=np.vstack([c.P,q[0]]),np.vstack([c.N,q[1]]),np.vstack([U,q[2]]),np.vstack([c.F,q[3]+len(c.P)]); return surf('cloth_hide',P2,N2,U2,F2,C_,M_,O_,cloth_cols(len(P2),0,0)),c
def rag_on(hf,dye,seed,wm,hm,yaw,c0,tris=900,mat='cloth_wool',S=512,squash=.72,edges=.02,moth=(10,3),lift=.10,fade=.5,ruck=1.,dirt=.65):
    """a rag or blanket thrown on something, rucked up"""
    def D(u,v): return np.minimum(np.minimum(u,wm-u),np.minimum(v,hm-v))+edges*(1.1*n2(u,v,4,seed)+.7*n2(u,v,15,seed+1))-edges*.3
    R=ry(math.radians(yaw)); ph=seed*1.7
    def place(u,v): x_=(u-wm/2)*squash; z_=(v-hm/2)*.95; w=.045*np.sin(u*2*math.pi/.16+ph+2.5*v)*ruck+.02*np.sin(v*31+u*9); p=np.stack([x_,np.zeros(len(u)),z_],1)@R.T; x,z=p[:,0]+c0[0],p[:,2]+c0[1]; return np.stack([x,hf.at(x,z)+lift+w,z],1)
    c=Cloth(wm,hm,.020,D,place,seed); bx=((hf.lo[0],-.06,hf.lo[1]),(hf.hi[0],.7,hf.hi[1])); c.run(2.4,hf.sdf,bx,bend=1.2e-5,damp=.992,mu=.85,thick=.008); c.V[:]=0; c.run(.5,hf.sdf,bx,bend=1.2e-5,damp=.96,mu=.9,thick=.008); c.surface(2,tris); f=c.f; fs=.095; h=int(round(S*(1-fs))); u,v=grid_uv(S,wm,hm,h); R_=lambda q:cv2.resize(np.asarray(q,np.float32),(S,h)); P,N=f['X'][::2,::2].reshape(-1,3),f['N'][::2,::2].reshape(-1,3); T=c.P[c.F]; ao=np.clip(R_(cv2.GaussianBlur(np.maximum(occl(P,N,T,.2,48,.006),occl(P,-N,T,.2,48,.006)*.8).reshape(f['U'][::2,::2].shape),(0,0),.8)),0,1); curv=np.clip(R_(f['curv'])*2.2,-1,1); d=D(u,v)
    C=old_cloth(u,v,dye,seed,fade,dirt,curv,ao,None,np.clip(d,0,1),2,wm=wm,hm=hm); hb=bump_small(u,v,seed+3,9,.004); H=holes(u,v,moth[0],seed,wm,hm,(.003,.012),moth[1]); C_,M_,O_=pack_cloth(C,hb,(wm/S,hm/h),.25+.75*ao,np.full(u.shape,.95),(H>0)*1.,fs,None,seed,S); U=np.stack([c.UV[:,0]/wm,c.UV[:,1]/hm*(1-fs)],1); q=fringe(c.P,c.N,c.UV,c.F,.028,.4,seed,strip=(0,1-fs+.002,1,1)); q[0][:,1]=np.maximum(q[0][:,1],.004)
    return surf(mat,np.vstack([c.P,q[0]]),np.vstack([c.N,q[1]]),np.vstack([U,q[2]]),np.vstack([c.F,q[3]+len(c.P)]),C_,M_,O_,np.vstack([cloth_cols(len(c.P),wm,hm/(1-fs)),cloth_cols(len(q[0]),0,0)])),c
def bed(id,seed,kind,dye,note,curl=.3,rag=(.70,.62),ragpos=(.08,.36),ragyaw=28,yaw=6):
    g=np.random.default_rng(seed)
    def H(X,Z):
        a=np.arctan2(Z/.68,X/.40); r=np.hypot(X/.40,Z/.68); out=1+.10*np.sin(3*a+seed)+.07*np.sin(5*a+seed*2)+.05*np.sin(9*a+seed*3); q=r/out; b=.115*np.clip(1-q**3.2,0,1)**.7; rim=.060*np.exp(-((q-.74)/.17)**2)*(.75+.5*np.sin(2*a+seed)); body=np.zeros_like(X)                 # curled-up sleeper pressed this in
        P=spline([(.02,-.40,0),(curl*.35,-.18,0),(curl*.30,.08,0),(-.06,.26,0),(.06,.44,0)],20)[:,:2]; d=np.min(np.hypot(X[...,None]-P[:,0],Z[...,None]-P[:,1]),-1); body=-.055*np.exp(-(d/.13)**2); head=.055*np.exp(-(((X-.02)/.17)**2+((Z+.52)/.09)**2)); h=b+(rim+body+head)*np.clip(1-q**5,0,1)+.012*n2(X,Z,9,seed)*np.clip(1-q,0,1)**.3+.005*n2(X,Z,28,seed+1)*(q<1); return np.where(q<1.02,np.maximum(h,0),0)
    hf=HF((-.62,-.92),(.62,.92),.02,H); mound=hf_mesh(hf,900,name='straw'); hs,hc=hide_surface(hf,kind,seed,yaw=yaw); h2=hf.over(hc.f['X'][::1].reshape(-1,3)[hc.D(hc.f['U'].ravel(),hc.f['V'].ravel())>0],.004); rs,rc=rag_on(h2,dye,seed+40,rag[0],rag[1],ragyaw,ragpos,squash=.62,edges=.035,dirt=.85,ruck=1.3,tris=1000)
    n_=30; a=np.linspace(0,2*np.pi,n_,endpoint=False)+g.normal(0,.10,n_); out=1+.10*np.sin(3*a+seed)+.07*np.sin(5*a+seed*2)+.05*np.sin(9*a+seed*3); k=out*g.uniform(.84,.98,n_); p=np.stack([.40*k*np.cos(a),np.zeros(n_),.68*k*np.sin(a)],1); p[:,1]=hf.at(p[:,0],p[:,2]); n=np.stack([np.cos(a),0*a,np.sin(a)],1); tf=tufts(p,n,.17,seed,1.18); save(id,[mound,hs,rs,tf],note)
def bed_a(): bed('bed_a',11,'deer','mustard','goblin bed: deer hide and a mustard rag on dry grass')
def bed_b(): bed('bed_b',24,'goat','walnut','goblin bed: spotted goat hide and a brown rag',curl=-.3,rag=(.66,.60),ragpos=(-.05,.40),ragyaw=-42,yaw=-9)
def bed_c(): bed('bed_c',37,'boar',(.40,.245,.215),'goblin bed: dark boar hide and an old rose rag',curl=.45,rag=(.72,.55),ragpos=(-.06,.30),ragyaw=65,yaw=14)
# --------------------------------------------------------------------------------------------- rags
RC=dict(madder=(172,64,50),mustard=(196,152,70),woad=(82,108,140),linen=(212,198,164),green=(104,116,74),rose=(184,122,108)); RC={k:A(v)/255 for k,v in RC.items()}
def rag(id,seed,dye,L,w,L2,note,w2=None,stripe=False):
    """one or two strips from one knot: gathered at the top, they open to their full width, soft S-curve, torn and tapered ends"""
    g=np.random.default_rng(seed); w2=w*g.uniform(.72,.92) if w2 is None else w2; gap=.03; wm=w+w2+gap; hm=L+.02; s=max(.0095,min(.013,w/6)); g_=g.uniform([.3,.3,.35],[.8,.9,.65])
    def D(u,v):
        e=.006*n2(u,v,8,seed)+.0045*n2(u,v,40,seed+1); tp=lambda x,l,ww:np.clip((v-(l-ww*1.5))/(ww*1.5),0,1)**1.5*ww*.34; q1=np.minimum(u,w-u)-tp(u,L,w); q2=np.minimum(u-w-gap,wm-u)-tp(u,L2,w2); l1=L-g_[0]*np.abs(u-w*.35); l2=L2-g_[1]*np.abs(u-w-gap-w2*.6); d=np.maximum(np.minimum(q1,l1-v),np.minimum(q2,l2-v))+e
        d=np.minimum(d,slit(u,v,(w*g_[2],L+.01),(w*(g_[2]+.06),L*.70),.010)+e)
        if w>.15: d=np.minimum(d,slit(u,v,(w*.82,L+.01),(w*.76,L*.45),.020)+e); d=np.minimum(d,np.hypot(u-w*1.02,v-L*1.02)-w*.42+e*2)
        return d
    tw=g.uniform(.15,.5)*g.choice([-1,1]); wn=unit(A([g.choice([-1,1])*g.uniform(.6,1.),0,g.uniform(.1,.4)])); ph=g.uniform(0,6.3)
    def place(u,v):
        a=u<w+gap/2; c=np.where(a,(u-w/2),(u-w-gap-w2/2)); t=v/L; op=.04+w*.42; sq=np.clip(.030/w+v/op,0,1)*(.96 if w<.15 else .90); th=np.where(a,.15+tw*t,-.35-tw*.8*t); x=c*sq*np.cos(th)+np.where(a,-.010,.012)*np.clip(v/.1,0,1); z=c*sq*np.sin(th)+(.012 if w>.15 else .004)*np.sin(c*2*math.pi/(w*.38)+ph)*np.clip(1.1-v/(op*2.4),.25,1)+np.where(a,.004,.009); sw=np.where(a,.10,.24)*v+.035*np.sin(t*5.2+ph)*t+np.where(a,-.02,.05)*np.clip(v/.15,0,1); return np.stack([x+wn[0]*sw,-v*.965-.008,z+wn[2]*sw],1)
    c=Cloth(wm,hm,s,D,place,seed); c.pin|=c.v<s*1.5; c.run(.26,None,bend=2e-7,damp=.988,sub=24,wind=(wn[0]*2.2,0,wn[2]*2.2),selfd=.5); c.surface(1,230 if w<.15 else 420)
    S=256 if w<.15 else 512; fs=.12; h=int(round(S*(1-fs))); u,v=grid_uv(S,wm,hm,h); R_=lambda q:cv2.resize(np.asarray(q,np.float32),(S,h)); curv=np.clip(R_(c.f['curv'])*1.4,-1,1); C=old_cloth(u,v,RC[dye],seed,.45,.42,curv,None,None,np.clip(c.D(u,v),0,1)*2.5,1,wm=wm*4,hm=hm,streak=.8,bleach=(.80,.74,.62)); l_=C.mean((0,1)); C=mx(C,np.clip(l_*1.18+.05,0,1),np.clip(v/hm-.4,0,1)*.45); C=C*(1-.35*np.clip(1-v/.05,0,1))[...,None]
    if stripe:
        for x0,ww,cc in ((.30,.022,(.40,.45,.52)),(.45,.006,(.52,.30,.24)),(.62,.022,(.40,.45,.52))): k=np.clip((ww/2-np.abs(u-w*x0))/.0015,0,1)*np.clip(.62+1.3*n2(u,v,14,seed+60),0,1)*.75; C=mx(C,A(cc)*(.9+.2*n2(u,v,60,seed+61))[...,None],k)
    C_,M_,O_=pack_cloth(C,bump_small(u,v,seed,22,.0014),(wm/S,hm/h),np.clip(.6+v/.08,0,1),np.full(u.shape,.95),np.ones(u.shape),fs,None,seed,S,fr_dens=.55); U=np.stack([c.UV[:,0]/wm,c.UV[:,1]/hm*(1-fs)],1); q=fringe(c.P,c.N,c.UV,c.F,.020,.6,seed,skip=lambda p,uv:uv[1]<.05 or g.random()<.35,strip=(0,1-fs+.004,1,1),span=.16 if S==256 else .30,step=.018)
    # the knot: a flat band that goes round twice and through itself
    r=.0085+min(w,.11)*.055; t=np.linspace(0,1,15); a=t*2*math.pi*1.6; path=np.stack([r*1.25*np.cos(a),r*.75*np.sin(a*1.02)+.004*np.sin(a*2.6),r*.62*np.sin(a*1.6+.6)+.004],1); k=tube('x',path,np.interp(t,[0,.15,.85,1],[.4,1,1,.4])*r*.80,5,flat=.62)+tube('x',[(-r*.9,r*.5,-r*.2),(-r*.3,0,r*.9),(r*.4,-r*.5,r*.8),(r*.8,-r*1.2,r*.2)],[r*.35,r*.62,r*.62,r*.4],5); kv,kf,_=k.parts['x']; kn=_vn(kv,kf); ku=np.stack([(.15+.7*(kv[:,0]-kv[:,0].min())/np.ptp(kv[:,0]))*w/wm,.02+.10*(kv[:,1]-kv[:,1].min())/np.ptp(kv[:,1])],1); mpu=(wm,hm/(1-fs))
    P=np.vstack([c.P,kv,q[0]]); N=np.vstack([c.N,kn,q[1]]); U=np.vstack([U,ku,q[2]]); F=np.vstack([c.F,kf+len(c.P),q[3]+len(c.P)+len(kv)]); col=np.vstack([cloth_cols(len(c.P),*mpu),cloth_cols(len(kv),*mpu),cloth_cols(len(q[0]),0,0)]); col[:,0]=np.clip(-P[:,1]-.02,0,1)**.8*.95; col[len(c.P):len(c.P)+len(kv),0]=0; save(id,[surf('cloth_linen',P,N,U,F,C_,M_,O_,col)],note,'the knot; hangs down, moves in the wind')
RAGS=[('rag_a',3,'madder',.70,.082,.38),('rag_b',8,'mustard',.52,.070,.40),('rag_c',14,'woad',.92,.088,.30),('rag_d',21,'linen',.62,.098,.34),('rag_e',29,'green',.40,.066,.28),('rag_f',35,'rose',.58,.072,.50),('rag_g',44,'linen',.52,.26,.16),('rag_h',52,'woad',.56,.24,.20)]
def rags():
    for i,s,d,L,w,l2 in RAGS: wide=w>.15; rag(i,s,d,L,w,l2,f'{"wide torn piece" if wide else "strip"} of {d} cloth tied to something',.05 if wide else None,i=='rag_g')
def webs():
    """old cobweb sheets for a corner: hang from the corner lines, sag in the middle"""
    for id,seed,R in (('net_web_a',5,.62),('net_web_b',9,.42)):
        g=np.random.default_rng(seed); S=1024; ss=2; W=S*ss; im=np.zeros((W,W),np.float32)
        def ln(p,w,v): cv2.polylines(im,[np.round(A(p)*W*8).astype(np.int32).reshape(-1,1,2)],False,v,w,cv2.LINE_AA,3)
        an=np.sort(g.uniform(0,np.pi/2,17)); an[0],an[-1]=.0,np.pi/2; Rm=.62+.33*g.random(17)
        for a,r in zip(an,Rm): t=np.linspace(0,1,9); w=.012*np.sin(t*5+a*9); ln(np.stack([.01+np.cos(a)*r*t-np.sin(a)*w,.01+np.sin(a)*r*t+np.cos(a)*w],1),2,.9)
        for r in np.cumsum(g.uniform(.008,.034,46)):
            if r>.95: break
            for k in range(16):
                if g.random()<.16+.35*r or r>min(Rm[k],Rm[k+1])*.97: continue
                t=np.linspace(0,1,6); a=an[k]+(an[k+1]-an[k])*t; q=r*(1-.10*np.sin(t*np.pi)*(1+6*(an[k+1]-an[k])*.3)); ln(np.stack([.01+np.cos(a)*q,.01+np.sin(a)*q],1),2,float(g.uniform(.6,1.)))
        y,x=np.mgrid[0:W,0:W]/W; 
        for i in range(260): p=g.random(2)*.9; r=np.hypot(*p); a=g.uniform(0,6.3); l=g.uniform(.03,.2); q=np.clip(np.stack([p[0]+np.cos(a)*l*np.linspace(0,1,5),p[1]+np.sin(a)*l*np.linspace(0,1,5)+.01*g.normal(size=5)],1),0,1); (r<.8 and ln(q,1,float(g.uniform(.3,.7))))
        al=cv2.resize(im,(S,S),interpolation=cv2.INTER_AREA); y,x=np.mgrid[0:S,0:S]/S; r=np.hypot(x,y); film=np.clip((n2(x,y,7,seed)*1.6+.62-r*1.0),0,1)*np.clip(.42+1.1*n2(x,y,120,seed+1,2)+.6*n2(x*3,y*.4,60,seed+2,2),0,1); al=np.clip(al*1.0+film*.75,0,1)*np.clip((.97-r)/.2,0,1)**.4; d=n2(x,y,5,seed+3); c=np.dstack([.36+.10*d,.35+.10*d,.32+.09*d])
        n=9; t=np.linspace(0,1,n); u,v=np.meshgrid(t,t); m=(u+v)<1.45; X=u*R*(1-.10*v); Y=-v*R*(1-.06*u); Z=.30*R*(np.minimum(u,v)**.8)*1.1+.05*R*np.sin(u*5+v*3)*u*v; k=.5; P=np.stack([X,Y-.22*R*u*v,Z],-1); du,dv=np.gradient(P,axis=1),np.gradient(P,axis=0); N=np.cross(du,-dv); N/=np.linalg.norm(N,axis=2)[...,None]+1e-9; I=np.arange(n*n).reshape(n,n); F=[]
        for j in range(n-1):
            for i in range(n-1):
                if u[j,i]+v[j,i]<1.25: a,b,c2,e=I[j,i],I[j,i+1],I[j+1,i],I[j+1,i+1]; F+=[[a,c2,b],[b,c2,e]]
        col=np.zeros((n*n,3)); col[:,0]=.8; save(id,[surf('still_web',P.reshape(-1,3),N.reshape(-1,3),np.stack([u.ravel(),v.ravel()],1),A(F),b8(np.dstack([c,al])),alpha=True,col=col)],'cobweb for an upper left corner: along the ceiling (+x) and down the wall (-y), sags forward (+z)','the corner')
# --------------------------------------------------------------------------------------------- human things
def tube_cloth(sdf,box_,girth,hm,s,place,seed,pins,ties,bend=1.5e-5,sec=2.4,D=None,tris=1400,**k):
    """a cloth sewn to a tube: first and last column are the same seam"""
    D=D or (lambda u,v:np.minimum(v,hm-v)+.02); c=Cloth(girth,hm,s,D,place,seed)
    for j in range(c.ny): c.extra.append(((j,0),(j,c.nx-1),.0005,0.))
    if pins: pins(c)
    c.run(sec,sdf,box_,bend=bend,damp=.992,**k); c.V[:]=0; c.run(.4,sdf,box_,bend=bend,damp=.96,**k); m=(c.X[:,0]+c.X[:,-1])/2; c.X[:,0]=c.X[:,-1]=m; c.surface(2,tris); return c
def cloth_surface(c,dye,seed,mat,S=512,fade=.5,dirt=.6,low=None,moth=(6,2),fr=.0,occ=None,crease=(9,.004),stains=2,paint=None,t=0,skip=None,wind=None,ao_r=.25,clampy=True):
    wm,hm=c.wm,c.hm; f=c.f; T=c.P[c.F]; T=T if occ is None else np.vstack([T,occ]); fs=.095; h=int(round(S*(1-fs))); u,v=grid_uv(S,wm,hm,h); R_=lambda q:cv2.resize(np.asarray(q,np.float32),(S,h)); P,N=f['X'][::2,::2].reshape(-1,3),f['N'][::2,::2].reshape(-1,3); ao=np.clip(R_(cv2.GaussianBlur(occl(P,N,T,ao_r,48,.006).reshape(f['U'][::2,::2].shape),(0,0),.8)),0,1); curv=np.clip(R_(f['curv'])*2.2,-1,1); y=R_(f['X'][...,1]); d=c.D(u,v); lw=None if low is None else np.clip((low-y)/low+.25*n2(u,v,6,seed+31),0,1)**1.5
    C=old_cloth(u,v,dye,seed,fade,dirt,curv,ao,lw,np.clip(d,0,1),stains,wm=wm,hm=hm); hb=bump_small(u,v,seed+3,*crease)
    if paint: C,hb=paint(C,hb,u,v,curv,ao)
    al=np.ones(u.shape) if not moth else (holes(u,v,moth[0],seed,wm,hm,(.003,.012),moth[1])>0)*1.; C_,M_,O_=pack_cloth(C,hb,(wm/S,hm/h),.25+.75*ao,np.full(u.shape,.95),al,fs,None,seed,S); U=np.stack([c.UV[:,0]/wm,c.UV[:,1]/hm*(1-fs)],1); P,N,U,F=(c.P,c.N,U,c.F) if not t else two(c.P,c.N,U,c.F,t); col=cloth_cols(len(P),wm,hm/(1-fs),0 if wind is None else np.clip(wind(P),0,1))
    if fr:
        q=fringe(c.P,c.N,c.UV,c.F,fr,.4,seed,skip,strip=(0,1-fs+.002,1,1))
        if q: 
            if clampy: q[0][:,1]=np.maximum(q[0][:,1],.004)
            P=np.vstack([P,q[0]]); N=np.vstack([N,q[1]]); U=np.vstack([U,q[2]]); F=np.vstack([F,q[3]+len(col)]); col=np.vstack([col,cloth_cols(len(q[0]),0,0,0 if wind is None else np.clip(wind(q[0]),0,1))])
    return surf(mat,P,N,U,F,C_,M_,O_,col)
def sack(id,seed,lean,h,r,note,slump=0.):
    ff=lambda p:np.minimum(p[:,1],smin(sd_ellipsoid(p,(0,h*.36,0),(r*1.02,h*.40,r*.92)),sd_ellipsoid(p,(lean*.4,h*.66,lean*.2),(r*(.80-.2*slump),h*.24,r*.74)),.06)-.012*noise3(p*11+seed)-.007*noise3(p*26+seed)); gir=2*math.pi*r*1.17; hm=h*1.18
    ax=lambda y:A([lean,0,lean*.5])*step(.35,1.,y)
    def place(u,v):
        a=u/gir*2*math.pi; y=hm*.99-v; t=np.clip(y/h,0,1.4); R=r*np.interp(t,[0,.06,.35,.7,.86,.93,1.06,1.3],[.85,1.02,1.1,.95,.5,.20,.36,.50]); R=R*(1+.05*np.sin(a*9)*(t>.7)+.10*np.sin(a*13+1)*(t>.93)); return np.stack([R*np.cos(-a)+lean*np.clip(t-.3,0,1),y*.97+.01,R*np.sin(-a)*.95+lean*.5*np.clip(t-.3,0,1)],1)
    ny_=0
    def pins(c):
        k=np.abs(c.v-(hm-h*.93))<c.s*.8; c.pin|=k
    c=tube_cloth(ff,((-.5,-.06,-.5),(.6,1.1,.55)),gir,hm,.018,place,seed,pins,None,bend=7e-6,mu=.6,thick=.006); s=cloth_surface(c,(.47,.385,.27),seed,'cloth_sack',512,.35,.62,low=.16,moth=(3,1),crease=(10,.004),stains=2,fr=.02,skip=lambda p,uv:p[1]<.05,ao_r=.2)
    k=np.abs(c.v-(hm-h*.93))<c.s*.8; q=c.X[k]; ce=q.mean(0); rr=np.linalg.norm((q-ce)[:,[0,2]],axis=1).mean()+.007; m=Mesh(); t=np.linspace(0,2*math.pi*2.6,42); m+=tube('x',np.stack([ce[0]+rr*np.cos(t),ce[1]+(t/t[-1]-.5)*.022,ce[2]+rr*np.sin(t)],1),.0052,5); e=ce+A([0,0,rr+.004]); m+=sphere('x',.011,7,5).move(0,-.011,0).move(*e)
    for sd in (-1,1): m+=tube('x',spline([e,e+A([sd*.02,-.015,.012]),e+A([sd*.03,-.07,.018]),e+A([sd*.026,-.11,.012])],7),.0042,4)
    rope=solid(id+'_r',lambda c_:c_.mesh('r',m,ropep),.2,128); save(id,[s,rope],note)
def sack_a(): sack('sack_a',4,.03,.60,.20,'full sack of grain, tied, stands')
def sack_b():
    """fell over and half ran out: lies on its side"""
    seed=9; r=.17; L=.60; ff=lambda p:np.minimum(p[:,1],smin(smin(sd_ellipsoid(p,(-.10,.085,0),(.24,.135,.21)),sd_ellipsoid(p,(.12,.06,.02),(.20,.085,.18)),.07),sd_ellipsoid(p,(.30,.03,.03),(.12,.035,.13)),.05)-.010*noise3(p*12+seed)-.006*noise3(p*27)); gir=2*math.pi*r*1.12; hm=.92
    def place(u,v): a=u/gir*2*math.pi+2.2; x=-.36+v*.93; t=v/hm; R=np.interp(t,[0,.08,.35,.7,.88,1],[.03,.13,.175,.15,.11,.13]); R=R*(1+.06*np.sin(a*7+2)); return np.stack([x,.13+R*np.cos(a)*np.interp(t,[0,1],[1,.75])+.03,R*np.sin(a)*1.15],1)
    def pins(c): c.pin|=False
    c=tube_cloth(ff,((-.6,-.06,-.5),(.8,.6,.5)),gir,hm,.018,place,seed,pins,None,bend=7e-6,mu=.7,thick=.006,sec=2.); s=cloth_surface(c,(.43,.35,.25),seed,'cloth_sack',512,.35,.66,low=.10,moth=(5,2),fr=.02,ao_r=.2,skip=lambda p,uv:uv[1]<.1); save('sack_b',[s],'slumped, nearly empty sack on its side, mouth to +x')
def bedroll_a():
    r=.115; L=.60; g=np.random.default_rng(5)
    def f(p):
        q=p-A([0,r*.95,0]); x=q[:,0]; R=np.hypot(q[:,1]*1.06,q[:,2]*.97); th=np.arctan2(q[:,1],q[:,2]); rr=r*(1+.05*noise3(p*A([7,3,3])+2))-.020*sum(np.exp(-((x-a)/.024)**2) for a in (-.17,.18))+.006*noise3(p*A([22,9,9])); d=R-rr; e=np.abs(x+.012*np.sin(th*2)+.02*(R/r))-L/2; sp=((R/r)*4.6+th/(2*np.pi))%1; e=e+.016*np.exp(-((sp-.5)/.13)**2)*(R<r*.97); return smax(d,e,.012)*.8
    def paint(p,n,k):
        q=p-A([0,r*.95,0]); R=np.hypot(q[:,1],q[:,2]); th=np.arctan2(q[:,1],q[:,2]); c=old_cloth(q[:,0]+.4,th*r+.4,'wool',5,.35,.55,np.clip(k.cav,-1,1),None,np.clip((.05-p[:,1])/.05,0,1),None,0); st=np.exp(-((np.abs(q[:,0])-.235)/.008)**2)+np.exp(-((np.abs(q[:,0])-.262)/.004)**2); c=mx(c,A(DYE['madder'])*1.1,st*.75*(R>r*.8)); pw=n2(q[:,0],th*r,520,3,2); return c*(1+.22*pw)[:,None]*(1-.4*np.clip(-k.cav,0,1))[:,None],.05
    def b(k):
        k.part('roll',f,(-.36,-.02,-.15),(.36,.27,.15),.006,1500,paint,bump=lambda p:.0009*noise3(p*420)+.0015*noise3(p*90))
        for i,a in enumerate((-.17,.18)):
            t=np.linspace(0,2*np.pi,25); rr=r*.88; m=tube('x',np.stack([a+.006*np.sin(t*2),r*.95+rr*np.cos(t)/1.03+.004,rr*np.sin(t)],1),.0125,6,cap=False,flat=.30); m+=box('x',.032,.006,.030,.002).rot(0) .move(a,r*1.86,.02); k.mesh(f's{i}',m,leather('#4a3020','#1c120b',i+3,stitch=.0),dens=1.4)
    save('bedroll_a',[solid('bedroll_a',b,.6,512)],'rolled wool blanket with two leather straps')
def bedroll_b():
    def H(X,Z): d=-sd_box(np.stack([X.ravel(),np.zeros(X.size),Z.ravel()],1),(0,0,0),(.31,9,.86),.05).reshape(X.shape); h=.034*np.clip(d/.03,0,1)**.5+.010*n2(X,Z,5,3)*(d>0)+.075*np.exp(-((Z+.72)/.09)**4)*np.clip((.27-np.abs(X))/.05,0,1)**.5-.012*np.exp(-((X-.02)/.13)**2-((Z)/.5)**2)*(d>0); return np.where(d>0,np.maximum(h,0),0)
    hf=HF((-.75,-1.15),(.75,1.15),.02,H); s1,c1=rag_on(hf,'wool',61,.78,1.86,2,(0,0),1300,S=1024,squash=.97,edges=.012,moth=(8,3),lift=.02,fade=.35,ruck=.15); h2=hf.over(c1.f['X'].reshape(-1,3),.004); s2,c2=rag_on(h2,'green',72,.86,1.25,-7,(.05,.34),1500,S=1024,squash=.80,edges=.014,moth=(10,3),lift=.09,fade=.42); save('bedroll_b',[s1,s2],'open bedroll: wool mat with a bundle for the head at -z, green blanket pushed back')
def robe():
    wm,hm=1.42,1.34; cx=wm/2; bw=.33
    def D(u,v):
        x=np.abs(u-cx); body=np.minimum(bw+.10*v/hm-x,hm-.03-v); sl=np.minimum(np.minimum(v-.03-.10*np.clip(x-.2,0,1),.29+.05*(x-.3)-v),wm/2-x-.01); neck=np.hypot(x,(v+.02)*1.2)-.075; d=np.minimum(np.maximum(np.minimum(body,v),sl),neck); return d+.010*n2(u,v,5,81)+.007*n2(u,v,20,82)-.35*0
    def D2(u,v):
        d=D(u,v)
        for a,b,w in (((.62,hm),(.66,1.0),.05),((.92,hm),(.90,1.12),.035)): d=np.minimum(d,slit(u,v,a,b,w))
        return d
    def place(u,v): x=u-cx; s=np.sign(x); ax=np.abs(x); d=np.clip(ax-.10,0,1); return np.stack([s*(np.minimum(ax,.10)*.7+d*.42),-v-.02-d*.80,.05+.022*np.sin(u*34)+.05*d+.012*np.sin(v*9)],1)
    c=Cloth(wm,hm,.020,D2,place,8)
    for x in (-.085,-.045,0,.045,.085): c.pin_at(cx+x,.085+.0*abs(x) if abs(x)<.06 else .05,.020)
    k=c.pin; c.X[k]=np.stack([(c.u[k]-cx)*.22,-.012-(c.v[k]-.05)*.4,.026+.012*np.sin(c.u[k]*90)],1); wall=lambda p:p[:,2]; bx=((-1,-1.9,-.2),(1,.3,.6)); c.run(5,wall,bx,bend=3e-5,damp=.995,mu=.25,thick=.012); c.V[:]=0; c.run(.8,wall,bx,bend=3e-5,damp=.96,mu=.4,thick=.012); c.surface(2,2300)
    def paint(C,h,u,v,curv,ao):
        thin=np.clip(n2(u,v,4,88)*2.2-.25,0,1)*np.clip(.5+n2(u,v*.2,60,89)*1.5,0,1); C=mx(C,C*1.35+.04,thin); hem=np.exp(-((c.D(u,v)-.02)/.003)**2); return C*(1-.3*hem)[...,None],h-hem*.001
    s=cloth_surface(c,(.30,.235,.165),17,'cloth_wool',1024,.55,.62,None,(26,6),.03,None,(9,.004),3,paint,0,lambda p,uv:p[1]>-.1,lambda p:np.clip(-p[:,1]/1.4,0,1)**1.5*.12,clampy=False)
    def b(k): k.mesh('peg',tube('x',[(0,-.012,-.02),(0,-.006,.03),(0,.006,.075)],[.010,.010,.012],7),wood('#4d3a26','#1c130b',(0,0,1),4))
    save('robe',[s,solid('robe_peg',b,.2,128)],'threadbare brown robe on a wooden peg, 1.3 m long','the peg, wall behind at z 0')
def clothes_a():
    """old clothes on the floor. nobody is in them any more, but they still lie the way she lay: on her side, knees drawn up. head at -x, faces +z"""
    parts=[([(-.62,.055,-.02),(-.55,.045,.0)],[.100,.055]),([(-.40,.105,-.03),(-.22,.100,-.08),(-.04,.075,-.10),(.10,.115,-.06)],[.120,.110,.082,.130]),([(.10,.125,-.04),(.40,.120,.22)],[.100,.062]),([(.12,.060,-.06),(.44,.050,.13)],[.080,.055]),([(.40,.105,.22),(.70,.050,-.04)],[.058,.040]),([(.44,.050,.13),(.76,.035,-.12)],[.050,.036]),([(-.38,.185,.02),(-.16,.120,.20),(-.36,.045,.32)],[.052,.040,.034])]
    f0=lambda p:np.minimum(p[:,1],U(.035,*[chain(p,a,r,.03) for a,r in parts])-.006*noise3(p*14)); hf=HF((-1.1,-.75),(1.2,.85),.02,lambda X,Z:np.zeros_like(X))
    def drop(wm,hm,D,yaw,c0,seed,dye,mat,tris,sdf,squash=.80,bend=2e-6,S=1024,fade=.45,lift=.24,fr=.03,dirt=.62,low=.05,moth=(18,5)):
        R=ry(math.radians(yaw))
        def place(u,v): p=np.stack([(u-wm/2)*squash,np.zeros(len(u)),(v-hm/2)*squash],1)@R.T; return np.stack([p[:,0]+c0[0],lift+.035*np.sin(u*2*np.pi/.17+v*5+seed)+.03*np.sin(v*2*np.pi/.21+u*4),p[:,2]+c0[1]],1)
        c=Cloth(wm,hm,.020,D,place,seed); bx=((-1.2,-.06,-.9),(1.3,.7,1.)); c.run(3.,sdf,bx,bend=bend,damp=.992,mu=.55,thick=.005,g=(0,-24,0)); c.V[:]=0; c.run(.6,sdf,bx,bend=bend,damp=.96,mu=.9,thick=.007); c.surface(2,tris); return c,cloth_surface(c,dye,seed,mat,S,fade,dirt,low,moth,fr)
    def rough(wm,hm,seed,e=.018): return lambda u,v:np.minimum(np.minimum(u,wm-u),np.minimum(v,hm-v))+e*(1.2*n2(u,v,3.5,seed)+.8*n2(u,v,14,seed+1))
    dd=rough(1.35,.92,4); D1=lambda u,v:np.minimum(np.minimum(dd(u,v),(.27+.28*np.clip(u-.15,0,2)**.8)-np.abs(v-.46)+.02*n2(u,v,8,9)),slit(u,v,(1.37,.5),(1.05,.46),.05)); c1,s1=drop(1.35,.92,D1,-8,(.13,.02),5,'plum','cloth_linen',1900,f0,.86)
    over=HF((-1.1,-.75),(1.2,.95),.02,lambda X,Z:np.zeros_like(X)).over(c1.f['X'].reshape(-1,3)[c1.D(c1.f['U'].ravel(),c1.f['V'].ravel())>0],.003); f2=lambda p:np.minimum(f0(p),over.sdf(p)); d2=rough(1.05,.95,14,.02); D2=lambda u,v:np.minimum(np.minimum(d2(u,v),.60-np.hypot(u-.42,v-.40)*.9+.03*n2(u,v,4,19)),slit(u,v,(.6,.97),(.56,.66),.06)); c2,s2=drop(1.05,.95,D2,14,(-.36,-.13),13,'walnut','cloth_wool',1700,f2,.84,fade=.5)
    # a grey wisp under the hood
    g=np.random.default_rng(3); from creatures.glb import cardtex; t=cardtex().copy(); hc=np.dstack([t[...,:3]/255.*A([.40,.375,.33]),t[...,3]/255.]); P,N,U_,F,C=[],[],[],[],[]
    for i in range(13):
        p=A([-.70+g.uniform(-.02,.05),.05,g.uniform(-.08,.09)]); an=math.pi+g.normal(-.25,.45); L=g.uniform(.16,.30); q=g.integers(0,4)*.25; bend=g.normal(0,1.1); w0=g.uniform(.022,.038); o=len(P)
        for k,t in enumerate(np.linspace(0,1,5)):
            d=A([math.cos(an+bend*t),0,-math.sin(an+bend*t)]); p=p+d*L/4*(k>0); y=.055*(1-t)**2+.006+.0015*i; sd=A([-d[2],0,d[0]])*w0*(1-.4*t); P+=[[p[0]-sd[0],y,p[2]-sd[2]],[p[0]+sd[0],y+.002,p[2]+sd[2]]]; N+=[[0,1,0]]*2; U_+=[[q+.02,.52+.47*t],[q+.23,.52+.47*t]]; C+=[[.55,0,.3]]*2
            if k: F+=[[o+2*k-2,o+2*k-1,o+2*k+1],[o+2*k-2,o+2*k+1,o+2*k]]
    save('clothes_a',[s1,s2,surf('still_hair',A(P),A(N,float),A(U_),A(F),b8(hc),alpha=True,col=A(C))],'heap of old clothes, plum dress and brown cloak; from close by it has the shape of somebody lying on the side (head at -x)')
ALL=[bed_a,bed_b,bed_c,rags,webs,sack_a,sack_b,bedroll_a,bedroll_b,robe,clothes_a]
if __name__=='__main__':
    for f in ALL:
        if len(sys.argv)<2 or f.__name__ in sys.argv[1:]:
            t=time.time()
            try: f(); print('  ',f'{time.time()-t:.0f}s',flush=True)
            except Exception: import traceback; print('FAIL',f.__name__); traceback.print_exc(limit=4)
