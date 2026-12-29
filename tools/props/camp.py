"""Camp things. python3 tools/props/camp.py [id ...]"""
from bones import *
from pl import _vn
W_=lambda b='#5d4630',d='#21160d',ax=(0,1,0),s=0:wood(b,d,ax,s)
def wd(b='#5d4630',d='#21160d',ax=(0,1,0),s=0,char=None):
    """old wood; char(p)->0..1 burnt"""
    w=wood(b,d,ax,s)
    def f(p,n,k):
        c,g=w(p,n,k); gy=step(.0,.4,nz(p,6,s+2)); c=mix(c,lum(c)[:,None]*A([1.05,.98,.88]),gy*.45); c=mix(c,A([.10,.08,.055]),step(.03,.45,nz(p,4,s+5))*.4); g=np.full(len(p),.10)
        if char is not None: q=np.clip(char(p)+.35*nz(p,16,s+7),0,1); f1,f2,_=worley(p*A([34,34,34])); c=mix(c,mix('#0c0a09','#2b2724',step(.0,.10,.10-(f2-f1))*.8),q)
        return c,g
    return f
def grain(ax,h=.0016):
    k=A([210.,210,210]); k[int(np.argmax(np.abs(ax)))]=16; return lambda p:h*(noise3(p*k)+.6*noise3(p*k*.4)+.5*(np.clip(np.abs(noise3(p*k*.23)),0,.06)/.06-1))
def place(m,R=np.eye(3),t=(0,0,0)): return m.map(lambda v:v@R.T+A(t,float))
def broken(m,axis,at,seed,amp=.03):
    """splinters the end of a stick or board: pushes the points beyond `at` back unevenly"""
    def f(v): v=v.copy(); s=np.sign(at); k=np.abs(v[:,axis])>abs(at)-1e-6; k&=np.sign(v[:,axis])==s; o=[i for i in range(3) if i!=axis]; v[k,axis]-=s*amp*(1+np.sin(v[k][:,o[0]]*311+seed)*.6+np.sin(v[k][:,o[1]]*197+seed*2)*.6); return v
    return m.map(f)
def board(L,w,t,seed,nseg=5,split=True):
    """old board along x, centre at 0, slightly bent, ends broken unevenly"""
    g=np.random.default_rng(seed); x=np.linspace(-L/2,L/2,nseg+1); m=Mesh(); nz_=5; z=np.linspace(-w/2,w/2,nz_); e0=g.normal(0,.030,nz_)*split; e1=g.normal(0,.045,nz_)*split; bend=g.normal(0,.008); V=[]; ed=g.normal(0,.004,(nseg+1,2))
    for s in (1,-1):
        for i in range(nseg+1):
            for j in range(nz_): xx=x[i]+(e0[j] if i==0 else 0)+(e1[j] if i==nseg else 0); zz=z[j]+(ed[i,0] if j==0 else ed[i,1] if j==nz_-1 else 0); V.append([xx,s*t/2*(1-.12*(j in(0,nz_-1)))+bend*math.cos(x[i]/L*math.pi)+g.normal(0,.0008),zz])
    n=(nseg+1)*nz_; I=lambda s,i,j:(0 if s>0 else n)+i*nz_+j; F=[]
    for i in range(nseg):
        for j in range(nz_-1): a,b,c,d=I(1,i,j),I(1,i,j+1),I(1,i+1,j),I(1,i+1,j+1); F+=[[a,b,d],[a,d,c]]; a,b,c,d=I(-1,i,j),I(-1,i,j+1),I(-1,i+1,j),I(-1,i+1,j+1); F+=[[a,d,b],[a,c,d]]
        for j,q in ((0,1),(nz_-1,-1)): a,b,c,d=I(1,i,j),I(1,i+1,j),I(-1,i,j),I(-1,i+1,j); F+=[[a,b,d],[a,d,c]] if q>0 else [[a,d,b],[a,c,d]]
    for j in range(nz_-1):
        for i,q in ((0,-1),(nseg,1)): a,b,c,d=I(1,i,j),I(1,i,j+1),I(-1,i,j),I(-1,i,j+1); F+=[[a,b,d],[a,d,c]] if q>0 else [[a,d,b],[a,c,d]]
    return m.add('x',V,F,np.zeros((len(V),2)))
