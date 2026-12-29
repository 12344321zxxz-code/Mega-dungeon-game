"""Gatehouse and wall: what is made by hand. See README.md in this folder.
solids(): buttresses, brow over the gate, light holes, stair hatches that a head fits through, the rotten board field of G9.
stones(): dressed ring, rope over the gate, portcullises, doors, cranks, bunks, ladder ... Parts that move are written to own files
(game/assets/level/gate_door, gate_floor .bin/json) and loaded by gate.gd. gate_col.json = simple boxes for collision and shadow."""
import math,json,os
import numpy as np
from shapely.geometry import Polygon,box as sbox
from shapely.ops import unary_union
FIRES=[dict(id='goblin_coals',p=[158.8, 0.45, 28.9],c=[1.0, 0.68, 0.40],e=1.5,r=6.0,flicker=0.5)]
F2,RF=4.2,8.2
# ---------------------------------------------------------------- room for hand-laid stones
def ring(c,w,h,r,wid,n=30): return Polygon([(c+(w/2+wid)*math.cos(t),h+(r+wid)*math.sin(t)) for t in np.linspace(0,math.pi,n)])
GATE_E=unary_union([ring(46.5,4.5,2.7,.95,.86),sbox(46.5-2.25-.82,-.3,46.5+2.25+.82,2.72)]); GATE_W=unary_union([ring(46.5,4.5,2.7,.95,.50),sbox(46.5-2.25-.66,-.3,46.5+2.25+.66,2.72)])
DOORW=lambda c:unary_union([ring(c,1.7,2.1,.6,.32),sbox(c-.85-.42,-.3,c+.85+.42,2.12)])
PATCH=[Polygon([(57.0,1.35),(59.3,1.35),(59.6,2.2),(59.0,3.3),(57.6,3.0),(56.8,2.1)]),Polygon([(30.6,1.4),(33.0,1.4),(33.3,2.5),(32.2,3.1),(30.9,2.7)]),Polygon([(37.5,5.9),(39.6,5.9),(39.8,6.8),(38.8,7.3),(37.4,6.9)])]
PX=171.80                                                 # the gate stands in an own porch of stone, upright, in front of the battered foot
SKIP=[('wall','x',PX,.06,GATE_E),('wall','x',171.0,.3,sbox(43.4,-.5,49.6,4.5)),('wall','x',154.5,.3,GATE_W),('wall','x',154.5,.3,DOORW(34.4)),('wall','x',154.5,.3,DOORW(58.9))]+[('wall','x',171.0,.10,q) for q in PATCH]+[('wall','x',171.0,.10,sbox(42.93,4.90,50.07,5.50))]
BANDS=[]
STYLE={'gate':dict(mix=.13,step=.36),'gin':dict(step=.30)}
# ---------------------------------------------------------------- solids
SUNHOLE=((169.2,2.55,27.5),(171.0,3.50,28.46))          # morning sun falls through it on the secret shelf of G4
ROOFG10=[(163.9,47.0,1.05),(164.6,46.1,.75),(160.9,27.9,.95),(160.2,27.2,.6)]
HOLEG3=(160.2,27.3,.85)                                 # rain came through roof and floor: daylight for the goblins
SLIT=(5.02,6.85,36.05,37.75)                            # arrow slit of G11 that fell out: y0,y1,z0,z1
WEAK=(160.35,53.85,161.75,55.45)                        # the rotten boards of G9: x0,z0,x1,z1
def solids(K):
    g=K.box.__globals__; M=K.M; box=K.box
    for z0,z1 in((40.7,42.9),(50.1,52.3)):
        K.add('gate',M.hull_points([(x,y,z) for z in(z0,z1) for x,y in((170.8,-1.),(172.55,-1.),(172.45,3.5),(170.8,3.5),(171.95,4.05),(170.8,4.05))])+M.hull_points([(x,y,z) for z in(z0+.18,z1-.18) for x,y in((170.8,4.0),(171.95,4.0),(171.9,6.6),(171.05,7.35),(170.8,7.35))]))
    # the brow over the gate, on corbels. Its north end has fallen
    brow=box(170.9,7.62,43.2,172.40,9.95,49.8)-box(171.3,8.75,43.5,172.02,11,49.5)-K.U([box(171,9.2,z-.38,173,11,z+.38) for z in(44.4,46.5,48.6)])
    fall=K.U([K.rubble_cut(172.1,9.7,43.4,1.35,901),K.rubble_cut(172.3,8.2,43.0,.95,902),K.rubble_cut(172.3,9.9,49.9,.65,903),K.rubble_cut(172.2,10.0,46.9,.45,904)])
    corb=[]
    for i,z in enumerate((43.55,45.03,46.5,47.97,49.45)):
        if i==0: corb.append(box(170.9,6.75,z-.19,171.38,7.12,z+.19)); continue
        corb+=[box(170.9,6.42,z-.2,171.40,6.82,z+.2),box(170.9,6.82,z-.2,171.78,7.22,z+.2),box(170.9,7.22,z-.2,172.16,7.64,z+.2)]
    K.add('gate',(brow-fall)+K.U(corb))
    # hatch lids: the old openings lay beyond the top step, so the head hit the roof. Opening moved over the stair, rest closed with boards
    K.add('boards',box(159.9,RF-.07,34.6,161.33,RF-.0,36.3)); K.add('boards',box(163.88,RF-.07,56.5,165.3,RF-.0,58.2))
    # what the engine may skip must know the new holes too
    c=holes(K); g['rotten'].append(K.rubble_cut(HOLEG3[0],F2-.1,HOLEG3[1],HOLEG3[2],950)); g['rotten'].append(box(WEAK[0]-.05,3.6,WEAK[1]-.05,WEAK[2]+.05,4.6,WEAK[3]+.05)); g['GH']=battlements(K,g['GH'])-c-K.U(g['rotten'])-K.box(161.6+.3,F2-.5,26.0,163.9,F2+.1,27.2)
