"""The mason: lays single stones as real geometry. Every stone has rounded edges, chips, its own tilt, and a deep joint around it.
Vertex colour: r,b = random numbers of the stone, g = 0 in the joint .. 1 on the face. Used by stone.gdshader."""
import numpy as np,math
from shapely.geometry import Polygon,box as sbox,MultiPolygon,Point
from shapely.ops import unary_union
from scipy.spatial import Delaunay,Voronoi
G={}                                                                                          # material -> list of (P,N,C) triangle soups with shared normals
rng=np.random.default_rng(21)
def wob(p,s=1.): q=np.asarray(p)*s; return .5*np.sin(q[...,0]*2.1+np.sin(q[...,1]*1.7)*1.3+q[...,2]*.9)+.3*np.sin(q[...,1]*4.3+q[...,2]*3.1+q[...,0]*1.1)+.2*np.sin(q[...,2]*8.7+q[...,0]*7.3+q[...,1]*5.9)
def push(mat,V,F,C):
    V=np.asarray(V,float); F=np.asarray(F,int); n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V)
    for k in range(3): np.add.at(N,F[:,k],n)
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12; G.setdefault(mat,[]).append((V.astype(np.float32),N.astype(np.float32),np.asarray(C,np.float32),F))
def polys(g):
    if g.is_empty: return []
    if g.geom_type=='Polygon': return [g]
    return [q for q in getattr(g,'geoms',[]) if q.geom_type=='Polygon']
def ring(p,n):
    L=p.exterior.length; return np.array([p.exterior.interpolate(L*i/n).coords[0] for i in range(n)])
def stone(mat,poly,fmap,depth=.09,r=.019,joint=.020,out=.032,step=.085,chip=.9,flat=1.):
    """one stone. poly in wall coordinates (u,v); fmap(u,v,z) -> world, z points into the room"""
    for q in polys(poly.buffer(-joint/2,join_style=2)):
        q=q.buffer(-.012).buffer(.012,quad_segs=2)
        for q in polys(q):
            if q.area<.004: continue
            rr=min(r,.22*math.sqrt(q.area)); n=max(8,int(q.exterior.length/step)); rnd=rng.random(2); cz=rng.uniform(-out*.6,out); tilt=rng.normal(0,.018,2)*flat; c0=np.array(q.centroid.coords[0]); st=rng.uniform(0,40,3)
            a=q.buffer(-rr*.35); b=q.buffer(-rr)
            if a.geom_type!='Polygon' or b.geom_type!='Polygon' or b.is_empty or a.is_empty: b=q.buffer(-rr*.4); a=q.buffer(-rr*.15); 
            if a.geom_type!='Polygon' or b.geom_type!='Polygon' or b.is_empty: continue
            R0=ring(q,n)
            def follow(p):                                                                    # same number of points, nearest on the inner outline
                L=p.exterior; return np.array([L.interpolate(L.project(Point(x))).coords[0] for x in R0])
            R1,R2=follow(a),follow(b); x0,y0,x1,y1=b.bounds; k=max(step*.9,math.sqrt(q.area)/9); gx,gy=np.meshgrid(np.arange(x0+k*.6,x1,k),np.arange(y0+k*.6,y1,k)); I=np.stack([gx.ravel(),gy.ravel()],1)+rng.normal(0,k*.16,(gx.size,2)); bb=b.buffer(-k*.35)
            I=np.array([i for i in I if bb.contains(Point(i))]).reshape(-1,2)
            uv=np.vstack([R0,R0,R1,R2,I]); z=np.concatenate([np.full(n,-depth),np.full(n,-rr),np.full(n,-rr*.35),np.zeros(n),np.zeros(len(I))]); g=np.concatenate([np.zeros(n),np.full(n,.38),np.full(n,.72),np.ones(n+len(I))])
            face=z>-depth*.99; d=uv-c0; w=wob(np.stack([uv[:,0]*5+st[0],uv[:,1]*5+st[1],np.full(len(uv),st[2])],1)); z=z+face*(cz+d@tilt+w*.015*flat)
            for _ in range(rng.poisson(chip)):                                                # a corner broken off
                e=np.array(q.exterior.coords)[rng.integers(0,len(q.exterior.coords)-1)]; s=rng.uniform(.035,.12); t=np.exp(-(np.hypot(*(uv-e).T)/s)**4); z=z-face*t*s*.62; g=np.where(face,g*(1-.35*t),g)
            V=fmap(uv[:,0],uv[:,1],z); F=[]
            for j in range(3):
                for i in range(n): p_,q_=j*n+i,j*n+(i+1)%n; F+=[(p_,q_,q_+n),(p_,q_+n,p_+n)]
            T=uv[3*n:]; 
            if len(T)>=3:
                try: D=Delaunay(T).simplices
                except Exception: continue
                cc=T[D].mean(1); bf=b.buffer(1e-4); D=D[[bf.contains(Point(c)) for c in cc]]; F+=[tuple(t+3*n) for t in D]
            F=np.array(F); o=fmap(np.array([c0[0]]),np.array([c0[1]]),np.array([1.]))[0]-fmap(np.array([c0[0]]),np.array([c0[1]]),np.array([0.]))[0]
            m=F[len(F)-1]; nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); fl=(nn[6*n:]@o)
            if len(fl): Fi=F[6*n:]; Fi[fl<0]=Fi[fl<0][:,::-1]; F[6*n:]=Fi
            # strips: outward from the middle of the stone
            mid=V[:n].mean(0); S=F[:6*n]; ce=V[S].mean(1)-mid; ce-=np.outer(ce@o,o)*.6; bad=(nn[:6*n]*ce).sum(1)<0; S[bad]=S[bad][:,::-1]; F[:6*n]=S
            push(mat,V,F,np.stack([np.full(len(V),rnd[0]),g,np.full(len(V),rnd[1])],1))
