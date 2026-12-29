"""Arch, hall of the dungeon, hidden base: what is made by hand.
Two materials are borrowed here as place holders and get their own look in west.gd: 'gin' = painted boards, 'shrine' = floor tiles of W16."""
import math,numpy as np
from shapely.geometry import Polygon,Point,box as sbox
from shapely.ops import unary_union
TAU=2*math.pi; S2=math.sqrt(.5); CX,CZ=33.9183,16.6266
L10=lambda a,b:(CX+(a-b)*S2,CZ+(a+b)*S2)              # W10 stands at 45 degrees: a along its short side (to the way in), b along its long side
# ------------------------------------------------------------------ light
# ids that end in _x are stored light only: west.gd hides the lamp itself, its beam or the sky does the rest
FIRES=[dict(id='below',p=[12.62,-7.25,45.72],c=[1.0,.60,.31],e=3.2,r=9.0,flicker=.5),
 dict(id='hall_fire',p=[14.75,1.45,48.2],c=[1.0,.68,.40],e=5.6,r=13.,flicker=.35),
 dict(id='hall_candles',p=[6.95,.55,45.0],c=[1.0,.68,.38],e=2.4,r=7.,flicker=.25),
 dict(id='hall_top_x',p=[12.0,7.6,45.0],c=[.72,.84,1.0],e=7.5,r=15.,flicker=0.),
 dict(id='hall_day_x',p=[21.6,2.4,45.0],c=[.74,.85,1.0],e=2.4,r=14.,flicker=0.),
 dict(id='w10_day_x',p=[37.6,2.0,20.4],c=[.86,.90,.82],e=2.4,r=9.,flicker=0.),
 dict(id='w11_air_x',p=[43.3,2.75,10.4],c=[.72,.82,.95],e=2.6,r=8.,flicker=0.),
 dict(id='w11_lamp',p=[47.6,1.62,6.42],c=[1.0,.66,.36],e=2.2,r=6.,flicker=.15),
 dict(id='w12_lamp',p=[58.75,.72,7.9],c=[1.0,.66,.36],e=3.4,r=7.5,flicker=.15),
 dict(id='w12_air_x',p=[55.2,2.75,3.8],c=[.72,.82,.95],e=1.8,r=7.,flicker=0.),
 dict(id='w13_air_x',p=[58.1,2.75,13.4],c=[.72,.82,.95],e=2.6,r=8.,flicker=0.),
 dict(id='w14_lamp',p=[53.35,.42,17.45],c=[1.0,.66,.36],e=2.4,r=6.,flicker=.15),
 dict(id='w14_joke',p=[45.75,.30,18.0],c=[1.0,.68,.38],e=1.8,r=5.5,flicker=.25),
 dict(id='w15_crack_x',p=[24.3,2.0,8.6],c=[.72,.82,.95],e=2.6,r=8.,flicker=0.),
 dict(id='w15_lamp',p=[27.2,1.75,5.2],c=[1.0,.66,.36],e=3.0,r=7.5,flicker=.15),
 dict(id='w16_air_x',p=[7.2,3.0,22.0],c=[.76,.85,.94],e=3.6,r=10.,flicker=0.),
 dict(id='w16_candles',p=[4.95,.85,24.15],c=[1.0,.68,.38],e=3.2,r=7.,flicker=.25),
 dict(id='w17_candle',p=[6.3,1.30,8.6],c=[1.0,.68,.38],e=2.0,r=6.5,flicker=.25)]
OCULUS=(11.4,44.4,12.6,45.6)                                                               # an air shaft in the top of the vault, over the hole
WELLS=[(55.0,3.6,55.4,4.0,3.0),(43.0,10.1,43.6,10.7,3.0),(57.8,13.1,58.4,13.7,3.0),(6.9,21.7,7.6,22.4,3.4)]       # air shafts to the top of the hill
STYLE={'prison':{'step':.175}}
def coarse():
    """the long rope around hall and passage is seen from metres away: a wider grid saves 300,000 triangles"""
    import stones as T
    if getattr(T.band,'coarse',0): return True
    b=T.band
    def band(*a,**k):
        if k.get('cell')==.016: k['cell']=.027
        return b(*a,**k)
    band.coarse=1; T.band=band; return True
BANDS=[(lambda p,n:coarse() and p[0]<27.45 and 38<p[2]<52 and abs(n[1])<.05 and -.1<p[1]<7,1.62,2.06,.0,.10)]
ROOMS_=[(39,6,45,12,3.0),(54,3,60,9,3.0),(54,12,60,18,3.0),(45,15,51,21,2.8),(18,3,30,12,3.0),(3,18,15,27,3.4),(3,6,12,12,3.0)]
SKIP=[('wall','x',27.5,.1,sbox(40,-1,50,9)),('box',27.66,.2,40.5,28.8,7.4,49.5),('box',9.95,.14,42.95,14.05,.6,47.05),('box',3.4,.15,21.5,5.2,3.2,23.5),('box',4.8,.1,7.4,9.8,1.1,10.8),('box',11.3,8.3,44.3,12.7,9.3,45.7),('box',27,3.001,9.5,41,3.1,24)]+[('box',a,h+.001,b,c,h+.1,d) for a,b,c,d,h in ROOMS_]
NICHE12=[(z,y) for y in(.45,1.45) for z in(3.75,5.3,6.7,8.25)]; NICHE13=[(z,1.15) for z in(12.75,14.4,15.6,17.3)]
SP=dict(n=35,s=7.38/35,per=-.36,a0=.35)
def sector(j,r0=.2,r1=1.6,k=1.18,n=5): return [(r*math.cos(t),r*math.sin(t)) for r,ts in((r0,np.linspace(0,1,2)),(r1,np.linspace(1,0,n))) for t in(SP['a0']+(j+k*q)*SP['per'] for q in ts)]
def solids(K):
    M=K.M
    for s in(-1,1): K.add('prison',M.hull_points([(x,y,45+s*z) for x in(26,28.12) for z in(2.58,3.52) for y in(-1,5.45)]))
    K.add('prison',K.box(26,5.45,41.4,28.16,6.62,48.6)); K.add('prison',K.box(26,6.62,41.2,28.36,6.92,48.8))
    # the shaft goes on below the grille
    K.add('prison',K.cyl(12,45,2.3,-16.6,-8.45,36)-K.cyl(12,45,1.62,-16.2,-8,36)); st=[K.cyl(12,45,.22,-16.3,-7.3,14)]
    for j in range(-1,-41,-1):
        y=-7.4+(j+1)*SP['s']; st.append(M.hull_points([(12+a,h,45+b) for a,b in sector(j) for h in(y-2*SP['s'],y)]))
    K.add('prison',K.U(st))
