"""Where every plant and loose rock stands. Trees come from the tree marks on the map. Writes scatter.json (models) and grass.bin (tufts)."""
import numpy as np,cv2,json,os,sys
sys.path.insert(0,os.path.dirname(__file__)); from layout import *
H=os.path.dirname(os.path.abspath(__file__)); L=f'{H}/../../game/assets/level'; MAPS=os.environ.get('MAPS','/home/claude/work/maps')
hj=json.load(open(f'{L}/height.json')); nx,nz=hj['nx'],hj['nz']; HT=np.fromfile(f'{L}/height.bin',np.float32).reshape(nz,nx); ED=np.fromfile(f'{L}/edge.bin',np.float32).reshape(nz,nx); gi=json.load(open(f'{L}/gi.json')); GM=cv2.imread(f'{L}/ground_mask.png')[...,::-1]/255.
rng=np.random.default_rng(21)
def at(A,x,z): 
    u=(np.asarray(x)-hj['x0'])/hj['r']; v=(np.asarray(z)-hj['z0'])/hj['r']; i=np.clip(np.floor(u).astype(int),0,nx-2); j=np.clip(np.floor(v).astype(int),0,nz-2); a=np.clip(u-i,0,1); b=np.clip(v-j,0,1); return (A[j,i]*(1-a)+A[j,i+1]*a)*(1-b)+(A[j+1,i]*(1-a)+A[j+1,i+1]*a)*b
def path(x,z): i=np.clip(((np.asarray(x)-gi['lo'][0])*4).astype(int),0,GM.shape[1]-1); j=np.clip(((np.asarray(z)-gi['lo'][2])*4).astype(int),0,GM.shape[0]-1); return GM[j,i]
def slope(x,z): e=.5; return np.hypot(at(HT,x+e,z)-at(HT,x-e,z),at(HT,x,z+e)-at(HT,x,z-e))/(2*e)
BL=[(153,22.5,172.5,70.5),(156.5,-10,169,24),(156.5,69,169,95),(119.7,26.8,135.2,41.8),(119.8,57.2,135.2,72),(98.8,57.5,111.2,67.7),(92.6,23.5,111.3,36.3),(46.5,46,57.8,57)]
def free(x,z,pad=0.):
    x=np.asarray(x,float); z=np.asarray(z,float); ok=np.ones(x.shape,bool)
    for a,b,c,d in BL: ok&=~((x>a-pad)&(x<c+pad)&(z>b-pad)&(z<d+pad))
    e=np.sqrt(((x-POOL[0])/(POOL[2]*1.0))**2+((z-POOL[1])/np.where(z>POOL[1],POOL[3]*1.4,POOL[3]))**2); return ok&(e>1.08)
def in_room(x,z):
    o=np.zeros(np.shape(x),bool)
    for (a,b,c,d),*_ in ROOMS.values(): o|=(x>a-1)&(x<c+1)&(z>b-1)&(z<d+1)
    return o|(np.hypot(np.asarray(x)-W10['c'][0],np.asarray(z)-W10['c'][1])<6.5)
def in_ruin(x,z): 
    o=np.zeros(np.shape(x),bool)
    for a,b,c,d in ((120.9,28,133.9,40.6),(121,58.3,134,70.9),(100,58.7,110,66.5),(48.5,48,55.7,55)): o|=(x>a)&(x<c)&(z>b)&(z<d)
    return o
out={}
def put(m,x,z,s=1,yaw=None,pitch=0,roll=0,sink=0,y=None): out.setdefault(m,[]).append([round(float(x),2),round(float(at(HT,x,z) if y is None else y)-sink,2),round(float(z),2),round(float(rng.uniform(0,360) if yaw is None else yaw),1),round(float(pitch),1),round(float(roll),1),round(float(s),3)])
# ---- trees on the map
def marks(fn,f,box):
    g=cv2.imread(f'{MAPS}/{fn}',0); t=cv2.imread(f'{MAPS}/p22-000.png',0)[488:508,701:720]; r=cv2.matchTemplate(g,t,cv2.TM_CCOEFF_NORMED); P=[]
    while True:
        _,v,_,(x,y)=cv2.minMaxLoc(r)
        if v<.70: break
        cv2.rectangle(r,(x-8,y-8),(x+8,y+8),-1,-1); q=((x+9.5)*1624/902,(y+18)*1624/902); P.append(f(*q))
    return P
