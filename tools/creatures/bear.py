"""Coal, the old black bear of the canyon. About 270 kg, 1.9 m from nose to rump, 1.15 m at the shoulder; grey in the muzzle, the left ear torn long ago. Tolerant, until he is not."""
from creatures.quad import *
HS=1.13; HD=A([0,.905,.70])
def bear():
    c=Creature('bear','Coal','animals','surface',30,tex=2048,mass=270); c.radius=.62
    J=dict(hips=(0,.80,-.50),spine=(0,.86,-.22),chest=(0,.88,.10),neck=(0,.92,.42),head=(0,.905,.70),nose=(0,.830,.99),jaw=(0,.840,.770),chin=(0,.785,.950),ear=(.096,.985,.725),eartip=(.128,1.050,.720),eye=(.0530,.918,.862),
        sh=(.115,1.00,.30),uparm=(.170,.70,.50),forearm=(.185,.50,.30),hand=(.165,.135,.355),toe=(.165,.035,.50),thigh=(.140,.74,-.54),shin=(.190,.44,-.40),foot=(.160,.115,-.62),btoe=(.170,.035,-.38),tail=[(0,.88,-.74),(0,.80,-.84)],
        r=dict(hips=.24,spine=.26,chest=.27,neck=.18,head=.13,ear=.035,shoulder=.10,uparm=.105,forearm=.075,hand=.065,thigh=.135,shin=.080,foot=.060,tail=.035))
    for q_ in ('nose','jaw','chin','ear','eartip','eye'): J[q_]=tuple(HD+(A(J[q_])-HD)*HS)
    quad_bones(c,J,1.15); hd=HD
    def headf(p):
        a=(p-hd)/HS; q=sym(a); x=a[:,0]
        d=ell(a,(0,.022,.045),(.116,.108,.130)); d=smin(d,ell(q,(.070,-.022,.045),(.066,.076,.090)),.03)                      # skull, broad cheeks
        d=smin(d,chain(a,[(0,.030,.120),(0,.000,.185),(0,-.016,.250)],[.076,.061,.050],.02),.028); d=smin(d,chain(a,[(0,-.040,.165),(0,-.044,.245)],[.056,.043],.02),.02)     # muzzle, upper lips
        d=smin(d,chain(q,[(.030,.080,.110),(.064,.050,.142)],[.022,.016],.01),.02)                                       # brow
        d=smax(d,-ell(q,(.066,.012,.176),(.018,.015,.024)),.012)                                                          # eye socket
        d=smin(d,ell(a,(0,.004,.283),(.032,.024,.020)),.007)                                                              # nose pad
        d=smax(d,-chain(q,[(.012,.003,.306),(.024,.001,.292)],[.0068,.0052],.003),.003); d=smax(d,-cap(a,(0,-.008,.305),(0,-.045,.292),.0028),.004)
        j=chain(a,[(0,-.060,.050),(0,-.082,.150),(0,-.086,.228)],[.064,.037,.0235],.02); j=smin(j,chain(q,[(.068,-.052,.035),(.040,-.076,.140)],[.040,.022],.02),.02)
        d=smin(d,j,.004); d=smax(d,-mouth(a),.003); return d*HS
    def mouth(a): return smax(ell(a,(0,-.0655-.10*0,.215),(.080,.0042,.150)),.108-a[:,2],.006)
    EO=A([.094,.080,.022])
    def ear(p,m):
        a=((p-hd)/HS-EO*[m,1,1])@R3(-8,m*24,-m*24); b=ell(a,(0,.022,0),(.049,.052,.024)); d=smax(b,-ell(a,(0,.030,.026),(.036,.040,.026)),.006)
        if m>0: d=smax(d,-ell(a,(.034,.066,0),(.015,.026,.05)),.004); d=smax(d,-ell(a,(-.012,.080,0),(.009,.014,.05)),.004)  # torn
        return d*HS
    def leg(p,m):
        q=p*[m,1,1]; e=lambda *k:ell(q,*k)
        f=chain(q,[(.150,.80,.36),(.180,.66,.46),(.188,.52,.31)],[.155,.132,.102],.04); f=smin(f,ell(q,(.165,.66,.34),(.085,.17,.13)),.05); f=smin(f,chain(q,[(.188,.52,.30),(.184,.40,.315),(.170,.25,.335),(.165,.130,.355)],[.106,.102,.086,.070],.03),.04); f=smin(f,ell(q,(.190,.50,.235),(.050,.070,.050)),.03)
        w=ell(q,(.165,.070,.400),(.074,.060,.095)); w=smin(w,ell(q,(.165,.045,.345),(.058,.045,.055)),.03)
        for i in range(5): u=(i-2)*.0285; w=smin(w,ell(q,(.165+u,.036,.488-.16*abs(u)-.05*max(0,-u)),(.0185,.032,.036)),.008)
        f=smin(f,w,.03)
        b=chain(q,[(.120,.78,-.56),(.170,.60,-.48),(.192,.46,-.41)],[.200,.165,.105],.05); b=smin(b,ell(q,(.150,.62,-.62),(.105,.20,.13)),.06); b=smin(b,chain(q,[(.190,.46,-.41),(.180,.30,-.51),(.162,.135,-.61)],[.126,.102,.072],.03),.04)
        v=chain(q,[(.160,.066,-.645),(.166,.058,-.52),(.172,.058,-.44)],[.050,.052,.060],.03)
        for i in range(5): u=(i-2)*.0265; v=smin(v,ell(q,(.172+u,.034,-.375-.16*abs(u)),(.0170,.030,.034)),.008)
        return smax(np.minimum(f,smin(b,v,.03)),-p[:,1]+.001,.006)
    def body(p):
        t=ell(p,(0,.790,.170),(.262,.300,.400)); t=smin(t,ell(p,(0,.720,-.170),(.295,.315,.400)),.10); t=smin(t,ell(p,(0,.800,-.500),(.245,.262,.270)),.10); t=smin(t,ell(p,(0,.955,.250),(.150,.170,.260)),.10)
        t=smin(t,ell(p,(0,.900,-.13),(.190,.185,.42)),.10); t=smin(t,chain(p,[(0,.880,.360),(0,.885,.540),(0,.895,.680)],[.235,.185,.128],.05),.08); t=smin(t,ell(p,(0,.700,.450),(.170,.170,.130)),.08)
        t=smin(t,cap(p,(0,.86,-.72),(0,.79,-.83),.050,.030),.04)
        return t
    fl=flowfield(c,side=.60)
    def sdf(p):
        b=body(p); l=np.minimum(leg(p,1),leg(p,-1)); d=smin(b,l,.055); near=np.linalg.norm(p-(hd+A([0,0,.12])),axis=1)<.42; h=np.full(len(p),9.); 
        if near.any(): h[near]=smin(headf(p[near]),np.minimum(ear(p[near],1),ear(p[near],-1)),.012)
        d=smin(d,h,.050); sh=step(.98,.60,p[:,2])*step(.10,.45,p[:,1]); return d-.010*sh*noise3(p*[13,8,13])-.006*sh*noise3(p*[30,15,30]+4)
    c.jawdef=(hd+A([0,-.0655,.05])*HS,hd+A([0,-.0655,.13])*HS,.004,'head'); ey=A(J['eye'])
    def muz(p): a=(p-hd)/HS*[1,1,1.12]; return step(.125,.215,a[:,2]+.35*np.maximum(0,-a[:,1]-.03)-.25*np.maximum(0,a[:,1]))
    def colour(p,n):
        m=nz(p,3.2,3)+.4*nz(p,11,4); lo=mix('#090909','#100d0b',.5+m); hi=mix('#242222','#33291f',np.clip(.35+1.1*m+.5*step(.30,.05,p[:,1]),0,1)); hi=mix(hi,'#4a3c2e',.35*step(.95,1.10,p[:,1])*step(.75,.4,p[:,2])*step(-.05,.4,m))
        g=muz(p)*np.clip(.85+1.2*nz(p,30,6),0,1); eb=np.exp(-(np.linalg.norm(sym(p)-hd+A([.046,.054,.150])*HS,axis=1)/.020)**2); lo=mix(lo,'#54504b',np.maximum(g*.92,eb*.5)); hi=mix(hi,'#a39f97',np.maximum(g*.95,eb*.6)); chin=step(.80,.77,p[:,1])*step(.86,.95,p[:,2]); lo=mix(lo,'#6a625a',chin*.7); hi=mix(hi,'#b3aa9c',chin*.8)
        bl=np.exp(-((np.abs(p[:,0])-.35*np.clip(p[:,1]-.60,0,1))/.035)**2)*step(.60,.64,p[:,1])*step(.78,.72,p[:,1])*step(.46,.52,p[:,2])*(n[:,2]>0); lo=mix(lo,'#6e5f48',bl*.55); hi=mix(hi,'#a3916f',bl*.6); return lo,hi
    def skinbits(p,n,k,r,g):
        a=(p-hd)/HS; q=sym(a); r=np.clip(r,0,1); no=step(.004,-.004,ell(a,(0,.004,.290),(.037,.029,.024))); r=mix(r,mix('#17130f','#2e2823',.5+nz(p,90)),no); g=np.where(no>.5,.62+.2*nz(p,200),g)
        mo=ell(a,(0,-.0655,.215),(.084,.0075,.156)); lip=step(.0075,.001,np.abs(mo))*(a[:,2]>.10); r=mix(r,'#120d0c',lip*.9); g=np.where(lip>.5,.45,g); ins=(mo<.0008)&(a[:,2]>.10); r=mix(r,mix('#7a3a38','#3a1516',.5+nz(p,40)+.8*step(.22,.12,a[:,2])),ins*1.); g=np.where(ins,.6,g)
        e=np.linalg.norm(sym(p)-ey,axis=1); r=mix(r,'#0a0807',step(.030,.018,e)*.95); g=np.where(e<.020,.5,g); pad=step(-.55,-.8,n[:,1])*step(.03,.012,p[:,1]); r=mix(r,'#1d1815',pad)
        ie=0*e
        for m in (1,-1): v=((p-hd)/HS-EO*[m,1,1])@R3(-8,m*24,-m*24); ie=np.maximum(ie,step(.006,-.002,ell(v,(0,.030,.022),(.034,.038,.026))))
        r=mix(r,'#3a2c26',ie*.75); dirt=step(.20,.02,p[:,1])*(.5+nz(p,9,9)); r=mix(r,'#3a3024',np.clip(dirt,0,1)*.45); return np.clip(r,0,1),g
    P,B=fur_paint(c,fl,colour,f=250,h=.0020,gloss=.24,extra=skinbits,clump=24)
    bare=lambda p:np.clip(step(.150,.19,(p-hd)[:,2])*(p[:,2]>.8)+step(.16,.05,p[:,1]),0,1); bm=lambda p:B(p)*(1-.85*bare(p))
    c.part('body',sdf,(-.42,-.01,-.92),(.42,1.17,1.10),.0105,7600,P,bump=bm,focus=[(hd+A([0,0,.18]),.21,6.5),(hd+A([0,.07,.03]),.13,3)],p=3.2,dens=1.); c.parts[-1]['bonesx']=1
    # eyes, teeth, tongue, claws
    for s,m in (('l',1),('r',-1)): e=ey*[m,1,1]; c.eye(s,.0128,iris='#4a2a12',white='#1a100c',pupil='round',psize=.55,isize=1.05,look=(m*.62,.05,.78),pos=e-A([m*.0032,0,.0030]),veins=0.); c.parts[-1]['shade']=.2
    T,T2=Mesh(),Mesh(); tp=lambda p,n,k:(mix('#c9b98c','#6a5230',np.clip(.35+.8*nz(p,60)-.5*k.cav,0,1)),.5); at=lambda x,y,z:hd+A([x*.86,y+.0165+.004*(y<-.09),z-.040])*HS
    for m in (1,-1):
        T+=tube('x',[at(m*.026,-.062,.272),at(m*.027,-.080,.276),at(m*.026,-.100,.270)],[.0080,.0068,.0008],6); T2+=tube('x',[at(m*.022,-.108,.262),at(m*.024,-.088,.268),at(m*.025,-.066,.266)],[.0080,.0066,.0008],6)
        for i in range(3): T+=tube('x',[at(m*(.004+.0065*i),-.066,.290-.003*i),at(m*(.004+.0065*i),-.083,.291-.003*i)],[.0036,.0022],4); T2+=tube('x',[at(m*(.004+.0055*i),-.102,.278-.003*i),at(m*(.004+.0055*i),-.086,.280-.003*i)],[.0032,.0020],4)
        for i in range(4): z=.235-.026*i; T+=tube('x',[at(m*(.034+.003*i),-.062,z),at(m*(.034+.003*i),-.086-.002*i,z)],[.0095,.0030],5); T2+=tube('x',[at(m*(.030+.003*i),-.106,z),at(m*(.030+.003*i),-.084,z)],[.0090,.0030],5)
    c.mesh('teeth_up',T,tp,rigid='head',dens=1.3); c.mesh('teeth_low',T2,tp,rigid='jaw',dens=1.3); c.mesh('tongue',tube('x',[at(0,-.092,.110),at(0,-.090,.170),at(0,-.091,.230),at(0,-.095,.262)],[.022,.024,.021,.010],8,flat=.55),lambda p,n,k:(mix('#8a4a4a','#4a2024',.4+nz(p,50)),.6),rigid='jaw')
    cl=lambda p,n,k:(mix('#3a332b','#8a7d66',np.clip(.35+.9*nz(p,40),0,1)),.42); paw_claws(c,([(.165+(i-2)*.0285,.040,.512-.16*abs((i-2)*.0285)) for i in range(5)],.058,.0078),([(.172+(i-2)*.0265,.034,-.352-.16*abs((i-2)*.0265)) for i in range(5)],.036,.0068),cl)
    # fur
    def where(p,n):
        q=sym(p); d=p[:,1]; ruff=np.exp(-((p[:,2]-.52)/.16)**2)*(d>.55); belly=step(.60,.45,d)*step(.15,.25,d)*(np.abs(p[:,2])<.35)*(np.abs(p[:,0])<.24)*3.2; back=.9*step(.95,1.05,d)*(p[:,2]<.6); elbow=np.exp(-(np.linalg.norm(q-A([.19,.50,.22]),axis=1)/.12)**2)*2.2; rump=np.exp(-(np.linalg.norm(q-A([.14,.62,-.76]),axis=1)/.22)**2)*2.; cheek=np.exp(-(np.linalg.norm(q-hd+A([.115,-.03,.02]),axis=1)/.09)**2)*2.6; ears=0.
        w=.42+1.2*step(.55,.45,d)*step(.10,.2,d)*(np.abs(p[:,0])>.10)*(1-(np.abs(p[:,2])<.18))+1.5*ruff+belly+back+elbow+rump+cheek; return w*step(.92,.82,p[:,2])*step(.12,.20,d)*(np.linalg.norm(q-ey,axis=1)>.07)*(np.linalg.norm(q-hd+(EO+A([.012,.03,0]))*HS,axis=1)>.080)
    fur_cards(c,'body',sdf,fl,colour,1350,where,lambda p:np.interp(p[:,2],[-.9,.3,.55,.72,.85],[.095,.095,.115,.065,.030])*np.interp(p[:,1],[.1,.35,.5],[.42,.7,1.]),np.full(1350,.062),seed=3,lift=.20,curl=.28)
    bear_clips(c); return c