def leg(L,r,seed,turned=True):
    """a turned table or chair leg along x, broken at one end"""
    t=np.linspace(0,1,11); R=r*(np.interp(t,[0,.08,.14,.2,.3,.55,.8,.86,.92,1],[.9,1.05,.7,1.15,.8,1.0,.75,1.1,1.15,.9]) if turned else np.ones(11)); m=tube('x',np.stack([(t-.5)*L,0*t,0*t],1),R,8); return broken(m,0,L/2,seed,.035)
def furniture_stack():
    """a table, a chair and a chest chopped up for the fire"""
    g=np.random.default_rng(5); it=[]
    def add(m,yaw,x,y,z,tilt=0,roll=0,c=0): it.append((place(m,ry(math.radians(yaw))@rz(math.radians(tilt))@rx(math.radians(roll)),(x,y,z)),c))
    add(board(.82,.17,.024,1),12,0,.022,.10,0,3,0); add(board(.74,.15,.024,2),-6,.03,.021,-.09,0,-4,1); add(leg(.62,.024,3),84,-.20,.055,.0,2,0,2); add(leg(.58,.024,4),97,.21,.056,.02,-2,0,2); add(board(.70,.14,.022,5),4,-.02,.096,.07,2,6,3); add(board(.62,.20,.020,6),-14,.05,.100,-.10,-2,-3,0); add(leg(.55,.020,7),70,.02,.128,-.02,3,0,2); add(board(.52,.12,.022,8),24,-.06,.160,.02,-5,10,1); add(leg(.46,.021,9),-30,.12,.168,.05,8,0,2); add(board(.60,.10,.020,10),-52,-.10,.205,-.02,14,20,3)
    # half a chair back that leans on the pile
    ch=place(leg(.62,.019,11),rz(math.pi/2),(-.17,.31,0))+place(leg(.60,.019,12),rz(math.pi/2),(.17,.30,0))
    for y,w in ((.22,.045),(.34,.040),(.50,.065)): ch+=place(board(.34,w,.014,int(y*100),3,False),rx(math.pi/2),(0,y,0))
    it.append((place(ch,ry(math.radians(-24))@rx(math.radians(-52))@rz(.10),(.10,.03,.36)),2)); add(board(.22,.06,.018,14),40,.43,.012,.22,0,0,1); add(board(.15,.035,.015,15),-20,-.42,.010,.25,0,0,3)
    P_=[('#5f4730','#241810'),('#6e5a40','#2c2015'),('#4a3020','#1a100a'),('#66533c','#2a1f15')]
    def b(k):
        for i,(m,c) in enumerate(it):
            v=list(m.parts.values())[0][0]; ax=np.linalg.svd(v-v.mean(0),full_matrices=False)[2][0]; w0=wd(*P_[c],(1,0,0) if abs(ax[0])>.7 else tuple(ax),i)
            def pt(p,n,q,w0=w0,ax=ax,v=v,m0=v.mean(0)):
                r,gl=w0(p,n,q); s=np.abs((p-m0)@ax); e=np.abs((v-m0)@ax).max(); fresh=step(e-.05,e-.012,s+.012*nz(p,60)); return mix(r,'#8f7350',fresh*.55),gl
            k.mesh(f'p{i}',m,pt,crease=40,bump=grain(ax,.0012))
    s=solid('furniture_stack',b,.8,1024,'wood'); save('furniture_stack',[s],'chopped-up table and chair, piled for firewood, 0.9 m')
