"""The mason: lays single stones as real geometry. Every stone has rounded edges, chips, its own tilt, and a deep joint around it.
Vertex colour: r,b = random numbers of the stone, g = 0 in the joint .. 1 on the face. Used by stone.gdshader."""
import numpy as np,math
from shapely.geometry import Polygon,box as sbox,MultiPolygon,Point
from shapely.ops import unary_union
from scipy.spatial import Delaunay,Voronoi
G={}                                                                                          # material -> list of (P,N,C) triangle soups with shared normals
rng=np.random.default_rng(21)
def wob(p,s=1.): q=np.asarray(p)*s; return .5*np.sin(q[...,0]*2.1+np.sin(q[...,1]*1.7)*1.3+q[...,2]*.9)+.3*np.sin(q[...,1]*4.3+q[...,2]*3.1+q[...,0]*1.1)+.2*np.sin(q[...,2]*8.7+q[...,0]*7.3+q[...,1]*5.9)
def push(mat,V,F,C,UV=None):
    V=np.asarray(V,float); F=np.asarray(F,int); n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V)
    for k in range(3): np.add.at(N,F[:,k],n)
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12; UV=np.zeros((len(V),2)) if UV is None else np.asarray(UV); G.setdefault(mat,[]).append((V.astype(np.float32),N.astype(np.float32),np.asarray(C,np.float32),F,UV.astype(np.float32)))
def polys(g):
    if g.is_empty: return []
    if g.geom_type=='Polygon': return [g]
    return [q for q in getattr(g,'geoms',[]) if q.geom_type=='Polygon']
def ring(p,n):
    L=p.exterior.length; return np.array([p.exterior.interpolate(L*i/n).coords[0] for i in range(n)])
def stone(mat,poly,fmap,depth=.09,r=.019,joint=.020,out=.032,step=.085,chip=.9,flat=1.,sink=0.):
    """one stone. poly in wall coordinates (u,v); fmap(u,v,z) -> world, z points into the room"""
    for q in polys(poly.buffer(-joint/2,join_style=2)):
        q=q.buffer(-.012).buffer(.012,quad_segs=2)
        for q in polys(q):
            if q.area<.004: continue
            rr=min(r*rng.uniform(.35,1.6),.2*math.sqrt(q.area)); n=max(8,int(q.exterior.length/step)); rnd=rng.random(2); cz=rng.uniform(-out*.6,out)-sink; tilt=rng.normal(0,.018,2)*flat; c0=np.array(q.centroid.coords[0]); st=rng.uniform(0,40,3)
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
            push(mat,V,F,np.stack([np.full(len(V),rnd[0]),g,np.full(len(V),rnd[1])],1),uv*[1,-1]+np.stack([z*0,np.minimum(z,0)],1))
def wall(mat,region,fmap,ch=(.26,.42),ln=(.38,.85),zones=None,whole=None,mix=.10,**k):
    """courses. zones: [(up to height above the foot, course heights, lengths)] for a wall that grows finer upwards.
    whole: outline in which a stone must lie by its middle, or it is missing entirely (broken tops)"""
    x0,y0,x1,y1=region.bounds; y=y0
    while y<y1-.02:
        c,l_=ch,ln
        for z in zones or ():
            if y-y0<z[0]-.05: c,l_=z[1],z[2]; break
        h=rng.uniform(*c); h=h if y+h<y1-.12 else y1-y; x=x0-rng.uniform(0,l_[1])
        while x<x1:
            l=rng.uniform(*l_)
            if rng.random()<mix and h>.30:                                                      # a gap filled with small stuff
                n=2 if h<.5 else 3; e=np.sort(np.concatenate([[0,1],(np.arange(1,n)+rng.normal(0,.1,n-1))/n]))
                for i in range(n):
                    m=rng.uniform(.35,.65) if rng.random()<.5 else None
                    for a,b in(((0,m),(m,1)) if m else ((0,1),)): q=sbox(x+a*l*.55,y+e[i]*h,x+b*l*.55,y+e[i+1]*h); (whole is None or whole.contains(q.centroid)) and stone(mat,q.intersection(region),fmap,**k)
                x+=l*.55; continue
            j=rng.normal(0,.010,(4,2)); s=Polygon([(x+j[0,0],y+j[0,1]),(x+l+j[1,0],y+j[1,1]),(x+l+j[2,0],y+h+j[2,1]),(x+j[3,0],y+h+j[3,1])]).buffer(0)
            if whole is None or whole.contains(s.centroid): stone(mat,s.intersection(region),fmap,**k)
            x+=l
        y+=h
