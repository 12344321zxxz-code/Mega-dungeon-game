"""7.d: the improved look test. Same rooms, same cameras as scene.py; new walls, rock, light. python3 tools/look/after.py"""
import sys,math,json,os; sys.argv=['x','after']
import numpy as np,cv2,scipy.ndimage as ND
from scipy.spatial import cKDTree
import scene as S; from scene import *; import stones as T; from stones import sbox,Polygon,Point,unary_union,rng
from build import box,cyl,vault,U,M,rubble_cut
HF=.012
def ell(cx,sp,rx,ry,y0=0,n=24): return Polygon([(cx-rx,y0),(cx+rx,y0),(cx+rx,sp)]+[(cx+rx*math.cos(t),sp+ry*math.sin(t)) for t in np.linspace(0,math.pi,n)[1:-1]]+[(cx-rx,sp)])
st=lambda *a:np.stack(np.broadcast_arrays(*a),1)
px=lambda x0,s:(lambda u,v,z:st(x0+s*z,v,u)); pz=lambda z0,s:(lambda u,v,z:st(u,v,z0+s*z)); floor=lambda y:(lambda u,v,z:st(u,y+z,v)); ceil=lambda y:(lambda u,v,z:st(u,y-z,v))
def vmap(cx,sp,rx,ry):
    """barrel vault: u = length along the curve, v = along the axis"""
    t=np.linspace(0,math.pi,400); X=cx-rx*np.cos(t); Y=sp+ry*np.sin(t); L=np.concatenate([[0],np.cumsum(np.hypot(np.diff(X),np.diff(Y)))]); 
    def f(u,v,z): a=np.interp(u,L,t); nx,ny=np.cos(a)/rx,-np.sin(a)/ry; l=np.hypot(nx,ny); return cx-rx*np.cos(a)+nx/l*z,sp+ry*np.sin(a)+ny/l*z,v
    return f,L[-1]
# ================= crypt
f,L=vmap(5.5,2.7,3.5,1.7); T.wall('stone',sbox(0,2,L,9),lambda u,v,z:st(*f(u,v,z)),ch=(.24,.40),ln=(.45,.95),depth=.06,out=.018,chip=.25,step=.13)
BND=(1.62,1.98); cut=lambda r:r.difference(sbox(-50,BND[0],50,BND[1]))
doorA=ell(5.7,1.9,.95,.75); lun=ell(5.5,2.7,3.5,1.7); ringA=ell(5.7,1.9,1.27,1.07,-1)
T.wall('stone',cut(sbox(2,0,9,2.7)),px(2,1),ch=(.30,.44),ln=(.5,1.05)); T.wall('stone',cut(sbox(2,0,9,2.7)).difference(ringA),px(9,-1),ch=(.30,.44),ln=(.5,1.05))
niche=ell(5.5,2.35,.85,.75); T.wall('stone',cut(lun).difference(ell(5.5,2.35,1.17,1.07,-1)),pz(2,1),ch=(.30,.44),ln=(.5,1.05)); T.wall('stone',cut(lun),pz(9,-1),ch=(.30,.44),ln=(.5,1.05))
T.arch('stone',5.7,1.9,.95,.75,.32,px(9,-1),n=11,out=.05,depth=.3)
for s in(-1,1):
    for y in np.arange(0,1.9,.475): T.stone('stone',sbox(5.7+s*.95-(0 if s>0 else .32+.05*(y%.95>.1)),y,5.7+s*.95+(0 if s<0 else .32+.05*(y%.95>.1)),y+.475),px(9,-1),depth=.3,out=.05)
for q in ((2.02,8.98,px(2,1),()),(2.02,8.98,px(9,-1),((4.35,7.05),)),(2.02,8.98,pz(2,1),((4.33,6.67),)),(2.02,8.98,pz(9,-1),())): T.band('stone',q[0],q[1],*BND,q[2],skip=q[3])
# niche of the king: behind the fire
T.arch('stone',5.5,2.35,.85,.75,.32,pz(2,1),n=11,out=.05,depth=.2); 
for s in(-1,1):
    for y in np.arange(0,2.35,.47): T.stone('stone',sbox(5.5+s*.85-(0 if s>0 else .32),y,5.5+s*.85+(0 if s<0 else .32),y+.47),pz(2,1),depth=.2,out=.05)