def torch_dead():
    def head(p): q=p-A([0,.028,0]); r=np.hypot(q[:,1],q[:,2]); return smax(r-.026-.007*np.sin(q[:,0]*30+1)-.008*noise3(p*38),np.abs(p[:,0]-.225)-.055-.02*noise3(p*50),.01)*.8
    def b(k):
        m=tube('x',[(-.27,.017,.004),(-.12,.019,-.002),(.05,.021,.002),(.20,.026,.0)],[.0135,.0145,.0155,.0150],8); k.mesh('stick',m,wd('#5a432d','#20150c',(1,0,0),3,lambda p:step(.06,.17,p[:,0])),bump=grain((1,0,0))); k.part('head',head,(.13,-.01,-.06),(.31,.085,.06),.0038,420,lambda p,n,c:(mix(mix('#14100e','#2a2420',.5+nz(p,40)),'#57504a',step(.15,.45,nz(p,24,3)+.4*n[:,1]-.1))*(1-.4*np.clip(-c.cav,0,1))[:,None],.08),bump=lambda p:.0022*noise3(p*160))
        a=np.linspace(0,2*np.pi*3,40); k.mesh('band',tube('x',np.stack([.150+a/a[-1]*.03,.024+.0185*np.cos(a),.0185*np.sin(a)],1),.0030,4),leather('#2c2119','#0f0b08',4))
    save('torch_dead',[solid('torch_dead',b,.4,256,'wood')],'burnt-out torch lying on the floor, 0.55 m along x')
def spikes_():
    IR=iron('#50483f','#6e3d1f',.75,4)
    def spike(L,bend=0): t=np.linspace(0,1,6); m=tube('x',np.stack([(t-.5)*L,bend*np.sin(t*np.pi),0*t],1),L*.055*np.interp(t,[0,.3,1],[1,.9,.12]),4); m+=place(lathe('x',[(.0005,.010),(.016,.007),(.017,-.002),(.010,-.008)],7,cap=False),rz(math.pi/2),(-L/2,0,0)); a=np.linspace(0,2*np.pi,11); m+=tube('x',np.stack([-L/2+.012+0*a,.021+.013*np.cos(a),.013*np.sin(a)],1),.0032,4); return m
    def b(k):
        for i,(L,x,z,yw) in enumerate(((.24,-.05,.17,14),(.22,.03,.225,-12),(.25,.22,.14,62))): k.mesh(f's{i}',place(spike(L,.004*i),ry(math.radians(yw)),(x,.011,z)),IR,bump=lambda p:.0012*noise3(p*120))
        g=np.random.default_rng(3); a=np.linspace(0,2*np.pi*5.3,130); t=a/a[-1]; R=.115+.020*np.sin(a*.37+1)+.012*np.sin(a*1.31); y=.011+.056*t+.006*np.sin(a*.8); P=np.stack([-.06+R*np.cos(a)*1.08,y,-.04+R*np.sin(a)],1); e=P[-1]; P=np.vstack([P,spline([e,e+A([.03,.0,.05]),e+A([.10,-.035,.08]),e*[1,0,1]+A([.19,.010,.05]),e*[1,0,1]+A([.27,.010,.09])],16)[1:]]); r=.0098*(1+.05*np.sin(np.arange(len(P))*1.7)); r[-3:]*=[1,1.15,1.4]; k.mesh('rope',tube('x',P,r,6),lambda p,n,c:(ropep(p,n,c)[0]*.72,.05),dens=.8); q=P[-1]; d=unit(P[-1]-P[-3]); m=Mesh()
        for i in range(11): v=unit(d+g.normal(0,.45,3)*[1,.5,1]); L=g.uniform(.02,.05); m+=tube('x',[q,q+v*L*.5+[0,.002,0],[*(q+v*L)[[0]],.003,(q+v*L)[2]]],[.0022,.0018,.0007],3)
        k.mesh('fray',m,ropep,dens=.7)
    save('spikes',[solid('spikes',b,.5,512,'iron')],'three rusty iron spikes with rings and a coil of frayed rope, 0.5 m')
