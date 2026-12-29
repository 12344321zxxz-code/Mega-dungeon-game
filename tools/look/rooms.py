"""7.g: second improved version of the look test, after three critics (docs/07-look-plan-2.md). python3 tools/look/rooms.py -> game/assets/look/after"""
import sys,math,json,os; sys.argv=['x','after']
import numpy as np,cv2,scipy.ndimage as ND
from scipy.spatial import cKDTree
import scene as S; from scene import *; import stones as T; from stones import sbox,Polygon,Point,unary_union,rng,Pile
from build import box,cyl,vault,U,M,rubble_cut
def ell(cx,sp,rx,ry,y0=0,n=24): return Polygon([(cx-rx,y0),(cx+rx,y0),(cx+rx,sp)]+[(cx+rx*math.cos(t),sp+ry*math.sin(t)) for t in np.linspace(0,math.pi,n)[1:-1]]+[(cx-rx,sp)])
st=lambda *a:np.stack(np.broadcast_arrays(*a),1)
px=lambda x0,s:(lambda u,v,z:st(x0+s*z,v,u)); pz=lambda z0,s:(lambda u,v,z:st(u,v,z0+s*z)); floor=lambda y:(lambda u,v,z:st(u,y+z,v))
def vmap(cx,sp,rx,ry):
    t=np.linspace(0,math.pi,400); X=cx-rx*np.cos(t); Y=sp+ry*np.sin(t); L=np.concatenate([[0],np.cumsum(np.hypot(np.diff(X),np.diff(Y)))])
    def f(u,v,z): a=np.interp(u,L,t); nx,ny=np.cos(a)/rx,-np.sin(a)/ry; l=np.hypot(nx,ny); return cx-rx*np.cos(a)+nx/l*z,sp+ry*np.sin(a)+ny/l*z,v
    return f,L[-1]
alongz=lambda f:(lambda u,v,z:st(*f(u,v,z))); alongx=lambda f:(lambda u,v,z:(lambda a,b,c:st(c,b,a))(*f(u,v,z)))
PROXY=[]; pb=lambda *a:PROXY.append(box(*a))
def jamb(mat,c,half,h,w,fmap,out=.05,depth=.3,course=.48,r=.03):
    for s in(-1,1):
        n=max(1,round(h/course)); 
        for i in range(n): ww=w*(1.35 if i%2 else 1.); a=c+s*half; T.stone(mat,sbox(a if s>0 else a-ww,h*i/n,a+ww if s>0 else a,h*(i+1)/n),fmap,depth=depth,out=out,r=r)
# ================================================================ crypt: huge raw base, dressed frames, smaller stones above
BIG=[(1.2,(.95,1.2),(1.0,1.9))]; Z=dict(zones=BIG,ch=(.32,.48),ln=(.45,1.05),mix=.16); BND=(1.20,1.62); cut=lambda r:r.difference(sbox(-50,BND[0],50,BND[1]))
f,L=vmap(5.5,2.7,3.5,1.7); T.wall('stone_v',sbox(0,2,L,9),alongz(f),ch=(.30,.50),ln=(.5,1.15),depth=.06,out=.02,chip=.4,step=.14,mix=.12); T.mortar('mortar',sbox(0,2,L,9),alongz(f),cell=.16,hi=-.022)
dA=ell(5.7,1.9,1.27,1.07,-1); lun=ell(5.5,2.7,3.5,1.7); nic=ell(5.5,2.35,1.2,.95); nicR=ell(5.5,2.35,1.54,1.29,-1)
for reg,fm,hole,sd in((sbox(2,0,9,2.7),px(2,1),None,1),(sbox(2,0,9,2.7),px(9,-1),dA,2),(lun,pz(2,1),nicR,3),(lun,pz(9,-1),None,4)):
    r=reg if hole is None else reg.difference(hole); T.wall('stone',cut(r),fm,**Z); T.mortar('mortar',reg if hole is None else reg.difference(ell(5.7,1.9,.95,.75,-1) if hole is dA else nic),fm,hi=-.018,seed=sd)