nf,nl=vmap(5.5,2.35,.85,.75); T.wall('stone',sbox(0,1.0,nl,2.0),lambda u,v,z:st(*nf(u,v,z)),ch=(.26,.34),ln=(.3,.5),depth=.05,out=.01); T.wall('stone',niche,pz(1.0,1),ch=(.3,.42),ln=(.35,.6)); T.wall('stone',sbox(1.0,0,2.0,2.35),px(4.65,1),ch=(.3,.42),ln=(.4,.6)); T.wall('stone',sbox(1.0,0,2.0,2.35),px(6.35,-1),ch=(.3,.42),ln=(.4,.6)); T.block('stone',(5.5,.16,1.52),(1.66,.34,.96),n=5)
hole=unary_union([sbox(x-.46,z-.46,x+.46,z+.46) for x in(3.6,7.4) for z in(3.6,7.4)]); T.flags('floor',sbox(2,2,9,9).difference(hole),floor(0),size=.78,depth=.05,out=.012,joint=.03,r=.02,chip=.8,step=.13,flat=.45)
def pillar(x,z,h):
    T.block('stone',(x,.13,z),(.98,.28,.98),n=5); T.block('stone',(x,.36,z),(.84,.2,.84),n=4); y=.46
    while y<h-.62: k=min(rng.uniform(.42,.58),h-.55-y); T.block('stone',(x+rng.normal(0,.006),y+k/2,z+rng.normal(0,.006)),(.64,k-.012,.64),yaw=rng.normal(0,.7),n=5); y+=k
    T.block('stone',(x,h-.46,z),(.74,.16,.74)); T.block('stone',(x,h-.24,z),(.92,.30,.92),n=5)
vy=lambda x:2.7+1.7*math.sqrt(max(0,1-((x-5.5)/3.5)**2))
for z in (3.6,7.4):
    for x in (3.6,7.4): pillar(x,z,3.10); 
    # heavy rib from pillar to pillar, and from the pillars to the walls
    cx,rx,ry=5.5,1.62,1.06
    for dz in(-.27,.27): T.arch('stone',cx,3.1,rx,ry-.02,.30,pz(z+dz,1 if dz>0 else -1),n=9,out=.02,depth=.1)
    rf,rl=vmap(cx,3.1,rx,ry); T.wall('stone',sbox(0,z-.26,rl,z+.26),lambda u,v,q_:st(*rf(u,v,q_)),ch=(.52,.52),ln=(.45,.6),depth=.05,out=.012)
    for x_ in(3.40,7.60): T.block('stone',(x_,3.30,z),(.52,.42,.56),n=5)
    for a,b in((2.0,3.2),(7.8,9.0)): T.block('stone',((a+b)/2,2.98,z),(b-a+.1,.42,.5),n=5)
for k,(x,z) in enumerate(((5.5,7.4),(5.5,3.6))): T.chain('iron',x+(.35 if k else -.9),4.05,2.35 if k else 2.75,z+(.0 if k else -1.1))
T.block('stone',(5.5,.12,5.5),(2.74,.26,2.34),n=6); T.block('stone',(5.5,.50,5.5),(2.26,.56,1.86),n=6); T.block('stone',(5.5,.87,5.5),(2.56,.20,2.10),n=7,r=.045,chip=3)
for x0,m in((4.36,None),):
    for s in(-1,1): T.band('stone',4.42,6.58,.30,.70,pz(5.5+s*.93,s),relief=.03); T.band('stone',4.62,6.38,.30,.70,px(5.5+s*1.13,s),relief=.03)