def cut(mat,m,k=None):
    b=m.bounding_box() if not m.is_empty() else None
    if b is None: return m
    from build import box,cyl,U
    if mat=='prison' and abs(b[0]-25.4)<.05 and b[4]>6.5: return m-box(27.5,.05,40,29,9,50)                       # the smooth front goes, stones by hand come
    if mat=='prison' and k and 'inside' in k: return m-cyl(12,45,1.62,-9.5,-7.0,36)-box(OCULUS[0],8.3,OCULUS[1],OCULUS[2],9.8,OCULUS[3])
    if mat=='base' and k and 'inside' in k: return m-U([box(a,h-.2,c,b_,h+.5,d) for a,c,b_,d,h in WELLS]+[box(59.8,y,z-.4,60.45,y+.6,z+.4) for z,y in NICHE12]+[box(59.8,y,z-.42,60.45,y+.55,z+.42) for z,y in NICHE13])
    return m
# ------------------------------------------------------------------ helpers
def tone(T,mat,i,j,n=1):
    """choose the colour of the last n stones laid: i,j are the two random numbers the shader reads"""
    for q in range(1,n+1): e=T.G[mat][-q]; c=e[2].copy(); c[:,0]=i; c[:,2]=j; T.G[mat][-q]=(e[0],e[1],c,e[3],e[4])
GREEN,MUST,BARE=0,1,2
def pboard(T,c,size,col,yaw=0.,pitch=0.,roll=0.,rough=.004):
    r=T.rng; T.block('gin',c,size,yaw=yaw,pitch=pitch,roll=roll,r=.007,rough=rough,n=2,chip=.3); tone(T,'gin',[r.uniform(.02,.45),r.uniform(.55,.98),r.random()][col],r.uniform(.02,.42) if col<2 else r.uniform(.86,.99))
def wains(T,ax,where,side,a0,a1,h=1.12,gone=(),col=GREEN,miss=.10):
    """painted boards along the foot of a wall. gone: [(from,to)] where they were torn off"""
    r=T.rng; a=a0
    while a<a1-.06:
        w=min(r.uniform(.15,.27),a1-a); c=a+w/2; a+=w
        if any(p<c<q for p,q in gone) or r.random()<miss: continue
        hh=h+r.normal(0,.012); lean=r.normal(0,.5) if r.random()<.85 else r.normal(0,5); o=where+side*(.062+r.uniform(0,.010))
        p=(o,hh/2+.01,c) if ax=='x' else (c,hh/2+.01,o); sz=(.024,hh,w-.010) if ax=='x' else (w-.010,hh,.024)
        pboard(T,p,sz,col if r.random()<.86 else BARE,pitch=lean if ax=='x' else 0,roll=0 if ax=='x' else lean)
    a=a0
    while a<a1-.3:
        l=min(r.uniform(1.2,2.4),a1-a); c=a+l/2; b=a+l
        if not any(p<c<q for p,q in gone): o=where+side*.085; pboard(T,(o,h-.05,c) if ax=='x' else (c,h-.05,o),(.03,.085,l-.02) if ax=='x' else (l-.02,.085,.03),MUST)
        a=b
def planks(T,x0,z0,x1,z1,y,ax='z',miss=.05,holes=(),mat='wood',yaw=0.,c=None):
    """boards under a ceiling. yaw and c: whole field turned around c"""
    r=T.rng; a0,a1,b0,b1=(x0,x1,z0,z1) if ax=='z' else (z0,z1,x0,x1); a=a0
    while a<a1-.03:
        w=min(r.uniform(.17,.32),a1-a); b=b0-r.uniform(0,.8)
        while b<b1:
            l=r.uniform(1.6,3.2); s,e=max(b,b0),min(b+l,b1); b+=l
            if e-s<.15: continue
            u,v=a+w/2,(s+e)/2; X,Z=(u,v) if ax=='z' else (v,u)
            if r.random()<miss or any(abs(u-(hx if ax=='z' else hz))<q+w/2 and s<(hz if ax=='z' else hx)+q and e>(hz if ax=='z' else hx)-q for hx,hz,q in holes): continue
            if c: X,Z=c(X,Z)
            T.block(mat,(X,y+r.normal(0,.005),Z),(w-r.uniform(.006,.022),.034,e-s-.012) if ax=='z' else (e-s-.012,.034,w-r.uniform(.006,.022)),yaw=yaw+r.normal(0,.25),r=.006,rough=.003,n=2,chip=0)
        a+=w
def earth(T,poly,y=0.,seed=1): T.mortar('earth',poly,lambda a,b,z:np.stack(np.broadcast_arrays(a,y+np.asarray(z),b),1),lo=-.028,hi=.012,cell=.13,seed=seed)
def scree(T,P,mat,n,fx,fz,lo,hi):
    for _ in range(n): s=lo+(hi-lo)*T.rng.random()**2.2; P.drop(mat,fx(),fz(),(s*1.35,s*.75,s),n=2,rough=.03,chip=2)
def frame_t(T,x,z,ax,w,h,d=.16):
    """a pair of posts and a lintel in a narrow passage"""
    r=T.rng
    for s in(-1,1): p=(x,z+s*(w/2-d/2-.03)) if ax=='x' else (x+s*(w/2-d/2-.03),z); q=r.normal(0,.03,2); T.beam('timber',(p[0]+q[0],0,p[1]+q[1]),(p[0],h-.15,p[1]),d,d,r=.03,rough=.015)
    a,b=((x,h-.10,z-w/2),(x,h-.10,z+w/2)) if ax=='x' else ((x-w/2,h-.10,z),(x+w/2,h-.10,z)); T.beam('timber',a,b,d*1.1,d*1.15,r=.03,rough=.018)
def ring(T,x,y,z,ax='x',s=1):
    T.block('iron',(x,y+.09,z),(.07,.06,.05),r=.008,n=2,chip=0,rough=.002)
    T.link('iron',(x+(s*.035 if ax=='x' else 0),y,z+(s*.035 if ax=='z' else 0)),(0,-1,0) if ax=='x' else (.001,-1,0),0 if ax=='x' else math.pi/2,R=.075,r=.011)