T.arch('stone',5.7,1.9,.95,.75,.34,px(9,-1),n=11,out=.05,depth=.3); jamb('stone',5.7,.95,1.9,.30,px(9,-1))
T.arch('stone',5.5,2.35,1.2,.95,.36,pz(2,1),n=13,out=.05,depth=.2,key=.10); jamb('stone',5.5,1.2,2.35,.32,pz(2,1),depth=.2)
# the rope runs once around the room, unbroken; beside the tomb's head it was hacked through
K=dict(relief=.05); T.band('stone',2.03,8.97,*BND,px(2,1),off=0.,crack=.05,**K); T.band('stone',2.03,8.97,*BND,pz(9,-1),off=1.1,cut=(6.9,),crack=.25,**K); T.band('stone',2.03,8.97,*BND,px(9,-1),skip=((4.30,7.10),),off=2.3,crack=.10,**K); T.band('stone',2.03,8.97,*BND,pz(2,1),skip=((3.86,7.14),),off=.4,crack=.35,cut=(3.2,),**K)
# niche
nf,nl=vmap(5.5,2.35,1.2,.95); T.wall('stone',sbox(0,.35,nl,2.0),alongz(nf),ch=(.3,.42),ln=(.35,.6),depth=.05,out=.012); T.wall('stone_n',nic,pz(.35,1),zones=BIG,ch=(.34,.5),ln=(.45,.8)); T.wall('stone',sbox(.35,0,2.0,2.35),px(4.3,1),ch=(.4,.6),ln=(.5,.9)); T.wall('stone',sbox(.35,0,2.0,2.35),px(6.7,-1),ch=(.4,.6),ln=(.5,.9)); T.block('stone',(5.5,.10,1.30),(2.34,.22,1.86),n=6,r=.03,chip=3); T.block('stone',(5.5,.32,1.26),(2.0,.24,1.60),n=6,r=.03,chip=3)
pil=[(x,z) for x in(3.6,7.4) for z in(3.6,7.4)]; hole=unary_union([sbox(x-.46,z-.46,x+.46,z+.46) for x,z in pil]+[sbox(4.2,4.4,6.8,6.6)])
T.slabs('floor',sbox(2,2,9,9).difference(hole),floor(0),depth=.05,out=.010,joint=.026,r=.016,chip=.8,step=.13,flat=.5); T.mortar('earth',sbox(2,2,9,9),floor(0),lo=-.05,hi=.002,cell=.10,seed=5)
def pillar(x,z,h):
    T.block('stone',(x,.15,z),(1.0,.32,1.0),n=6,r=.03,chip=2); T.block('stone',(x,.40,z),(.84,.2,.84),n=5); y=.50
    while y<h-.62:
        k=min(rng.uniform(.42,.78),h-.55-y); w=.64
        if rng.random()<.45: s=rng.uniform(.4,.6)*w; o=rng.random()<.5; T.block('stone',(x-w/2+s/2 if o else x,y+k/2,z if o else z-w/2+s/2),((s if o else w)-.006,k-.012,(w if o else s)-.006),n=5); T.block('stone',(x+s/2 if o else x,y+k/2,z if o else z+s/2),((w-s if o else w)-.006,k-.012,(w if o else w-s)-.006),n=5)
        else: T.block('stone',(x+rng.normal(0,.006),y+k/2,z+rng.normal(0,.006)),(w,k-.012,w),yaw=rng.normal(0,.7),n=6)
        y+=k
    T.block('stone',(x,h-.46,z),(.76,.16,.76)); T.block('stone',(x,h-.24,z),(.94,.30,.94),n=6,chip=2); pb(x-.32,0,z-.32,x+.32,h,z+.32); pb(x-.46,0,z-.46,x+.46,.3,z+.46); pb(x-.46,h-.4,z-.46,x+.46,h,z+.46)
for x,z in pil: pillar(x,z,3.10)
for z in(3.6,7.4):
    cx,rx,ry=5.5,1.62,1.06
    for dz in(-.27,.27): T.arch('stone',cx,3.1,rx,ry-.02,.30,pz(z+dz,1 if dz>0 else -1),n=9,out=.02,depth=.1)
    rf,rl=vmap(cx,3.1,rx,ry); T.wall('stone',sbox(0,z-.26,rl,z+.26),alongz(rf),ch=(.52,.52),ln=(.45,.6),depth=.05,out=.012,mix=0); PROXY.append((vault(3.6,7.4,3.1,.1,1.36,'z',z-.26,z+.26)-vault(3.88,7.12,3.0,.1,1.06,'z',z-.3,z+.3)))
    for a,b,o in((1.9,3.28,.20),(7.72,9.1,.80)):                                                 # short half arch from pillar to wall, so nothing ends in the air
        T.block('stone',((a+b)/2,3.30,z),(b-a,.42,.52),n=6,chip=2); w_=2.18 if o<.5 else 8.82; T.block('stone',(w_,2.90,z),(.36,.42,.48),n=5,chip=2); T.block('stone',(w_-.04*(1 if o<.5 else -1),2.60,z),(.26,.24,.42),n=5); pb(a,3.1,z-.26,b,3.5,z+.26)
    for x_ in(3.46,7.54): T.block('stone',(x_,3.62,z),(.62,.34,.54),n=5)
# tomb, tied down
T.block('stone',(5.5,.13,5.5),(2.86,.28,2.44),n=7,r=.03,chip=4); T.block('stone',(5.5,.52,5.5),(2.26,.56,1.86),n=6); T.block('stone',(5.5,.90,5.5),(2.56,.22,2.10),n=8,r=.035,chip=5); pb(4.1,0,4.3,6.9,.26,6.7); pb(4.37,.2,4.57,6.63,.8,6.43); pb(4.22,.8,4.45,6.78,1.0,6.55)
for s in(-1,1): T.band('stone',4.40,6.60,.31,.75,pz(5.5+s*.94,s),off=1.7+s,crack=.30,cut=(5.05,) if s>0 else (),**K); T.band('stone',4.60,6.40,.31,.75,px(5.5+s*1.14,s),off=.3+s,crack=.2,**K)
T.band('stone',4.36,6.64,5.18,5.82,lambda u,v,z:st(u,1.004+z,v),relief=.045,depth=.006,off=.2,crack=.15,cut=(5.95,))
for i,(x,z) in enumerate(pil):
    s,q=(1 if x>5.5 else -1),(1 if z>5.5 else -1); a=(x-s*.35,1.95,z-q*.35); b=(5.5+s*1.16,1.03,5.5+q*.93); T.lathe('iron',(x-s*.335,1.95,z-q*.335),[(0,-.02),(.07,-.02),(.07,.02),(0,.02)],n=10,tilt=90,yaw=45 if s*q>0 else -45); T.block('iron',(b[0]-s*.02,1.035,b[2]-q*.02),(.11,.06,.11),n=2,chip=0,rough=.002)
    if i==3: T.chain('iron',a,(a[0]-.02,.18,a[2]-.05),0.); T.chain('iron',b,(b[0]+.52,.05,b[2]+.46),-.12)           # one is torn
    else: T.chain('iron',a,b,sag=.16)