T.band('stone',4.55,6.45,5.15,5.85,lambda u,v,z:st(u,.965+z,v),relief=.035,depth=.004)
# ================= corridor
cf,cl=vmap(5.7,1.9,.95,.75)
for z0,s in((4.75,1),(6.65,-1)): T.wall('stone',sbox(9.05,0,14,1.9),pz(z0,s),ch=(.28,.42),ln=(.42,.9))
T.wall('stone',sbox(0,9.05,cl,14),lambda u,v,z:(lambda a,b,c:st(c,b,a))(*cf(u,v,z)),ch=(.24,.36),ln=(.4,.8),depth=.05,out=.018); T.flags('floor',sbox(9,4.75,14,6.65),floor(0),size=.62,depth=.05,out=.014,joint=.03,r=.02,flat=.5)
# ================= daylight room: rougher, smaller stones, a later age
dw=ell(18,2.0,.8,.7); sl=[Polygon([(x-.5,1.45),(x+.5,1.45),(x+.5,3.3),(x+.28,3.55),(x-.28,3.55),(x-.5,3.3)]) for x in (15.4,20.6)]; K=dict(ch=(.15,.30),ln=(.22,.62),out=.035,joint=.028,step=.09,chip=.7)
T.wall('rubble',sbox(1.5,0,9.5,4.6).difference(ell(5.7,1.9,1.25,1.05,-1)),px(14,1),**K); T.wall('rubble',sbox(1.5,0,9.5,4.6),px(22,-1),**K); T.wall('rubble',sbox(14,0,22,4.6),pz(1.5,1),**K); T.wall('rubble',sbox(14,0,22,4.6).difference(unary_union([ell(18,2.0,1.1,1.0,-1)]+[q.buffer(.16,join_style=2) for q in sl])),pz(9.5,-1),**K)
T.arch('stone',5.7,1.9,.95,.75,.30,px(14,1),n=9,out=.05,depth=.3); T.arch('stone',18,2.0,.8,.7,.30,pz(9.5,-1),n=9,out=.05,depth=.3)
for s in(-1,1):
    for y in np.arange(0,1.9,.475): T.stone('stone',sbox(5.7+s*.95-(0 if s>0 else .3),y,5.7+s*.95+(0 if s<0 else .3),y+.475),px(14,1),depth=.3,out=.05)
    for y in np.arange(0,2.0,.5): T.stone('stone',sbox(18+s*.8-(0 if s>0 else .3),y,18+s*.8+(0 if s<0 else .3),y+.5),pz(9.5,-1),depth=.3,out=.05)
for q in sl:
    x=q.centroid.x; T.block('stone',(x,1.36,9.50),(1.35,.20,.26)); T.block('stone',(x,3.68,9.50),(1.35,.26,.24))
    for s in(-1,1):
        for y in(1.72,2.24,2.76,3.28): T.block('stone',(x+s*.58,y,9.52),(.17,.50,.2))
T.flags('floor',sbox(14,1.5,22,9.5),floor(0),size=.95,depth=.05,out=.016,joint=.035,r=.022,chip=1,step=.14,flat=.5)
# roof: planks over beams, broken in the corner
bad=[(15.6,3.1,1.55),(16.7,2.6,1.1)]; z=1.5
while z<9.5:
    w=min(rng.uniform(.2,.31),9.5-z); x=14.0
    while x<22:
        l=min(rng.uniform(2.2,4.2),22-x); e=x+l; hit=[b for b in bad if abs(z+w/2-b[1])<b[2]*.8 and x<b[0]+b[2] and e>b[0]-b[2]]
        if hit: a_=max(b[0]+b[2]*rng.uniform(.7,1.15) for b in hit); seg=[(a_,e)] if e-a_>.3 else []
        else: seg=[(x,e)]
        for a,b in seg: T.block('wood',((a+b)/2,4.60+rng.normal(0,.006),z+w/2),(b-a-.01,.045,w-.012),r=.008,rough=.003,n=2,chip=0,roll=rng.normal(0,.25))
        x=e
    z+=w
for x in (17.9,19.6,21.2): T.block('wood',(x,4.40,5.5),(.27,.32,8.1),r=.03,rough=.012,n=4)
T.block('wood',(16.25,4.40,6.6),(.26,.32,5.9),r=.03,rough=.012); T.block('wood',(16.5,2.05,3.4),(.24,.28,4.6),yaw=14,pitch=52,r=.03,rough=.012); T.block('wood',(15.1,.35,4.9),(.2,.18,2.6),yaw=70,pitch=9,r=.02,rough=.01)
for p in ((21.7,9.2),(14.3,9.2)): T.block('wood',(p[0],2.2,p[1]-.05),(.24,4.4,.24),r=.03,rough=.01)
for _ in range(46): # fallen roof
    a=rng.uniform(0,6.28); d=abs(rng.normal(0,1.0)); s=rng.uniform(.12,.42)*(1.2-.25*min(d,2)); h=max(0,.75-.55*d); T.block('rubble',(15.7+d*math.cos(a)*1.05,s*.32+h*rng.uniform(.3,1),3.0+d*math.sin(a)*.95 if 3.0+d*math.sin(a)*.95>1.8 else 2.1),(s*1.3,s*.75,s),yaw=rng.uniform(0,360),pitch=rng.normal(0,16),roll=rng.normal(0,16),n=3,rough=.02,chip=2)