def holes(K):
    a,b=np.array(SUNHOLE[0]),np.array(SUNHOLE[1]); d=(b-a)/np.linalg.norm(b-a); a=a-d*.35; b=b+d*.5
    sun=K.M.hull_points([(p[0],p[1]+y,p[2]+z) for p in(a,b) for y,z in((-.20,-.17),(-.22,.15),(.17,-.20),(.21,.13),(.03,.23))])
    r=[K.rubble_cut(x,RF-.1,z,q,910+i) for i,(x,z,q) in enumerate(ROOFG10)]
    slit=K.box(168.9,SLIT[0]+.3,SLIT[2]+.25,171.6,SLIT[1]-.25,SLIT[3]-.2)+K.box(168.9,SLIT[0],SLIT[2]+.55,171.6,SLIT[1],SLIT[3]-.6)+K.box(170.3,SLIT[0]+.62,SLIT[2],171.6,SLIT[1]-.6,SLIT[3])
    return K.U([sun,slit]+r+[K.box(161.33,RF-1,34.72,164.15,RF+1,36.2),K.box(160.95,RF-1,56.6,163.88,RF+1,58.12),K.box(164.1,RF-.8,34.72,164.95,RF-.355,36.2),K.box(160.2,RF-.8,56.6,161.0,RF-.355,58.12)]
        # scars of two hundred winters
        +[K.rubble_cut(x,y,z,q,930+i) for i,(x,y,z,q) in enumerate(((171.25,6.35,57.3,1.0),(171.3,5.75,33.4,.95),(171.2,5.2,24.0,1.7),(171.3,2.6,69.0,1.5),(171.35,6.6,64.6,.8),(171.2,8.0,40.4,.75),(171.2,8.3,24.2,1.6)))])
# whole stones are missing from the battlements, in steps. One wide gap in the west opens the view over the canyon
GAPS=[('w',40.1,3.1,.40),('w',28.6,.9,.9),('w',52.4,.7,.7),('w',63.4,1.0,1.0),('e',25.6,1.0,.7),('e',36.6,.8,1.0),('e',51.6,.6,.8),('e',57.9,1.1,.55),('e',66.2,.8,.9),('s',164.6,1.0,.8),('n',160.2,.8,.9)]
def battlements(K,m):
    x0,x1,z0,z1=154.5,171.,24.,69.; b=K.box; q=np.random.default_rng(77)
    par=b(x0-.3,RF+.02,z0-.3,x1+.3,RF+2.0,z1+.3)-b(x0+.55,RF-1,z0+.55,x1-.55,RF+3,z1-.55); cr=[b(x0-2,RF+1.05,z-.42,x1+2,RF+3,z+.42) for z in np.arange(z0+1.2,z1-.5,2.35)]+[b(x-.42,RF+1.05,z0-2,x+.42,RF+3,z1+2) for x in np.arange(x0+1.6,x1-1,2.35)]
    G=[]
    for side,c,h,low in GAPS:
        y=low; k=0
        while y<2.1:
            a,e=c-h-k*q.uniform(.22,.46),c+h+k*q.uniform(.22,.46); t=RF+y; G.append({'w':b(x0-1,t,a,x0+.6,RF+3,e),'e':b(x1-.6,t,a,x1+1,RF+3,e),'s':b(a,t,z1-.6,e,RF+3,z1+1),'n':b(a,t,z0-1,e,RF+3,z0+.6)}[side]); y+=q.uniform(.30,.42); k+=1
    # the porch, and the two rough bites in the jambs filled again: one body with the wall, so that no stone is laid twice
    porch=K.M.hull_points([(x,y,z) for z in(43.36,49.64) for x,y in((170.9,-1.),(PX,-1.),(PX,4.56),(170.9,4.56),(171.02,4.84),(170.9,4.84))])+b(169.7,-1.,43.6,171.1,4.2,49.4)-K.vault(44.25,48.75,0,2.7,.95,'x',169,173)
    return m+(par-K.U(cr))-K.U(G)+porch
_c={}
def cut(mat,m,k=None):
    if mat not in('gate','beam','boards'): return m
    b=m.bounding_box()
    if b[3]<150: return m
    import sys; B=sys.modules.get('build') if 'build' in sys.modules and hasattr(sys.modules['build'],'Kit') else sys.modules['__main__']; K=B.Kit
    if mat=='boards':                                                                          # stairs keep their steps: only the floor is opened
        if b[1]>F2-.2 and b[4]>F2+.5 or b[1]>RF-.5: return m
        return m-K.rubble_cut(HOLEG3[0],F2-.1,HOLEG3[1],HOLEG3[2],950)-K.box(WEAK[0],F2-.5,WEAK[1],WEAK[2],F2+.1,WEAK[3])-K.box(164.2,F2-.2,63.42,167.6,F2+.1,63.63)-K.box(158.3,F2-.2,38.52,161.2,F2+.1,38.70)-K.box(165.0,F2-.2,30.1,167.3,F2+.1,30.27)
    if 'h' not in _c: _c['h']=holes(K)
    if mat=='gate' and b[4]>RF+1: m=battlements(K,m)
    m=m-_c['h']
    if mat=='gate': m=m-K.U([K.box(156.3,F2-.01,z0,169.2,F2+.0005,z1) for z0,z1 in((25.8,34.2),(34.5,41.7),(51.3,58.3),(58.6,67.2))])   # a film one millimetre thick lay over all boards: it carried stone slabs and closed the holes
    return m-K.box(WEAK[0],F2-.5,WEAK[1],WEAK[2],F2+.1,WEAK[3])-K.rubble_cut(HOLEG3[0]+.1,F2-.15,HOLEG3[1],HOLEG3[2]*.8,951) if mat=='beam' else m