def slabs(mat,region,fmap,lo=.38,hi=1.7,worn=None,**k):
    """floor of real slabs: cut from big to small by chance, some cracked, some sunk"""
    def cut(q,d=0):
        x0,y0,x1,y1=q; w,h=x1-x0,y1-y0; m=max(w,h)
        if m>hi or (m>lo*2.1 and min(w,h)>lo*.8 and rng.random()<.62) :
            t=rng.uniform(.33,.67)
            return cut((x0,y0,x0+w*t,y1),d+1)+cut((x0+w*t,y0,x1,y1),d+1) if w>h*rng.uniform(.8,1.25) else cut((x0,y0,x1,y0+h*t),d+1)+cut((x0,y0+h*t,x1,y1),d+1)
        return [q]
    x0,y0,x1,y1=region.bounds; an=rng.uniform(-3,3)
    for q in cut((x0-.3,y0-.3,x1+.3,y1+.3)):
        c=np.array(sbox(*q).exterior.coords)[:4]+rng.normal(0,.022,(4,2)); P=[Polygon(c).buffer(0)]
        if rng.random()<.16 and P[0].area>.25: # cracked through
            m=np.array(P[0].centroid.coords[0]); t=rng.uniform(0,math.pi); d=np.array([math.cos(t),math.sin(t)]); n=np.array([-d[1],d[0]]); z=[m+d*u+n*rng.normal(0,.05) for u in np.linspace(-3,3,13)]; h=Polygon([tuple(v) for v in z]+[tuple(m+d*3+n*4),tuple(m-d*3+n*4)]).buffer(0); P=[P[0].intersection(h),P[0].difference(h)]
        for p in P: stone(mat,p.intersection(region),fmap,sink=max(0,rng.normal(-.002,.014))+(.03 if rng.random()<.07 else 0),**k)
def mortar(mat,region,fmap,lo=-.055,hi=-.008,cell=.11,seed=0):
    """lime mortar behind and between the stones: deep in some places, nearly flush in others"""
    for q in polys(region):
        x0,y0,x1,y1=q.bounds; nx,ny=max(2,int((x1-x0)/cell)),max(2,int((y1-y0)/cell)); U_,V_=np.meshgrid(np.linspace(x0,x1,nx+1),np.linspace(y0,y1,ny+1),indexing='ij'); w=wob(np.stack([U_*1.1+seed,V_*1.3,0*U_+seed*2.1],-1)); z=lo+(hi-lo)*np.clip(.62+w*1.0,0,1)+.006*wob(np.stack([U_*9,V_*9,0*U_],-1)); I=np.arange((nx+1)*(ny+1)).reshape(nx+1,ny+1); big=q.buffer(cell*.75); F=[]
        for i in range(nx):
            for j in range(ny):
                if big.contains(Point((U_[i,j]+U_[i+1,j+1])/2,(V_[i,j]+V_[i+1,j+1])/2)): F+=[(I[i,j],I[i+1,j],I[i+1,j+1]),(I[i,j],I[i+1,j+1],I[i,j+1])]
        if not F: continue
        P=fmap(U_.ravel(),V_.ravel(),z.ravel()); F=np.array(F); o=fmap(np.array([x0]),np.array([y0]),np.array([1.]))[0]-fmap(np.array([x0]),np.array([y0]),np.array([0.]))[0]; n=np.cross(P[F[0,1]]-P[F[0,0]],P[F[0,2]]-P[F[0,0]]); F=F if n@o>0 else F[:,::-1]
        push(mat,P,F,np.tile([.5,.9,.3],(len(P),1)),np.stack([U_.ravel(),-V_.ravel()],1))
