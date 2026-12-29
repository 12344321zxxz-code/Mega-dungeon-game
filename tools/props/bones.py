"""Bones of people and deer. python3 tools/props/bones.py [id ...]"""
from beds import *
from creatures.skeleton import skeleton,bonep,boneb
from creatures.anim import *
from pl import _vn
SK=None
def skel():
    global SK
    if SK is None: SK=skeleton()
    return SK
BP=lambda s=0:bonep(s,'#86714f','#43301f','#bba985','#3f4427')
def pieces(names,tex=512,seed=0,H=1.0,extra=None):
    """bones of the walking skeleton as loose parts with one picture: {name:(P,N,U,F)} centred on themselves, long axis kept"""
    sk=skel(); c=Creature('b','b','prop',tex=tex); c.H=H; c.bone('root',None,(0,0,0),(0,.1,0)); P=BP(seed)
    for q in sk.parts:
        if q['name'] in names: q=dict(q); q['rigid']='root'; q['paint']=P; q['bones']=None; q['jaw']=False; c.parts.append(q)
    if extra: extra(c,P)
    c.build(); nx=(c.M[...,0].astype(np.float32)/255-.5)*2; ny=-(c.M[...,1].astype(np.float32)/255-.5)*2; n=np.dstack([nx,ny,np.sqrt(np.clip(1-nx*nx-ny*ny,.05,1))]); n/=np.linalg.norm(n,axis=2)[...,None]; T=(c.C[...,:3].copy(),b8(n*.5+.5),np.dstack([c.O[...,0],b8(np.clip(1-.82*(c.M[...,2]/255.)**.9,.08,1)),c.O[...,1]])); out={}
    for i,q in enumerate(c.parts): f=c.F[c.partrng==i]; u,k=np.unique(f,return_inverse=True); out[q['name']]=[c.P[u],c.N[u],c.U[u],k.reshape(-1,3)]
    return out,T
def group(D,names):
    P,N,U,F=[],[],[],[]; o=0
    for n in names: p,nn,u,f=D[n]; P.append(p); N.append(nn); U.append(u); F.append(f+o); o+=len(p)
    return [np.vstack(P),np.vstack(N),np.vstack(U),np.vstack(F)]
def lay(g,R,x=0,z=0,sink=.004,c=None):
    """turn it and put it on the floor"""
    P,N,U,F=g; P=(P-(P.mean(0) if c is None else c))@R.T; P=P+A([x,-P[:,1].min()-sink,z]); return [P,N@R.T,U,F]
def out(id,gs,T,note,origin='floor centre',centre=True):
    P=np.vstack([g[0] for g in gs]); o=np.cumsum([0]+[len(g[0]) for g in gs]); F=np.vstack([g[3]+k for g,k in zip(gs,o)])
    save(id,[surf('bone',P,np.vstack([g[1] for g in gs]),np.vstack([g[2] for g in gs]),F,*T)],note,origin)
def flat(P):
    """turn that lays the longest axis down along x and the flattest side up"""
    q=P-P.mean(0); w,v=np.linalg.eigh(q.T@q); R=np.stack([v[:,2],v[:,0],v[:,1]]); 
    if np.linalg.det(R)<0: R[2]*=-1
    return R