def arrows():
    g=np.random.default_rng(8); S=Mesh(); H=Mesh(); Fz=Mesh()
    for i in range(7):
        L=[.62,.40,.30,.66,.24,.35,.52][i]; x,z=g.uniform(-.28,.28),g.uniform(-.26,.26); yw=g.uniform(0,2*np.pi); R=ry(yw); T=(x,.0055+.004*(i%3),z); snap=i in(1,2,4,5); m=tube('x',[(-L/2,0,0),(0,.002*(i%2),0),(L/2,0,0)],.0042,6); S+=place(broken(m,0,L/2,i,.018) if snap else m,R,T)
        if i in(0,3,6): H+=place(tube('x',[(0,0,0),(.012,0,0),(.030,0,0),(.055,0,0)],[.0050,.0050,.0095,.0004],4,flat=.40),R,(x+math.cos(yw)*L/2,T[1],z-math.sin(yw)*L/2))
        if i!=2 and i!=5:
            for k in range(3):
                a=k*2.094+.5; q=quad('x',(-L/2+.02,0,0),(-L/2+.11,0,0),(-L/2+.10,.013,0),(-L/2+.012,.016,0)); v,f,u=q.parts['x']; Fz+=place(Mesh().add('x',np.vstack([v,v+[0,0,.0008]]),np.vstack([f,f[:,::-1]+len(v)]),np.vstack([u,u])),R@rx(a),T)
    def b(k): k.mesh('shaft',S.map(lambda v:np.maximum(v,[-9,.001,-9])),wd('#5d4a30','#241a10',(1,0,0),2),dens=1.2); k.mesh('head',H.map(lambda v:np.maximum(v,[-9,.001,-9])),iron('#5a5249','#6b3d20',.6,3),dens=1.6); k.mesh('feather',Fz.map(lambda v:np.maximum(v,[-9,.0015,-9])),lambda p,n,c:(mix(mix('#8d8470','#4c4336',.5+1.2*nz(p,30,2)),'#5a2018',step(.1,.3,nz(p,5,4))*.8)*(.8+.35*noise3(p*600))[:,None],.05),dens=1.3)
    save('arrows',[solid('arrows',b,.4,256,'wood')],'seven broken arrows, scattered over 0.7 m')
def trinkets():
    """string of what the goblins find pretty"""
    g=np.random.default_rng(12); L=.50; pt=lambda t:A([.012*math.sin(t*5),-t*L,.008*math.sin(t*8+1)]); it=dict(c=Mesh(),b=Mesh(),t=Mesh(),k=Mesh(),w=Mesh()); s=tube('x',[pt(t) for t in np.linspace(0,1,22)],.0017,4); a=np.linspace(0,2*np.pi,12); s+=tube('x',np.stack([.010*np.sin(a),.008+.010*np.cos(a)-.01,0*a],1),.0018,4)
    for i,t in enumerate(np.linspace(.09,1.,17)):
        p=pt(t); kd='ctbctkcwtbctcbtkc'[i]; sd=1 if i%2 else -1; e=p+A([sd*g.uniform(.008,.016),-.010,g.normal(0,.004)]); s+=tube('x',[p,(p+e)/2+[0,.002,0],e],.0012,3); s+=sphere('x',.0034,5,4).move(0,-.0034,0).move(*p); R=ry(g.uniform(-.9,.9))@rz(g.uniform(-.3,.3))
        if kd=='c': r=g.uniform(.0095,.0135); it['c']+=place(place(lathe('x',[(.0022,-.0008),(r*.93,-.0009),(r,0),(r*.93,.0009),(.0022,.0008)],14,cap=False),rx(math.pi/2)),R,e+A([0,-r*.8,0]))
        elif kd=='b': r=g.uniform(.008,.011); it['b']+=place(place(lathe('x',[(.0004,.0022),(r*.55,.0018),(r*.8,.0030),(r,.0016),(r*.8,-.0012),(.0004,-.0014)],12,cap=False),rx(math.pi/2)),R,e+A([0,-r*.8,0]))
        elif kd=='t': q=g.uniform(.022,.034); it['t']+=tube('x',[e+[0,.004,0],e+A([0,-q*.35,0]),e+A([sd*.003,-q*.75,.001]),e+A([sd*.008,-q,.002])],[.0038,.0050,.0036,.0005],6,flat=.75)
        elif kd=='k': it['k']+=place(tube('x',[(0,-.008,0),(0,-.040,0)],.0021,5)+tube('x',np.stack([.0075*np.sin(a),.0*a+.0065*np.cos(a)-.002,0*a],1),.0019,4)+box('x',.009,.007,.0024,0).move(.0045,-.040,0),R,e)
        else: it['w']+=lathe('x',[(.002,-.012),(.0085,-.008),(.010,0),(.0085,.008),(.002,.012)],8,cap=True).move(*(e+A([0,-.010,0])))
    COP=lambda p,n,c:(mix(mix('#7c4a2a','#3b2214',.5+1.3*nz(p,60,2)),'#4f8a74',step(.02,.30,nz(p,45,3)-.4*c.cav-.02))*(1+.5*np.clip(c.cav,0,1))[:,None],.42)
    def b(k):
        k.mesh('string',s,leather('#4a3624','#1b120b',2)); k.mesh('coin',it['c'],COP,bump=lambda p:.0005*noise3(p*330),dens=1.6); k.mesh('button',it['b'],lambda p,n,c:(mix('#6d5a34','#2e2414',.4+nz(p,70,5)),.45),dens=1.4); k.mesh('tooth',it['t'],lambda p,n,c:(mix('#c0ad82','#6a4f2e',step(-.1,.5,nz(p,50,6)+.25)),.4),dens=1.4); k.mesh('key',it['k'],iron('#4a433b','#6e3d1f',.8,5),dens=1.4); k.mesh('bead',it['w'],lambda p,n,c:(mix('#2e4a58','#16242c',.5+nz(p,60,8)),.5),dens=1.4)
    save('trinkets',[solid('trinkets',b,.12,512,'mix')],'string of copper coins, buttons, teeth, two keys and a blue bead, 0.5 m','top of the string')