T.chain('iron',(4.6,4.12,2.5),(4.6,2.62,2.5)); T.lathe('iron',(4.6,2.30,2.5),[(.02,.30),(.16,.27),(.17,.0),(.13,-.03),(.13,.0),(.14,.25)],n=14)
# ================================================================ corridor: the rope goes with you
cf,cl=vmap(5.7,1.9,.95,.75); cB=(1.20,1.56)
for z0,s in((4.75,1),(6.65,-1)):
    r=sbox(9.05,0,14,1.9); T.wall('stone',r.difference(sbox(0,cB[0],50,cB[1])),pz(z0,s),zones=[(1.2,(.52,.72),(.8,1.5))],ch=(.30,.36),ln=(.45,1.0),mix=.12); T.mortar('mortar',r,pz(z0,s),hi=-.018,seed=7+s); T.band('stone',9.30,13.72,*cB,pz(z0,s),off=1.3*s,crack=.10 if s>0 else .28,cut=() if s>0 else (12.3,),**K)
T.wall('stone',sbox(0,9.0,cl,14.05),alongx(cf),ch=(.26,.40),ln=(.45,.95),depth=.05,out=.018,mix=.1); T.mortar('mortar',sbox(0,8.9,cl,14.1),alongx(cf),cell=.14); T.slabs('floor',sbox(9,4.75,14,6.65),floor(0),lo=.34,hi=1.2,depth=.05,out=.012,joint=.028,r=.018,flat=.5); T.mortar('earth',sbox(9,4.75,14,6.65),floor(0),lo=-.05,hi=.0,seed=8)
# ================================================================ daylight room: a later, poorer age. raw base, rubble, lime plaster
sl=[Polygon([(x-.5,1.45),(x+.5,1.45),(x+.5,3.3),(x+.28,3.55),(x-.28,3.55),(x-.5,3.3)]) for x in(15.4,20.6)]; RZ=dict(zones=[(1.05,(.85,1.05),(.8,1.7)),(2.6,(.30,.46),(.4,.95))],ch=(.16,.34),ln=(.25,.7),out=.036,joint=.024,mix=.30,chip=.8); dc=ell(5.7,1.9,1.25,1.05,-1); dd=ell(18,2.0,1.1,1.0,-1)
for reg,fm,hole,full,sd in((sbox(1.5,0,9.5,4.6),px(14,1),dc,ell(5.7,1.9,.95,.75,-1),11),(sbox(1.5,0,9.5,4.6),px(22,-1),None,None,12),(sbox(14,0,22,4.6),pz(1.5,1),None,None,13),(sbox(14,0,22,4.6),pz(9.5,-1),unary_union([dd]+[q.buffer(.16,join_style=2) for q in sl]),unary_union([ell(18,2.0,.8,.7,-1)]+sl),14)):
    T.wall('rubble',reg if hole is None else reg.difference(hole),fm,**RZ); T.mortar('lime',reg if full is None else reg.difference(full),fm,lo=-.05,hi=.004,seed=sd)
for fm,c,r,sd,reg in((px(22,-1),(6.6,2.6),(1.7,1.15),3,sbox(1.5,.3,9.5,4.6)),(px(22,-1),(2.7,3.5),(.9,.8),5,sbox(1.5,.3,9.5,4.6)),(pz(1.5,1),(19.6,2.5),(1.9,1.2),8,sbox(14,.3,22,4.6)),(px(14,1),(8.6,3.3),(.9,1.1),9,sbox(1.5,.3,9.5,4.6)),(pz(9.5,-1),(18.1,3.9),(1.2,.5),12,sbox(14,.3,22,4.6))): T.plaster('plaster',c,r,reg,fm,seed=sd)
T.arch('stone',5.7,1.9,.95,.75,.32,px(14,1),n=9,out=.05,depth=.3); jamb('stone',5.7,.95,1.9,.30,px(14,1)); T.arch('stone',18,2.0,.8,.7,.32,pz(9.5,-1),n=9,out=.05,depth=.3); jamb('stone',18,.8,2.0,.30,pz(9.5,-1))
for q in sl:
    x=q.centroid.x; T.block('stone',(x,1.36,9.50),(1.4,.20,.28)); T.block('stone',(x,3.70,9.50),(1.5,.30,.26),chip=2)
    for s in(-1,1):
        for y,h in((1.80,.66),(2.42,.54),(3.08,.72)): T.block('stone',(x+s*.60,y,9.52),(.20,h-.01,.22))
        # slanted sides of the window, lined
        T.wall('rubble',sbox(9.56,1.45,11.1,3.45),(lambda s_,x_:(lambda u,v,z:st(x_+s_*(.50-.33*(u-9.5)/1.65)-s_*z,v,u)))(s,x),ch=(.24,.42),ln=(.35,.7),depth=.05,out=.012)
    T.stone('stone',sbox(x-.55,9.55,x+.55,11.1),lambda u,v,z:st(u,1.44+z,v),depth=.05); T.stone('stone',sbox(x-.55,9.55,x+.55,11.1),lambda u,v,z:st(u,3.50-z,v),depth=.05)