def humans():
    D,T=pieces(['skull','teeth_up'],512,1,H=.6); out('skull',[lay(group(D,['skull','teeth_up']),R3(-14,0,9))],T,'human skull without jaw, old and brown; face to +z')
    D,T=pieces(['femur_l'],256,2,H=.6); out('bone_a',[lay(D['femur_l'],flat(D['femur_l'][0]))],T,'thigh bone, 0.45 m along x')
    D,T=pieces(['humerus_r','ulna_r'],256,3,H=.6); out('bone_b',[lay(D['humerus_r'],flat(D['humerus_r'][0]),-.03,-.03),lay(D['ulna_r'],ry(.5)@flat(D['ulna_r'][0]),.09,.06)],T,'two arm bones')
    D,T=pieces(['ribcage','vert_chest','vert_spine'],512,4,H=1.); out('ribs',[lay(group(D,['ribcage','vert_chest','vert_spine']),R3(0,12,0)@rx(math.radians(-78)),sink=.02)],T,'human rib cage and spine on its back, half sunk in')
    names=['skull','teeth_up','jaw','teeth_low','femur_l','tibia_l','fibula_l','humerus_l','ulna_l','radius_l','pelvis','scapula_l','clavicle_l','vert_spine','vert_neck','patella_l']; D,T=pieces(names,1024,5,H=1.)
    g=np.random.default_rng(6); L=[]; f=lambda n,yaw,x,z,y=0.,tilt=0.,k=1: L.append((lambda q:[q[0]+A([0,y,0]),*q[1:]])(lay(D[n],ry(math.radians(yaw))@rz(math.radians(tilt))@flat(D[n][0]),x,z)))
    f('pelvis',30,-.03,-.06); f('femur_l',18,.0,.08); f('femur_l',-38,.02,-.10,.035,5); f('tibia_l',70,.12,.02,.045,-4); f('fibula_l',-12,-.02,.15); f('humerus_l',115,-.14,.03,.05,7); f('ulna_l',-60,.14,-.10,.02); f('radius_l',8,.05,.19); f('scapula_l',200,-.17,.13,.012,8); f('vert_spine',55,-.08,-.17,.01); f('clavicle_l',20,-.12,.20)
    s=lay(group(D,['skull','teeth_up']),ry(.5)@R3(-20,0,14)); s[0]=s[0]+A([.02,.085,.0]); L.append(s); j=lay(group(D,['jaw','teeth_low']),ry(-1.9)@rx(.2),.19,.13); L.append(j); f('patella_l',0,.23,.02); out('bones_a',L,T,'pile of old human bones with a skull on top, 0.5 m')
    L.clear(); f('femur_l',24,-.12,-.16); f('tibia_l',-50,.22,.10); f('ulna_l',80,-.26,.13); f('radius_l',10,.02,.26); f('vert_neck',140,.10,-.08); f('scapula_l',30,.32,-.18,0,0); f('patella_l',0,.02,.03); f('clavicle_l',-70,-.36,-.10); L.append(lay(group(D,['jaw','teeth_low']),ry(.9)@rx(.15),-.06,.12)); out('bones_b',L,T,'a few scattered human bones, 0.8 m')