# ------------------------------------------------------------------ the arch
def rope_path(o0=1.62,a=1.5,sp=3.2,ry=1.3,mid=.62):
    t=np.linspace(math.pi,0,300); X=(a+mid)*np.cos(t); Y=(ry+mid)*np.sin(t); L=np.concatenate([[0],np.cumsum(np.hypot(np.diff(X),np.diff(Y)))]); La=sp-o0; Lb=La+L[-1]
    def f(u,v,z,x0=27.5):
        u,v,z=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float),np.asarray(z,float)); q=np.interp(np.clip(u-La,0,L[-1]),L,t); zz=np.where(u<La,-(a+v),np.where(u>Lb,a+v,(a+v)*np.cos(q))); y=np.where(u<La,o0+u,np.where(u>Lb,sp-(u-Lb),sp+(ry+v)*np.sin(q))); return np.stack([x0+z,y,45+zz],1)
    return f,Lb+La
def arch(H):
    T=H.T; r=T.rng; f=H.face('x',27.5,1); op=lambda d:unary_union([sbox(45-1.5-d,-1,45+1.5+d,3.2),Polygon([(45+(1.5+d)*math.cos(t),3.2+(1.3+d)*math.sin(t)) for t in np.linspace(0,math.pi,40)]).buffer(0)])
    face=sbox(41,-.12,49,7.12); high=sbox(40,1.60,50,9); hole=unary_union([op(.36),op(.88).intersection(high)])
    whole=Polygon([(41,-.2),(49,-.2),(49,4.2),(48.7,5.3),(48.9,7.2),(41.3,7.2),(41.1,5.6),(41.35,4.6),(41,3.4)])
    T.wall('front',face.difference(hole),f,zones=[(1.6,(.62,.95),(.8,1.5))],ch=(.34,.56),ln=(.45,1.2),whole=whole,out=.055,joint=.026,chip=1.3,depth=.2,r=.032,mix=.16,step=.12); T.mortar('mortar',face.difference(op(.05)),f,lo=-.09,hi=-.015,seed=31)
    T.arch('front',45,3.2,1.5,1.3,.36,f,n=13,out=.07,depth=.45,key=.02,r=.034,step=.10)
    for s in(-1,1):
        y=-.1; i=0
        while y<3.19:
            h=min(r.uniform(.42,.66),3.2-y); h=h if 3.2-y-h>.2 else 3.2-y; w=.36 if y+h>1.62 else (.86 if (i+(s>0))%2 else .5); a=45+s*1.5; T.stone('front',sbox(min(a,a+s*w),y,max(a,a+s*w),y+h),f,depth=.45,out=.07,r=.034,step=.11,chip=1.2); y+=h; i+=1
    # the rope comes out of the dungeon on both sides, turns up and closes over the mouth. One length is gone, twice it was hacked
    g,L=rope_path(); T.band('stone',0,L,.40,.86,g,relief=.085,cell=.015,depth=.03,off=.15,crack=.16,cut=(2.55,7.9),skip=((8.62,9.35),))
    for s in(-1,1): T.block('front',(27.56,1.70,45+s*2.13),(.30,.30,.58),r=.03,n=5,chip=2)                           # corner stones where it turns
    # the lost length lies in front, face up
    c,s_=math.cos(.6),math.sin(.6); o=(29.35,47.75); T.block('front',(o[0],.13,o[1]),(.74,.24,.47),yaw=math.degrees(.6),r=.03,n=5,chip=3); T.band('front',-.35,.35,-.21,.21,lambda u,v,z:np.stack([o[0]+u*c+v*s_,.235+z,o[1]-u*s_+v*c],1),relief=.05,cell=.015,depth=.0,off=.9,crack=.3)
    # two piers of old single blocks, a lintel in three pieces that carries the verse, and a worn drip course
    for s in(-1,1):
        y=-.35; 
        for h in((1.95,1.35,1.75) if s>0 else (1.55,1.95,1.55)): T.block('front',(27.60+r.normal(0,.015),y+h/2,45+s*3.05+r.normal(0,.012)),(1.10,h-.015,.98),yaw=r.normal(0,.8),roll=r.normal(0,.3),r=.05,n=8,rough=.045,chip=5); y+=h
        T.block('front',(27.62,5.27,45+s*3.05),(1.24,.36,1.14),r=.045,n=6,rough=.03,chip=4)
    for z0,z1,dy,ro,dx in((41.42,43.22,-.035,1.3,-.02),(43.25,46.78,0,0,.05),(46.82,48.6,-.05,-1.9,-.03)): T.block('front',(27.62+dx,6.035+dy,(z0+z1)/2),(1.12,1.14,z1-z0),pitch=ro,r=.05,n=9,rough=.018 if dx>0 else .045,chip=2 if dx>0 else 6)
    z=41.15
    while z<48.7: w=min(r.uniform(.9,1.6),48.85-z); r.random()<.88 and T.block('front',(27.66+r.normal(0,.03),6.78+r.normal(0,.012),z+w/2),(1.36,.30,w-.015),yaw=r.normal(0,1),pitch=r.normal(0,.8),r=.045,n=6,rough=.04,chip=4); z+=w
    for x,y,z,a in((28.19,1.75,42.0,0),(28.19,2.45,41.88,0),(28.19,2.1,48.05,0),(28.19,2.75,47.95,0),(28.19,1.35,47.98,0),(28.19,3.3,42.05,0)): ring(T,x,y,z)
    # roots that came over the edge
    for z,l,b in((42.2,2.9,.5),(42.75,1.7,.2),(41.7,3.6,.3),(47.9,2.2,-.4),(48.35,3.1,-.2)):
        p=np.array([28.1,7.15,z]); R=.036
        for i in range(int(l/.42)): q=p+np.array([.12*math.exp(-i) +r.normal(0,.04),-.42,b*.12+r.normal(0,.07)]); q[0]=max(q[0],28.22); T.rope('char',p,q,0,R,m=7,step=.14); p=q; R*=.80
    P=T.Pile(27.4,46.4,31,50.4)
    for s in sorted([r.uniform(.12,.70) for _ in range(34)],reverse=True): x,z=28.7+abs(r.normal(0,.55)),48.75+r.normal(0,.55); z>47.2 and P.drop('front',x,z,(s*r.uniform(1,1.6),s*r.uniform(.55,.85),s),ground=-.05,n=3,rough=.04,chip=3)
    P=T.Pile(27.4,39.5,31,43.6)
    for s in sorted([r.uniform(.10,.42) for _ in range(16)],reverse=True): x,z=28.6+abs(r.normal(0,.4)),41.0+r.normal(0,.5); z<42.4 and P.drop('front',x,z,(s*1.35,s*.75,s),ground=-.05,n=3,rough=.04,chip=3)
    # what is left of the prison's own gate: two hinge pins, torn half out
    for s in(-1,1):
        for y in(.7,2.6): T.beam('iron',(26.4,y,45+s*1.56),(26.42,y+(.04 if s>0 else -.02),45+s*1.33),.07,.09,r=.012,n=2,rough=.004,chip=0); T.lathe('iron',(26.42,y,45+s*1.31),[(0,-.02),(.028,-.02),(.028,.16),(0,.16)],n=8)