# ---------------------------------------------------------------- stones
COL=[]
def col(c,s,yaw=0.,pitch=0.,roll=0.,mat='stone',shadow=0): COL.append(dict(p=[round(float(v),3) for v in c],s=[round(float(v),3) for v in s],r=[pitch,yaw,roll],mat=mat,shadow=shadow))
def rot(yaw,pitch,roll):
    a,b,c=(math.radians(v) for v in(yaw,pitch,roll)); return np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]])@np.array([[1,0,0],[0,math.cos(b),-math.sin(b)],[0,math.sin(b),math.cos(b)]])@np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]])
def stones(H):
    T=H.T; r=T.rng; COL.clear(); FX=H.face('x',171.0,1); WX=H.face('x',154.5,-1); W=H.frame.__func__.__globals__['write']
    def lean(foot):                                                                            # wall coordinates on the battered foot: it stands out below 1.3 m
        return lambda a,y,z:FX(a,y,np.asarray(z)+np.clip((1.3-np.asarray(y))/2.8,0,1)*.73+.02)
    LF=lean(1)
    # ==== the face. A ring of big pale stones, worn by two hundred years of shoulders
    def jamb(c,half,h,w,f,out,mat,course=.46,depth=.4):
        n=round(h/course)
        for s in(-1,1):
            for i in range(n): ww=w*(1.32 if (i+(s>0))%2 else 1.); a=c+s*half; T.stone(mat,sbox(min(a,a+s*ww),h*i/n,max(a,a+s*ww),h*(i+1)/n),f,depth=depth,out=out,r=.034,step=.11,chip=1.4)
    PF=H.face('x',PX,1); jamb(46.5,2.25,2.7,.62,PF,.07,'shrine'); T.arch('shrine',46.5,2.7,2.25,.95,.60,PF,n=15,out=.09,depth=.45,key=.16,r=.034,step=.11,chip=1.3); T.arch('front',46.5,2.7,2.86,1.56,.20,PF,n=19,out=.17,depth=.4,key=.02,r=.03,step=.12,chip=1.2)
    jamb(46.5,2.25,2.7,.50,WX,.07,'front',depth=.3); T.arch('front',46.5,2.7,2.25,.95,.48,WX,n=13,out=.09,depth=.35,key=.10,r=.03,step=.12)
    for c in(34.4,58.9): jamb(c,.85,2.1,.32,WX,.06,'front',.42,.25); T.arch('front',c,2.1,.85,.6,.30,WX,n=9,out=.07,depth=.3,key=.07,r=.026,step=.12)
    # kobold repairs: small stones, too much lime, already loose
    for i,q in enumerate(PATCH): f=LF if q.bounds[1]<1.36 and 0 else FX; T.wall('rubble',q,f,ch=(.13,.24),ln=(.16,.42),out=.03,joint=.045,chip=.6,mix=0,depth=.08,step=.14); T.mortar('lime',q,f,lo=-.02,hi=.030,cell=.10,seed=i+3)
    # the binding rope runs over the gate, hacked through in two places
    T.band('front',42.95,50.05,4.92,5.48,FX,relief=.075,cell=.018,off=.12,crack=.30,cut=(44.6,48.05))
    # iron rings where people stood in line. The chains are gone, except the ones nobody wanted
    for i,z in enumerate((40.05,38.75,37.45,36.15,53.0,54.3,55.6)):
        x=171.0+.73*max(0,(1.3-1.18)/2.8)+.07; T.block('iron',(x+.02,1.18,z),(.10,.10,.10),n=2,r=.012,rough=.003,chip=0); T.link('iron',(x+.095,1.10,z),(.12,-1,.0),1.57,R=.085,r=.013)
        if i in(1,2,5): T.chain('iron',(x+.10,1.02,z),(x+.10+.10*(i%2),.22 if i!=5 else .62,z+.10),0.)
        if i==2: T.chain('iron',(x+.2,.05,z+.12),(x+.62,.05,z+.40),0.); T.link('iron',(x+.70,.045,z+.46),(1,0,.5),1.57,R=.085,r=.014)
    # the list of the dead has its own shelf for lights
    T.block('front',(171.62,.50,54.45),(.46,.13,1.75),n=6,r=.03,chip=3,yaw=1); [T.block('front',(171.60,.21,z),(.34,.44,.30),n=4,r=.03,chip=2,yaw=r.uniform(-8,8)) for z in(53.85,55.05)]; col((171.62,.3,54.45),(.46,.55,1.75))
    # what is left of the paved road: big worn slabs, two ruts, more missing than there
    def road(poly,keep):
        T_=T.stone
        def some(mat,q,f,**k):
            c=q.centroid; e=poly.exterior.distance(c) if not q.is_empty else 0
            if not q.is_empty and r.random()<keep(c.x,c.y)*min(1,.35+e*1.1): T_(mat,q,f,**k)
        T.stone=some
        try: T.slabs('front',poly,lambda a,b,z:np.stack(np.broadcast_arrays(a,.03+np.asarray(z)-.035*np.exp(-((np.abs(np.asarray(b)-46.5)-.75)/.22)**2),b),1),lo=.55,hi=1.35,depth=.14,out=.012,joint=.035,r=.03,chip=1.6,step=.14,flat=1.)
        finally: T.stone=T_
    road(Polygon([(172.0,44.35),(174.6,44.2),(178.2,44.7),(181.5,45.4),(184.5,45.8),(184.3,47.4),(180.6,48.0),(176.5,48.7),(171.9,48.7)]),lambda x,z:1-.75*max(0,(x-174)/10)); road(Polygon([(153.6,44.4),(150.4,44.6),(146.5,45.6),(146.5,47.5),(150.4,48.2),(153.6,48.5)]),lambda x,z:1-.7*max(0,(153.6-x)/7))
    # the cage: an iron arm on the south buttress, and somebody who has been in it for a long time
    X,Z=173.35,51.2; T.beam('timber',(171.6,6.35,Z),(173.75,6.42,Z),.19,.21,r=.02,rough=.015,n=4); T.beam('timber',(171.98,5.35,Z),(173.0,6.30,Z),.13,.15,r=.02,rough=.012,n=3); T.block('iron',(172.0,6.36,Z),(.07,.30,.27),n=2,r=.01,chip=0); T.chain('iron',(X,6.31,Z),(X+.02,5.55,Z),0.)
    pr=lambda y:.30*(1-((y-4.35)/1.02)**4)**.5 if abs(y-4.35)<1.0 else .10
    for k in range(9):
        if k==4: continue
        a=k*2*math.pi/9; ys=np.linspace(3.42,5.34,7); q=[(X+pr(y)*math.cos(a),y,Z+pr(y)*math.sin(a)) for y in ys]+[(X,5.52,Z)]
        for u,v in zip(q[:-1],q[1:]): T.beam('iron',u,v,.024,.020,r=.006,rough=.003,n=2,chip=0)
    for y in(3.42,3.95,4.55,5.10): R0=pr(y)+.004; T.lathe('iron',(X,y,Z),[(R0-.010,-.022),(R0+.010,-.022),(R0+.010,.022),(R0-.010,.022),(R0-.010,-.022)],n=18)
    T.lathe('timber',(X,3.43,Z),[(0,.0),(pr(3.42)-.01,.0),(pr(3.42)-.01,.03),(0,.03)],n=14)
    # what fell from the brow
    P=T.Pile(171,38,180,57)
    for x,z,s,k in((174.2,42.3,.95,0),(173.3,41.0,.7,0),(175.2,43.0,.62,0),(173.2,43.2,.55,1),(174.0,41.6,.60,1),(175.9,41.3,.5,0),(174.9,40.6,.42,0),(172.9,40.2,.45,0),(176.6,42.6,.34,0),(174.1,43.6,.30,0),(173.5,42.2,.36,1),(175.6,42.1,.28,0)): P.drop('front',x,z,(s*1.45,s*.72,s),ground=-.03,n=5,rough=.03,chip=3); 
    for x,z,s in((174.2,42.3,.95),(173.3,41.0,.7),(175.2,43.0,.62),(174.0,41.6,.6)): col((x,s*.25,z),(s*1.1,s*.6,s*1.1),20*x%90)
    for _ in range(34): s=.05+.22*r.random()**2; P.drop('front',174.2+r.normal(0,1.2),42.0+r.normal(0,1.0),(s*1.3,s*.75,s),ground=-.01,n=2,rough=.03,chip=2)
    # ==== the two great doors
    def leaf(c,yaw,pitch,roll,z0,z1,x0=-1.12,x1=1.12,seed=1,straps=(-1.25,0.,1.25)):
        q=np.random.default_rng(seed); R=rot(yaw,pitch,roll); C=np.array(c,float); put=lambda mat,l,s,**k:T.block(mat,C+R@np.array(l,float),s,yaw=yaw,pitch=pitch,roll=roll,**k); x=x0
        while x<x1-.05:
            w=min(q.uniform(.19,.29),x1-x); a,b=z0+q.uniform(0,.05)+(q.uniform(.0,.65) if z0>-1.7 else 0),z1-q.uniform(0,.05)-(q.uniform(.1,.7) if z1<1.7 else 0)
            if q.random()>.07: put('timber',(x+w/2,q.normal(0,.006),(a+b)/2),(w-.014,.085,b-a),r=.012,rough=.008,n=4,chip=1)
            x+=w
        for z in straps:
            if not z0+.1<z<z1-.15: continue
            put('timber',((x0+x1)/2,-.085,z),(x1-x0-.08,.08,.20),r=.012,rough=.008,n=3,chip=1); put('iron',((x0+x1)/2-.04,.050,z),(x1-x0-.16,.018,.105),r=.006,rough=.003,n=3,chip=0)
            for u in np.arange(x0+.15,x1-.1,.26): put('iron',(u,.066,z),(.05,.03,.05),r=.012,rough=.002,n=2,chip=0)
        col(C,(x1-x0-.1,.13,z1-z0-.3),yaw,pitch,roll,'wood',1); return C,R
    C,R=leaf((175.0,.20,51.6),58,3.0,-4.0,-1.75,1.75,seed=3)                                    # lies nearly whole
    leaf((174.9,.62,43.9),-52,-17.,4.,-.55,1.75,seed=8,straps=(.35,1.35)); leaf((173.7,.13,45.0-.2),-40,2.,3.,-1.75,-.75,x0=-1.1,x1=.2,seed=9,straps=(-1.35,))
    # ==== portcullises: down for ever, bent open where people wanted through
    arch_y=lambda z:2.7+.95*math.sqrt(max(0,1-((z-46.5)/2.25)**2))
    def port(x,gap,seed):
        q=np.random.default_rng(seed); zs=[44.40+.35*i for i in range(13)]
        for i,z in enumerate(zs):
            top=arch_y(z)+.05
            if i in gap:
                y=q.uniform(1.95,2.55) if i!=gap[len(gap)//2] else 2.75; T.beam('iron',(x,y,z),(x,top,z),.055,.055,r=.012,rough=.004,n=2,chip=0); e=np.array([x,y,z]); s=q.choice([-1,1])
                for k in range(2): f=e+np.array([s*q.uniform(.12,.22),-.24+.10*k,q.normal(0,.05)]); T.beam('iron',e,f,.052,.052,r=.012,rough=.004,n=2,chip=0); e=f
                continue
            b=(i==gap[0]-1 or i==gap[-1]+1); s=-1 if i==gap[0]-1 else 1
            if b: m=(x+.05*s,1.15,z+s*.09); T.beam('iron',(x,-.02,z),m,.055,.055,r=.012,rough=.004,n=2,chip=0); T.beam('iron',m,(x,top,z),.055,.055,r=.012,rough=.004,n=2,chip=0)
            else: T.beam('iron',(x+q.normal(0,.008),-.03,z+q.normal(0,.01)),(x,top,z),.055,.055,r=.012,rough=.004,n=2,chip=0)
            col((x,1.35,z),(.07,2.7,.07),mat='metal')
        for y in(.42,1.02,1.62,2.22,2.82,3.30):
            h=math.sqrt(max(0,1-((y-2.7)/.95)**2))*2.25 if y>2.7 else 2.22; runs=[(46.5-h,zs[gap[0]-1]+.05),(zs[gap[-1]+1]-.05,46.5+h)] if y<2.4 else [(46.5-h,46.5+h)]
            for a,b in runs:
                if b-a>.2: T.beam('iron',(x+.045,y+q.normal(0,.01),a),(x+.045+q.normal(0,.01),y+q.normal(0,.02),b),.05,.028,r=.008,rough=.003,n=2,chip=0)
    port(170.25,(4,5,6,7),5); port(155.25,(5,6,7,8),6)
    # ==== passage: a prop put up by kobolds, rubble at the walls, floor stays free
    for z in(43.72,): T.beam('timber',(160.2,0,43.80),(160.2,2.55,43.72),.20,.20,r=.03,rough=.02); T.beam('timber',(161.7,0,43.86),(161.55,2.55,43.72),.17,.19,r=.03,rough=.02); T.beam('timber',(159.7,2.64,43.74),(162.1,2.68,43.74),.20,.20,r=.03,rough=.02); T.block('wood',(160.2,2.50,43.95),(.4,.07,.3),yaw=8,n=2,chip=0); T.beam('wood',(160.25,.7,43.92),(161.6,1.9,43.90),.13,.035,r=.006,n=2,chip=0)
    col((160.2,1.3,43.78),(.2,2.6,.2),mat='wood',shadow=1); col((161.62,1.3,43.8),(.2,2.6,.2),mat='wood',shadow=1); col((160.9,2.66,43.74),(2.4,.2,.2),mat='wood',shadow=1)
    P=T.Pile(154,43,172,50)
    for x,z,n_,s0 in((165.2,49.15,20,.34),(157.6,43.85,14,.26),(168.2,43.9,12,.22),(159.5,49.2,12,.20)):
        for _ in range(n_): s=.05+s0*r.random()**1.8; P.drop('gin',x+r.normal(0,.55),z+(1 if z<46 else -1)*abs(r.normal(0,.16)),(s*1.4,s*.75,s),n=2,rough=.03,chip=2)
    # ==== G3 fire of the goblins: charred ring, half-burnt chair legs, coals
    X,Z=158.8,28.9; O=T.Pile(157.5,27.6,160.1,30.2)
    for i in range(13): a=i/13*2*math.pi+r.normal(0,.10); s=r.uniform(.10,.19); O.drop('charstone',X+.46*math.cos(a),Z+.43*math.sin(a),(s*1.35,s*.85,s),n=3,rough=.03,chip=2)
    for i in range(8): a=r.uniform(0,6.28); T.beam('char',(X+.36*math.cos(a),.05,Z+.36*math.sin(a)),(X-.12*math.cos(a),.15,Z-.12*math.sin(a)),.07,.07,r=.02,rough=.012,n=3)
    for _ in range(260): a=r.uniform(0,6.28); d=abs(r.normal(0,.17)); s=r.uniform(.016,.050); T.block('ember',(X+d*math.cos(a),.045+s*.3+.05*math.exp(-(d/.15)**2),Z+d*math.sin(a)),(s*1.3,s*.8,s),yaw=r.uniform(0,360),n=2,chip=0,r=.006)
    # under the hole: the beam that came down, boards, stones. The rest of the old lime on two walls
    def fallen(a,b,w=.24,h=.27): T.beam('timber',a,b,w,h,r=.03,rough=.02,n=5); d=np.subtract(b,a); L=np.linalg.norm(d); d=d/L; col(np.add(a,b)/2,(w*.8,h*.8,L*.96),math.degrees(math.atan2(d[0],d[2])),-math.degrees(math.asin(d[1])),0,'wood',1)
    fallen((161.30,.14,29.35),(159.85,3.95,26.55)); P=T.Pile(159,25.8,161.6,29.6)
    for _ in range(34): s=.05+.27*r.random()**1.7; P.drop('gin',160.75+r.normal(0,.36),26.75+r.normal(0,.42),(s*1.4,s*.7,s),n=2,rough=.03,chip=2)
    for a,b in(((159.8,.05,26.4),(161.2,.34,27.3)),((160.2,.26,26.2),(161.3,.06,28.1))): T.beam('wood',a,b,.21,.04,r=.007,rough=.005,n=2)
    IW=H.face('x',156.3,1); IN=H.face('z',25.8,1)
    for fm,c,q,sd,reg in((IW,(29.3,2.05),(1.55,1.05),3,sbox(25.9,.35,32.9,3.7)),(IW,(26.6,3.0),(.6,.6),5,sbox(25.9,.35,32.9,3.7)),(IN,(158.3,2.55),(1.25,.85),8,sbox(156.4,.35,161.5,3.7))): T.plaster('plaster',c,q,reg,fm,seed=sd)
    # G5: plaster on the north and west wall, a beam from the broken floor
    N5=H.face('z',51.3,1); S5=H.face('z',57.5,-1)
    for fm,c,q,sd,reg in((N5,(160.45,2.0),(1.25,1.10),4,sbox(159.0,.4,162.0,3.7)),(N5,(165.4,2.6),(1.2,.8),7,sbox(163.6,.4,166.7,3.7)),(IW,(54.2,2.2),(1.3,1.0),9,sbox(51.5,.4,57.3,3.7)),(S5,(166.6,2.2),(1.6,.9),12,sbox(164.4,.4,169.0,3.7))): T.plaster('plaster',c,q,reg,fm,seed=sd)
    fallen((157.95,.14,55.0),(159.05,3.95,51.85))
    # G11: the room where the watch ate and drank. G12, G9: a little lime
    N11=H.face('z',34.5,1); S11=H.face('z',41.7,-1)
    for fm,c,q,sd,reg in((N11,(159.2,6.1),(1.7,1.1),6,sbox(156.4,4.7,163.6,7.7)),(IW,(38.6,6.1),(1.0,.9),10,sbox(37.6,4.6,39.6,7.7)),(S11,(167.2,6.2),(1.3,.9),13,sbox(165.2,4.7,169.0,7.7)),(IN,(166.3,6.3),(1.6,1.0),15,sbox(164.0,4.7,169.0,7.7)),(IW,(30.0,6.2),(1.1,.9),17,sbox(28.6,4.6,31.3,7.7))): T.plaster('plaster',c,q,reg,fm,seed=sd)
    for z in(38.9,40.2): T.beam('timber',(168.85,F2+.10,z-.42),(168.85,F2+.10,z+.42),.12,.14,r=.016,n=3); T.beam('timber',(168.15,F2+.10,z-.42),(168.15,F2+.10,z+.42),.12,.14,r=.016,n=3)
    T.rope('hemp',(156.95,F2-.30,31.95),(156.95,2.62,31.95),0,.009)
    # ==== north shaft: iron ladder
    for s in(-1,1): T.beam('iron',(162.9+s*.23,.0,26.02),(162.9+s*.23,F2+.95,25.98),.05,.032,r=.008,n=2,rough=.003,chip=0)
    for i in range(16):
        if i==9: T.beam('iron',(162.68,.30+i*.29,26.0),(162.95,.16+i*.29,26.03),.03,.03,r=.008,n=2,rough=.002,chip=0); continue
        T.beam('iron',(162.67,.30+i*.29,26.0),(163.13,.30+i*.29+r.normal(0,.006),26.0),.032,.032,r=.009,n=2,rough=.002,chip=0)
    for y in(1.0,3.0): T.beam('iron',(162.9-.23,y,26.0),(162.9-.23,y,25.8),.04,.04,n=2,chip=0,r=.006); T.beam('iron',(162.9+.23,y,26.0),(162.9+.23,y,25.8),.04,.04,n=2,chip=0,r=.006)
    # hatch: its lid stands open against the wall
    for i in range(5): T.block('wood',(162.42+i*.24,F2+.62,25.90),(.225,1.18,.045),pitch=-3,r=.007,n=2,rough=.004)
    for y in(.25,.98): T.block('wood',(162.9,F2+y,25.95),(1.12,.12,.035),r=.006,n=2,rough=.003); T.block('iron',(162.9,F2+y,25.975),(1.0,.05,.012),r=.004,n=2,rough=.002,chip=0)
    # ==== G4: desk with its back broken, bed that fell into itself, shelf behind the wall
    def plank(a,b,w=.2,h=.04,m='wood',**k): T.beam(m,a,b,w,h,**dict(dict(r=.007,rough=.005,n=3,chip=1),**k))
    plank((167.0,.72,32.55),(167.9,.40,32.5),.62,.05); plank((168.75,.74,32.5),(167.95,.36,32.52),.62,.05)
    for x,z,h in((167.1,32.3,.70),(167.1,32.78,.70),(168.7,32.3,.72),(168.7,32.78,.72)): T.beam('timber',(x,0,z),(x+r.normal(0,.02),h,z),.075,.075,r=.012,n=3)
    plank((167.4,.03,31.9),(168.3,.03,32.15),.24,.03); T.block('wood',(168.35,.10,31.85),(.42,.16,.34),yaw=25,n=3,r=.008)
    col((167.9,.36,32.55),(1.8,.7,.6),mat='wood')
    for i in range(6): plank((165.0+.02*i,.10+.05*(i%2),26.3+i*.30),(166.35-.2*(i%3),.06+.09*((i+1)%2),26.35+i*.30),.17,.032)
    T.beam('timber',(164.75,.34,26.1),(164.80,.08,28.35),.11,.13,r=.016); T.beam('timber',(166.45,.07,28.2),(166.5,.07,26.75),.10,.12,r=.016); T.beam('timber',(164.72,0,26.12),(164.72,.92,26.12),.10,.10,r=.016); T.beam('timber',(164.8,.05,28.5),(166.3,.12,28.35),.10,.10,r=.016)
    for y in(.72,1.32): T.block('gin',(166.25,y,25.22),(1.28,.07,.42),n=5,r=.012,chip=2)
    # the door of the shelf: one piece of the wall that can move. origin = floor, middle, face at z 0
    keep=dict(T.G); T.G.clear(); T.wall('gin',sbox(-.655,.0,.655,2.02),lambda a,y,z:np.stack(np.broadcast_arrays(a,y,z),1),zones=[(1.0,(.55,.62),(.7,1.4))],ch=(.30,.40),ln=(.40,.85),out=.026,joint=.022,depth=.10,chip=.7,step=.14); T.mortar('mortar',sbox(-.65,.0,.65,2.0),lambda a,y,z:np.stack(np.broadcast_arrays(a,y,z),1),lo=-.04,hi=-.01); W(name='gate_door')
    # the rotten floor of G9. origin = middle of the field, top at y 0
    T.G.clear(); z=WEAK[1]-.02
    while z<WEAK[3]-.04:
        w=min(r.uniform(.17,.27),WEAK[3]+.02-z); a=WEAK[0]-.06-r.uniform(0,.05); b=WEAK[2]+.05; m=r.uniform(.35,.65); cx,cz=(WEAK[0]+WEAK[2])/2,(WEAK[1]+WEAK[3])/2
        for p,q in(((a,a+(b-a)*m),(a+(b-a)*m,b)) if r.random()<.5 else ((a,b),)): T.block('wood',((p+q)/2-cx,-.045+r.normal(0,.012),z+w/2-cz),(q-p-.02,.045,w-.02),pitch=r.normal(0,1.5),roll=r.normal(0,1.2),r=.012,rough=.012,n=3,chip=3)
        z+=w
    W(name='gate_floor'); T.G.clear(); T.G.update(keep)
    # ==== G6 hooks of the captains; G7 shelves
    for j in range(3):
        T.block('wood',(164.9,1.25+.28*j,67.14),(2.6,.09,.035),n=2,r=.006,rough=.003)
        for i in range(13):
            if r.random()<.86: T.beam('iron',(163.74+i*.193,1.25+.28*j,67.10),(163.74+i*.193,1.23+.28*j,67.035),.012,.012,r=.003,n=2,rough=0,chip=0); T.beam('iron',(163.74+i*.193,1.23+.28*j,67.035),(163.74+i*.193,1.262+.28*j,67.02),.012,.012,r=.003,n=2,rough=0,chip=0)
    for y,sag in((.45,.0),(1.0,.05),(1.55,-.02)):
        T.beam('timber',(156.35,y-.06,60.55),(156.75,y-.06,60.55),.06,.06,n=2); T.beam('timber',(156.35,y-.06,62.4),(156.75,y-.06,62.4),.06,.06,n=2)
        for a,b in((60.4,61.5),(61.5,62.6)): plank((156.54,y-(0 if a<61 else sag),a),(156.54,y-(sag if a<61 else 0),b),.36,.035)
    T.beam('timber',(156.75,0,60.55),(156.75,1.9,60.55),.07,.07,n=3); T.beam('timber',(156.75,0,62.4),(156.79,1.9,62.4),.07,.07,n=3); plank((157.4,.03,62.45),(158.7,.26,62.55),.30,.035); col((156.55,.85,61.5),(.4,1.7,2.1),mat='wood')
    # ==== G8 pegs along the south wall
    plank((162.0,F2+1.78,67.17),(167.2,F2+1.74,67.17),.035,.12)
    for i in range(11): T.beam('timber',(162.2+i*.48,F2+1.76,67.15),(162.2+i*.48,F2+1.82,67.02),.028,.028,r=.008,n=2,chip=0)
    # ==== G9 bunks: posts, two shelves of boards. The south one stands, the north one came down with the rain
    def bunk(x,z,broken):
        for dx in(-.42,.42):
            for dz in(-.95,.95): T.beam('timber',(x+dx,F2,z+dz),(x+dx+(r.normal(0,.05) if broken else 0),F2+(1.55 if not broken or dz>0 else .8),z+dz),.085,.085,r=.014,n=3)
        for y in(.38,1.22):
            if broken and y>1: 
                for i in range(5): plank((x-.36+i*.18,F2+1.12,z+.93),(x-.34+i*.19+r.normal(0,.04),F2+.42+r.uniform(0,.05),z-.55),.16,.03)
                continue
            for dx in(-.42,.42): T.beam('timber',(x+dx,F2+y,z-.95),(x+dx,F2+y,z+.95),.05,.10,r=.01,n=3)
            for i in range(9):
                if r.random()<.82: plank((x-.42,F2+y+.06,z-.86+i*.215),(x+.42,F2+y+.06+r.normal(0,.01),z-.86+i*.215+r.normal(0,.02)),.18,.028)
        col((x,F2+.7,z),(.95,1.4,2.0),mat='wood',shadow=0)
    bunk(168.55,54.45,1); bunk(168.55,58.0-.55-.0,0) if False else None; bunk(166.4,52.0+.0,0) if False else None; bunk(156.85,52.75,0)
    # beams that came down with the roof, propped on each other
    T.beam('timber',(157.0,F2+.12,57.6),(158.9,RF-.45,55.4),.22,.24,r=.03,rough=.02,n=5); T.beam('timber',(156.6,F2+.12,55.3),(158.7,F2+.14,57.75-.0),.18,.2,r=.03,rough=.02,n=4); col((157.95,6.0,56.5),(.24,.24,4.2),math.degrees(math.atan2(1.9,-2.2)),-math.degrees(math.asin(3.43/4.52)),0,'wood',1)
    P=T.Pile(156.3,51.3,169.2,58.3,y=F2)
    for _ in range(46): s=.05+.30*r.random()**2; x=157.6+r.normal(0,.55); z=56.6+r.normal(0,.6); P.drop('gin',x,z,(s*1.4,s*.7,s),n=2,rough=.03,chip=2)
    # ==== G10: drums for the portcullises, stones to throw, sky on the floor
    for x,s in((168.72,1),(156.78,-1)):
        for dz in(-1.05,1.05):
            for k in(-1,1): T.beam('timber',(x+k*.27,F2,46.5+dz),(x+k*.02,F2+1.02,46.5+dz),.10,.12,r=.015,n=3)
            T.beam('timber',(x-.30,F2+.30,46.5+dz),(x+.30,F2+.30,46.5+dz),.08,.08,r=.012,n=2)
        T.lathe('timber',(x,F2+.98,45.42),[(0,0),(.035,0),(.035,.28),(.15,.30),(.15,1.86),(.035,1.88),(.035,2.16),(0,2.16)],n=14,tilt=90)
        for i in range(7): T.lathe('iron',(x,F2+.98,45.95+i*.105),[(.155,-.035),(.185,-.03),(.19,0),(.185,.03),(.155,.035)],n=16,tilt=90)
        for k in range(4): a=.35+k*math.pi/2; e=(x+.56*math.cos(a),F2+.98+.56*math.sin(a),47.62); T.beam('timber',(x,F2+.98,47.62),e,.055,.055,r=.012,n=3); T.beam('timber',(e[0],e[1],e[2]-.05),(e[0],e[1],e[2]+.24),.04,.04,r=.012,n=2) if k!=2 else None
        T.chain('iron',(x+s*.17,F2+.95,46.2),(x+s*.40,F2+.02,46.2),0.); col((x,F2+.6,46.5),(.7,1.2,2.4),mat='wood')
    P=T.Pile(156.3,43.5,169.2,49.5,y=F2)
    for _ in range(64): s=.10+.16*r.random(); d=abs(r.normal(0,.42)); a=r.uniform(0,6.28); P.drop('rubble',165.3+d*math.cos(a)*1.2,48.75+d*math.sin(a)*.55,(s*1.25,s*.95,s),n=3,rough=.03,chip=1,cap=F2+.62)
    col((165.3,F2+.2,48.8),(1.3,.4,.9),shadow=0)
    for _ in range(40): s=.05+.30*r.random()**2; P.drop('gin',164.35+r.normal(0,.50),46.5+r.normal(0,.42),(s*1.4,s*.7,s),n=2,rough=.03,chip=2)
    T.beam('timber',(165.55,F2+.10,46.0),(163.4,F2+.62,47.25),.2,.22,r=.03,rough=.02,n=4)
    # murder holes: a kerb of worn wood; one is still closed with a grate
    for x in(158.2,162.75,167.3):
        for z in(45.4,47.6):
            for s in(-1,1): T.block('timber',(x+s*.375,F2+.035,z),(.11,.08,.86),n=3,r=.014); T.block('timber',(x,F2+.035,z+s*.375),(.64,.08,.11),n=3,r=.014)
    # ==== G12 the first fire of the goblins, long out
    X,Z=159.9,30.4; O=T.Pile(158.5,29,161.3,31.8,y=F2)
    for i in range(12): a=i/12*2*math.pi+r.normal(0,.12); s=r.uniform(.11,.19); O.drop('charstone',X+.50*math.cos(a),Z+.47*math.sin(a),(s*1.35,s*.85,s),n=3,rough=.03,chip=2)
    T.lathe('lime',(X,F2+.005,Z),[(0,.055),(.16,.048),(.30,.022),(.42,.0)],n=18)
    for i in range(5): a=r.uniform(0,6.28); T.beam('char',(X+.33*math.cos(a),F2+.05,Z+.33*math.sin(a)),(X-.10*math.cos(a),F2+.08,Z-.10*math.sin(a)),.06,.06,r=.02,rough=.012,n=3)
    # ==== G11 the nest: grey-brown paper in layers, under the top stone of the south-west window
    T.lathe('hemp',(155.98,5.90,40.42),[(0,-.03),(.05,-.02),(.09,.02),(.12,.03),(.13,.08),(.18,.09),(.185,.17),(.225,.18),(.23,.29),(.235,.31),(.23,.40),(.20,.42),(.19,.50),(.14,.52),(.10,.60),(.05,.66),(0,.68)],n=22); T.lathe('hemp',(156.10,6.18,40.60),[(0,0),(.05,.0),(.09,.05),(.10,.10),(.12,.12),(.11,.22),(.06,.30),(0,.34)],n=16)
    # ==== breaches. North: the ram of the people who came to open the prison. South: what they struck off
    T.beam('timber',(168.9,.62,18.6),(173.8,.40,16.6),.44,.44,r=.10,rough=.04,n=6); d=np.array([-4.9,.22,2.0]); d/=np.linalg.norm(d); e=np.array([168.9,.62,18.6])
    for k,l,w in((.05,.34,.50),(.75,.07,.49),(3.2,.07,.49)): T.beam('iron',e-d*k,e-d*(k+l),w,w,r=.09,rough=.012,n=4,chip=0)
    col((171.35,.5,17.6),(.45,.45,5.2),math.degrees(math.atan2(4.9,-2.0)),2.4,0,'wood',1)
    for i in range(46): a=r.uniform(0,6.28); q=abs(r.normal(0,.36)); h=.05+.22*math.exp(-(q/.3)**2)*r.uniform(.6,1.1); T.link('iron',(170.3+q*math.cos(a),h,78.9+q*math.sin(a)),(math.cos(a*3),r.normal(0,.3),math.sin(a*3)),r.uniform(0,3),R=.075,r=.013)
    for i in range(6): a=i*1.05; T.chain('iron',(170.3+.15*math.cos(a),.22,78.9+.15*math.sin(a)),(170.3+.75*math.cos(a),.05,78.9+.7*math.sin(a)),-.03)
    P=T.Pile(154,36,160,45,y=RF)
    for _ in range(26): s=.08+.34*r.random()**1.6; P.drop('front',155.9+abs(r.normal(0,.55)),40.1+r.normal(0,1.7),(s*1.4,s*.75,s),n=3,rough=.03,chip=2)
    # roof: a mast stump, a loose slab as table for a game
    T.beam('timber',(170.2,RF,46.5),(170.28,RF+2.6,46.62),.16,.16,r=.03,rough=.012,n=5); T.block('front',(169.7,RF+.36,33.1),(.62,.12,.60),yaw=12,n=5,r=.02,chip=2); T.block('front',(169.7,RF+.15,33.1),(.42,.32,.40),yaw=30,n=4); T.block('front',(169.0,RF+.17,33.5),(.42,.34,.38),yaw=50,n=4,r=.03); T.block('front',(169.75,RF+.16,32.2),(.44,.32,.36),yaw=5,n=4,r=.03); col((169.7,RF+.2,33.1),(.6,.42,.6))
    for l in T.G.values():
        for it in l: n=it[1]; bad=np.linalg.norm(n,axis=1)<.5; n[bad]=(0,1,0)
    # sides of the stones: the picture ran along one line there and came out as stripes. Push the back edge outward in the picture by the depth of the stone
    for l in T.G.values():
        for k,it in enumerate(l):
            V,N_,C,F,UV=it; g=C[:,1]; n=int(np.argmax(g>.01))
            if n<8 or len(g)<4*n or abs(g[n]-.38)>.02 or abs(g[2*n]-.72)>.35: continue
            d=UV[n:2*n]-UV[3*n:4*n]; d=d/(np.linalg.norm(d,axis=1,keepdims=True)+1e-6); q=UV.copy(); q[:n]=UV[n:2*n]+d*np.linalg.norm(V[:n]-V[n:2*n],axis=1)[:,None]; l[k]=(V,N_,C,F,q.astype(np.float32))
    json.dump(COL,open(os.path.join(H.frame.__func__.__globals__['OUT'],'gate_col.json'),'w'))