def wall(mat,region,fmap,ch=(.26,.42),ln=(.38,.85),**k):
    x0,y0,x1,y1=region.bounds; y=y0; row=0
    while y<y1-.02:
        h=rng.uniform(*ch); h=h if y+h<y1-.12 else y1-y; x=x0-rng.uniform(0,ln[1])
        while x<x1:
            l=rng.uniform(*ln)
            if rng.random()<.07 and h>.32: # two small ones instead of one
                for a,b in((y,y+h*.52),(y+h*.52,y+h)): stone(mat,sbox(x,a,x+l*.7,b).intersection(region),fmap,**k)
                x+=l*.7; continue
            s=sbox(x,y,x+l,y+h)
            if row%1==0: j=rng.normal(0,.008,(4,2)); c=np.array(s.exterior.coords)[:4]+j; s=Polygon(c).buffer(0)
            stone(mat,s.intersection(region),fmap,**k); x+=l
        y+=h; row+=1
def flags(mat,region,fmap,size=.62,**k):
    """irregular floor slabs"""
    x0,y0,x1,y1=region.bounds; P=[]; 
    for i,y in enumerate(np.arange(y0-size,y1+size*1.5,size*.86)):
        for x in np.arange(x0-size,x1+size*1.5,size): P.append((x+(i%2)*size/2+rng.normal(0,size*.19),y+rng.normal(0,size*.17)))
    v=Voronoi(np.array(P))
    for r in v.point_region:
        q=v.regions[r]
        if -1 in q or not q: continue
        stone(mat,Polygon(v.vertices[q]).intersection(region),fmap,**k)