# ------------------------------------------------------------------ hall: the hole and its stair
def shaft(H):
    T=H.T; R=1.62; cy=lambda R,s:(lambda u,v,z:np.stack([12+(R-s*np.asarray(z))*np.cos(np.asarray(u)/R),np.broadcast_to(np.asarray(v,float),np.shape(u)),45+(R-s*np.asarray(z))*np.sin(np.asarray(u)/R)],1))
    T.wall('stone',sbox(0,-16.2,TAU*R,-.20),cy(R,1),ch=(.34,.52),ln=(.5,1.1),out=.018,depth=.08,step=.17,joint=.022,mix=.08)
    g=.72; T.wall('stone',sbox(g*R,.14,(TAU-g)*R,.415),cy(R,1),ch=(9,9),ln=(.45,.8),out=.015,depth=.07,mix=0)
    R2=1.95; T.band('stone',.56*R2,(TAU-.56)*R2,.145,.40,cy(R2,-1),relief=.045,cell=.013,depth=.012,off=.0,crack=.10,cut=(6.2,))
    n=15; a0,a1=.60,TAU-.60
    for i in range(n): a,b=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n; T.stone('floor',Polygon([(12+q*math.cos(t),45+q*math.sin(t)) for q,ts in((1.57,np.linspace(a,b,5)),(2.01,np.linspace(b,a,5))) for t in ts]),H.floor(.425),depth=.06,out=.010,joint=.014,r=.022,chip=1.3,step=.10)
    for s in(-1,1):                                                                                  # two short posts: here is the way in
        x,z=12+1.785*math.cos(.655),45+s*1.785*math.sin(.655); T.block('stone',(x,.30,z),(.46,.64,.40),yaw=-s*37,r=.03,n=6,chip=3,rough=.018); T.block('stone',(x,.66,z),(.54,.13,.48),yaw=-s*37,r=.03,n=5,chip=3)
    for i in range(14):                                                                              # a border of fitted slabs around the ring
        a,b=.60+(TAU-1.2)*i/14,.60+(TAU-1.2)*(i+1)/14; T.stone('floor',Polygon([(12+q*math.cos(t),45+q*math.sin(t)) for q,ts in((1.97,np.linspace(a,b,5)),(2.72+.10*math.sin(i*2.3),np.linspace(b,a,5))) for t in ts]),H.floor(.030),depth=.07,out=.008,joint=.016,r=.022,chip=1.2,step=.14)
    T.stone('floor',Polygon([(12+1.60*math.cos(t),45+1.60*math.sin(t)) for t in np.linspace(-.56,.56,7)]+[(14.62,46.35),(14.62,43.65)]),H.floor(.026),depth=.07,out=.004,joint=.012,r=.03,chip=2,step=.14)
    # the air shaft: a dressed rim and four bars
    a,b,c,d=OCULUS
    for x,z,sx,sz in((12,b-.17,1.9,.34),(12,d+.17,1.9,.34),(a-.17,45,.34,1.2),(c+.17,45,.34,1.2)): T.block('stone',(x,8.93,z),(sx,.34,sz),r=.03,n=5,chip=2)
    for x in(11.7,12.0,12.3): T.beam('iron',(x,9.10,b),(x,9.10,d),.035,.035,r=.006,n=2,rough=.002,chip=0)
    # an iron fire basket: the crew dries its lime here
    x,z=14.75,48.2; T.lathe('iron',(x,.78,z),[(.05,0),(.22,.05),(.33,.20),(.37,.32),(.345,.32),(.30,.21),(.19,.09),(0,.07)],n=22)
    for q in(.4,2.5,4.6): T.beam('iron',(x+.40*math.cos(q),0,z+.40*math.sin(q)),(x+.20*math.cos(q),1.0,z+.20*math.sin(q)),.045,.045,r=.01,n=2,rough=.003,chip=0)
    r=T.rng
    for i in range(7): q=i*.9; T.beam('char',(x+.27*math.cos(q),1.08,z+.27*math.sin(q)),(x-.10*math.cos(q),1.00,z-.10*math.sin(q)),.06,.06,r=.02,rough=.01,n=3)
    for _ in range(90): q=r.uniform(0,TAU); l=abs(r.normal(0,.11)); w=r.uniform(.016,.045); T.block('ember',(x+l*math.cos(q),.96+w*.4,z+l*math.sin(q)),(w*1.3,w*.8,w),yaw=r.uniform(0,360),n=2,chip=0,r=.006)
    P=T.Pile(12,46,18,51); scree(T,P,'rubble',34,lambda:15.7+r.normal(0,.30),lambda:49.0+r.normal(0,.22),.08,.26)
    for j in range(-26,35):
        y=-7.4+(j+1)*SP['s']; T.stone('floor',Polygon([(12+a,45+b) for a,b in sector(j,.23,1.60,1.0)]).buffer(0),H.floor(y),depth=.19,out=.006,joint=.012,r=.03,chip=1.0,step=.15)
    T.lathe('stone',(12,-7.6,45),[(.235,0),(.235,7.54),(.20,7.58),(0,7.58)],n=16)
    # the grille: bars let into the wall, a hatch in it, chained
    y=-6.0
    for q in np.arange(-1.52,1.53,.17): l=math.sqrt(1.63**2-q*q); T.beam('iron',(12-l,y,45+q),(12+l,y,45+q),.030,.030,r=.008,n=2,rough=.002,chip=0)
    for q in(-1.0,-.42,.42,1.0): l=math.sqrt(1.63**2-q*q); T.beam('iron',(12+q,y-.03,45-l),(12+q,y-.03,45+l),.055,.022,r=.006,n=2,rough=.002,chip=0)
    for a,b in(((12.36,44.22),(13.24,44.22)),((12.36,44.86),(13.36,44.86)),((12.36,44.22),(12.36,44.86)),((13.22,44.22),(13.22,44.86))): T.beam('iron',(a[0],y+.035,a[1]),(b[0],y+.035,b[1]),.05,.03,r=.006,n=2,rough=.002,chip=0)
    T.chain('iron',(12.50,y+.05,44.16),(12.66,y+.05,44.42),-.05); T.chain('iron',(12.62,y+.05,44.10),(12.46,y+.05,44.40),-.04); T.block('iron',(12.56,y+.10,44.30),(.13,.06,.16),yaw=24,r=.012,n=3,chip=0,rough=.003)