def plaster(mat,c,r,region,fmap,z=.022,seed=1):
    """what is left of an old coat of lime: ragged island that lies over the stones"""
    t=np.linspace(0,2*math.pi,46,endpoint=False); rr=1+.34*wob(np.stack([np.cos(t)*1.6+seed,np.sin(t)*1.6,0*t+seed],-1))+.10*wob(np.stack([np.cos(t)*7+seed,np.sin(t)*7,0*t],-1)); q=Polygon(np.stack([c[0]+r[0]*rr*np.cos(t),c[1]+r[1]*rr*np.sin(t)],1)).buffer(0).intersection(region)
    for p in polys(q): stone(mat,p,lambda u,v,h:fmap(u,v,h+z),depth=.05,r=.010,joint=0,out=.004,step=.09,chip=0,flat=.35)
def flags(mat,region,fmap,size=.62,**k):
    x0,y0,x1,y1=region.bounds; P=[]
    for i,y in enumerate(np.arange(y0-size,y1+size*1.5,size*.86)):
        for x in np.arange(x0-size,x1+size*1.5,size): P.append((x+(i%2)*size/2+rng.normal(0,size*.24),y+rng.normal(0,size*.2)))
    v=Voronoi(np.array(P))
    for r in v.point_region:
        q=v.regions[r]
        if -1 in q or not q: continue
        stone(mat,Polygon(v.vertices[q]).intersection(region),fmap,sink=max(0,rng.normal(0,.010)),**k)
def arch(mat,cx,sp,rx,ry,wid,fmap,n=11,key=.05,**k):
    """ring of wedge stones around an opening: centre cx, springing height sp, half axes rx, ry"""
    for i in range(n):
        a,b=math.pi*i/n,math.pi*(i+1)/n; w=wid+(key if i==n//2 else 0)+rng.uniform(-.015,.02); t=np.linspace(a,b,4); stone(mat,Polygon([(cx+rx*math.cos(x),sp+ry*math.sin(x)) for x in t]+[(cx+(rx+w)*math.cos(x),sp+(ry+w)*math.sin(x)) for x in t[::-1]]),fmap,**k)
def block(mat,c,size,yaw=0.,r=.02,n=5,rough=.012,chip=1,pitch=0.,roll=0.,g0=.45):
    """a free stone, all sides visible"""
    s=np.array(size)/2; r=min(r*rng.uniform(.6,1.4),s.min()*.6); V=[];F=[];idx={}; UV=[]; lax=int(np.argmax(s))
    for ax in range(3):
        u,v=(ax+1)%3,(ax+2)%3; nu=max(2,int(round(n*min(2.2,s[u]/s.min()*.8)))); nv=max(2,int(round(n*min(2.2,s[v]/s.min()*.8))))
        gu=np.concatenate([[-s[u]],np.linspace(-s[u]+r,s[u]-r,nu),[s[u]]]); gv=np.concatenate([[-s[v]],np.linspace(-s[v]+r,s[v]-r,nv),[s[v]]])
        for sg in(-1,1):
            I=np.zeros((len(gu),len(gv)),int)
            for i,a in enumerate(gu):
                for j,b in enumerate(gv):
                    p=np.zeros(3); p[ax]=sg*s[ax]; p[u]=a; p[v]=b; key=(ax,sg)+tuple(np.round(p,5))
                    if key not in idx: idx[key]=len(V); V.append(p); UV.append((p[v],p[u]) if u==lax else (p[u],p[v]))
                    I[i,j]=idx[key]
            for i in range(len(gu)-1):
                for j in range(len(gv)-1): q=[I[i,j],I[i+1,j],I[i+1,j+1],I[i,j+1]]; q=q if sg>0 else q[::-1]; F+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
    V=np.array(V); inn0=V.copy(); inn=np.clip(V,-s+r,s-r); d=V-inn; l=np.linalg.norm(d,axis=1,keepdims=True); V=inn+d/np.maximum(l,1e-9)*np.minimum(l,r); edge=(np.abs(d)>1e-6).sum(1); g=np.where(edge>=3,g0,np.where(edge==2,g0+.22,1.))
    o=rng.uniform(0,50,3); w=wob(V*4+o); V=V*(1+0*w[:,None])+(V/np.maximum(np.linalg.norm(V,axis=1,keepdims=True),1e-6))*w[:,None]*rough
    for _ in range(rng.poisson(chip)): e=s*rng.choice([-1,1],3); q=rng.uniform(.06,.14)*min(1,s.min()/.12); t=np.exp(-(np.linalg.norm(V-e,axis=1)/q)**2)[:,None]; V=V-t*(e/np.linalg.norm(e))*q*.6
    cy,sy=math.cos(math.radians(yaw)),math.sin(math.radians(yaw)); Ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]); cp,sp=math.cos(math.radians(pitch)),math.sin(math.radians(pitch)); Rx=np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]]); cr,sr=math.cos(math.radians(roll)),math.sin(math.radians(roll)); Rz=np.array([[cr,-sr,0],[sr,cr,0],[0,0,1]])
    rnd=rng.random(2); W=V@(Ry@Rx@Rz).T+np.array(c); F=np.array(F)
    # one normal per place, although each side has its own uv
    n0=np.cross(W[F[:,1]]-W[F[:,0]],W[F[:,2]]-W[F[:,0]]); kk=np.unique(np.round(inn0,4),axis=0,return_inverse=True)[1].ravel(); N=np.zeros((kk.max()+1,3))
    for q in range(3): np.add.at(N,kk[F[:,q]],n0)
    N=N[kk]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
    G.setdefault(mat,[]).append((W.astype(np.float32),N.astype(np.float32),np.stack([np.full(len(V),rnd[0]),g,np.full(len(V),rnd[1])],1).astype(np.float32),F,(np.array(UV)+rng.uniform(0,9,2)).astype(np.float32)))