def scree(mat,n,fx,fz,lo,hi):
    for _ in range(n): s=rng.uniform(lo,hi)**1.0; T.block(mat,(fx(),s*.28,fz()),(s*1.3,s*.7,s),yaw=rng.uniform(0,360),pitch=rng.normal(0,14),roll=rng.normal(0,14),n=2,rough=.02,chip=1)
scree('stone',26,lambda:rng.choice([2.12,8.88])+rng.normal(0,.12),lambda:rng.uniform(2.3,8.7),.04,.17); scree('rubble',30,lambda:rng.uniform(14.3,21.7),lambda:rng.choice([1.7,9.3])+rng.normal(0,.15),.04,.16); scree('stone',14,lambda:rng.uniform(9.3,13.8),lambda:rng.choice([4.86,6.54])+rng.normal(0,.05),.03,.12)
# ================= front: masonry built into the cliff, door with king's band, worn steps
t=np.linspace(0,1,15); top=[(14.0+8.2*a,4.9+1.0*math.sin(a*9)+.7*math.sin(a*23+1)-1.8*abs(a-.5)) for a in t[::-1]]; front=Polygon([(13.4,-.3),(22.8,-.3)]+top).buffer(0)
rf_=unary_union([ell(18,2.0,1.17,1.07,-1)]+[Polygon([(x-.34,1.35),(x+.34,1.35),(x+.34,3.65),(x-.34,3.65)]) for x in(15.4,20.6)]+[sbox(16.4,3.2,19.6,3.78)])
T.wall('front',front.difference(rf_),pz(11.15,1),ch=(.30,.52),ln=(.45,1.15),out=.05,joint=.03,chip=1.0,depth=.16,r=.045)
T.arch('front',18,2.0,.8,.7,.38,pz(11.15,1),n=11,out=.05,depth=.5,key=.10,r=.04)
for s in(-1,1):
    for i,y in enumerate(np.arange(0,2.0,.5)): w=.38+.14*(i%2); T.stone('front',sbox(18+s*.8-(0 if s>0 else w),y,18+s*.8+(0 if s<0 else w),y+.5),pz(11.15,1),depth=.5,out=.07,r=.04)
T.block('front',(18,3.87,11.28),(3.7,.20,.62),r=.04,n=5,chip=3); T.band('front',16.42,19.58,3.24,3.76,pz(11.17,1),relief=.05,cell=.016,depth=.05)
for x in(15.4,20.6):
    T.block('front',(x,1.28,11.2),(.95,.18,.36)); T.block('front',(x,3.72,11.2),(.95,.26,.32)); 
    for s in(-1,1):
        for y in(1.62,2.12,2.62,3.14): T.block('front',(x+s*.27,y,11.14),(.2,.49,.3))
    for dx in(-.09,.09): T.block('iron',(x+dx,2.45,11.05),(.028,2.3,.028),r=.008,n=2,rough=.002,chip=0)
T.block('front',(18,-.02,11.75),(2.5,.24,.74),r=.05,n=5,chip=3); T.block('front',(18.05,-.13,12.35),(2.9,.24,.8),r=.05,n=5,chip=3,yaw=1.5)
for s in(-1,1): T.block('front',(18+s*2.0,.30,11.75),(.9,.7,.9),r=.05,n=5); T.block('front',(18+s*2.0,.76,11.75),(.74,.24,.74),r=.05,n=4)
def ruin(a,b,hf,t=.72):
    l=math.hypot(b[0]-a[0],b[1]-a[1]); d=((b[0]-a[0])/l,(b[1]-a[1])/l); yaw=-math.degrees(math.atan2(d[1],d[0])); y=-.25; r=0
    while y<3:
        u=-rng.uniform(0,.5); h=rng.uniform(.24,.38); any_=0
        while u<l:
            w=rng.uniform(.34,.85); m=u+w/2
            if 0<m<l and y+h*.6<hf(m)+rng.normal(0,.12):
                any_=1; e=hf(m)-y<.55
                for q in((-t/4,t/4) if rng.random()<.6 else (0,)): T.block('front',(a[0]+d[0]*m-d[1]*q+rng.normal(0,.012+.03*e),y+h/2,a[1]+d[1]*m+d[0]*q+rng.normal(0,.012+.03*e)),(w-.02,h-.015,(t/2 if q else t)-.02),yaw=yaw+rng.normal(0,.6+3*e),n=3,rough=.014,chip=1)
            u+=w
        if not any_: break
        y+=h; r+=1