# ------------------------------------------------------------------------------ deer
DB=bonep(9,'#94805c','#4c3824','#c8b793','#454a2c')
MEAT=lambda s=0,dry=.6:(lambda p,n,k:(lambda l,a,f:(mix(mix(mix('#2f150e','#190b08',.5+1.3*a),'#5a3422',step(.12,.5,f)*.55),'#8a7450',step(.30,.55,nz(p,11,s+4))*.45)*np.clip(.55+.5*l,.4,1.5)[:,None]*(1-.45*np.clip(-k.cav,0,1))[:,None],.10+.14*step(.1,.4,nz(p,8,s+9))))(lum(photo(p,n,'flesh_raw',.13))/.25,nz(p,9,s),nz(p*A([60,14,60]),1,s+2)))
def meatb(p): return .0022*nz(p*A([70,16,70]),1)+.0012*nz(p,60)
def deer_skull():
    """nose to +z, lies on the floor"""
    def f(p):
        w=sym(p); a=ell(p,(0,.075,-.055),(.043,.044,.062)); d=smin(a,chain(p,[(0,.082,-.02),(0,.070,.05),(0,.050,.13),(0,.036,.185)],[.040,.031,.020,.012],.01),.012); d=smin(d,cap(w,(.040,.060,-.02),(.030,.045,.055),.010,.007),.012); d=smin(d,cap(w,(.020,.030,.02),(.014,.022,.165),.011,.007),.010)          # cheek bone, upper jaw
        d=smax(d,-ell(w,(.043,.072,.010),(.019,.017,.020)),.004); d=smin(d,smax(np.abs(np.linalg.norm((w-A([.040,.072,.010]))/A([.021,.020,.022]),axis=1)-1)*.018-.003,-(w[:,0]-.028),.003),.004); d=smax(d,-ell(p,(0,.062,.150),(.011,.013,.040)),.004); d=smax(d,-cap(w,(.018,.066,.055),(.014,.056,.085),.006,.004),.004); d=smax(d,-ell(p,(0,.045,-.118),(.013,.012,.02)),.004); d=smax(d,-ell(p,(0,.018,.07),(.011,.018,.10)),.006); return smin(d,sd_sphere(w,(.024,.120,-.030),.0115),.008)+.0008*noise3(p*70)
    def ant(p):
        w=sym(p); w=w+A([0,0,0]); s=np.where(p[:,0]>0,1.,.93)[:,None]; q=w/s; m=chain(q,[(.024,.120,-.030),(.045,.165,-.055),(.095,.225,-.075),(.120,.300,-.050),(.112,.355,-.015)],[.0115,.0095,.0085,.0065,.0022],.004); m=smin(m,chain(q,[(.040,.155,-.050),(.050,.185,.010),(.045,.215,.040)],[.0075,.0055,.0018],.003),.006); m=smin(m,chain(q,[(.108,.262,-.066),(.128,.300,-.110),(.126,.335,-.135)],[.0065,.0048,.0016],.003),.006); m=np.where((p[:,0]<0)&(p[:,1]>.27),np.maximum(m,p[:,1]-.272+.006*noise3(p*90)),m); f1=.0012*noise3(p*A([160,40,160])); a=np.linalg.norm(q-A([.026,.126,-.032]),axis=1); return (m+f1-.0035*np.exp(-(a/.010)**2))*.85
    def b(k):
        k.part('skull',f,(-.07,-.0,-.14),(.07,.15,.21),.0034,1500,DB,bump=boneb,focus=[((0,.07,.03),.07,3)]); k.part('ant',ant,(-.16,.10,-.17),(.16,.40,.07),.0036,900,lambda p,n,c:(mix(mix('#5a4128','#2f2014',.5+nz(p,20,3)),'#a08a62',step(.24,.38,p[:,1]+.04*nz(p,30))*.7)*(1-.4*np.clip(-c.cav,0,1))[:,None],.22),bump=lambda p:.0010*noise3(p*A([210,40,210])))
        m=Mesh()
        for sd in(-1,1):
            for i in range(6): m+=box('x',.008,.010,.0105,.002).move(sd*(.0195-.0007*i),.010,.022+i*.0125)
        k.mesh('teeth',m,lambda p,n,c:(mix('#a89770','#5b4528',.45+nz(p,60)+.6*(p[:,1]>.017)),.3))
    s=solid('deer_skull',b,.7,512,'bone'); P=s['P']@rx(math.radians(4)).T; s['P']=P-A([0,P[:,1].min()+.003,0]); s['N']=s['N']@rx(math.radians(4)).T; save('deer_skull',[s],'skull of a young deer with small antlers, one broken; nose to +z')
