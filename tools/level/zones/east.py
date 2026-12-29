"""East canyon E2-E17: what is made by hand. See README.md in this folder."""
import math,numpy as np
from frames import skip
FIRES=[dict(id='shrine_candles',p=[100.9, 0.75, 26.9],c=[1.0, 0.7, 0.4],e=1.0,r=4.0,flicker=0.3),
 dict(id='beetle',p=[122.6, 0.55, 5.8],c=[1.0, 0.13, 0.05],e=1.5,r=8.0,flicker=0.12),          # what still glows when the beetle has moved or is dead
 dict(id='eternal',p=[126.0, 1.2, 86.6],c=[0.18, 0.24, 0.62],e=0.35,r=7.0,flicker=0.05),       # E11: the eyes of the six
 dict(id='cenotaph',p=[148.6, 1.95, 87.0],c=[0.20, 0.30, 0.80],e=0.55,r=6.0,flicker=0.05)]     # E12: the signs on the stone
C=(148.6,87.0); FA=math.radians(67.5); FD=(math.cos(FA),math.sin(FA))                            # cenotaph; direction of the face with the compartment
RP=[('z',84.0,1,146.4,148.7),('z',84.0,1,149.2,151.6),('z',90.0,-1,146.0,148.5),('x',153.0,-1,85.4,88.6)]   # reliefs in E12: axis, wall, side, from, to
RY=(.62,2.42)
from shapely.geometry import box as _b
SKIP=[('wall',a,w,.3,_b(p-.04,RY[0]-.04,q+.04,RY[1]+.04)) for a,w,s,p,q in RP]
BD=(1.22,1.66)                                                                                   # the binding rope in the cold rooms, carved band: axis, wall, side, pieces
ROPE=[('z',90.0,-1,((132.03,140.97),)),('x',132.0,1,((81.05,84.55),(86.45,89.97))),('x',141.0,-1,((81.05,84.55),(86.45,89.97))),('x',129.0,-1,((81.05,84.55),(86.45,89.97))),('z',81.0,1,((132.03,135.1),(137.9,140.97)))]
SKIP+=[('wall',a,w,.3,_b(p,BD[0],q,BD[1])) for a,w,s,l in ROPE for p,q in l]
SKIP+=[('wall','z',z,.12,_b(132.62,-.3,134.18,2.52)) for z in(8.76,9.24)]                       # timber frame of the mildewed door
def slit(K):
    """a crack in the wall between E2 and the passage to E5: red light comes through it in the dark"""
    q=np.random.default_rng(3); o=[]; y=.25
    while y<1.9: h=q.uniform(.14,.30); w=.045+.10*math.sin(min(1,(y-.2)/1.75)*math.pi); x=130.30+.10*math.sin(y*3.1); o.append(K.box(x-w+q.uniform(-.03,.02),y,8.6,x+w+q.uniform(-.02,.03),y+h+.01,9.4)); y+=h
    return K.U(o)
def solids(K):
    global KIT; KIT=K
    K.add.__globals__['SINK']['cut']=.080                                                        # only E2-E5 and E10-E12 are 'cut': the wall behind the stones came through between them as black patches
    K.add('ruin',K.box(95.88,17.7,7.7,96.24,21.3,11.2))                                             # the hermit walled up a crack of his store: outside is the cliff
    K.add('shrine',K.box(105.9,-.2,31.2,107.0,.55,32.0)); K.add('shrine',K.box(107.6,-.2,32.6,108.5,.42,33.9))    # two large pieces of the fallen arch