T=marks('p22-000.png',W,None)+marks('p18-001.png',E,None); T=[p for p in T if at(ED,*p)<.5]; cop=[p for p in T if 60<p[0]<90 and 45<p[1]<75]; nor=[p for p in T if 36<p[0]<56 and 22<p[1]<36]; oth=[p for p in T if p not in cop and p not in nor]; print('trees: copse',len(cop),'north',len(nor),'others',len(oth))
for i,p in enumerate(cop): put(['oak_a','maple_a','oak_a','maple_a','oak_a'][i%5],p[0],p[1],rng.uniform(.8,1.2),sink=.1)
for i,p in enumerate(nor): put(['fir_a','fir_b','pine_b'][i%3],p[0],p[1],rng.uniform(.5,.8),sink=.12)
for i,p in enumerate(oth): put((['maple_a','fir_b','oak_a','pine_a','maple_a'] if p[0]>84 else ['pine_a','fir_b','pine_b','fir_a','maple_a'])[i%5],p[0],p[1],rng.uniform(.65,1.0),sink=.12)
# ---- trees on the rim and shelves, and outside the gate
def tryput(n,cond,fn,x=(-8,215),z=(-30,120)):
    X=rng.uniform(*x,n*60); Z=rng.uniform(*z,n*60); k=np.flatnonzero(cond(X,Z)); 
    for i in k[:n]: fn(X[i],Z[i])
    return len(k[:n])
rim=lambda x,z:(at(HT,x,z)>50)&(slope(x,z)<.7)&(at(ED,x,z)<37)
tryput(150,rim,lambda x,z:put(rng.choice(['pine_a','fir_a','fir_b','pine_b']),x,z,rng.uniform(.6,1.1),sink=.2))
shelf=lambda x,z:(at(HT,x,z)>4)&(at(HT,x,z)<50)&(slope(x,z)<.75)
tryput(46,shelf,lambda x,z:put(rng.choice(['fir_b','pine_b','fir_s','fir_s']),x,z,rng.uniform(.3,.6),sink=.15)); tryput(190,shelf,lambda x,z:put(rng.choice(['bush_a','bush_b']),x,z,rng.uniform(.6,1.2),sink=.1))
gout=lambda x,z:(x>184)&(at(ED,x,z)<-3)&(np.abs(z-46)>9)&free(x,z,2)
tryput(34,gout,lambda x,z:put(rng.choice(['pine_a','fir_a','maple_a','oak_a']),x,z,rng.uniform(.7,1.1),sink=.15),x=(184,232))
# ---- floor of the canyon
fl=lambda x,z:(at(ED,x,z)<-1)&free(x,z,.7)&(path(x,z)[...,0]<.25)
def near_tree(x,z,d):
    a=np.array(T); return (np.hypot(np.asarray(x)[...,None]-a[:,0],np.asarray(z)[...,None]-a[:,1]).min(-1))<d
tryput(120,lambda x,z:fl(x,z)&(at(ED,x,z)>-9),lambda x,z:put(rng.choice(['bush_a','bush_b']),x,z,rng.uniform(.5,1.05),sink=.06)); tryput(28,lambda x,z:fl(x,z)&near_tree(x,z,6)&(z<40),lambda x,z:put('fir_s',x,z,rng.uniform(.35,.9),sink=.05))
tryput(700,lambda x,z:fl(x,z)&(near_tree(x,z,4)|(np.hypot(x-67,z-27)<15)),lambda x,z:put(rng.choice(['fern_a','fern_b']),x,z,rng.uniform(.8,1.7),sink=.02)); tryput(500,lambda x,z:((at(ED,x,z)<-.6)&free(x,z,.1)&(at(ED,x,z)>-5))|in_ruin(x,z),lambda x,z:put(rng.choice(['nettle','weed_0','weed_1','shrub_a']),x,z,rng.uniform(1.6,3.4),sink=.01))
tryput(60,lambda x,z:fl(x,z)&near_tree(x,z,5),lambda x,z:put(rng.choice(['branch_a','branch_b','bark_a','roots_a']),x,z,rng.uniform(.8,1.5),sink=.01)); 
for x,z,y in ((71,68,40),(83,55,120),(49,31,10),(118,50,75)): put('log_a',x,z,rng.uniform(1.2,1.9),yaw=y,sink=.05)
put('stump',142.5,58.5,.62,yaw=20,sink=.04); put('stump',80,70,.8,sink=.06)
# fallen rock at the cliff foot
R_=['rock_a','rock_b','rock_c','rock_d','rock_e','rock_f']; S_=['stone_a','stone_b','stone_c','stone_d','stone_e','stone_f']
DOORS_=[(27,45,5),(133.5,18.6,3.4),(136.5,77.4,3.4),(41.4,24.8,3.4),(52,64,4)]
def clear(x,z): 
    o=~in_room(x,z)
    for a,b,r in DOORS_: o&=np.hypot(x-a,z-b)>r
    for P in RAMPS+[TRAIL]: 
        for q in P: o&=np.hypot(np.asarray(x)-q[0],np.asarray(z)-q[1])>2.4
    return o