ruin((24,17),(31,15.5),lambda u:2.0-.24*u+.4*math.sin(u*2.1)); ruin((31,15.5),(32.2,21),lambda u:.7+.35*math.sin(u*1.7))
for _ in range(34): s=rng.uniform(.10,.42); T.block('front',(rng.uniform(23.4,31),s*.2,16.6+rng.normal(0,.9)),(s*1.4,s*.8,s),yaw=rng.uniform(0,360),pitch=rng.normal(0,12),roll=rng.normal(0,12),n=3,rough=.02,chip=1)
# ================= rock: upright blocks (cells stretched in y), cut by strata that stand forward or back
def terrain2():
    R=S.R; xs,ys,zs=np.arange(X0,X1,R),np.arange(Y0,Y1,R),np.arange(Z0,Z1,R); Y,Z,X=np.meshgrid(ys,zs,xs,indexing='ij',sparse=False); sh=Y.shape
    def vn(cell,seed,o=3):
        r=np.random.default_rng(seed); v=np.zeros(sh,np.float32); a=1.; s=0
        for k in range(o): n=[max(2,int(np.ceil(d*R/cell*2**k))+3) for d in sh]; g=r.uniform(-1,1,n).astype(np.float32); c=np.meshgrid(*[np.arange(d)*R/cell*2**k for d in sh],indexing='ij'); v+=a*ND.map_coordinates(g,c,order=1); s+=a; a*=.5
        return v/s*1.6
    n1,n2,n3=vn(6,1),vn(1.7,2,2),vn(11,3,2); wx,wz=n1*.7,n3*.8; d=np.maximum.reduce([10.75-Z,X-33.0+0*Y,Z-33.0])
    near=np.abs(d)<9
    def cells(size,stretch,seed):
        r=np.random.default_rng(seed); q=np.stack([(X+wx)[near],((Y+.35*X+.2*Z+n1*.6)/stretch)[near],(Z+wz)[near]],1)/size; lo,hi=q.min(0)-1,q.max(0)+1; n=int(np.prod(hi-lo)); p=r.uniform(lo,hi,(n,3)); D,I=cKDTree(p).query(q,k=2,workers=-1); h=r.uniform(-1,1,n); t=r.normal(0,.5,(n,3)); o=np.zeros(sh,np.float32); e=np.full(sh,1.,np.float32); o[near]=h[I[:,0]]+((q-p[I[:,0]])*t[I[:,0]]).sum(1); e[near]=D[:,1]-D[:,0]; return o,e
    a,ea=cells(3.4,2.1,5); b,eb=cells(1.25,1.7,6); per=3.4; q=Y+.32*X*.35+.9*n3; k=np.floor(q/per).astype(int); ph=q/per-k; r=np.random.default_rng(8); sb=r.uniform(-.55,.55,64)[k%64]; ledge=np.where(ph>.88,(ph-.88)/.12*.35,0)
    hgt=np.clip((Y-2.5)/4,.0,1); front=np.exp(-((X-18)/5.2)**4)*np.clip((6.6-Y)/1.2,0,1)                                                          # calm where the masonry stands
    back=np.maximum(Y-6.5,0)*.26; crack=lambda e,w:np.clip(1-e/w,0,1)**2
    rock=d-back+(1-front)*(a*1.15+b*.42+sb*.9-ledge-crack(ea,.16)*.9-crack(eb,.12)*.22+n2*.16)*np.clip(.35+hgt,0,1)-front*.05
    cone=.9*np.exp(-np.maximum(-d-.0,0)/1.5)*np.clip(1-front*1.4,0,1)*(.6+.5*n1[0:1]); ground=Y-(.10*n3[0:1]+.05*n1[0:1]+.03*n2[0:1]+np.where(d<0,cone[0:1]*(1),.6))                                     # broken stone piles up at the foot
    pa=np.exp(-((X-18-.35*(Z-11)-1.2*np.sin(Z*.35))/1.1)**2)*(Z>11); ground=ground+.07*pa
    s=np.maximum(rock,-ground); m=.5; car=lambda a,b,c,x,y,z:np.maximum.reduce([a-X,X-x,b-Y,Y-y,c-Z,Z-z])
    for bx in [(2-m,-m,2-m,9+m,4.4+m,9+m),(4.2,-m,.7,6.8,3.5,2.5),(9,-m,4.75-m,14,2.7+m,6.65+m),(14-m,-m,1.5-m,22+m,4.75+m*.5,9.5+m),(17.2-m,-m,9,18.8+m,2.7+m,12.2)]: s=np.minimum(s,car(*bx))
    s=np.minimum(s,car(14.6,4,1.9,16.9,16,3.9)); s=np.minimum(s,car(14.9,1.3,9.4,15.9,3.6,12)); s=np.minimum(s,car(20.1,1.3,9.4,21.1,3.6,12)); s=np.where((Y<-.02)&(Z>10.2)&(Z<12.4)&(X>16.4)&(X<19.6)&(Y>-.6),np.maximum(s,.03),s)
    s[-2:]=-1; s[:,:2]=-1; s[:,:,:2]=-1; s[:,:,-2:]=-1; s[:,-2:]=-1; return -s.astype(np.float32),xs,ys,zs