for x0,s in((17.2,1),(18.8,-1)): T.wall('stone',sbox(9.8,0,11.0,2.0),px(x0,s),ch=(.42,.6),ln=(.45,.8),out=.012)
tf,tl=vmap(18,2.0,.8,.7); T.wall('stone',sbox(0,9.7,tl,11.1),alongz(tf),ch=(.3,.4),ln=(.4,.7),depth=.05,out=.012)
T.slabs('floor',unary_union([sbox(14,1.5,22,9.5),sbox(17.2,9.45,18.8,11.45)]),floor(0),lo=.42,hi=2.0,depth=.05,out=.014,joint=.030,r=.018,chip=1,step=.14,flat=.5); T.mortar('earth',unary_union([sbox(14,1.5,22,9.5),sbox(17.2,9.45,18.8,11.45)]),floor(0),lo=-.05,hi=.012,cell=.10,seed=15)
bad=[(15.6,3.1,1.6),(16.7,2.6,1.15)]; z=1.5
while z<9.5:
    w=min(rng.uniform(.17,.34),9.5-z); x=14.0
    while x<22:
        l=min(rng.uniform(2.2,4.2),22-x); e=x+l; hit=[b for b in bad if abs(z+w/2-b[1])<b[2]*.8 and x<b[0]+b[2] and e>b[0]-b[2]]; seg=[(x,e)]
        if hit: a_=max(b[0]+b[2]*rng.uniform(.7,1.2) for b in hit); seg=[(a_,e)] if e-a_>.3 else []
        for a,b in seg: T.block('wood',((a+b)/2,4.60+rng.normal(0,.008),z+w/2),(b-a-.012,.05,w-rng.uniform(.008,.03)),r=.007,rough=.003,n=2,chip=0,roll=rng.normal(0,.3))
        x=e
    z+=w
for x in(17.9,19.6,21.2): T.beam('timber',(x,4.40,1.45),(x+rng.normal(0,.03),4.40,9.55),.29,.33,r=.03,rough=.02,n=5)
T.beam('timber',(16.25,4.40,3.7),(16.25,4.40,9.55),.27,.33,r=.03,rough=.02)
for x,z in((21.76,9.25),(14.24,9.25)): T.beam('timber',(x,0,z),(x,4.24,z),.24,.24,r=.03,rough=.012); T.beam('timber',(x-(.0 if x>18 else -.0),3.4,z-.05),(x,4.22,z-.85),.15,.15,r=.02)
P=Pile(14,1.5,22,9.5); R_=sorted([rng.uniform(.10,.62)**1.15 for _ in range(95)],reverse=True)
for s in R_: a=rng.uniform(0,6.28); d=abs(rng.normal(0,.95)); x,z=15.6+d*math.cos(a)*1.15,2.85+d*math.sin(a)*.95; (14.15<x<21 and 1.65<z<7) and P.drop('rubble',x,z,(s*rng.uniform(.9,1.6),s*rng.uniform(.5,.85),s),cap=max(.12,.95-.62*d),n=3,rough=.03,chip=3)
T.beam('timber',(17.15,.16,4.75),(14.55,4.15,1.80),.25,.28,r=.03,rough=.02,n=5); T.beam('timber',(14.5,.42,4.6),(17.0,.12,5.6),.2,.2,r=.02,rough=.015); pb(14.0,4.62,1.5,14.2,4.7,9.5)
for (a,b) in(((14.9,.55,2.6),(16.0,.75,3.9)),((15.9,.62,2.2),(17.4,.10,3.3)),((14.5,.35,3.9),(15.5,.5,2.9))): T.beam('wood',a,b,.22,.045,r=.007,rough=.004,n=2)
def scree(pile,mat,n,fx,fz,lo,hi):
    for _ in range(n): s=lo+(hi-lo)*rng.random()**2.2; pile.drop(mat,fx(),fz(),(s*1.3,s*.75,s),n=2,rough=.03,chip=2)
C_=Pile(2,2,9,9); scree(C_,'stone',46,lambda:rng.choice([2.12,8.88])+rng.normal(0,.10),lambda:rng.uniform(2.3,8.7),.03,.22); scree(C_,'stone',22,lambda:rng.uniform(2.3,8.7),lambda:8.86+rng.normal(0,.08),.03,.18); scree(P,'rubble',60,lambda:rng.uniform(14.3,21.7),lambda:rng.choice([1.7,9.3])+rng.normal(0,.10),.03,.20); scree(P,'rubble',26,lambda:21.85+rng.normal(0,.06),lambda:rng.uniform(1.8,9.2),.03,.17); Q_=Pile(9,4.75,14,6.65); scree(Q_,'stone',26,lambda:rng.uniform(9.3,13.8),lambda:rng.choice([4.86,6.54])+rng.normal(0,.05),.03,.13)
# logs and embers
for a,b in(((5.18,.10,3.24),(5.74,.16,2.98)),((5.28,.09,2.92),(5.72,.20,3.26)),((5.50,.10,2.84),(5.46,.26,3.22)),((5.25,.24,3.12),(5.70,.24,3.10))): T.beam('char',a,b,.085,.085,r=.03,rough=.012,n=3)
for _ in range(60): a=rng.uniform(0,6.28); d=abs(rng.normal(0,.17)); s=rng.uniform(.015,.045); T.block('ember',(5.5+d*math.cos(a),.05+s*.3,3.1+d*math.sin(a)),(s*1.3,s*.8,s),yaw=rng.uniform(0,360),n=2,chip=0,r=.006)
# ================================================================ 7.j: the goblins' fire, in the dry corner away from the hole
FX,FZ_=19.55,3.95; O_=Pile(18.4,2.8,20.8,5.2)
for i in range(13): a=i/13*2*math.pi+rng.normal(0,.10); s=rng.uniform(.10,.19); O_.drop('charstone',FX+.44*math.cos(a),FZ_+.41*math.sin(a),(s*1.35,s*.85,s),n=3,rough=.03,chip=2)
for i in range(8): a=rng.uniform(0,6.28); T.beam('char',(FX+.34*math.cos(a),.05,FZ_+.34*math.sin(a)),(FX-.12*math.cos(a),.15,FZ_-.12*math.sin(a)),.07,.07,r=.02,rough=.012,n=3)
for _ in range(260): a=rng.uniform(0,6.28); d=abs(rng.normal(0,.16)); s=rng.uniform(.016,.050); T.block('ember',(FX+d*math.cos(a),.045+s*.3+.05*math.exp(-(d/.15)**2),FZ_+d*math.sin(a)),(s*1.3,s*.8,s),yaw=rng.uniform(0,360),n=2,chip=0,r=.006)
T.rope('hemp',(21.2,4.26,5.35),(21.2,2.65,5.35),0,.009)
# the line of ribbons: from the leaning stone to the ruin
RL=[((19.98,3.05,12.42),(23.9,2.15,16.75),.34)]
for y in(2.62,2.70): 
    q=[(16.16+.56*math.cos(t),y+.03*math.sin(3*t),12.0+.51*math.sin(t)) for t in np.linspace(0,2*math.pi,15)]; [T.rope('hemp',q[i],q[i+1],0,.012,step=.06) for i in range(14)]