def ringchain(u,v):
    """the binding rope: two flat ribbons that cross, held together by a ring at every crossing. u in metres along the band, v -1..1"""
    L=.60; k=u/L*math.pi; h=np.zeros_like(u)
    for s in(1,-1):
        c=s*.58*np.sin(k); sl=.58*math.pi/L*np.cos(k)*.21; d=np.abs(v-c)/(.20*np.sqrt(1+sl*sl)); over=.5+.5*s*np.cos(k); prof=np.clip((1-d)/.16,0,1)*(1-.42*np.clip(1-np.abs(d-.52)/.12,0,1)); h=np.maximum(h,prof*(.52+.42*over))
    x=(u/L-np.round(u/L))*L/.21; d=np.hypot(x,v/.98); ring=np.clip((1-np.abs(d-.60)/.15)/.35,0,1); top=np.sin(np.arctan2(v,x)*2+.6)>0; h=np.where(ring>0,np.where(top,np.maximum(h*(1-ring),ring),np.maximum(h,ring*.50)),h); return np.maximum(h,np.clip((np.abs(v)-.90)/.03,0,1)*.62)
def band(mat,u0,u1,v0,v1,fmap,relief=.045,cell=.0125,depth=.03,skip=(),cut=(),crack=0.,off=0.):
    """carved band in blocks; the drawing runs on unbroken. skip: doors. cut: places where the rope was hacked away"""
    E=[u0]; 
    while E[-1]<u1-.3: E.append(min(E[-1]+rng.uniform(.75,1.35),u1))
    E[-1]=u1; seg=[]
    for a,b in zip(E[:-1],E[1:]):
        P=[(a,b)]
        for q in skip: P=[t for a_,b_ in P for t in((a_,min(b_,q[0])),(max(a_,q[1]),b_)) if t[1]-t[0]>.06]
        seg+=P
    for a,b in seg:
        a+=.004; b-=.004; nu=max(4,int((b-a)/cell)); nv=max(8,int((v1-v0)/cell)); U,V_=np.meshgrid(np.linspace(a,b,nu+1),np.linspace(v0+.004,v1-.004,nv+1),indexing='ij'); t=(V_-(v0+v1)/2)/((v1-v0)/2); h=ringchain(U+off,t); W=np.stack([U*2.3+off,V_*3,0*U+3],-1); wear=np.clip(1.05-1.0*np.clip(wob(W)-.42+crack,0,1),.15,1); hk=np.ones_like(h)
        for c in cut: d=np.abs(U-c+.05*wob(np.stack([U*0+c,V_*14,0*U],-1))); hk=np.minimum(hk,np.clip((d-.09-.03*np.abs(wob(W*5)))/.03,0,1))
        ed=np.minimum(np.minimum(U-a,b-U),np.minimum(V_-v0,v1-V_)); z=depth+rng.normal(0,.004)+h*relief*wear*hk-(1-hk)*(.035+.02*wob(W*7))-.028*np.clip(1-ed/.014,0,1)+.0025*wob(np.stack([U*9,V_*9,0*U],-1)); g=np.clip(.22+.80*h*hk*wear,0,1)*np.clip(ed/.016,.3,1); rnd=(.30+.2*rng.random(),.3*rng.random())
        P=fmap(U.ravel(),V_.ravel(),z.ravel()); I=np.arange((nu+1)*(nv+1)).reshape(nu+1,nv+1); F=np.concatenate([np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,3)])
        o=fmap(np.array([a]),np.array([v0]),np.array([1.]))[0]-fmap(np.array([a]),np.array([v0]),np.array([0.]))[0]; n=np.cross(P[F[0,1]]-P[F[0,0]],P[F[0,2]]-P[F[0,0]]); F=F if n@o>0 else F[:,::-1]
        rim=np.concatenate([I[:,0],I[-1,1:],I[::-1,-1][1:],I[0,::-1][1:-1]]); m=len(rim); B=fmap(U.ravel()[rim],V_.ravel()[rim],np.full(m,-.05)); k=len(P); P=np.vstack([P,B]); R=[]
        for i in range(m): p,q=rim[i],rim[(i+1)%m]; R+=[(p,k+i,k+(i+1)%m),(p,k+(i+1)%m,q)]
        R=np.array(R); mid=P[I[nu//2,nv//2]]; nr=np.cross(P[R[:,1]]-P[R[:,0]],P[R[:,2]]-P[R[:,0]]); c=P[R].mean(1)-mid; c-=np.outer(c@o,o); bad=(nr*c).sum(1)<0; R[bad]=R[bad][:,::-1]; uv=np.stack([U.ravel(),-V_.ravel()],1)
        push('carved' if mat=='stone' else 'carvedf',P,np.vstack([F,R]),np.stack([np.full(len(P),rnd[0]),np.concatenate([g.ravel(),np.zeros(m)]),np.full(len(P),rnd[1])],1),np.vstack([uv,uv[rim]]))
def link(mat,c,d,twist,R=.050,r=.0125,n=12,m=6):
    """one chain link at c, its long side along d"""
    d=np.array(d,float); d/=np.linalg.norm(d); a=np.cross(d,[0,1,0] if abs(d[1])<.9 else [1,0,0]); a/=np.linalg.norm(a); b=np.cross(d,a); s=a*math.cos(twist)+b*math.sin(twist); w=np.cross(d,s); A,B=np.meshgrid(np.linspace(0,2*math.pi,n,endpoint=False),np.linspace(0,2*math.pi,m,endpoint=False),indexing='ij')
    x=(R*.62+r*np.cos(B))*np.cos(A); y=(R*1.25+r*np.cos(B))*np.sin(A); z=r*np.sin(B); P=x[...,None]*s+y[...,None]*d+z[...,None]*w; P=P.reshape(-1,3)+np.array(c); F=[]
    for i in range(n):
        for j in range(m): p,q,u,t=i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m; F+=[(p,q,u),(p,u,t)]
    F=np.array(F); q=P[F]; nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); ring=np.stack([(R*.62*np.cos(A))[...,None]*s+(R*1.25*np.sin(A))[...,None]*d],0).reshape(-1,3)+np.array(c); 
    if (nn*(q.mean(1)-ring[F].mean(1))).sum()<0: F=F[:,::-1]
    push(mat,P,F,np.tile([.5,1.,.5],(len(P),1)),np.stack([A.ravel()*.05,B.ravel()*.012],1))
def chain(mat,p0,p1,sag=0.,step=.098,to=1.):
    """hanging chain between two points. to<1: torn, ends in the air"""
    p0,p1=np.array(p0,float),np.array(p1,float); t=np.linspace(0,1,400); C=p0+(p1-p0)*t[:,None]; C[:,1]-=sag*4*t*(1-t); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]); n=int(L[-1]*to/step)
    for i in range(n): l=(i+.5)*step; q=np.array([np.interp(l,L,C[:,k]) for k in range(3)]); e=np.array([np.interp(l+.02,L,C[:,k]) for k in range(3)]); link(mat,q,e-q+[0,1e-6,1e-6],(i%2)*math.pi/2+.15*math.sin(i))