foot=lambda x,z:(at(ED,x,z)>-3.2)&(at(ED,x,z)<.9)&clear(x,z)&((x<150)|(x>176))
tryput(120,foot,lambda x,z:put(rng.choice(R_),x,z,rng.uniform(.35,1.35),pitch=rng.uniform(-20,20),roll=rng.uniform(-20,20),sink=.3)); tryput(420,lambda x,z:(at(ED,x,z)>-6)&(at(ED,x,z)<.6)&clear(x,z)&free(x,z,.3),lambda x,z:put(rng.choice(S_),x,z,rng.uniform(.18,.62),pitch=rng.uniform(-25,25),roll=rng.uniform(-25,25),sink=.05))
tryput(70,fl,lambda x,z:put(rng.choice(S_),x,z,rng.uniform(.2,.8),sink=.08))
tryput(260,shelf,lambda x,z:put(rng.choice(S_+R_[:2]),x,z,rng.uniform(.25,.8),pitch=rng.uniform(-20,20),sink=.1))
# rubble of the wall breaches, the gatehouse and the ruins
for zc,(a,b) in ((18,(13,23)),(75.3,(71,80))):
    for i in range(80): x=rng.normal(162.7,5.2); z=rng.uniform(a,b); put(rng.choice(S_),x,z,rng.uniform(.2,.75),pitch=rng.uniform(-40,40),roll=rng.uniform(-40,40),sink=.05)
for a,b,c,d in ((119.5,26.5,135.5,42),(119.5,57,135.5,72.4),(98.6,57,111.4,68),(46.6,46,57.6,57)):
    for i in range(46):
        s=rng.integers(4); t=rng.random(); o=rng.normal(0,1.1); x,z=((a+t*(c-a),b+o) if s==0 else (a+t*(c-a),d+o) if s==1 else (a+o,b+t*(d-b)) if s==2 else (c+o,b+t*(d-b))); put(rng.choice(S_),x,z,rng.uniform(.15,.5),pitch=rng.uniform(-40,40),roll=rng.uniform(-40,40),sink=.04)
for i in range(50): put(rng.choice(S_),102+rng.normal(4,3.6),36+rng.normal(0,2),rng.uniform(.12,.42),pitch=rng.uniform(-40,40),sink=.03)
# ---- autumn: leaves under the broad trees, drifts at the foot of walls, flowers in few groups
LT=[(q[0],q[2],q[6]) for k in('maple_a','oak_a') for q in out.get(k,[])]; bw,bh=1760,928; bx,bz=-10.,-12.; gx,gz=np.meshgrid(bx+(np.arange(bw)+.5)/8,bz+(np.arange(bh)+.5)/8); LM=np.zeros((bh,bw),np.float32)
for x,z,s_ in LT:
    r=4.3*s_; i0,i1=int(max((x-9-bx)*8,0)),int(min((x+9-bx)*8,bw)); j0,j1=int(max((z-9-bz)*8,0)),int(min((z+9-bz)*8,bh))
    if i1>i0 and j1>j0: q=np.s_[j0:j1,i0:i1]; LM[q]=np.maximum(LM[q],np.exp(-(((gx[q]-x+.8)**2+(gz[q]-z)**2)/(r*r))**1.3))