def patch(H):
    """a kobold mends the corner between hall and passage: small stones, much too much mortar, nothing in line"""
    T=H.T; f=lambda a,y,z:np.stack(np.broadcast_arrays(18.36+np.asarray(z),y,a),1); reg=Polygon([(46.98,.0),(47.92,.0),(47.94,1.1),(47.75,1.5),(47.45,1.42),(47.2,1.85),(46.98,1.9)])
    T.plaster('lime',(47.45,.8),(.62,1.0),reg.buffer(.05),f,z=.0,seed=7); T.wall('rubble',reg,f,ch=(.10,.19),ln=(.14,.34),out=.055,joint=.05,depth=.06,mix=.0,chip=1.5,step=.07)
    P=T.Pile(18.3,46.2,20.6,48); scree(T,P,'rubble',26,lambda:19.0+T.rng.normal(0,.28),lambda:47.62+T.rng.normal(0,.12),.07,.20)
# ------------------------------------------------------------------ hidden base
def w10(H):
    T=H.T; r=T.rng; rect=Polygon([L10(a,b) for a,b in((-4.38,-5.28),(4.38,-5.28),(4.38,5.28),(-4.38,5.28))]); way=Polygon([L10(a,b) for a,b in((4.2,-1.0),(9.4,-1.0),(9.4,1.55),(4.2,1.55))]); out_=Polygon([L10(a,b) for a,b in((-2.55,-5),(.05,-5),(.05,-9.2),(-2.55,-9.2))]); earth(T,unary_union([rect,way,out_]).buffer(.02),seed=3)
    planks(T,-4.4,-5.3,4.4,5.3,2.972,ax='z',miss=.07,holes=((2.6,3.6,.5),(-3.2,-3.6,.4)),yaw=-45,c=L10)
    for b in(-3.9,-1.3,1.3,3.9): p,q=L10(-4.4,b),L10(4.4,b); T.beam('timber',(p[0],2.84,p[1]),(q[0],2.84,q[1]),.24,.22,r=.035,rough=.022,n=5)
    for b in(-3.9,1.3,3.9):
        for a in(-4.16,4.16):
            if a>0 and b==1.3: continue
            p=L10(a,b); T.beam('timber',(p[0],0,p[1]),(p[0]+r.normal(0,.03),2.75,p[1]),.23,.23,r=.04,rough=.02,n=5)
    for b in(-1.0,1.55): p=L10(4.55,b); T.beam('timber',(p[0],0,p[1]),(p[0],2.5,p[1]),.20,.20,r=.035,rough=.02)
    p,q=L10(4.55,-1.2),L10(4.55,1.75); T.beam('timber',(p[0],2.56,p[1]),(q[0],2.56,q[1]),.24,.22,r=.035,rough=.02)
    c=L10(-.5,.6); P=T.Pile(c[0]-1,c[1]-1,c[0]+1,c[1]+1)                                                                  # three stones carry the shield
    for i in range(3): a=i*2.1+.4; P.drop('charstone',c[0]+.24*math.cos(a),c[1]+.24*math.sin(a),(.20,.17,.18),n=3,rough=.03,chip=2)
    T.lathe('iron',(c[0],.155,c[1]),[(0,.0),(.10,.004),(.26,.045),(.40,.12),(.425,.15),(.41,.15),(.25,.065),(.09,.022),(0,.02)],n=26,tilt=5,yaw=30); T.lathe('iron',(c[0]+.01,.100,c[1]),[(0,0),(.07,.01),(.085,.06),(0,.06)],n=14)
    for _ in range(90): a=r.uniform(0,TAU); d=abs(r.normal(0,.13)); s=r.uniform(.012,.04); T.block('char',(c[0]+d*math.cos(a),.195+.10*(d/.4)**2+s*.3,c[1]+d*math.sin(a)),(s*1.5,s*.7,s),yaw=r.uniform(0,360),n=2,chip=0,r=.006)
    for a in(.3,1.7,3.9): T.beam('char',(c[0]+.26*math.cos(a),.25,c[1]+.26*math.sin(a)),(c[0]-.07*math.cos(a),.24,c[1]-.07*math.sin(a)),.05,.05,r=.015,rough=.01,n=3)
    # the board with the rules, on the wall that you see from the way in
    for i,(w,dy) in enumerate(((2.05,0),(2.15,.24),(2.10,.48),(1.98,.72))): q=L10(-4.27,.62+r.normal(0,.03)); pboard(T,(q[0],1.12+dy,q[1]),(.035,.232,w),GREEN,yaw=-45,roll=0)
    for b in(-.2,1.45): q=L10(-4.30,b); T.block('wood',(q[0],1.48,q[1]),(.03,1.05,.10),yaw=-45,r=.006,n=2,chip=0,rough=.003)
    P=T.Pile(26,8,42,26)
    for _ in range(70):
        s=r.uniform(.04,.19); e=r.integers(0,3); a,b=((-4.2+r.normal(0,.08),r.uniform(-5,5)),(4.2+r.normal(0,.08),r.choice([-1,1])*r.uniform(1.9,5.1)),(r.uniform(-4,4),5.1+r.normal(0,.08)))[e]; P.drop('rubble',*L10(a,b),(s*1.3,s*.75,s),n=2,rough=.03,chip=2)
def w11(H):
    T=H.T; r=T.rng; earth(T,unary_union([sbox(39,6,45,12),sbox(30,3,45,6),sbox(45,6,54,9),sbox(51,9,54,15)]),seed=5); planks(T,39,6,45,12,2.972,ax='z',miss=.05,holes=((43.3,10.4,.36),(40.2,8.0,.3)))
    for x in(36.2,40.6): frame_t(T,x,4.5,'x',3.0,3.0)
    frame_t(T,48.6,7.5,'x',3.0,2.7); frame_t(T,52.5,11.2,'z',3.0,2.7)
    # the door to the east was kicked in: one hinge, three boards
    for z,l,ro in((6.98,2.2,0),(7.20,1.35,0)): T.block('wood',(45.18,l/2,z),(.045,l,.20),r=.008,n=2,rough=.004,chip=1)
    T.block('wood',(46.05,.05,8.15),(1.9,.045,.21),yaw=18,r=.008,n=2,chip=1); T.block('wood',(46.35,.055,7.05),(1.2,.045,.20),yaw=-31,r=.008,n=2,chip=1)
    P=T.Pile(38,2,55,16); scree(T,P,'rubble',30,lambda:r.uniform(39.3,44.7),lambda:r.choice([6.25,11.8])+r.normal(0,.08),.04,.17); scree(T,P,'rubble',26,lambda:r.uniform(33,44),lambda:3.2+r.normal(0,.08),.04,.2); scree(T,P,'rubble',22,lambda:r.uniform(46,51),lambda:r.choice([6.2,8.8])+r.normal(0,.07),.04,.16)