def rope(mat,p0,p1,sag=0.,r=.012,m=6,step=.10):
    """hemp line between two points"""
    p0,p1=np.array(p0,float),np.array(p1,float); n=max(2,int(np.linalg.norm(p1-p0)/step)); t=np.linspace(0,1,n+1); C=p0+(p1-p0)*t[:,None]; C[:,1]-=sag*4*t*(1-t); D=np.gradient(C,axis=0); D/=np.linalg.norm(D,axis=1,keepdims=True); A=np.cross(D,[0,1,0] if abs(D[0,1])<.9 else [1,0,0]); A/=np.linalg.norm(A,axis=1,keepdims=True); B=np.cross(D,A); a=np.linspace(0,2*math.pi,m+1); P=C[:,None]+r*(np.cos(a)[None,:,None]*A[:,None]+np.sin(a)[None,:,None]*B[:,None]); I=np.arange((n+1)*(m+1)).reshape(n+1,m+1); F=np.concatenate([np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[1:,:-1]],-1).reshape(-1,3)]); P=P.reshape(-1,3); q=P[F]; nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); cc=np.repeat(C,m+1,0)[F].mean(1)
    if (nn*(q.mean(1)-cc)).sum()<0: F=F[:,::-1]
    push(mat,P,F,np.tile([.5,1.,.5],(len(P),1)),np.stack([np.tile(a*r,n+1),np.repeat(t*np.linalg.norm(p1-p0),m+1)],1))