def write_stones():
    bl=bytearray(); meta=[]; tot=0
    for mat,l in T.G.items():
        cells={}
        for it in l: c=it[0].mean(0); cells.setdefault((int(c[0]//7),int(c[2]//7)),[]).append(it)
        for k,q in cells.items():
            o=0; P=[];N=[];C=[];F=[]
            for p,n,c,f in q: P.append(p);N.append(n);C.append(c);F.append(f+o); o+=len(p)
            P=np.vstack(P).astype(np.float32);N=np.vstack(N).astype(np.float32);C=np.vstack(C);F=np.vstack(F).astype(np.uint32); C=np.concatenate([np.clip(C*255,0,255),np.full((len(C),1),255)],1).astype(np.uint8)
            meta.append(dict(mat=mat,nv=len(P),ni=int(F.size),o=len(bl))); bl+=P.tobytes()+N.tobytes()+C.tobytes()+F.tobytes(); tot+=len(F)
    open(f'{S.OUT}/stones.bin','wb').write(bl); json.dump(meta,open(f'{S.OUT}/stones.json','w')); print('stones',sum(len(l) for l in T.G.values()),'tris',tot,{m:sum(len(i[3]) for i in l) for m,l in T.G.items()})
def backing():
    """earth and mortar behind the stones: the old shells, pushed back 6 cm"""
    e=.06; big=lambda m:U([m.translate([dx,dy,dz]) for dx in(-e,e) for dy in(-e*.7,e) for dz in(-e,e)]+[m]); S.P.clear(); nich=vault(4.65,6.35,0,2.35,.75,'z',1.0,2.2); pl=U([box(x-.29,-.2,z-.29,x+.29,2.95,z+.29) for x in(3.6,7.4) for z in(3.6,7.4)])
    S.shell('mortar',big(A+COR+nich)-pl,[((14.2+e,5.7),(1,0))]); S.shell('mortar',big(RB+box(13.8,0,4.75,14.3,1.9,6.65)+box(17.2,0,9.4,18.8,2.0,10.3)+U(HOLE)+U(SLIT)+vault(4.75,6.65,0,1.9,.75,'x',13.8,14.3)+vault(17.2,18.8,0,2.0,.7,'z',9.4,11.4)),[((13.8-e,5.7),(1,0)),((18,11.4+e),(0,1))])
    S.built()
if __name__=='__main__':
    V,xs,ys,zs=terrain2(); rock(V,xs,ys,zs); write_stones()
    # solids for the light grid
    S.P.append(('stone',U([box(16.8,3.8,10.9,19.8,4,11.6)]),{})); C=[]
    for i,(x,y,z) in enumerate([(4.62,1.22,4.75),(4.8,1.16,4.62),(6.42,1.2,6.25),(2.45,.35,8.3),(2.6,.28,8.45),(8.6,.4,2.5),(8.35,.3,2.4),(9.35,.25,4.98),(13.6,.3,6.45)]): C.append(dict(id=f'c{i}',p=[x,y+.12,z],c=[1.,.56,.24],e=.55,r=4.5,flicker=.25))
    f=[dict(id='crypt',p=[5.5,.62,3.0],c=[1.,.50,.20],e=8.5,r=10.,flicker=.35)]+C
    L=json.load(open(f'{H}/../../game/data/lights.json')); src=dict(sun_color=[1.,.90,.76],sun_energy=7.0,sky_zenith=[.42,.50,.60],sky_horizon=[.70,.74,.76],sky_energy=1.7); L.update(src); tmp=f'{H}/../../game/data/lights.json'; old=open(tmp).read(); open(tmp,'w').write(json.dumps(L))
    try: bake(V,xs,ys,zs,PR=.5,rays=128,fires=f)
    finally: open(tmp,'w').write(old)
    backing(); scatter()