FURP=lambda s=0:(lambda p,n,k:(mix(mix('#6e4a2c','#432c1b',.5+1.2*nz(p,9,s)),'#a08a64',step(.1,.45,nz(p,5,s+3)+.8*n[:,0]*0))*(.75+.5*noise3(p*A([420,40,420])+s))[:,None],.07))
def haunch():
    """hind leg of a deer, hung by the foot from a rope. origin = top of the rope, 1.1 m"""
    y0=-.25; K=A([.0,y0-.27,-.035]); hk=A([.012,y0-.02,.0]); kn=A([.0,y0-.50,.045]); hp=A([.0,-1.075,-.02])
    shank=lambda p:chain(p,[hk+A([0,.045,.012]),hk,hk+A([-.004,-.05,-.015]),K+A([0,.05,.012]),K],[.0125,.0135,.0130,.0135,.020],.012)
    def meat(p):
        d=chain(p,[K+A([0,-.010,.004]),K+A([0,-.09,.018]),kn+A([0,-.02,-.012]),kn+A([0,-.12,-.035]),kn+A([0,-.20,-.045])],[.021,.034,.054,.074,.050],.035); d=smin(d,ell(p,kn+A([.0,-.11,-.080]),(.046,.105,.060)),.03); d=d+.007*noise3(p*A([16,5,16])+2)+.004*noise3(p*A([48,9,48])+1)
        for c_,r in ((kn+A([.070,-.19,.03]),(.045,.085,.060)),(kn+A([-.075,-.27,-.03]),(.050,.085,.07)),(kn+A([.03,-.30,.05]),(.06,.075,.055)),(kn+A([-.035,-.07,.070]),(.032,.060,.034))): d=smax(d,-(ell(p,c_,r)+.007*noise3(p*42)),.007)
        return d*.8
    fem=lb_(kn+A([0,-.05,-.01]),hp,.0125,[((0,0,0),.02)],[((.012,.0,.004),.021),((-.018,.02,0),.015)])
    toe=lambda p:np.minimum(chain(p,[hk+A([.006,.045,.012]),hk+A([.014,.085,.004]),hk+A([.012,.115,.002])],[.010,.011,.0045],.006),chain(p,[hk+A([-.006,.045,.012]),hk+A([-.012,.083,.010]),hk+A([-.012,.112,.012])],[.010,.011,.0045],.006))
    def b(k):
        k.part('meat',meat,(-.14,-1.10,-.21),(.14,-.48,.14),.0050,1300,MEAT(3),bump=meatb); k.part('femur',fem,(-.06,-1.13,-.09),(.06,-.77,.08),.0042,320,DB,bump=boneb)
        k.part('shank',lambda p:shank(p)-.0012*noise3(p*A([90,14,90])),(-.05,K[1]-.045,-.09),(.05,y0+.05,.05),.0042,420,lambda p,n,c:(lambda f,m,t:(mix(f[0],m[0],t),.07+.05*t))(FURP(2)(p,n,c),MEAT(3)(p,n,c),step(.05,-.03,p[:,1]-(K[1]+.075)+.03*noise3(p*40))),bump=lambda p:.0012*noise3(p*A([330,30,330])))
        k.part('hoof',toe,(-.05,y0+.0,-.03),(.05,y0+.12,.05),.0036,260,lambda p,n,c:(mix('#241c16','#4b3c2c',.4+nz(p,30)),.3))
        t=np.linspace(0,1,8); m=tube('x',np.stack([.006*np.sin(t*3),-t*(-y0+.0-.02),.003*np.sin(t*5)],1),.0085,7); a=np.linspace(0,2*np.pi*3.3,46); m+=tube('x',np.stack([hk[0]+.0215*np.cos(a),hk[1]+.012+(a/a[-1]-.5)*.040,hk[2]+.004+.0205*np.sin(a)],1),.0082,6); m+=sphere('x',.017,8,6).move(0,-.017,0).move(hk[0]+.004,hk[1]+.028,hk[2]+.026); m+=tube('x',spline([hk+A([.004,.02,.028]),hk+A([.022,-.01,.040]),hk+A([.026,-.07,.034]),hk+A([.02,-.115,.030])],8),np.linspace(.0072,.0062,8),6); k.mesh('rope',m,ropep,dens=.9)
    save('haunch',[solid('haunch',b,.9,1024,'meat')],'gnawed deer leg on a rope, hangs 1.1 m','top of the rope')
def lb_(a,b,r,h1,h2):
    from creatures.skeleton import lb; return lb(a,b,r,h1,h2)