def bear_clips(c):
    st=dict(pose={'neck':(4,0,0),'head':(4,0,0),'jaw':(-3,0,0)}); B=lambda **k:qpose(st,**k); F=lambda **k:qpose(st,plant=False,**k)
    def ears(P,l,r): P.rot('ear_l',0,0,-l); P.rot('ear_r',0,0,r)
    def idle(P,t,u):
        w,b=wave(u),wave(u*2); base_(P,st); P.move('hips',.022*w,-.006*(1+b),0); P.rot('hips',0,0,1.2*w); P.rot('spine',.8*b,1.5*w,0); P.rot('chest',-1.4*b,1.5*w,0); P.rot('neck',2*b,4*wave(u,.2),0); P.rot('head',2*wave(u*2,.3),5*wave(u,.25),3*w); P.rot('jaw',1.2*max(0,b)); k=max(0,wave(u*2,.6))**14; ears(P,16*k,-6*k); P.rot('tail1',0,8*wave(u*3)); plant4(P)
    clip(c,'idle',5.,idle,True)
    def idle2(P,t,u):                                     # looks round slowly, shakes its head, chews
        base_(P,st); l=ease((t-.4)/.9)*(1-ease((t-2.2)/.8)); r=ease((t-2.4)/.8)*(1-ease((t-4.2)/.8)); sh=wave(t*4.2)*ease((t-4.9)/.2)*(1-ease((t-5.9)/.3)); ch=max(0,wave(t*1.7))*r; P.move('hips',.03*l-.03*r,-.008*(1+wave(u*3)),0); P.rot('spine',0,6*l-6*r,0); P.rot('chest',0,8*l-8*r+3*sh,3*sh); P.rot('neck',-8*l+4*r,22*l-20*r+8*sh,10*sh); P.rot('head',-4*l+6*r,18*l-16*r+10*sh,-4*l+4*r+20*sh); P.rot('jaw',9*ch,0,0); ears(P,14*l+16*sh,14*r-16*sh); plant4(P)
    clip(c,'idle2',6.5,idle2,True)
    ph=dict(leg_bl=0.,leg_fl=.76,leg_br=.5,leg_fr=.26)
    def wk(P,u):
        a=2*math.pi*u; P.move('hips',.022*math.sin(a),-.030-.012*math.cos(2*a+.6),0); P.rot('hips',1.2*math.sin(2*a),4.*math.cos(a),-3.2*math.sin(a)); P.rot('spine',0,-4*math.cos(a),1.5*math.sin(a)); P.rot('chest',-1.5*math.sin(2*a+1.),-4*math.cos(a),4*math.cos(a+.3)); P.rot('neck',4+3*math.sin(2*a+1.2),3*math.cos(a),-2*math.cos(a)); P.rot('head',2-3*math.sin(2*a+1.),2*math.cos(a),0)
        for s in 'lr': P.rot('shoulder_'+s,-13*math.cos(2*math.pi*(u+ph['leg_f'+s]-.30)+math.pi*.6+math.pi),0,0)
        P.rot('tail1',0,6*math.sin(a))
    quad_gait(c,'walk',1.35,ph,.80,.085,.66,st,wk)
    pr=dict(leg_br=0.,leg_bl=.88,leg_fr=.56,leg_fl=.44)
    def rn(P,u):
        a=2*math.pi*u; g=math.cos(a-.4); P.move('hips',0,-.075+.060*math.sin(a+.9),.05*math.sin(a)); P.rot('hips',9*math.sin(a+.2)+4*g,2*math.sin(a),0); P.rot('spine',-10*g-2,0,0); P.rot('chest',-7*g-4*math.sin(a+.2),0,2*math.sin(a)); P.rot('neck',8-9*math.sin(a+.2),0,0); P.rot('head',-4-2*math.sin(a),0,0); P.rot('jaw',9+4*math.sin(2*a)); ears(P,18,18)
        for s in 'lr': P.rot('shoulder_'+s,-20*math.cos(2*math.pi*(u+pr['leg_f'+s]-.2)),0,0)
    quad_gait(c,'run',.62,pr,1.25,.17,.34,st,rn,roll=40,froll=52)
    def eat(P,t,u):
        base_(P,st); a=u*2*math.pi; ch=max(0,wave(u*7)); tg=max(0,wave(u*2,.6))**6; P.move('hips',0,-.05,.04); P.rot('hips',5); P.rot('spine',6); P.rot('chest',15+1.5*wave(u*2),4*wave(u),0); P.rot('neck',34+2*wave(u*7)-6*tg,6*wave(u),0); P.rot('head',8-10*tg+3*ch,4*wave(u*2),10*wave(u)); P.rot('jaw',13*ch+4); ears(P,8*max(0,wave(u*3))**6,0); P.rot('shoulder_l',-8); P.rot('shoulder_r',6); plant4(P,dict(leg_fl=(.03,0,.10),leg_fr=(-.03,0,-.06)))
    clip(c,'eat',4.2,eat,True)
    def sniff(P,t,u):                                     # nose up, swinging, short breaths
        base_(P,st); k=ease(t/.8)*(1-ease((t-3.7)/.8)); n=wave(t*3.4)*k; P.move('hips',0,.0,-.03*k); P.rot('chest',-6*k,5*wave(u)*k,0); P.rot('neck',-20*k+1.5*n,16*wave(u*2)*k,0); P.rot('head',-12*k+2.5*n,10*wave(u*2,.05)*k,6*wave(u*2)*k); P.rot('jaw',2*k+1.5*n); ears(P,-6*k,-6*k); plant4(P)
    clip(c,'sniff',4.5,sniff,True)
    up=dict(hips=(-58,0,0),spine=(-8,0,0),chest=(-4,0,0),leg_bl_=(.05,0,.06),leg_br_=(-.05,0,.02)); UP=lambda **k:qpose(st,plant=False,**{**up,**k})
    paws=lambda f,o,b:dict(uparm_l=(f,0,o),uparm_r=(f,0,-o),forearm_l=(b,0,0),forearm_r=(b,0,0),hand_l=(34,0,0),hand_r=(34,0,0))
    keyed(c,'roar',4.2,[(0,B()),(.45,B(body=(0,-.12,-.10),hips=(-6,0,0),chest=(8,0,0),neck=(16,0,0),head=(-4,0,0),leg_bl_=(.05,0,.06,0),leg_br_=(-.05,0,.02,0))),(1.15,UP(body=(0,.06,.10),neck=(20,0,0),head=(20,0,0),**paws(24,10,-34)),'ease'),(1.45,UP(body=(0,.09,.10),neck=(34,0,0),head=(24,0,0),jaw=(8,0,0),**paws(30,8,-40))),(1.80,UP(body=(0,.10,.12),chest=(-9,0,0),neck=(30,0,0),head=(20,0,0),jaw=(34,0,0),**paws(2,30,-26)),'snap'),(2.75,UP(body=(0,.09,.12),chest=(-8,8,0),neck=(32,-10,0),head=(22,10,8),jaw=(36,0,0),**paws(6,28,-22))),(3.05,UP(body=(0,.07,.10),neck=(28,0,0),head=(18,0,0),jaw=(6,0,0),**paws(22,12,-34))),(3.65,B(body=(0,-.10,0),hips=(4,0,0),chest=(8,0,0),neck=(6,0,0),head=(-4,0,0),leg_bl_=(.05,0,.06),leg_br_=(-.05,0,.02)),'in'),(4.2,B())],events={'roar':1.75},over=lambda P,t,u:(P.rot('head',0,0,3*wave(t*9)),P.rot('jaw',2*wave(t*11))) if 1.8<t<2.75 else None)
    keyed(c,'atk1',1.15,[(0,B()),(.36,B(body=(-.05,-.05,-.12),hips=(-13,6,0),spine=(-8,12,0),chest=(-8,14,6),neck=(4,-14,0),head=(4,-14,0),jaw=(12,0,0),shoulder_l=(-10,0,10),leg_fl_=(.24,.62,.10,40),leg_fr_=(-.05,0,-.02))),(.44,B(body=(-.05,-.05,-.13),hips=(-14,7,0),spine=(-9,14,0),chest=(-9,16,6),neck=(4,-16,0),head=(4,-16,0),jaw=(18,0,0),shoulder_l=(-10,0,12),leg_fl_=(.30,.66,.06,44),leg_fr_=(-.05,0,-.02)),'lin'),(.58,B(body=(.06,-.06,.16),hips=(-2,-8,0),spine=(4,-14,0),chest=(6,-18,-6),neck=(-8,18,0),head=(-8,16,0),jaw=(28,0,0),shoulder_l=(-22,0,-8),leg_fl_=(-.24,.42,.46,10),leg_fr_=(-.05,0,-.02)),'snap'),(.72,B(body=(.06,-.09,.14),hips=(0,-9,0),spine=(6,-16,0),chest=(8,-20,-8),neck=(-6,20,0),head=(-8,18,0),jaw=(16,0,0),shoulder_l=(-10,0,-8),leg_fl_=(-.30,.10,.32,0),leg_fr_=(-.05,0,-.02)),'out'),(1.15,B())],events={'hit':.55})
    keyed(c,'atk2',1.0,[(0,B()),(.32,B(body=(0,-.10,-.16),hips=(2,0,0),chest=(6,0,0),neck=(-14,8,0),head=(6,6,0),jaw=(10,0,0))),(.38,B(body=(0,-.11,-.18),hips=(2,0,0),chest=(6,0,0),neck=(-18,8,0),head=(4,6,0),jaw=(26,0,0)),'lin'),(.50,B(body=(0,-.04,.22),hips=(-3,0,0),spine=(3,0,0),chest=(4,0,0),neck=(20,-4,0),head=(-16,0,0),jaw=(36,0,0),leg_fl_=(.02,0,.20),leg_fr_=(-.02,0,.12)),'snap'),(.56,B(body=(0,-.05,.23),hips=(-3,0,0),spine=(3,0,0),chest=(5,0,0),neck=(22,-6,0),head=(-10,0,6),jaw=(2,0,0),leg_fl_=(.02,0,.20),leg_fr_=(-.02,0,.12)),'lin'),(.70,B(body=(.02,-.06,.16),chest=(4,-6,0),neck=(14,-18,0),head=(-6,-12,-14),jaw=(4,0,0),leg_fl_=(.02,0,.20),leg_fr_=(-.02,0,.12))),(1.0,B())],events={'hit':.51})
    quad_react(c,st); clip(c,'hit',.55,lambda P,t,u:None); h=next(k for k in c.clips if k['name']=='hit_l'); c.clips[-1].update(fr=h['fr'],n=h['n'])
    side=F(body=(.10,-.52,0),hips=(0,0,92),spine=(4,0,0),chest=(4,0,-4),neck=(10,0,-4),head=(4,0,-6),jaw=(14,0,0),shoulder_l=(0,0,-10),uparm_l=(-14,0,-14),forearm_l=(-10,0,0),uparm_r=(12,0,-4),forearm_r=(-26,0,0),hand_l=(40,0,0),hand_r=(40,0,0),thigh_l=(10,0,-20),shin_l=(-14,0,0),foot_l=(30,0,0),thigh_r=(-20,0,-4),shin_r=(14,0,0),foot_r=(34,0,0),ear_l=(0,0,-20))
    keyed(c,'die',2.3,[(0,B()),(.22,B(body=(.03,-.05,-.08),chest=(-4,0,0),neck=(-22,14,0),head=(-16,10,8),jaw=(34,0,0)),'snap'),(.60,B(body=(-.05,-.14,0),hips=(3,-4,-5),chest=(10,-4,0),neck=(18,-14,0),head=(12,-10,-8),jaw=(22,0,0),leg_fr_=(0,0,-.14),leg_fl_=(.05,0,.08))),(1.02,F(body=(.02,-.34,.04),hips=(8,0,20),spine=(4,0,6),chest=(4,0,6),neck=(16,10,0),head=(10,8,0),jaw=(16,0,0),uparm_l=(-30,0,14),forearm_l=(-60,0,0),uparm_r=(-22,0,0),forearm_r=(-70,0,0),hand_l=(60,0,0),hand_r=(60,0,0),thigh_l=(-20,0,10),shin_l=(40,0,0),thigh_r=(-30,0,0),shin_r=(50,0,0)),'in'),(1.42,F(body=(.10,-.50,0),hips=(2,0,86),spine=(4,0,2),chest=(2,0,0),neck=(4,0,8),head=(0,0,6),jaw=(18,0,0),uparm_l=(-22,0,14),forearm_l=(-26,0,0),uparm_r=(4,0,0),forearm_r=(-40,0,0),hand_l=(40,0,0),hand_r=(40,0,0),thigh_l=(0,0,12),shin_l=(6,0,0),thigh_r=(-20,0,0),shin_r=(24,0,0)),'in'),(1.60,F(body=(.10,-.50,0),hips=(0,0,96),spine=(4,0,0),chest=(4,0,-6),neck=(12,0,-10),head=(6,0,-8),jaw=(16,0,0),uparm_l=(-18,0,-2),forearm_l=(-14,0,0),uparm_r=(10,0,-6),forearm_r=(-30,0,0),hand_l=(40,0,0),hand_r=(40,0,0),thigh_l=(6,0,-8),shin_l=(-10,0,0),thigh_r=(-20,0,-4),shin_r=(16,0,0),foot_l=(30,0,0),foot_r=(34,0,0)),'out'),(1.9,side),(2.3,side)])
    def sleep(P,t,u):                                     # on the belly, chin on the paws, slow breath, a foot kicks in a dream
        base_(P,st); b=wave(u*2); k=max(0,wave(t*3.1))*ease((t-6.)/.3)*(1-ease((t-7.2)/.3)); P.move('hips',0,-.46,0); P.rot('hips',4,0,6); P.rot('spine',2+1.*b,-8,0); P.rot('chest',4-1.6*b,-12,0); P.rot('neck',20+.8*b,-24,0); P.rot('head',-14,-16,-10); P.rot('jaw',1); ears(P,14*k,0)
        P.foot('leg_fl',-.04,.02,.34,0); P.foot('leg_fr',-.10,.02,.24,0); P.foot('leg_bl',.10,.015,.30+.05*k,0); P.foot('leg_br',-.12,.015,.26,0)
    clip(c,'sleep',8.,sleep,True)
    c._lay=[('die',1.05,1),('sleep',0.,1)]
ALL=[bear]