DOORS=[(133.5,15,'z',1.9,2.6),(138,10.5,'x',1.7,2.3),(145.5,6,'z',1.7,2.3),(126,7.5,'x',1.7,2.3),(129,7.5,'x',1.8,2.4),(136.5,81,'z',1.8,2.5),(132,85.5,'x',1.6,2.3),(129,85.5,'x',1.6,2.3),(141,85.5,'x',1.6,2.3),(144,85.5,'x',1.6,2.3)]   # openings between the rock rooms (build.py)
def cut(mat,m,k):
    if mat=='cut' and 'inside' in k and k['inside'][2]<20: return m-slit(KIT)-KIT.rotY(KIT.box(147.42,3.2,1.0,147.62,7,2.5),24,147.5,1.8)      # crack; smoke hole over the old camp
    if mat=='black': b=KIT.box(C[0]+.78,.20,C[1]-.19,C[0]+1.5,.47,C[1]+.19); return m-KIT.rotY(b,-67.5,*C)        # the compartment
    return m
def relief(H,ax,wall,side,a0,a1,seed):
    """a carved panel: a procession of hooded people, and what they walk to. Later somebody took a hammer to it"""
    import cv2; T=H.T; q=np.random.default_rng(seed); y0,y1=RY; W,h=a1-a0,y1-y0; px=70; nx,ny=int(W*px),int(h*px); im=np.zeros((ny*2,nx*2),np.float32); P=lambda *v:np.array(v,np.int32).reshape(-1,1,2)
    S=px*2; big=seed==3                                                                          # px per metre in the drawing; y down
    if not big:
        for i in range(int(W/.36)):
            x=(.24+.36*i+q.normal(0,.02))*S; b=(h-.16)*S; t=(h-q.uniform(1.18,1.34))*S; w=.15*S; lean=.05*S
            cv2.fillPoly(im,[P(x-w,b,x+w,b,x+w*.72+lean,t+.34*S,x+w*.35+lean,t+.22*S,x-w*.3+lean,t+.22*S,x-w*.7+lean*.5,t+.40*S)],float(.55+.12*(i%2))); cv2.ellipse(im,(int(x+lean*1.3),int(t+.13*S)),(int(.095*S),int(.13*S)),12,0,360,.80,-1); cv2.ellipse(im,(int(x+lean*1.9),int(t+.15*S)),(int(.045*S),int(.075*S)),12,0,360,.30,-1); cv2.line(im,(int(x+w*.4),int(t+.55*S)),(int(x+w*1.35),int(t+.42*S)),.72,int(.06*S))
        for k in range(3): cv2.line(im,(int(.05*S),int((.12+.07*k)*S)),(int((W-.05)*S),int((.10+.07*k)*S)),.35,int(.018*S))
    else:                                                                                        # the thing that sleeps under the hills, and rays that go into the ground
        cv2.ellipse(im,(int(W/2*S),int(h*.66*S)),(int(W*.40*S),int(.36*S)),0,180,360,.75,-1); cv2.rectangle(im,(int(W*.10*S),int(h*.66*S)),(int(W*.90*S),int(h*.72*S)),.55,-1); cv2.ellipse(im,(int(W/2*S),int(h*.56*S)),(int(.42*S),int(.11*S)),0,0,360,.15,-1); cv2.ellipse(im,(int(W/2*S),int(h*.56*S)),(int(.40*S),int(.02*S)),0,0,360,.9,-1)
        for k in range(-7,8): cv2.line(im,(int((W/2+k*.09)*S),int(h*.76*S)),(int((W/2+k*.24)*S),int(h*.94*S)),.5,int(.026*S))
        for k in range(5): cv2.ellipse(im,(int((W*(.1+.2*k))*S),int(h*.24*S)),(int(.24*S),int((.13+.05*(k%2))*S)),0,180,360,.45,-1)
    im=cv2.resize(cv2.GaussianBlur(im,(0,0),2.2),(nx+1,ny+1),interpolation=cv2.INTER_AREA); hk=np.zeros_like(im)
    for _ in range(46 if not big else 40):                                                      # hammer marks, thickest where the faces were
        x=q.uniform(0,nx); y=(q.normal(.36,.12) if q.random()<.6 else q.uniform(.1,1))*ny; r=q.uniform(2.5,9); a=q.uniform(0,180); m=np.zeros_like(im); cv2.ellipse(m,(int(x),int(y)),(int(r*1.5),int(r*.7)),a,0,360,1.,-1); hk=np.maximum(hk,cv2.GaussianBlur(m,(0,0),1.1)*q.uniform(.5,1))
    U,V=np.meshgrid(np.linspace(a0,a1,nx+1),np.linspace(y1,y0,ny+1)); w=T.wob(np.stack([U*6,V*7,0*U+seed],-1)); w2=T.wob(np.stack([U*23,V*21,0*U+seed],-1)); ed=np.minimum(np.minimum(U-a0,a1-U),np.minimum(V-y0,y1-V)); fr=np.clip((.075-ed)/.02,0,1)
    z=-.055+.100*np.maximum(im,fr*.75)*(1-.60*hk)-.040*hk*(.6+.6*np.abs(w2))+.006*w+.003*w2-.02*np.clip(1-ed/.012,0,1); g=np.clip(.45+.65*np.maximum(im,fr)-.25*hk+.2*w2,.1,1)
    f=H.face(ax,wall,side); P3=f(U.ravel(),V.ravel(),z.ravel()); I=np.arange(U.size).reshape(U.shape); F=np.concatenate([np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,3)]); o=f(np.array([a0]),np.array([y0]),np.array([1.]))[0]-f(np.array([a0]),np.array([y0]),np.array([0.]))[0]; n=np.cross(P3[F[:,1]]-P3[F[:,0]],P3[F[:,2]]-P3[F[:,0]]).sum(0); F=F if n@o>0 else F[:,::-1]
    T.push('carvedf',P3,F,np.stack([np.full(U.size,.3),g.ravel(),np.full(U.size,.2)],1),np.stack([U.ravel(),-V.ravel()],1))