def carcass():
    """rib cage and spine of a deer, dried meat on it. lies on its side on the floor, spine along x, belly to +z"""
    g=np.random.default_rng(4); n=11; xs=np.linspace(-.42,.40,24); sy=lambda x:.150+.020*np.sin(x*4+.5); sz=lambda x:-.150+.05*x**2*2; S=np.stack([xs,sy(xs),sz(xs)],1)
    rib=[]; ends=[]
    for i in range(n):
        x=-.30+i*.050; u=i/(n-1); w=np.interp(u,[0,.3,.7,1],[.080,.112,.125,.105]); dp=np.interp(u,[0,.3,.7,1],[.21,.27,.27,.19]); 
        for sd in (1,-1):
            t=np.linspace(0,1,9)*(1 if g.random()<.72 else g.uniform(.45,.8)); a=t*math.pi*.93; k=.93 if sd<0 else 1.; y=sy(x)+sd*w*np.sin(a)**.8*k-(.02 if sd>0 else 0)*t; z=sz(x)+dp*(1-np.cos(a))/2+.0; xx=x+.055*t+.03*t*t; V=np.stack([xx,np.maximum(y,.010),z],1); rib.append((V,sd,i)); 
    def shell(p):                                             # skin and dried meat between the ribs, with holes
        x=p[:,0]; i=np.clip((x+.30)/.5,0,1); w=np.interp(i,[0,.3,.7,1],[.080,.112,.125,.105]); dp=np.interp(i,[0,.3,.7,1],[.21,.27,.27,.19]); v=(p[:,1]-sy(x))/w; q=(p[:,2]-sz(x)-dp/2)/(dp/2); r=np.sqrt(np.abs(v)**2.2+q*q); d=(np.abs(r-.985)*.105-.0042); d=np.maximum(d,np.maximum(-.34-x,x-.27+.05*noise3(p*9))); d=np.maximum(d,q*.1-.052-.03*noise3(p*7+3)); ph=np.cos((x-.055*np.clip((q+1)/2,0,1)+.30)/.050*2*np.pi); d=d-.0016*ph; h=noise3(p*A([13,8,8])+5)+.45*noise3(p*31+1)+.13-.38*np.clip(v,-1,1); d=np.maximum(d,(q+.25+.55*noise3(p*A([12,3,3])+8))*.10); return np.maximum(d,(h-.02)*.035)*.75
    def spinem(p): d=chain(p,[tuple(q+A([0,.0,.0])) for q in S[::3]],[.022,.026,.027,.028,.028,.026,.024,.018],.02); d=smin(d,chain(p,[tuple(q+A([0,.034,.026])) for q in S[2:20:4]],[.014,.020,.021,.018,.010],.02),.02); return (d+.007*noise3(p*A([10,28,28]))+.004*noise3(p*50)+.012*np.clip(noise3(p*9+4),0,1))*.8
    def b(k):
        m=Mesh()
        for V,sd,i in rib: V=spline([tuple(v) for v in V],9); k_=np.linspace(0,1,9); m+=tube('x',V,np.interp(k_,[0,.1,.5,1],[.0065,.0075,.0068,.0050]),5,flat=.6)
        k.mesh('ribs',m,DB,bump=boneb,dens=1.)
        v=Mesh(); T=np.gradient(S,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
        for i in range(0,24): q=S[i]; t=T[i]; Z=unit(A([0,.12,-1.])); Y=np.cross(Z,t); r=.0165; v+=tube('x',[q-t*.013,q,q+t*.013],[r,r*.8,r],6)+tube('x',[q+Z*.010,q+Z*.034,q+Z*(.056-.0012*i)-t*.012],[.0065,.0055,.0045],4,flat=.5)
        k.mesh('spine',v,DB,bump=boneb); k.part('skin',shell,(-.36,.0,-.20),(.34,.30,.16),.0052,1500,MEAT(7),bump=meatb); k.part('smeat',spinem,(-.46,.06,-.22),(.44,.24,-.02),.0060,650,MEAT(8),bump=meatb)
    s=solid('carcass',b,1.0,1024,'meat'); s['P']=s['P']-A([.03,s['P'][:,1].min()+.006,.0]); save('carcass',[s],'deer rib cage and spine with dried meat, 1 m along x, belly to +z; turn it by 90 degrees about z to hang it by the spine')
ALL=[humans,deer_skull,haunch,carcass]
if __name__=='__main__':
    for f in ALL:
        if len(sys.argv)<2 or f.__name__ in sys.argv[1:]:
            t=time.time()
            try: f(); print('  ',f'{time.time()-t:.0f}s',flush=True)
            except Exception: import traceback; print('FAIL',f.__name__); traceback.print_exc(limit=4)