def quarters(H):
    T=H.T; r=T.rng; earth(T,unary_union([sbox(54,3,60,9),sbox(54,12,60,18)]),seed=7); planks(T,54,3,60,9,2.972,miss=.05,holes=((55.2,3.8,.35),)); planks(T,54,12,60,18,2.972,miss=.05,holes=((58.1,13.4,.36),))
    wains(T,'z',3.0,1,54.1,59.9,gone=((57.0,57.7),)); wains(T,'z',9.0,-1,54.1,59.9,gone=((55.2,56.1),)); wains(T,'z',18.0,-1,54.1,59.9,gone=((58.4,59.3),)); wains(T,'x',54.0,1,14.5,17.9); wains(T,'x',54.0,1,3.1,6.5); wains(T,'z',12.0,1,54.1,57.2)
    def niche(z,y,h,w,col):
        x=59.955
        for s in(-1,1): pboard(T,(x,y+h/2,z+s*(w/2+.055)),(.04,h+.18,.11),col)
        pboard(T,(x-.01,y+h+.06,z),(.045,.11,w+.24),col); pboard(T,(x-.02,y-.045,z),(.10,.05,w+.26),col)
    for i,(z,y) in enumerate(NICHE12): niche(z,y,.60,.80,GREEN if y>1 else MUST)
    for z,y in NICHE13: niche(z,y,.55,.84,MUST)
    for f,c,rr,sd,reg in((H.face('z',3.0,1),(58.6,2.1),(1.2,.62),3,sbox(54.1,1.2,59.9,2.95)),(H.face('x',54.0,1),(4.6,2.2),(1.2,.55),5,sbox(3.1,1.2,6.6,2.95)),(H.face('z',9.0,-1),(57.4,2.15),(1.6,.6),8,sbox(54.1,1.2,59.9,2.95)),(H.face('z',18.0,-1),(56.2,2.1),(1.5,.6),9,sbox(54.1,1.2,59.9,2.95)),(H.face('z',12.0,1),(55.6,2.1),(1.1,.6),12,sbox(54.1,1.2,57.9,2.95))): T.plaster('plaster',c,rr,reg,f,z=.050,seed=sd)
    # W12: the hammock still hangs by one end from the post, its other rope on the floor
    T.rope('hemp',(54.35,2.35,4.45),(55.1,1.62,3.75),.04,.011); T.rope('hemp',(57.5,.03,4.0),(58.6,.03,4.3),0,.011); T.rope('hemp',(59.65,2.3,4.5),(59.62,1.7,4.46),0,.011)
    # W13: what was a bed: two sides, slats, all fallen in on itself
    for a,b in(((56.0,.24,17.35),(58.0,.10,17.45)),((55.9,.34,16.35),(57.9,.06,16.30))): T.beam('timber',a,b,.09,.16,r=.015,rough=.008)
    for i in range(9): x=56.1+i*.21; T.block('wood',(x+r.normal(0,.03),.13+.10*abs(math.sin(i*2.1)),16.85+r.normal(0,.08)),(.13,.025,1.0+r.normal(0,.1)),yaw=r.normal(0,13),pitch=r.normal(0,9),r=.005,n=2,chip=0)
    for x,z,h in((55.93,16.30,.92),(55.96,17.38,.70)): T.beam('timber',(x,0,z),(x-.05,h,z),.09,.09,r=.015)
    P=T.Pile(54,12,60,18); scree(T,P,'rubble',22,lambda:59.75+r.normal(0,.07),lambda:r.uniform(12.3,17.7),.04,.15)
def w14(H):
    T=H.T; r=T.rng; earth(T,unary_union([sbox(45,15,51,21),sbox(51,15,54,18)]),seed=9); planks(T,45,15,51,21,2.772,miss=.03); T.beam('timber',(50.0,2.62,15.02),(50.0,2.62,20.98),.17,.17,r=.03,rough=.015)
    for s,z in((-1,15.80),(1,17.20)): T.block('wood',(51.29,1.16,z),(.07,2.34,.13),r=.008,n=2,chip=0,rough=.003)                 # new frame, straight for once
    T.block('wood',(51.29,2.385,16.5),(.07,.13,1.56),r=.008,n=2,chip=0,rough=.003)
def w15(H):
    T=H.T; r=T.rng; earth(T,unary_union([sbox(18,3,30,12),sbox(21,12,24,24),sbox(15,21,21.02,24)]),seed=11)
    sag=lambda x,z:3.0-.72*math.exp(-((x-24.4)/3.3)**2-((z-7.8)/2.6)**2)-.42*math.exp(-((x-19.6)/1.6)**2-((z-5.0)/1.8)**2); z=3.0
    while z<12:
        h=min(r.uniform(.55,.85),12-z); x=18.
        while x<30:
            w=min(r.uniform(.6,1.25),30-x); c=(x+w/2,z+h/2); y=sag(*c); g=math.hypot(c[0]-24.4,(c[1]-8.6)); x+=w
            if g<.62: continue                                                                                              # the crack: here stones fell, cold light comes in
            d=3.0-y; T.block('rubble',(c[0],y+.13-r.uniform(0,.10)*(.3+d),c[1]),(w-.03,.34,h-.03),yaw=r.normal(0,1+5*d),pitch=r.normal(0,1.5+11*d),roll=r.normal(0,1.5+11*d),r=.035,n=4,rough=.035,chip=2.5)
        z+=h
    for x,z0,z1,y in((22.4,5.0,11.6,2.50),(26.6,4.6,11.4,2.42)): T.beam('timber',(x,y+.1,z0),(x+.1,y,z1),.24,.26,r=.04,rough=.025,n=5); T.beam('timber',(x-.05,0,z1-.7),(x+.05,y-.12,z1-.5),.19,.19,r=.035,rough=.02)
    T.beam('timber',(22.35,0,5.6),(22.4,2.4,5.5),.19,.19,r=.035,rough=.02); T.beam('timber',(26.5,.0,5.35),(26.75,1.25,5.15),.19,.19,r=.03,rough=.03); T.beam('timber',(27.4,.14,6.2),(28.9,.10,5.5),.19,.19,r=.03,rough=.03)   # this one broke
    P=T.Pile(18,3,30,12)
    for cx,cz,n,sp,m in((24.6,9.9,54,.95,.62),(19.2,4.5,34,.62,.45),(28.9,10.8,24,.5,.36)):
        for s in sorted([r.uniform(.07,m) for _ in range(n)],reverse=True): a=r.uniform(0,TAU); d=abs(r.normal(0,sp)); X,Z=cx+d*math.cos(a)*1.2,cz+d*math.sin(a)*.8; (18.2<X<29.8 and 3.2<Z<11.8 and not(21.4<X<23.6 and Z>9.6)) and P.drop('rubble',X,Z,(s*r.uniform(1,1.6),s*r.uniform(.5,.85),s),cap=.9-.55*d,n=3,rough=.03,chip=3)
    scree(T,P,'rubble',90,lambda:r.uniform(18.3,29.7),lambda:r.uniform(3.2,11.8),.02,.085)
    for z in(14.4,18.0): frame_t(T,22.5,z,'z',3.0,2.7)
    frame_t(T,18.4,22.5,'x',3.0,2.7); T.rope('lime',(20.1,.03,5.6),(20.55,.035,5.3),0,.021,m=8,step=.05)
    p=(20.55,.035,5.3); R=.021
    for i in range(16): a=-.4+1.1*math.sin(i*.75); q=(p[0]+.085*math.cos(a),.028,p[2]-.085*math.sin(a)); T.rope('lime',p,q,0,R,m=8,step=.05); p=q; R*=.93                  # the skin a snake left