def scree(T,q,pile,mat,n,fx,fz,lo,hi,**k):
    for _ in range(n): s=lo+(hi-lo)*q.random()**2.2; pile.drop(mat,fx(),fz(),(s*1.3,s*.75,s),n=2,rough=.03,chip=2,**k)
def stones(H):
    T=H.T; B=T.beam; q=np.random.default_rng(77); U=q.uniform; N=q.normal
    # ---- every opening between the rock rooms gets jambs of whole blocks and a lintel
    for x,z,ax,w,h in DOORS:
        for s_ in(-1,1):
            y=-.05
            while y<h-.1:
                c=min(U(.42,.66),h-y); c=h-y if h-y-c<.25 else c; o=s_*(w/2+.115+N(0,.012)); sz=(.36,c-.012,U(.66,.74)); T.block('hewn',(x+o,y+c/2,z) if ax=='z' else (x,y+c/2,z+o),sz if ax=='z' else (sz[2],sz[1],sz[0]),n=6,r=.035,rough=.022,chip=2,yaw=N(0,.8)); y+=c
        sz=(w+.95,.40,.72); T.block('hewn',(x,h+.17,z),sz if ax=='z' else (sz[2],sz[1],sz[0]),n=8,r=.04,rough=.025,chip=3)
    # ---- E2: earth blown in from the canyon. E2/E3: frame of a door that is half rotten
    P=T.Pile(129,9,138,18.6); scree(T,q,P,'rubble',26,lambda:q.choice([129.25,137.8])+N(0,.08),lambda:U(9.4,14.7),.03,.20); scree(T,q,P,'rubble',16,lambda:U(129.3,132.4),lambda:14.75+N(0,.07),.03,.18); scree(T,q,P,'rubble',14,lambda:130.3+N(0,.22),lambda:9.45+abs(N(0,.14)),.03,.15)
    for s in(-1,1): B('timber',(133.4+s*.565,-.05,9.0),(133.4+s*.555,2.30,9.0),.13,.60,r=.02,rough=.012,n=5)
    B('timber',(132.56,2.37,9.0),(134.24,2.35,9.0),.60,.17,r=.02,rough=.012,n=5)
    # two frames of props carry the bad roof; what is left of a coat of lime, with the red lines of the guards
    for x0,z in((129.32,12.35),):
        for x in(129.32,137.68): B('timber',(x,-.05,z),(x+N(0,.03),3.52,z),.25,.27,r=.03,rough=.02,n=7,chip=3); B('timber',(x,2.55,z),(x+(1.0 if x<133 else -1.0),3.48,z),.15,.17,r=.02,rough=.015,n=5)
        B('timber',(129.1,3.62,z),(137.9,3.56,z),.30,.32,r=.035,rough=.025,n=9,chip=4)
    from shapely.geometry import box as sb
    nw=sb(129.1,.2,137.9,3.5).difference(sb(132.3,-1,134.5,2.75)); [T.plaster('plaster',c,r,nw,H.face('z',9.24,1),seed=k) for c,r,k in(((136.3,1.75),(1.45,1.05),4),((131.2,2.35),(1.05,.85),11),((135.0,3.0),(.8,.45),21))]
    ew=sb(9.3,.2,14.9,3.5).difference(sb(9.2,-1,11.9,2.8)); T.plaster('plaster',(13.4,1.9),(1.15,.95),ew,H.face('x',138.0,-1),seed=7)
    # ---- E3: racks that broke under what they carried
    for y,dz,rl in((.62,0,0),(1.22,0,0)):
        B('wood',(134.3,y,3.42),(137.7,y-.02,3.40),.46,.045,r=.008,rough=.004,n=3) if y<1 else B('wood',(134.3,y,3.42),(136.2,y-.44,3.62),.44,.04,r=.008,rough=.004,n=3)
    for x in(134.35,136.05,137.65): B('timber',(x,0,3.24),(x+N(0,.02),1.75 if x!=136.05 else 1.1,3.24),.09,.09,r=.012,rough=.008); B('timber',(x,0,3.62),(x,1.30 if x>136 else .95,3.60),.09,.09,r=.012,rough=.008)
    P=T.Pile(132,3,138,9); scree(T,q,P,'rubble',18,lambda:U(132.3,137.8),lambda:3.2+N(0,.06),.03,.14)
    for _ in range(9): x,z,a=U(135.2,137.4),U(5.6,8.4),U(0,3.1); B('wood',(x,.02,z),(x+.7*math.cos(a),.025,z+.7*math.sin(a)*.6),U(.07,.13),.022,r=.004,rough=.003,n=2)
    # ---- E4: cold fire of the camp, a line for wet clothes
    P=T.Pile(143,1,148,5); FX,FZ=146.9,2.55
    for i in range(11): a=i/11*6.283+N(0,.1); s=U(.11,.19); P.drop('charstone',FX+.44*math.cos(a),FZ+.42*math.sin(a),(s*1.35,s*.85,s),n=3,rough=.03,chip=2)
    for i in range(7): a=U(0,6.28); B('char',(FX+.30*math.cos(a),.05,FZ+.30*math.sin(a)),(FX-.14*math.cos(a),.12,FZ-.14*math.sin(a)),.06,.06,r=.02,rough=.012,n=3)
    for _ in range(50): a=U(0,6.28); d=abs(N(0,.17)); s=U(.02,.05); T.block('char',(FX+d*math.cos(a),.03+s*.3,FZ+d*math.sin(a)),(s*1.3,s*.8,s),yaw=U(0,360),n=2,chip=0,r=.006)
    T.rope('hemp',(141.12,2.15,.9),(141.12,2.0,4.6),.22,.009); [T.lathe('iron',(141.05,y,z),[(0,-.07),(.018,-.07),(.016,.07),(0,.07)],n=6,tilt=80,yaw=90) for y,z in((2.15,.9),(2.0,4.6))]
    # ---- E6: hearth of a house. E7: roof beams that came down. E8: a threshold
    P=T.Pile(120,28,135,41); T.block('front',(127.4,.10,28.35),(1.9,.24,.8),n=6,chip=4); 
    for s in(-1,1): T.block('front',(127.4+s*.78,.42,28.2),(.44,.50,.75),n=5,chip=2,yaw=N(0,3)); T.block('front',(127.4+s*.80,.86,28.2),(.42,.44,.70),n=5,chip=2,yaw=N(0,4))
    T.block('front',(127.36,1.27,28.16),(2.15,.34,.78),n=6,chip=4,roll=-1.6); T.block('charstone',(127.4,.62,27.82),(1.24,1.05,.22),n=7,chip=3,rough=.025); P=T.Pile(126.6,28,128.3,29.4)
    for _ in range(26): a=U(0,6.28); d=abs(N(0,.2)); s=U(.03,.09); T.block('char',(127.4+d*math.cos(a)*1.3,.23+s*.3,28.35+d*math.sin(a)*.7),(s*1.6,s*.8,s),yaw=U(0,360),n=2,chip=0,r=.008)
    for a,b in(((122.0,.12,31.2),(126.6,.30,33.4)),((122.6,.30,34.6),(124.4,.08,30.6))): B('timber',a,b,.22,.24,r=.06,rough=.045,n=9,chip=5)
    for a,b in(((122.4,.14,60.4),(127.4,.20,63.2)),((129.6,.12,69.6),(133.2,.16,66.6)),((131.4,.12,64.4),(132.2,.30,69.4)),((121.6,.16,68.4),(124.6,.12,66.2))): B('timber',a,b,.22,.25,r=.06,rough=.045,n=9,chip=5)
    for a,b in(((101.0,.10,60.2),(104.6,.16,61.4)),((107.4,.10,59.4),(106.2,.08,62.6))): B('timber',a,b,.20,.22,r=.06,rough=.045,n=9,chip=5)
    T.block('front',(110.4,.02,63.2),(.75,.22,1.7),n=6,chip=3,rough=.02)
    # ---- E9: what fell from arch and roof, in the corner where the wall is gone; a low step before the saint
    P=T.Pile(103,28.5,112,37)
    for s in sorted([U(.12,.75)**1.1 for _ in range(60)],reverse=True):
        x,z=107.9+N(0,1.5),33.2+N(0,1.35)
        if (abs(x-104.1)<1.5 and z>31.5) or x<104.2 or z<29.2: continue
        P.drop('shrine',x,z,(s*U(1,1.6),s*U(.55,.85),s),ground=.04 if x<110.4 and z<35.3 else -.04,n=4,rough=.02,chip=3)
    P=T.Pile(93,24,111,36); scree(T,q,P,'shrine',40,lambda:U(93.9,110),lambda:24.95+abs(N(0,.12)),.04,.20,ground=.04); scree(T,q,P,'shrine',30,lambda:q.choice([94.15,109.85])+N(0,.12),lambda:U(25,35),.04,.24,ground=.04); scree(T,q,P,'shrine',26,lambda:U(97.4,101.6),lambda:31.9+N(0,.45),.03,.16,ground=.04)
    # ---- E10, E11: the rope that binds, once round the room; at the way to the six it was cut through
    for k,(a,w,s_,l) in enumerate(ROPE):
        for p,r in l: T.band('front',p,r,*BD,H.face(a,w,s_),relief=.05,cell=.020,depth=.012,off=1.3*k,crack=.12+.08*(k%3),cut=((p+r)/2+.4,) if a=='x' and w==129.0 else ((138.7,) if w==90.0 else ()))
    P=T.Pile(132,81,141,90); scree(T,q,P,'rubble',26,lambda:U(132.3,140.7),lambda:89.75-abs(N(0,.12)),.02,.14); scree(T,q,P,'rubble',14,lambda:138.7+N(0,.3),lambda:89.6-abs(N(0,.15)),.03,.12)
    # ---- E12: four chains from the roof held the stone down. two still do
    for i,(sx,sz) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
        a=(C[0]+sx*1.02,4.55,C[1]+sz*1.02); b=(C[0]+sx*.98,.78,C[1]+sz*.98); T.lathe('iron',a,[(0,-.05),(.09,-.05),(.09,.05),(0,.05)],n=10); T.block('iron',b,(.12,.09,.12),yaw=45,n=2,chip=0,rough=.002)
        if i in(1,3): T.chain('iron',a,b,sag=0.)
        elif i==0: T.chain('iron',a,(a[0]+.03,2.75,a[2]+.02),0.); T.chain('iron',b,(b[0]-.55,.03,b[2]-.75),-.10); T.chain('iron',(b[0]-.55,.03,b[2]-.75),(b[0]-1.15,.03,b[2]-.50),-.02)
        else: T.chain('iron',a,(a[0]-.02,1.95,a[2]-.03),0.)
    # ---- E12: reliefs; the lid of the compartment lies beside it
    for i,(a,w,s,p,r) in enumerate(RP): relief(H,a,w,s,p,r,i)
    c=(C[0]+FD[0]*1.72,C[1]+FD[1]*1.72); T.block('black',(c[0]+.42,.03,c[1]-.10),(.40,.055,.28),yaw=24,n=5,r=.012,chip=2)
    P=T.Pile(144,84,153,90); scree(T,q,P,'rubble',44,lambda:U(145.8,152.4),lambda:84.25+abs(N(0,.13)),.02,.13); scree(T,q,P,'rubble',22,lambda:U(145.8,148.8),lambda:89.75-abs(N(0,.13)),.02,.12); scree(T,q,P,'rubble',22,lambda:152.75-abs(N(0,.13)),lambda:U(85.3,88.8),.02,.13)
    # ---- E13: the ledge is broken at the mouth of the den: trodden earth between flat stones
    T.block('earth',(107.2,5.40,79.7),(2.3,.50,3.3),pitch=-6.4,n=9,r=.05,rough=.035,chip=5); P=T.Pile(105.6,77.8,109,81.6)
    for x,z,s,yw in((106.7,78.7,.80,12),(107.6,79.3,.95,-20),(106.9,80.1,.90,35),(107.8,80.5,.75,5)): T.block('front',(x,5.60+.112*(z-79.7),z),(s,.16,s*.72),yaw=yw,pitch=-6.4,n=6,r=.03,rough=.02,chip=3)
    scree(T,q,P,'rubble',24,lambda:q.choice([106.1,108.35])+N(0,.10),lambda:U(78.2,81.0),.04,.20,ground=5.5)
    # ---- E16/E17: the hermit's altar, what is left of his bed, shelves in his two stores
    T.block('shrine',(101.15,18.24,4.75),(1.36,.60,.66),n=8,r=.03,chip=4,rough=.02,yaw=4); T.block('shrine',(101.16,18.63,4.75),(1.56,.18,.80),n=8,r=.025,chip=4,rough=.015,yaw=4)
    y=17.95; cx,cz=100.3,8.75
    for a,b,w,h in(((cx-.95,y+.06,cz-.36),(cx+.95,y+.34,cz-.34),.07,.09),((cx-.95,y+.10,cz+.36),(cx+.95,y+.08,cz+.40),.07,.09),((cx-.92,y,cz-.36),(cx-.92,y+.42,cz-.36),.08,.08),((cx+.93,y,cz-.36),(cx+.93,y+.46,cz-.36),.08,.08),((cx+.97,y+.03,cz+.10),(cx+1.05,y+.03,cz+.58),.08,.08),((cx-.95,y,cz+.36),(cx-.93,y+.40,cz+.40),.08,.08)): B('timber',a,b,w,h,r=.012,rough=.008,n=4)
    for i in range(6): x=cx-.74+.30*i+N(0,.03); B('wood',(x,y+.10+.03*i,cz-.40),(x+N(0,.05),y+(.13 if i%3 else .02),cz+(.40 if i!=3 else .12)),.13,.022,r=.004,rough=.003,n=2)
    for x,yy,z,w,d,yw in((94.62,19.05,4.5,.62,2.1,0),(94.55,19.62,4.45,.60,1.9,0),(97.7,19.05,11.05,1.9,.60,0),(97.6,19.60,11.15,1.7,.58,0)): T.block('hewn',(x,yy,z),(w,.10,d),n=7,r=.025,chip=3,rough=.018,yaw=yw)