for x,z,r,k in ((28.6,42.2,1.8,.9),(28.8,47.9,1.8,.9),(26.6,45,1.3,.6),(153.6,27,1.2,.8),(153.6,41,1.6,.9),(153.7,52,1.5,.9),(153.6,66,1.4,.8),(158,46.5,2.6,.35),(173,40.5,1.8,.7),(173.2,53,1.8,.7),(133.5,19.6,1.4,.8),(136.5,76.3,1.4,.8),(127.4,34.3,5,.75),(127.5,64.6,5,.75),(105,62.6,4,.75),(52,51.5,3.2,.8),(97,33,2.6,.7),(108,32,2.4,.8)): LM=np.maximum(LM,k*np.exp(-((gx-x)**2+(gz-z)**2)/(r*r)))
cv2.imwrite('/tmp/leaf.png',(LM*255).astype(np.uint8)); open(f'{L}/leaf.bin','wb').write(open('/tmp/leaf.png','rb').read())
lv=lambda x,z:LM[np.clip(((np.asarray(z)-bz)*8).astype(int),0,bh-1),np.clip(((np.asarray(x)-bx)*8).astype(int),0,bw-1)]
for x,z,y in ((154.0,30.8,90),(154.1,40.2,90),(154.0,52.6,90),(172.4,42.0,-90),(172.6,51.4,-90),(29.0,41.8,60),(29.2,48.4,120),(121.4,30,90),(133.6,38,-90),(121.6,68,90),(100.0,60,90),(94.6,31.5,90)): put(rng.choice(['drift_a','drift_b']),x,z,rng.uniform(.8,1.15),yaw=y,sink=.03)
tryput(110,lambda x,z:fl(x,z)&(lv(x,z)>.35),lambda x,z:put('leaves_flat',x,z,rng.uniform(.8,1.4),sink=-.01))
for cx,cz,ids,n in ((146,52,('fl_yellow',),9),(118,42,('fl_blue2','fl_yellow'),12),(110,50,('fl_red',),8),(96,40,('fl_blue',),10),(92,52,('fl_yellow','fl_blue2'),10),(80,38,('fl_blue',),8),(58,38,('fl_red',),7),(188,38,('fl_yellow',),8),(186,56,('fl_blue2',),9)):
    for i in range(n):
        x,z=cx+rng.normal(0,1.5),cz+rng.normal(0,1.2)
        if fl(np.array([x]),np.array([z]))[0]: put(rng.choice(ids),x,z,rng.uniform(.8,1.25),sink=.01)
json.dump(out,open(f'{L}/scatter.json','w'),separators=(',',':')); print({k:len(v) for k,v in out.items()})
# ---- grass: x y z, size, kind(0 green..1 dry), yaw
N=330000; X=rng.uniform(26,226,N); Z=rng.uniform(-14,112,N); e=at(ED,X,Z); p=path(X,Z)[...,0]; h=at(HT,X,Z)
n=cv2.GaussianBlur(rng.normal(size=(400,400)).astype(np.float32),(0,0),9); n=(n-n.mean())/n.std(); nn=n[(Z*1.6).astype(int)%400,(X*1.6).astype(int)%400]; n2=cv2.GaussianBlur(rng.normal(size=(400,400)).astype(np.float32),(0,0),3); n2/=n2.std(); m2=n2[(Z*2).astype(int)%400,(X*2).astype(int)%400]
dens=np.clip(.62+.33*nn,.06,1)*np.clip(1-p*1.7,0,1)*np.clip((-e-.2)/2.2,0,1); keep=(rng.random(N)<dens*np.clip(1.15-lv(X,Z)*1.25,0,1))&(free(X,Z,.1)|in_ruin(X,Z))&(slope(X,Z)<.6)
X,Z,h,nn,m2=X[keep],Z[keep],h[keep],nn[keep],m2[keep]; wet=np.exp(-(np.hypot(X-67,Z-26)/14)**2); size=np.clip(.62+.24*m2+.22*nn+wet*.6,.32,1.7)*rng.uniform(.8,1.2,len(X)); dry=np.clip(.42-.25*nn+.22*m2-wet*.9+rng.normal(0,.12,len(X)),0,1)
G=np.stack([X,h-.02,Z,size,dry,rng.uniform(0,6.283,len(X))],1).astype(np.float32); G.tofile(f'{L}/grass.bin'); print('tufts',len(G))