# ================================================================ front
topw=[(13.2,-.3),(23.0,-.3),(23.0,2.6),(22.2,3.0),(21.9,4.1),(21.2,4.5),(20.9,5.2),(19.6,5.6),(17.2,5.7),(16.6,5.3),(16.1,3.9),(15.0,3.95),(14.6,2.7),(13.9,2.5),(13.2,1.5)]; front=Polygon(topw).buffer(0); FZ=11.15
rf_=unary_union([ell(18,2.0,1.20,1.10,-1)]+[Polygon([(x-.34,1.35),(x+.34,1.35),(x+.34,3.65),(x-.34,3.65)]) for x in(15.4,20.6)])
T.wall('front',sbox(13.2,-.3,23.0,5.7).difference(rf_),pz(FZ,1),zones=[(1.3,(.75,1.1),(.9,1.9))],ch=(.34,.60),ln=(.45,1.2),whole=front,out=.06,joint=.028,chip=1.2,depth=.2,r=.035,mix=.2); T.mortar('mortar',front.buffer(-.35).difference(unary_union([ell(18,2.0,.8,.7,-1)]+[Polygon([(x-.2,1.35),(x+.2,1.35),(x+.2,3.65),(x-.2,3.65)]) for x in(15.4,20.6)])),pz(FZ,1),lo=-.10,hi=-.02,seed=20)
T.arch('front',18,2.0,.8,.7,.40,pz(FZ,1),n=11,out=.05,depth=.5,key=.12,r=.035); jamb('front',18,.8,2.0,.36,pz(FZ,1),out=.07,depth=.5,r=.035)
for x in(15.4,20.6):
    T.block('front',(x,1.26,11.2),(1.1,.22,.40),chip=2); T.block('front',(x,3.74,11.2),(1.2,.34,.36),chip=2)
    for s in(-1,1):
        for y,h in((1.70,.66),(2.36,.62),(3.10,.84)): T.block('front',(x+s*.28,y,11.16),(.22,h-.01,.32))
    for dx in(-.09,.09): T.block('iron',(x+dx,2.45,11.06),(.03,2.3,.03),r=.008,n=2,rough=.002,chip=0)
# two leaning monoliths and a cracked lintel with the rope
for s,lean,h in((-1,-3.2,6.1),(1,2.6,5.95)):
    T.block('front',(18+s*(1.86-.10),h/2-.35,12.0),(.98,h+.7,.86),roll=lean,r=.05,n=9,rough=.05,chip=7,yaw=s*3)
T.block('front',(16.92,6.02,12.0),(2.5,.92,.96),roll=1.6,r=.05,n=7,rough=.04,chip=5); T.block('front',(19.42,6.03,12.02),(2.66,.94,.98),roll=-1.2,r=.05,n=7,rough=.04,chip=5)
for a,b,rl,cx in((15.78,18.08,1.6,16.92),(18.2,20.66,-1.2,19.42)): t_=math.tan(math.radians(rl)); T.band('front',a,b,5.70,6.36,(lambda t_,cx:(lambda u,v,z:st(u,v+(u-cx)*t_,12.49+z)))(t_,cx),relief=.07,cell=.020,depth=.0,off=.35,crack=.12)
T.block('front',(18,-.02,11.95),(2.5,.24,1.05),r=.05,n=6,chip=4); T.block('front',(18.05,-.13,12.75),(3.1,.24,.95),r=.05,n=6,chip=5,yaw=1.5); T.block('front',(18.0,-.22,13.5),(3.4,.24,.8),r=.05,n=6,chip=5,yaw=-2)
G_=Pile(12.5,11.2,24,16)
for s in sorted([rng.uniform(.12,.85) for _ in range(46)],reverse=True): x,z=14.6+rng.normal(0,.95),12.0+abs(rng.normal(0,.85)); (12.7<x<16.6) and G_.drop('front',x,z,(s*rng.uniform(1.0,1.6),s*rng.uniform(.55,.85),s),ground=-.05,n=3,rough=.04,chip=3)
for x,z,up in((21.3,13.0,1),(15.9,14.5,0)):
    pr=[(.05,0),(.24,.06),(.36,.22),(.40,.34),(.37,.34),(.33,.23),(.20,.10),(0,.08)]
    if up: T.lathe('iron',(x,.80,z),pr,n=22); [T.beam('iron',(x+.42*math.cos(a),0,z+.42*math.sin(a)),(x+.20*math.cos(a),1.02,z+.20*math.sin(a)),.045,.045,r=.01,n=2,rough=.003,chip=0) for a in(0,2.09,4.19)]
    else: T.lathe('iron',(x,.30,z),pr,n=22,tilt=112,yaw=40); T.beam('iron',(x+.1,.05,z+.2),(x+.95,.05,z+.55),.045,.045,r=.01,n=2,chip=0); T.beam('iron',(x-.1,.05,z+.4),(x+.6,.08,z+1.05),.045,.045,r=.01,n=2,chip=0)