def w16(H):
    T=H.T; r=T.rng; room=sbox(3,18,15,27); pit=sbox(5.88,20.38,9.12,23.62); g=.40; earth(T,room.difference(sbox(5.95,20.45,9.05,23.55)),seed=13); earth(T,sbox(6,20.5,9,23.5),y=-6,seed=14)
    bad=[(12.6,19.6,1.5),(4.2,26.0,1.2),(10.4,25.7,1.0),(13.9,24.9,.7),(10.6,21.2,.55),(4.0,19.0,.8)]; fl=H.floor(0)
    for i in range(int(12/g)):
        for j in range(int(9/g)+1):
            q=sbox(3+i*g,18+j*g,3+(i+1)*g,18+(j+1)*g).intersection(room).difference(pit)
            if q.is_empty or q.area<.02 or q.geom_type!='Polygon': continue
            x,z=q.centroid.coords[0]; k=min([math.hypot(x-a,z-b)/c for a,b,c in bad])
            if r.random()<(1.0 if k<.55 else .55 if k<.95 else .05): continue
            way=x>9.1 and abs(z-22.6)<.62; rim=5.4<x<9.6 and 19.9<z<24.1; edge=i in(1,28) and 0<j<21 or j in(1,21) and 0<i<29
            u=r.uniform(.02,.42),r.uniform(.05,.60)
            if edge or rim: u=(r.uniform(.05,.4),r.uniform(.965,.995))                                                       # dark
            elif way or (i+j)%2==0: u=(r.uniform(.93,.99),r.uniform(.05,.60))                                               # cream
            n0=len(T.G.get('shrine',[])); T.stone('shrine',q,(lambda a,b,z,s=r.normal(0,.011 if k>1.2 else .035,2),x=x,z0=z:fl(a,b,np.asarray(z)+.016+(np.asarray(a)-x)*s[0]+(np.asarray(b)-z0)*s[1])),depth=.030,r=.008,joint=.012,out=.004,step=.20,chip=1.0,flat=.4); m=len(T.G.get('shrine',[]))-n0; m and tone(T,'shrine',*u,n=m)
    P=T.Pile(3,18,15,27)
    for a,b,c in bad:
        for _ in range(int(16*c)): s=r.uniform(.05,.2); n0=len(T.G['shrine']); X,Z=a+r.normal(0,c*.5),b+r.normal(0,c*.5); (3.2<X<14.8 and 18.2<Z<26.8 and not(5.6<X<9.4 and 20.1<Z<23.9)) and P.drop('shrine',X,Z,(s,.028,s*r.uniform(.5,1)),n=2,rough=.01,chip=2); len(T.G['shrine'])>n0 and tone(T,'shrine',r.choice([.2,.95]),r.choice([.3,.3,.98]))
    # the pit
    for ax,w,s,a in(('x',6,1,20.5),('x',9,-1,20.5),('z',20.5,1,6),('z',23.5,-1,6)): T.wall('rubble',sbox(a,-6.05,a+3,-.13),H.face(ax,w,s),ch=(.20,.42),ln=(.3,.8),out=.03,depth=.07,mix=.1,step=.17)
    for a,b in(((5.9,20.40),(9.1,20.40)),((5.9,23.60),(9.1,23.60)),((5.90,20.4),(5.90,23.6)),((9.10,20.4),(9.10,23.6))): T.beam('timber',(a[0],-.055,a[1]),(b[0],-.055,b[1]),.20,.15,r=.02,rough=.012,n=4)
    for z,s in((20.56,1),(23.44,-1)):                                                                                        # the two leaves hang down
        for i in range(12): x=6.14+i*.247; w=.235; l=1.45-(.25 if r.random()<.2 else 0); (i,s) not in((8,1),(3,-1)) and T.block('wood',(x,-.12-l/2,z+s*(.05+.10)),(w,l,.05),pitch=-s*7,r=.008,n=2,chip=1,rough=.004)
        for y in(-.35,-1.15): T.beam('iron',(6.05,y,z+s*(.10+.12*(-y-.1))),(8.95,y,z+s*(.10+.12*(-y-.1))),.05,.014,r=.004,n=2,chip=0)
        T.chain('iron',(8.8,-1.2,z+s*.26),(8.95,.0,z-s*.04),.05)
    for i in range(6):
        for j in range(6):
            if r.random()<.18: continue
            x,z=6.28+i*.49+r.normal(0,.05),20.78+j*.49+r.normal(0,.05); h=r.uniform(.7,1.05); T.lathe('iron',(x,-6.02,z),[(.034,0),(.030,h*.4),(.020,h*.8),(0,h)],n=6,tilt=r.normal(0,5),yaw=r.uniform(0,360))
    T.beam('timber',(5.15,.0,24.35),(5.15,.62,24.35),.10,.10,r=.02); T.rope('hemp',(5.15,.42,24.35),(6.12,.02,23.30),.06,.016); T.rope('hemp',(6.12,.02,23.30),(6.14,-5.7,23.28),0,.016,step=.2)
    for k in range(12): T.block('hemp',(6.13,-.5-k*.44,23.29),(.055,.05,.055),r=.02,n=2,chip=0)
    # the throne: stones carried here from the prison, with a length of its rope
    T.block('stone',(4.32,.16,22.5),(1.70,.36,1.92),r=.035,n=7,chip=3); T.block('stone',(4.33,.64,22.5),(1.22,.62,1.36),r=.03,n=6,chip=2); T.block('stone',(3.76,1.42,22.5),(.44,1.02,1.46),r=.03,n=6,chip=2); T.block('stone',(3.76,2.45,22.5),(.42,.24,1.40),r=.03,n=6,chip=4); T.block('stone',(3.75,2.73,22.40),(.38,.34,.86),r=.04,n=6,chip=5,rough=.03)
    T.block('stone',(3.75,2.10,22.5),(.40,.44,1.44),r=.02,n=5); T.band('stone',21.80,23.20,1.90,2.30,H.face('x',3.955,1),relief=.05,cell=.013,depth=.004,off=.2,crack=.2,cut=(22.95,))
    for z in(21.95,23.05): T.block('stone',(4.36,1.10,z),(1.16,.34,.30),r=.028,n=6,chip=2); T.block('stone',(4.86,1.02,z),(.16,.52,.34),r=.028,n=4,chip=2)
    T.lathe('iron',(4.70,1.265,23.05),[(0,.02),(.028,.018),(.034,0)],n=12); T.lathe('iron',(4.70,1.262,23.05),[(.060,.0),(.060,.010),(.040,.012)],n=14)
    planks(T,3,18,15,27,3.375,ax='x',miss=.05,holes=((7.25,22.05,.44),(13.2,19.4,.5)))
    for x in(4.4,9.6,12.6): T.beam('timber',(x,3.24,18.02),(x,3.22,26.98),.24,.24,r=.04,rough=.02,n=5)
    wains(T,'x',15.0,-1,18.1,21.7,h=1.25,gone=((19.6,20.3),)); wains(T,'x',15.0,-1,23.3,26.9,h=1.25); wains(T,'z',27.0,-1,3.1,14.9,h=1.25,gone=((6.2,7.4),(11.6,12.3))); wains(T,'z',18.0,1,8.4,14.9,h=1.25,gone=((12.7,13.5),)); wains(T,'x',3.0,1,18.1,21.4,h=1.25); wains(T,'x',3.0,1,23.6,26.9,h=1.25)
    for i,dy in enumerate((0,.24,.48)): pboard(T,(14.90,1.62+dy,25.15+r.normal(0,.02)),(.035,.232,1.5+r.normal(0,.04)),MUST)
    for i,dy in enumerate((0,.24)): pboard(T,(18.6+r.normal(0,.02),1.42+dy,23.90),(1.15+r.normal(0,.04),.232,.035),GREEN)
    for f,c,rr,sd,reg in((H.face('z',18.0,1),(11.0,2.3),(1.9,.75),21,sbox(8.6,1.3,14.9,3.35)),(H.face('z',27.0,-1),(9.5,2.3),(2.2,.75),23,sbox(3.1,1.3,14.9,3.35)),(H.face('x',3.0,1),(25.2,2.4),(1.2,.7),24,sbox(23.7,1.3,26.9,3.35)),(H.face('x',3.0,1),(19.6,2.3),(1.1,.75),27,sbox(18.1,1.3,21.3,3.35))): T.plaster('plaster',c,rr,reg,f,z=.050,seed=sd)
    # bars under the light shaft, and roots
    for x in(7.02,7.18,7.34,7.50): T.beam('iron',(x,3.47,21.62),(x+.01,3.47,22.48),.022,.022,r=.005,n=2,chip=0,rough=.002)
    for x,z,l in((6.98,21.8,.9),(7.44,22.2,.6),(7.2,21.76,.4)):
        p=np.array([x,3.85,z]); R=.015
        for i in range(int((l+.4)/.2)): q=p+np.array([r.normal(0,.025),-.2,r.normal(0,.025)]); T.rope('char',p,q,0,R,m=5,step=.1); p=q; R*=.86