def arch(mat,cx,sp,rx,ry,wid,fmap,n=11,key=.05,**k):
    """ring of wedge stones around an opening: centre cx, springing height sp, half axes rx, ry"""
    for i in range(n):
        a,b=math.pi*i/n,math.pi*(i+1)/n; w=wid+(key if i==n//2 else 0)+rng.uniform(-.015,.02); t=np.linspace(a,b,4); stone(mat,Polygon([(cx+rx*math.cos(x),sp+ry*math.sin(x)) for x in t]+[(cx+(rx+w)*math.cos(x),sp+(ry+w)*math.sin(x)) for x in t[::-1]]),fmap,**k)
def block(mat,c,size,yaw=0.,r=.02,n=5,rough=.012,chip=1,pitch=0.,roll=0.,g0=.45):
    """a free stone, all sides visible"""
    s=np.array(size)/2; r=min(r,s.min()*.6); V=[];F=[];idx={}
    for ax in range(3):
        u,v=(ax+1)%3,(ax+2)%3; nu=max(2,int(round(n*min(2.2,s[u]/s.min()*.8)))); nv=max(2,int(round(n*min(2.2,s[v]/s.min()*.8))))
        gu=np.concatenate([[-s[u]],np.linspace(-s[u]+r,s[u]-r,nu),[s[u]]]); gv=np.concatenate([[-s[v]],np.linspace(-s[v]+r,s[v]-r,nv),[s[v]]])
        for sg in(-1,1):
            I=np.zeros((len(gu),len(gv)),int)
            for i,a in enumerate(gu):
                for j,b in enumerate(gv):
                    p=np.zeros(3); p[ax]=sg*s[ax]; p[u]=a; p[v]=b; key=tuple(np.round(p,5))
                    if key not in idx: idx[key]=len(V); V.append(p)
                    I[i,j]=idx[key]
            for i in range(len(gu)-1):
                for j in range(len(gv)-1): q=[I[i,j],I[i+1,j],I[i+1,j+1],I[i,j+1]]; q=q if sg>0 else q[::-1]; F+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
    V=np.array(V); inn=np.clip(V,-s+r,s-r); d=V-inn; l=np.linalg.norm(d,axis=1,keepdims=True); V=inn+d/np.maximum(l,1e-9)*np.minimum(l,r); edge=(np.abs(d)>1e-6).sum(1); g=np.where(edge>=3,g0,np.where(edge==2,g0+.22,1.))
    o=rng.uniform(0,50,3); w=wob(V*4+o); V=V*(1+0*w[:,None])+(V/np.maximum(np.linalg.norm(V,axis=1,keepdims=True),1e-6))*w[:,None]*rough
    for _ in range(rng.poisson(chip)): e=s*rng.choice([-1,1],3); q=rng.uniform(.06,.14)*min(1,s.min()/.12); t=np.exp(-(np.linalg.norm(V-e,axis=1)/q)**2)[:,None]; V=V-t*(e/np.linalg.norm(e))*q*.6
    cy,sy=math.cos(math.radians(yaw)),math.sin(math.radians(yaw)); Ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]); cp,sp=math.cos(math.radians(pitch)),math.sin(math.radians(pitch)); Rx=np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]]); cr,sr=math.cos(math.radians(roll)),math.sin(math.radians(roll)); Rz=np.array([[cr,-sr,0],[sr,cr,0],[0,0,1]])
    rnd=rng.random(2); push(mat,V@(Ry@Rx@Rz).T+np.array(c),F,np.stack([np.full(len(V),rnd[0]),g,np.full(len(V),rnd[1])],1))
def knot(u,v):
    """our own mark: two ropes that pass over and under each other, with an eye in every loop. u along the band, v -1..1. returns height 0..1"""
    k=u*math.pi/.52; h=np.zeros_like(u)
    for s,ph in((1,0),(-1,0)):
        c=s*.52*np.sin(k); w=.20; d=np.abs(v-c)/w/np.sqrt(1+(.52*math.pi/.52*np.cos(k)*.16)**2); over=.5+.5*s*np.cos(k); rope=np.sqrt(np.clip(1-d*d,0,1))*(.62+.38*over); groove=1-.35*np.exp(-(d/.18)**2); h=np.maximum(h,rope*groove)
    cu=(u/.52-.5)-np.round(u/.52-.5); e=np.hypot(cu*.52/.15*1.0,v/.30); eye=np.where(e<1,.50*np.sqrt(np.clip(1-e*e,0,1)),0)*(e>.0); eye=np.where((e<.42),.15,eye); return np.maximum(np.maximum(h,eye),np.where(np.abs(v)>.84,.75,0))