def ruin(a,b,hf,t=.8):
    l=math.hypot(b[0]-a[0],b[1]-a[1]); d=((b[0]-a[0])/l,(b[1]-a[1])/l); yaw=-math.degrees(math.atan2(d[1],d[0])); y=-.35; row=0
    while y<3:
        u=-rng.uniform(0,.5); h=rng.uniform(.62,.85) if row==0 else rng.uniform(.26,.46); any_=0
        while u<l:
            w=rng.uniform(.8,1.7) if row==0 else rng.uniform(.38,1.05); m=u+w/2
            if 0<m<l and y+h*.6<hf(m)+rng.normal(0,.10):
                any_=1; e=hf(m)-y<.6
                for q in((-t/4,t/4) if rng.random()<.6 and row else (0,)): T.block('front',(a[0]+d[0]*m-d[1]*q+rng.normal(0,.014+.04*e),y+h/2,a[1]+d[1]*m+d[0]*q+rng.normal(0,.014+.04*e)),(w-.02,h-.015,(t/2 if q else t)-.02),yaw=yaw+rng.normal(0,.8+4*e),pitch=rng.normal(0,.3+1.2*e),n=4,rough=.03,chip=2)
            u+=w
        if not any_: break
        y+=h; row+=1
ruin((24,17),(31,15.5),lambda u:2.0-.24*u+.4*math.sin(u*2.1)); ruin((31,15.5),(32.2,21),lambda u:.7+.35*math.sin(u*1.7))
W_=Pile(22,13,34,22); 
for s in sorted([rng.uniform(.10,.6) for _ in range(44)],reverse=True): W_.drop('front',rng.uniform(23.4,31),16.9+rng.normal(0,.8),(s*1.4,s*.75,s),ground=-.06,n=3,rough=.04,chip=2)
# ================================================================ rock with large planes and ledges
def terrain2():
    R=S.R; xs,ys,zs=np.arange(X0,X1,R),np.arange(Y0,Y1,R),np.arange(Z0,Z1,R); Y,Z,X=np.meshgrid(ys,zs,xs,indexing='ij'); sh=Y.shape
    def vn(cell,seed,o=3):
        r=np.random.default_rng(seed); v=np.zeros(sh,np.float32); a=1.; s=0
        for k in range(o): n=[max(2,int(np.ceil(d*R/cell*2**k))+3) for d in sh]; g=r.uniform(-1,1,n).astype(np.float32); c=np.meshgrid(*[np.arange(d)*R/cell*2**k for d in sh],indexing='ij'); v+=a*ND.map_coordinates(g,c,order=1); s+=a; a*=.5
        return v/s*1.6
    n1,n2,n3=vn(7,1),vn(1.7,2,2),vn(12,3,2); d=np.maximum.reduce([10.75-Z,X-33.0,Z-33.0]); near=np.abs(d)<10
    def cells(size,stretch,seed,tl):
        r=np.random.default_rng(seed); q=np.stack([(X+n1*.8)[near],((Y+.35*X+.2*Z+n1*.6)/stretch)[near],(Z+n3*.9)[near]],1)/size; lo,hi=q.min(0)-1,q.max(0)+1; n=int(np.prod(hi-lo)); p=r.uniform(lo,hi,(n,3)); D,I=cKDTree(p).query(q,k=2,workers=-1); h=r.uniform(-1,1,n); t=r.normal(0,tl,(n,3)); o=np.zeros(sh,np.float32); e=np.full(sh,1.,np.float32); o[near]=h[I[:,0]]+((q-p[I[:,0]])*t[I[:,0]]).sum(1); e[near]=D[:,1]-D[:,0]; return o,e
    a,ea=cells(5.6,1.9,5,.9); b,eb=cells(1.9,1.6,6,.6); per=4.6; q=Y+.12*X+1.1*n3; k=np.floor(q/per).astype(int); ph=q/per-k; r=np.random.default_rng(8); sb=r.uniform(-.7,.7,64)[k%64]; ledge=np.where(ph>.86,(ph-.86)/.14*.9,0)
    hgt=np.clip((Y-2.5)/4,.0,1); front_=np.exp(-((X-18)/5.2)**4)*np.clip((8.6-Y)/1.6,0,1); back=np.maximum(Y-8.4,0)*.22; crack=lambda e,w:np.clip(1-e/w,0,1)**2
    rock=d-back+(1-front_)*(a*1.7+b*.36+sb*1.0-ledge-crack(ea,.10)*1.0-crack(eb,.10)*.25+n2*.14)*np.clip(.35+hgt,0,1)-front_*.05
    cone=1.0*np.exp(-np.maximum(-d,0)/1.7)*np.clip(1-front_*1.4,0,1)*(.6+.5*n1[0:1]); ground=Y-(.12*n3[0:1]+.06*n1[0:1]+.03*n2[0:1]+np.where(d<0,cone[0:1],.6)); pa=np.exp(-((X-18-.35*(Z-11)-1.2*np.sin(Z*.35))/1.1)**2)*(Z>11); ground=ground+.09*pa+.10*np.exp(-((X-18)/2.4)**2-((Z-12.6)/1.6)**2)
    s=np.maximum(rock,-ground); m=.5; car=lambda a,b,c,x,y,z:np.maximum.reduce([a-X,X-x,b-Y,Y-y,c-Z,Z-z])
    for bx in [(2-m,-m,2-m,9+m,4.4+m,9+m),(3.8,-m,-.2,7.2,3.8,2.5),(9,-m,4.75-m,14,2.7+m,6.65+m),(14-m,-m,1.5-m,22+m,4.75+m*.5,9.5+m),(17.2-m,-m,9,18.8+m,2.7+m,12.2)]: s=np.minimum(s,car(*bx))
    s=np.minimum(s,car(14.6,4,1.9,16.9,16,3.9)); s=np.minimum(s,car(14.8,1.2,9.4,16.0,3.75,12)); s=np.minimum(s,car(20.0,1.2,9.4,21.2,3.75,12)); s=np.where((Y<-.10)&(Z>10.2)&(Z<12.4)&(X>16.4)&(X<19.6)&(Y>-.6),np.maximum(s,.03),s)
    s[-2:]=-1; s[:,:2]=-1; s[:,:,:2]=-1; s[:,:,-2:]=-1; s[:,-2:]=-1; return -s.astype(np.float32),xs,ys,zs