def beam(mat,p0,p1,w,h,**k):
    p0,p1=np.array(p0,float),np.array(p1,float); d=p1-p0; l=np.linalg.norm(d); d/=l; block(mat,(p0+p1)/2,(w,h,l),yaw=math.degrees(math.atan2(d[0],d[2])),pitch=-math.degrees(math.asin(d[1])),**k)
def lathe(mat,c,prof,n=20,tilt=0.,yaw=0.):
    """turned shape from a (radius, height) outline"""
    prof=np.array(prof,float); a=np.linspace(0,2*math.pi,n+1); P=np.stack([np.outer(prof[:,0],np.cos(a)),np.repeat(prof[:,1:2],n+1,1),np.outer(prof[:,0],np.sin(a))],-1); m=len(prof); I=np.arange(m*(n+1)).reshape(m,n+1); F=np.concatenate([np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,3)]); q=P.reshape(-1,3); t,y=math.radians(tilt),math.radians(yaw); R=np.array([[math.cos(y),0,math.sin(y)],[0,1,0],[-math.sin(y),0,math.cos(y)]])@np.array([[1,0,0],[0,math.cos(t),-math.sin(t)],[0,math.sin(t),math.cos(t)]])
    push(mat,q@R.T+np.array(c),F,np.tile([.5,1.,.5],(len(q),1)),np.stack([np.tile(a*.3,m),np.repeat(prof[:,1],n+1)],1))
class Pile:
    """keeps count of what already lies there, so that every stone rests on something"""
    def __init__(s,x0,z0,x1,z1,y=0.,c=.05): s.o=(x0,z0); s.c=c; s.h=np.full((int((x1-x0)/c)+1,int((z1-z0)/c)+1),y,float)
    def drop(s,mat,x,z,size,ground=None,cap=9.,**k):
        w=max(size[0],size[2])/2; i0,i1=int((x-w*.7-s.o[0])/s.c),int((x+w*.7-s.o[0])/s.c)+1; j0,j1=int((z-w*.7-s.o[1])/s.c),int((z+w*.7-s.o[1])/s.c)+1; q=s.h[max(i0,0):max(i1,1),max(j0,0):max(j1,1)]
        if q.size==0: return
        y=np.percentile(q,70) if ground is None else max(np.percentile(q,70),ground)
        if y>cap: return
        block(mat,(x,y+size[1]*.36,z),size,yaw=rng.uniform(0,360),pitch=rng.normal(0,11),roll=rng.normal(0,11),**k); q[:]=np.maximum(q,y+size[1]*.78)