def band(mat,u0,u1,v0,v1,fmap,relief=.028,cell=.017,depth=.03,skip=()):
    """carved band, made of blocks about 1 m long"""
    x=u0
    while x<u1-.05:
        l=min(rng.uniform(.8,1.15),u1-x); l=l if u1-x-l>.3 else u1-x; a,b=x+.006,x+l-.006; x+=l
        if any(a<q[1] and b>q[0] for q in skip): 
            continue
        nu=max(4,int((b-a)/cell)); nv=max(6,int((v1-v0)/cell)); U,V_=np.meshgrid(np.linspace(a,b,nu+1),np.linspace(v0+.005,v1-.005,nv+1),indexing='ij'); h=knot(U,(V_-(v0+v1)/2)/((v1-v0)/2)); wear=np.clip(1-.8*np.clip(wob(np.stack([U*2.1,V_*3,0*U+3],-1))-.25,0,1),.15,1)
        ed=np.minimum(np.minimum(U-a,b-U),np.minimum(V_-v0,v1-V_)); z=depth+h*relief*wear-.03*np.clip(1-ed/.02,0,1)+.004*wob(np.stack([U*9,V_*9,0*U],-1)); g=np.clip(.35+.65*h,0,1)*np.clip(ed/.02,.3,1); rnd=rng.random(2)
        P=fmap(U.ravel(),V_.ravel(),z.ravel()); I=np.arange((nu+1)*(nv+1)).reshape(nu+1,nv+1); F=np.concatenate([np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,3)])
        o=fmap(np.array([a]),np.array([v0]),np.array([1.]))[0]-fmap(np.array([a]),np.array([v0]),np.array([0.]))[0]; n=np.cross(P[F[0,1]]-P[F[0,0]],P[F[0,2]]-P[F[0,0]]); F=F if n@o>0 else F[:,::-1]
        # rim back to the wall
        rim=np.concatenate([I[:,0],I[-1,1:],I[::-1,-1][1:],I[0,::-1][1:-1]]); m=len(rim); B=fmap(U.ravel()[rim],V_.ravel()[rim],np.full(m,-.05)); k=len(P); P=np.vstack([P,B]); R=[]
        for i in range(m): p,q=rim[i],rim[(i+1)%m]; R+=[(p,k+i,k+(i+1)%m),(p,k+(i+1)%m,q)]
        R=np.array(R); mid=P[I[nu//2,nv//2]]; nr=np.cross(P[R[:,1]]-P[R[:,0]],P[R[:,2]]-P[R[:,0]]); c=P[R].mean(1)-mid; c-=np.outer(c@o,o); bad=(nr*c).sum(1)<0; R[bad]=R[bad][:,::-1]
        push(mat,P,np.vstack([F,R]),np.stack([np.full(len(P),rnd[0]),np.concatenate([g.ravel(),np.zeros(m)]),np.full(len(P),rnd[1])],1))
def torus_link(mat,c,axis,R=.045,r=.011,flatk=.62,n=14,m=7):
    a=np.linspace(0,2*math.pi,n,endpoint=False); b=np.linspace(0,2*math.pi,m,endpoint=False); A,B=np.meshgrid(a,b,indexing='ij'); x=(R*flatk+r*np.cos(B))*np.cos(A); y=(R*1.25+r*np.cos(B))*np.sin(A); z=r*np.sin(B); P=np.stack([x,y,z],-1).reshape(-1,3)
    if axis: P=P[:,[2,1,0]]
    F=[]; 
    for i in range(n):
        for j in range(m): p,q,s,t=i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m; F+=[(p,q,s),(p,s,t)] if not axis else [(p,s,q),(p,t,s)]
    push(mat,P+np.array(c),F,np.tile([.5,1.,.5],(len(P),1)))
def chain(mat,x,y1,y0,z):
    y=y1; i=0
    while y>y0: torus_link(mat,(x+.004*math.sin(i),y,z),i%2); y-=.078; i+=1