def rushes():
    """what is left of the rushes that covered the floor"""
    g=np.random.default_rng(6); im=straw_tex(768,8,.62); P=[]; n=54
    def H(X,Z): r=np.hypot(X/.72,Z/.60)/(1+.14*np.sin(3*np.arctan2(Z,X)+1)+.10*np.sin(5*np.arctan2(Z,X))); h=.020*np.clip(1-r**2,0,1)*(1+.8*n2(X,Z,6,3))+.010*n2(X,Z,15,4)*(r<1)-.004; return np.where(r<1,h,-.01)
    hf=HF((-.9,-.8),(.9,.8),.03,H); m=hf_mesh(hf,300,im,.5,.004,'rushes')
    a=g.uniform(0,2*np.pi,n); r=np.sqrt(g.random(n)); p=np.stack([.74*r*np.cos(a),np.zeros(n),.62*r*np.sin(a)],1); p[:,1]=np.maximum(hf.at(p[:,0],p[:,2]),0)+.002; k=np.stack([np.cos(a+g.normal(0,1.2,n)),0*a,np.sin(a+g.normal(0,1.2,n))],1); save('rushes',[m,tufts(p,k,.26,7,1.50)],'patch of old floor rushes, 1.5 m')
def spit():
    """forked sticks, a spit, the brass pot on a chain, over a fire pit of 0.8 m (firepit.glb)"""
    WP=lambda ax,s:wd('#5a4530','#22170e',ax,s,lambda p:np.exp(-((np.abs(p[:,0])/.30)**2+((p[:,1]-.70)/.5)**2))*.55)
    def b(k):
        for sd in (-1,1):
            f=lambda p,sd=sd:(U(.012,chain(p,[(sd*.545,-.06,.01*sd),(sd*.525,.28,-.008),(sd*.515,.62,.004),(sd*.512,.78,0)],[.021,.020,.018,.016],.01),chain(p,[(sd*.513,.73,0),(sd*.518,.80,.045),(sd*.520,.90,.060)],[.015,.0135,.010],.008),chain(p,[(sd*.513,.74,0),(sd*.510,.81,-.038),(sd*.507,.87,-.050)],[.015,.0125,.010],.008))+.0022*noise3(p*A([40,12,40]))+.0015*noise3(p*90))*.85
            k.part(f'fork{sd}',f,(sd*.53-.07,-.04,-.10),(sd*.53+.07,.93,.10),.0055,420,WP((0,1,0),4+sd),bump=grain((0,1,0)))
        sp=lambda p:(chain(p,[(-.68,.812,.010),(-.25,.803,.002),(.2,.806,.006),(.70,.822,-.004)],[.0155,.0165,.0160,.0125],.01)+.002*noise3(p*A([12,45,45])))*.9
        k.part('spit',sp,(-.71,.77,-.05),(.73,.86,.05),.0055,360,WP((1,0,0),8),bump=grain((1,0,0)))
        from creatures.gear import ringm
        m=Mesh(); y=.795
        for i in range(9): m+=ringm(A([0,y-.012-i*.0225,.004]),(1,0,0) if i%2 else (0,0,1),.0105,.0025,8,4,.72)
        yb=y-.012-9*.0225; m+=tube('x',[(0,yb+.012,.004),(-.05,yb-.03,.004),(-.150,yb-.085,.004),(-.162,yb-.125,.004)],.0032,5)+tube('x',[(0,yb+.012,.004),(.05,yb-.03,.004),(.150,yb-.085,.004),(.162,yb-.125,.004)],.0032,5); k.mesh('chain',m,iron('#3f3a34','#5f3820',.55,4)); b.y=yb-.125
    s=solid('spit',b,.8,512,'wood'); pot=load_glb('brass_b'); lo,hi=pot['P'].min(0),pot['P'].max(0); pot['P']=pot['P']+A([0,b.y-hi[1]+.012,.004]); 
    C=pot['C'].astype(float)/255; yy=pot['P'][:,1]; pot['C']=b8(C*A([.62,.56,.50])); save('spit',[s,pot],'forked sticks with a spit and a pot on a chain; stands over firepit.glb; pot rim at y %.2f, put stew.glb at y %.2f'%(b.y,b.y-.030),'floor centre of the fire pit')