def rock_cells(V,xs,ys,zs,C=32):
    """surface in 8 m cells; the hidden outside of the block is left out"""
    R=S.R; p,f,n,_=measure.marching_cubes(V,0,gradient_direction='ascent'); gr=np.stack(np.gradient(ND.gaussian_filter(V,.7)),-1); N=np.stack([ND.map_coordinates(gr[...,k],p.T,order=1) for k in range(3)],-1); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; p=(p*R+[Y0,Z0,X0])[:,[2,0,1]]; N=N[:,[2,0,1]]; f=f[:,::-1]; c=p[f].mean(1)
    ok=(c[:,1]>-1.4)&(c[:,1]<Y1-.8)&(c[:,0]>X0+.8)&(c[:,0]<X1-.8)&(c[:,2]>Z0+.8)&(c[:,2]<Z1-.8); f,c=f[ok],c[ok]; k=(np.floor(c[:,0]/8)*100+np.floor(c[:,2]/8)).astype(int); write([('',(p[f[k==i]].reshape(-1,3),N[f[k==i]].reshape(-1,3))) for i in np.unique(k)],'terrain')
def write_stones():
    bl=bytearray(); meta=[]; tot=0
    for mat,l in T.G.items():
        cells={}
        for it in l: c=it[0].mean(0); cells.setdefault((int(c[0]//3.5),int(c[2]//3.5)),[]).append(it)
        for k,q in cells.items():
            o=0; P=[];N=[];C=[];F=[];W=[]
            for p,n,c,f,u in q: P.append(p);N.append(n);C.append(c);F.append(f+o);W.append(u); o+=len(p)
            P=np.vstack(P).astype(np.float32);N=np.vstack(N).astype(np.float32);C=np.vstack(C);F=np.vstack(F).astype(np.uint32);W=np.vstack(W).astype(np.float32); C=np.concatenate([np.clip(C*255,0,255),np.full((len(C),1),255)],1).astype(np.uint8)
            meta.append(dict(mat=mat,nv=len(P),ni=int(F.size),o=len(bl))); bl+=P.tobytes()+N.tobytes()+C.tobytes()+W.tobytes()+F.tobytes(); tot+=len(F)
    open(f'{S.OUT}/stones.bin','wb').write(bl); json.dump(meta,open(f'{S.OUT}/stones.json','w')); print('stones',sum(len(l) for l in T.G.values()),'cells',len(meta),'tris',tot,{m:sum(len(i[3]) for i in l) for m,l in T.G.items()})
def shells():
    """not seen: simple shapes behind the stones that throw all shadows of the building"""
    e=.05; big=lambda m:U([m.translate([dx,dy,dz]) for dx in(-e,e) for dy in(-e*.7,e) for dz in(-e,e)]+[m]); S.P.clear(); nich=vault(4.3,6.7,0,2.35,.95,'z',.35,2.2)
    S.shell('a',big(A+COR+nich),[((14.2+e,5.7),(1,0))]); S.shell('b',big(RB+box(13.8,0,4.75,14.3,1.9,6.65)+box(17.2,0,9.4,18.8,2.0,10.9)+U(HOLE)+U(SLIT)+vault(4.75,6.65,0,1.9,.75,'x',13.8,14.3)+vault(17.2,18.8,0,2.0,.7,'z',9.4,11.0)),[((13.8-e,5.7),(1,0)),((18,11.0+e),(0,1)),((15.4,11.6+e),(0,1)),((20.6,11.6+e),(0,1))]); S.P.append(('c',U(PROXY),{})); 
    for x in(17.9,19.6,21.2): S.P.append(('c',box(x-.14,4.24,1.5,x+.14,4.56,9.5),{}))
    S.P.append(('c',box(15.7,5.6,11.5,20.7,6.5,12.5)+box(15.8,0,11.6,16.7,6,12.4)+box(19.3,0,11.6,20.2,6,12.4),{})); S.built()
def settle(V,xs,ys,zs):
    """plants and rocks stand on the real ground"""
    j=json.load(open(f'{S.OUT}/scatter.json')); i0=int((4.-Y0)/S.R)
    col=V[:i0]; top=np.full(col.shape[1:],np.nan)
    for i in range(1,i0): a=(col[i-1]<=0)&(col[i]>0); top=np.where(a,ys[i-1]+S.R*(-col[i-1])/(col[i]-col[i-1]+1e-9),top)
    def gy(x,z): return float(ND.map_coordinates(np.nan_to_num(top,nan=9.),[[(z-Z0)/S.R],[(x-X0)/S.R]],order=1)[0])
    n=0
    for k,l in j.items():
        o=[]
        if k[:4] in('oak_','mapl'): l=[]
        if k[:4] in('pine','fir_'): l=[q for q in l if q[0]<14]+([[3.5,0,23,40,0,0,1.05],[1.5,0,16.5,90,0,0,1.0]] if k=='pine_a' else [[7.5,0,29,10,0,0,1.0]] if k=='fir_a' else [])   # nothing may throw its shadow on the portal
        for q in l:
            if k[:4] in('rock','ston') and abs(q[0]-18-.35*(q[2]-11)-1.2*math.sin(q[2]*.35))<2.3: n+=1; continue
            y=gy(q[0],q[2]); inv=math.hypot(q[0]-18,(q[2]-12.6)*1.2)<3.2 or (q[2]<14.2 and 12.6<q[0]<23)
            if y>2.6 or (inv and k[:3] not in('fer','net','wee')) or (inv and abs(q[0]-18)<2.2): n+=1; continue
            q[1]=y-(.40*q[6] if k[:4]=='rock' else .07*q[6] if k[:5]=='stone' else .05); o.append(q)
        j[k]=o
    j['maple_a']=[[10.6,gy(10.6,21.0)-.05,21.0,40,0,0,.92],[12.3,gy(12.3,30.0)-.05,30.0,150,0,0,1.0]]; j['oak_a']=[[8.6,gy(8.6,16.4)-.05,16.4,20,0,0,.86]]; j['fir_s']=[[27.2,gy(27.2,14.6)-.03,14.6,30,0,0,1.0]]
    # where leaves lie: under the trees, at the foot of walls, in corners of the ruin
    zz,xx=np.meshgrid(np.linspace(8,40,256),np.linspace(0,40,320),indexing='ij'); lm=np.zeros_like(xx)
    for x,z,r,k_ in[(10.6,21.,4.2,1.),(8.6,16.4,3.8,1.),(12.3,30.,4.2,1.),(14.6,13.0,1.3,.9),(21.9,12.5,1.0,.8),(25.5,17.2,1.5,.9),(17.0,12.6,.5,.7),(18.9,12.9,.5,.6),(27.5,15.6,2.0,.7),(14.6,23.,1.8,.8),(16.5,19.5,1.0,.6),(20.6,16.5,.9,.55),(12.5,17.5,2.2,.8)]: lm=np.maximum(lm,k_*np.exp(-(((xx-x)**2+(zz-z)**2)/r**2)))
    cv2.imwrite(f'{S.OUT}/leaf.png',(lm*255).astype(np.uint8)); os.replace(f'{S.OUT}/leaf.png',f'{S.OUT}/leaf.bin'); json.dump(dict(rag=RL),open(f'{S.OUT}/lines.json','w'))
    json.dump(j,open(f'{S.OUT}/scatter.json','w')); g=np.fromfile(f'{S.OUT}/grass.bin',np.float32).reshape(-1,6); y=np.array([gy(a,b) for a,b in g[:,[0,2]]]); g[:,1]=y-.03; lv=lm[np.clip(((g[:,2]-8)/32*255).astype(int),0,255),np.clip((g[:,0]/40*319).astype(int),0,319)]; ok=(y<2.0)&(np.random.default_rng(4).random(len(g))>lv*1.1)&~((np.abs(g[:,0]-18)<2.0)&(g[:,2]<14.3)); g[ok].tofile(f'{S.OUT}/grass.bin'); print('settled; removed',n,'grass',ok.sum())
if __name__=='__main__':
    V,xs,ys,zs=terrain2(); rock_cells(V,xs,ys,zs); write_stones(); S.P.append(('ruin',U(PROXY),{})); S.P.append(('dress',box(15.7,5.6,11.5,20.7,6.5,12.5)+box(15.8,0,11.6,16.7,6,12.4)+box(19.3,0,11.6,20.2,6,12.4),{})); C=[]
    for i,(x,y,z,e) in enumerate([(4.62,1.22,4.75,.4),(6.42,1.2,6.25,.4),(2.5,.35,8.3,.7),(8.5,.4,2.45,.6),(9.40,.3,4.98,.7),(6.0,.3,7.4,.7)]): C.append(dict(id=f'c{i}',p=[x,y+.12,z],c=[1.,.62,.32],e=e,r=4.5,flicker=.25))
    f_=[dict(id='crypt',p=[5.5,.62,3.0],c=[1.,.60,.32],e=6.5,r=10.,flicker=.35),dict(id='coals',p=[FX,.38,FZ_],c=[1.,.50,.20],e=1.5,r=5.,flicker=.35),dict(id='brazier',p=[21.3,1.35,13.0],c=[1.,.58,.28],e=1.1,r=6.,flicker=.4)]+C
    tmp=f'{H}/../../game/data/lights.json'; old=open(tmp).read(); L_=json.loads(old); L_.update(sun_color=[1.,.88,.70],sun_energy=8.0,sky_zenith=[.30,.43,.62],sky_horizon=[.64,.72,.80],sky_energy=2.1); open(tmp,'w').write(json.dumps(L_))
    try: bake(V,xs,ys,zs,PR=.5,rays=160,fires=f_)
    finally: open(tmp,'w').write(old)
    shells(); scatter(); settle(V,xs,ys,zs)