def w17(H):
    T=H.T; r=T.rng; earth(T,unary_union([sbox(3,6,12,12),sbox(6,12,9,18.3)]),seed=17); planks(T,3,6,12,12,2.972,miss=.08,holes=((10.9,7.0,.4),))
    for x0,x1 in((5.0,6.52),(6.55,8.16),(8.19,9.6)): T.block('stone',((x0+x1)/2,.855+r.normal(0,.008),9.1),(x1-x0,.30,3.04),r=.035,n=8,chip=3,rough=.018,yaw=r.normal(0,.4))
    for a in(5.5,9.1):
        for b in(8.2,10.0):
            T.block('stone',(a,.36,b),(.62,.70,.62),r=.03,n=5,chip=2)
    for x in(7.0,): T.block('stone',(7.3,.30,9.1),(2.6,.26,.4),r=.03,n=5,chip=2)
    # shelves: uprights still stand, most boards are down
    for z in(6.6,8.0,9.4,10.8): T.beam('timber',(11.72,0,z),(11.76,2.2 if z<9 else 1.5,z),.10,.10,r=.018,rough=.008)
    for z,y,p in((7.3,.42,2),(7.3,1.0,-3),(8.7,.45,9),(7.35,1.66,1),(10.1,.40,-14)): pboard(T,(11.72,y,z),(.34,.028,1.42),[GREEN,MUST][int(z*10)%2],pitch=p)
    for x,z,yw,ro in((11.0,9.9,24,5),(10.75,10.9,70,3),(11.1,8.9,8,30),(4.0,11.3,95,4)): pboard(T,(x,.05+.012*ro,z),(.32,.028,1.3),GREEN if x>10.8 else MUST,yaw=yw,roll=ro)
    P=T.Pile(3,6,12,12); scree(T,P,'rubble',50,lambda:11.3+r.normal(0,.35),lambda:r.uniform(6.4,11.7),.03,.13); scree(T,P,'rubble',26,lambda:r.uniform(3.3,11),lambda:r.choice([6.2,11.8])+r.normal(0,.06),.03,.15)
    for i,dy in enumerate((0,.25,.50,.75)): pboard(T,(7.6+r.normal(0,.02),1.28+dy,6.10),(2.0+r.normal(0,.05),.242,.035),BARE)
    # the secret door never fitted: its lintel sits askew and light shows around it
    T.beam('timber',(6.72,2.20,18.27),(8.3,2.10,18.27),.14,.16,r=.02,rough=.01)
def stones(H): 
    for f in(arch,shaft,patch,w10,w11,quarters,w14,w15,w16,w17): f(H)