def load_glb(id):
    d=open(os.path.join(OUT,id+'.glb'),'rb').read(); n=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+n]); B=d[28+n:]; p=j['meshes'][0]['primitives'][0]; at=p['attributes']
    def acc(i): a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t={5126:np.float32,5123:np.uint16,5125:np.uint32}[a['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); r=np.frombuffer(B,t,a['count']*k,o); return r.reshape(-1,k) if k>1 else r
    def im(t): v=j['bufferViews'][j['images'][j['textures'][t['index']]['source']]['bufferView']]; o=v.get('byteOffset',0); return cv2.imdecode(np.frombuffer(B[o:o+v['byteLength']],np.uint8),1)[...,::-1].copy()
    m=j['materials'][p['material']]; q=m['pbrMetallicRoughness']; mt=A([[1,0,0],[0,1,0],[0,0,1.]]); return surf(m['name'],acc(at['POSITION']).astype(float),acc(at['NORMAL']).astype(float),acc(at['TEXCOORD_0']).astype(float),acc(p['indices']).reshape(-1,3).astype(int),im(q['baseColorTexture']),im(m['normalTexture']) if 'normalTexture' in m else None,im(q['metallicRoughnessTexture']) if 'metallicRoughnessTexture' in q else None)
def bench():
    def f(p):
        q=p-A([0,.36,0]); r=np.hypot(q[:,1]*1.0,q[:,2]); d=r-.150-.008*np.sin(np.arctan2(q[:,1],q[:,2])*5+1)-.010*noise3(p*A([5,9,9])); d=smax(d,q[:,1]-.045-.006*noise3(p*A([7,24,24])+3)-.004*np.abs(np.sin(p[:,0]*21+2*noise3(p*A([3,9,9])))),.012); d=smax(d,-(q[:,1]+.10)+.0,.02); e=np.abs(p[:,0]+.05*q[:,2])-.66-.010*noise3(p*30); return smax(d,e,.010)*.8
    def b(k):
        k.part('log',f,(-.72,.20,-.20),(.72,.44,.20),.0085,900,lambda p,n,c:(lambda r,t,e:(mix(mix(r[0]*.60,r[0]*1.10+.02,t),A([.33,.25,.165])*(1+.5*np.sin(np.hypot(p[:,1]-.36,p[:,2])*380))[:,None]*.8,e*.8),.08+.05*t))(wd('#604a34','#22170e',(1,0,0),5)(p,n,c),step(.5,.85,n[:,1]),step(.7,.9,np.abs(n[:,0]))),bump=lambda p:.0022*noise3(p*A([10,110,110]))+.0018*noise3(p*A([5,38,38])))
        for i,(x,z) in enumerate(((-.48,.10),(-.46,-.10),(.47,.10),(.49,-.09))): k.mesh(f'l{i}',tube('x',[(x,.34,z*.6),(x+np.sign(x)*.02,.16,z*1.05),(x+np.sign(x)*.045,-.005,z*1.45)],[.026,.025,.022],8),wd('#5a4430','#20150d',(0,1,0),i),bump=grain((0,1,0)))
    save('bench',[solid('bench',b,.9,512,'wood')],'hewn log bench, 1.35 m along x, seat at y 0.41')
def board_a():
    def b(k):
        m=Mesh()
        for i,(y,L,w) in enumerate(((.17,.86,.15),(.005,.90,.155),(-.165,.80,.16))): k.mesh(f'b{i}',place(board(L,w,.022,20+i,7),rz(.012*(i-1))@rx(math.pi/2),(.012*i-.01,y,.018)),wd('#75695a','#2e261d',(1,0,0),i+3),bump=grain((1,0,0),.0022),crease=40)
        for x in(-.27,.29): k.mesh(f'c{x}',place(board(.54,.07,.022,int(x*100)+60,3,False),rz(math.pi/2)@rx(math.pi/2),(x,0,-.004)),wd('#5f5344','#251d15',(0,1,0),7),bump=grain((0,1,0)))
        n=Mesh()
        for x in(-.27,.29):
            for y in (.17,.0,-.165): n+=place(lathe('x',[(.0005,.004),(.007,.003),(.0075,-.002)],6,cap=False),rx(math.pi/2),(x+.012*(y>0),y,.030))
        k.mesh('nails',n,iron('#40382f','#6b3b1e',.8,3))
    save('board_a',[solid('board_a',b,.6,512,'wood')],'weathered board of three planks, blank, 0.9 x 0.5 m, face +z, back at z -0.015','middle of the board')
def stew():
    n=26; R=.128; H=lambda x,z:.0035*n2(x,z,26,2)+.012*np.clip(n2(x,z,34,5)-.10,0,1)+.0; a=np.linspace(0,2*np.pi,25)[:-1]; P=[[0,0,0]]; 
    for r in np.linspace(.12,1,9): P+=[[R*r*math.cos(t+r*2),0,R*r*math.sin(t+r*2)] for t in a]
    P=A(P); P[:,1]=H(P[:,0],P[:,2]); from scipy.spatial import Delaunay; F=Delaunay(P[:,[0,2]]).simplices; fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); F[fn[:,1]<0]=F[fn[:,1]<0][:,::-1]; S=256; u,v=grid_uv(S,2*R,2*R); x,z=u-R,v-R; h=H(x,z)+.0015*n2(x,z,90,7); f1,f2,i=worley(np.stack([x.ravel()*42,z.ravel()*42,np.full(x.size,.5)],1)); f1=f1.reshape(x.shape); i=i.reshape(x.shape); fat=(f1<.24)*(i>.45); C=mx(A([.115,.065,.035]),A([.20,.12,.06]),.5+1.2*n2(x,z,18,3)); ch=np.clip(n2(x,z,34,5)*9-.9,0,1); C=mx(C,mx(A([.30,.17,.09]),A([.36,.26,.12]),(n2(x,z,9,8)>0)*1.),ch*.8); C=mx(C,A([.26,.17,.07]),fat*.45); r=np.hypot(x,z)/R; C=mx(C,A([.07,.045,.03]),np.clip((r-.86)/.1,0,1)*.8); ro=np.clip(.30+.35*ch-.12*fat,.1,1); nn=nmap(h,(2*R/S,)*2); s=surf('stew',P,_vn(P,F),np.stack([(P[:,0]+R)/(2*R),(P[:,2]+R)/(2*R)],1),F,b8(C),b8(nn*.5+.5),b8(np.dstack([np.ones_like(ro),ro,0*ro]))); save('stew',[s],'surface of a dark stew, radius 0.128, for brass_b (y about 0.075) or the pot of spit','middle of the surface')
def own_table():
    """rough trestle table instead of the modern one: three planks on two crossed trestles"""
    def b(k):
        for i,z in enumerate((-.225,0,.225)): k.mesh(f't{i}',place(board(1.42-.05*(i==1),.218,.038,40+i,7),rx(.01*(i-1)),(.012*i,.725+.003*i,z)),wd('#66503a','#281c12',(1,0,0),i+2),bump=grain((1,0,0),.0020),crease=40)
        for x in(-.48,.48):
            k.mesh(f'c{x}',place(board(.60,.075,.045,int(x*50)+80,3,False),ry(math.pi/2),(x,.683,0)),wd('#55412e','#20150d',(0,0,1),3),bump=grain((0,0,1)))
            for s in (-1,1): k.mesh(f'l{x}{s}',place(board(.80,.070,.040,int(x*50)+90+s,3,False),ry(math.pi/2)@rz(s*math.radians(58)),(x+s*.021,.335,0)),wd('#55412e','#20150d',(0,1,0),5+s),bump=grain((0,1,0)))
        k.mesh('bar',tube('x',[(-.60,.335,0),(0,.33,.004),(.60,.335,0)],[.021,.022,.020],8),wd('#5d4832','#22170e',(1,0,0),9),bump=grain((1,0,0)))
    save('table',[solid('table',b,1.0,1024,'wood')],'rough trestle table, 1.42 x 0.67 m, top at y 0.75')
def ladder():
    def b(k):
        for s in(-1,1): k.mesh(f'p{s}',tube('x',[(s*.215,0,0),(s*.205,.7,.012*s),(s*.20,1.5,-.008),(s*.185,2.35,.01)],[.027,.027,.025,.021],8),wd('#614b34','#24190f',(0,1,0),3+s),bump=grain((0,1,0),.002))
        for i,y in enumerate(np.arange(.28,2.2,.30)):
            if i==4: k.mesh('r4',broken(tube('x',[(-.23,y,.004),(-.12,y-.012,.004),(-.055,y-.030,.006)],[.017,.017,.016],7),0,.055,3,.02),wd('#6b553b','#2a1d12',(1,0,0),i)); continue
            k.mesh(f'r{i}',tube('x',[(-.235,y,.004),(0,y-.006+.004*(i%2),0),(.23,y+.004*(i%3),.004)],[.016,.0175,.016],7),wd('#66503a','#281c12',(1,0,0),i),bump=grain((1,0,0)))
            m=Mesh()
            for s in(-1,1): a=np.linspace(0,2*np.pi*2,18); m+=tube('x',np.stack([s*(.21-.008*y)+.0*a+.010*np.sin(a*.5),y+.030*np.cos(a),.030*np.sin(a)],1),.0050,4)
            k.mesh(f'q{i}',m,ropep,dens=.8)
    save('ladder',[solid('ladder',b,1.0,512,'wood')],'pole ladder with tied rungs, one broken, 2.35 m, stands upright; lean it with pitch -15','floor centre')
def mallet():
    def b(k):
        k.part('head',lambda p:(smax(np.hypot(p[:,0]*1.0,p[:,2])-.058-.004*noise3(p*30),np.abs(p[:,1])-.085-.004*noise3(p*40),.012))*.9,(-.07,-.10,-.07),(.07,.10,.07),.0045,340,wd('#6a5237','#2c1e12',(0,1,0),2),bump=grain((0,1,0))); k.mesh('handle',tube('x',[(-.02,0,0),(.12,.002,0),(.36,0,0)],[.0145,.0135,.0160],8),wd('#75603f','#33241a',(1,0,0),3))
    s=solid('mallet',b,.35,256,'wood'); s['P']=s['P']@ry(.0).T+A([-.12,.058,0]); s=dict(s); R=rx(math.pi/2); s['P']=(s['P']-A([0,.058,0]))@R.T+A([0,.058,0]); s['N']=s['N']@R.T; save('mallet',[s],'wooden mallet lying on the floor, 0.42 m along x')
ALL=[furniture_stack,trinkets,torch_dead,spikes_,arrows,rushes,spit,bench,board_a,stew,own_table,ladder,mallet]
if __name__=='__main__':
    for f in ALL:
        if len(sys.argv)<2 or f.__name__ in sys.argv[1:]:
            t=time.time()
            try: f()
            except Exception: import traceback; print('FAIL',f.__name__); traceback.print_exc(limit=5)
