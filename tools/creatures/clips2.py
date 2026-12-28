"""Clips for everyone on two legs. Key poses are blended joint by joint, so falls, landings and getting up work. Bodies are laid on the floor after the build (see settle)."""
from creatures.anim import *
from creatures.anim import skin as _skin
from scipy.spatial.transform import Rotation as _R
FPS=30
def copy_pose(P): Q=Pose(P.c); Q.R=dict(P.R); Q.T=dict(P.T); return Q
def blend(P,a,b,k):
    """P becomes the pose between a and b"""
    if k<=0 or k>=1: s=a if k<=0 else b; P.R=dict(s.R); P.T=dict(s.T); return P
    for n in set(a.R)|set(b.R): Ra,Rb=a.R.get(n,I3),b.R.get(n,I3); P.R[n]=Ra@_R.from_rotvec(_R.from_matrix(Ra.T@Rb).as_rotvec()*k).as_matrix()
    for n in set(a.T)|set(b.T): P.T[n]=a.T.get(n,np.zeros(3))*(1-k)+b.T.get(n,np.zeros(3))*k
    return P
EASE={'ease':ease,'snap':snap,'lin':lin,'in':lambda t:min(1,max(0,t))**2,'out':lambda t:1-(1-min(1,max(0,t)))**2,'fall':lambda t:min(1,max(0,t))**1.7}
def keyed(c,name,dur,keys,loop=False,speed=0.,events=None,over=None):
    """keys=[(time, fn(P) that makes a whole pose, easing into it)]. over(P,t,u): small movement on top"""
    ps=[]
    for k in keys: q=Pose(c); k[1](q); ps.append(q)
    def f(P,t,u):
        i=0
        while i<len(keys)-2 and t>keys[i+1][0]: i+=1
        a,b=keys[i],keys[i+1]; blend(P,ps[i],ps[i+1],EASE[b[2] if len(b)>2 else 'ease']((t-a[0])/max(1e-6,b[0]-a[0])))
        if over: over(P,t,u)
    return clip(c,name,dur,f,loop,speed,FPS,events)
def pose(st,plant=True,**k):
    """whole pose: stance of the style + extra turns. keys as in seq(), with hips_ = hips@ , leg_l_ = foot target (dx,dy,dz,pitch), arm_r_ = hand target"""
    def f(P):
        stand(P,st); late=[]; aim=None
        for b,v in k.items():
            if b=='hips_': P.move('hips',*(A(v,float)*P.c.H))
            elif b=='aim_r': aim=v
            elif b.startswith('hand_') and b.endswith('_'): late.append((b[:-1],v))
            elif b.startswith(('leg_','arm_')) and b.endswith('_'): late.append((b[:-1],v))
            else: P.rot(b,*v)
        L=dict(late)
        if plant:
            for l in ('leg_l','leg_r'): L.setdefault(l,(0,0,0))
        for l,v in L.items():
            if l.startswith('hand'): m=1 if l[-1]=='l' else -1; P.ik('arm_'+l[-1],A(v[:3],float)*P.c.H,pole=(m,-.35,.1),keep=False); continue      # hand on an absolute spot (in body heights)
            v=(A(v[:3],float)*P.c.H).tolist()+list(v[3:])
            if l.startswith('leg'): P.foot(l,*v)
            else: up,lo,en=P.c.limbs[l]; P.ik(l,P.c.h(en)+v[:3],keep=False)
        if aim is not None: point_weapon(P,aim)
    return f
def point_weapon(P,d,sd='r'):
    """turns the hand so that the blade points along d"""
    c=P.c; ax=c._grips[sd][1]; ax=ax if ax[2]>0 else -ax; W=P.world('hand_'+sd)[0]; Rf=P.world('forearm_'+sd)[0]; a,d=W@ax,unit(d); v=np.cross(a,d); s=np.linalg.norm(v); an=math.atan2(s,a@d); P.R['hand_'+sd]=Rf.T@(_R.from_rotvec(v/(s+1e-9)*an).as_matrix() if s>1e-6 else I3)@W
def settle(c,name,start=0.,parts=None,lift=0.,every=False):
    """after build(): lifts the hips so that nothing sinks into the floor; from time `start` on the body also rests on it"""
    k=next(q for q in c.clips if q['name']==name); skip=[c.bi[b] for b in ('hand_l','hand_r','forearm_l','forearm_r','uparm_l','uparm_r') if b in c.bi]; use=np.where(np.isin(c.IX[:,0],[c.bi[b] for b in ('hips','spine','chest','neck','head') if b in c.bi]))[0] if every=='trunk' else np.where(~np.isin(c.IX[:,0],[] if every else skip))[0] if parts is None else parts; use=use[::max(1,len(use)//2500)]; P,W,IX=c.P[use],c.W[use],c.IX[use]; off=[]
    for i,p in enumerate(k['fr']):
        w=[p.world(b['n']) for b in c.bones]; Rm=A([x[0] for x in w]); Tm=A([x[1]-x[0]@b['h'] for x,b in zip(w,c.bones)]); y=np.einsum('nk,nkj,nj->n',W,Rm[IX][:,:,1,:],P)+np.einsum('nk,nk->n',W,Tm[IX][:,:,1]); lo=y.min()-lift; t=i/(k['n']-1)*k['dur']; off.append(-lo if t>=start else max(0,-lo-.006*c.H))
    off=A(off); s=off.copy()
    for i in range(1,len(s)-1): s[i]=max(off[i],(off[i-1]+off[i]+off[i+1])/3) if k['n']>4 else off[i]
    root=c.bones[0]['n']
    for p,o in zip(k['fr'],s): p.T[root]=p.T.get(root,np.zeros(3))+A([0,o,0])
def people_clips(c,st,**o):
    """idle walk run hit_l hit_r stagger block fall_back getup die_back die_fwd flee talk; attacks and idle2 come from the creature. o: crouch, walk etc. go in st"""
    biped_clips(c,**st); H=c.H; g=o.get; J='jaw' in c.bi
    for k in list(c.clips):                                   # the standard ones again at 30 pictures a second
        pass
    B=lambda **k:pose(st,**k); h_=g('hunch',0); nf_=g('neckf',0); st0=dict(arm=(0,16,8)); s0={k:v for k,v in st.items() if k not in('pose','arm_l','arm_r','arm')}; s0.update(arm=(0,16,8)); flat=lambda k,a:{**k,'spine':tuple(A(k.get('spine',(0,0,0)))-[a*h_*.55,0,0]),'chest':tuple(A(k.get('chest',(0,0,0)))-[a*h_*.45,0,0]),'neck':(-a*nf_*.7,0,0),'head':tuple(A(k.get('head',(0,0,0)))+[a*(h_+nf_*.7)*.8,0,0])}
    F=lambda lie=1.,**k:pose(s0,plant=False,**flat(k,lie)); jw=(lambda a:{'jaw':(a,0,0)}) if J else (lambda a:{})
    back=F(hips_=(0,-.42,-.02),hips=(-90,4,0),spine=(-4,0,6),chest=(4,0,0),head=(-6,26,0),hand_l_=(.40,.035,-.42),hand_r_=(-.40,.045,-.16),aim_r=(-.3,.03,.9),thigh_l=(-26,0,14),shin_l=(44,0,0),thigh_r=(-8,0,-12),shin_r=(16,0,0),foot_l=(16,0,0),foot_r=(20,0,0),**jw(8)); c._back=back
    air=F(lie=.3,hips_=(0,-.12,-.03),hips=(-46,0,0),spine=(24,4,0),chest=(12,0,0),head=(26,0,0),uparm_l=(-74,0,34),uparm_r=(-70,0,-36),forearm_l=(-20,0,0),forearm_r=(-20,0,0),thigh_l=(-50,0,8),shin_l=(30,0,0),thigh_r=(-30,0,-8),shin_r=(36,0,0),**jw(24))
    land=F(hips_=(0,-.42,-.02),hips=(-94,2,0),spine=(-8,0,0),chest=(-4,0,0),head=(-20,8,0),uparm_l=(-30,0,66),uparm_r=(-30,0,-70),forearm_l=(-6,0,0),forearm_r=(-6,0,0),thigh_l=(-62,0,12),shin_l=(50,0,0),thigh_r=(-44,0,-12),shin_r=(30,0,0),**jw(26))
    bounce=F(hips_=(0,-.39,-.02),hips=(-88,3,0),spine=(6,0,3),chest=(8,0,0),head=(18,16,0),uparm_l=(-34,0,52),uparm_r=(-30,0,-58),forearm_l=(-34,0,0),forearm_r=(-30,0,0),thigh_l=(-36,0,14),shin_l=(52,0,0),thigh_r=(-16,0,-12),shin_r=(24,0,0),**jw(18))
    keyed(c,'fall_back',1.15,[(0,B()),(.10,B(hips_=(0,-.03,-.06),hips=(-6,0,0),spine=(30,0,0),chest=(16,0,0),head=(22,0,0),uparm_l=(-52,0,16),uparm_r=(-52,0,-16),forearm_l=(-24,0,0),forearm_r=(-24,0,0),**jw(22)),'snap'),(.30,air,'lin'),(.50,land,'in'),(.66,bounce,'out'),(.84,back,'in'),(1.15,back)])
    c._lay=[('fall_back',.48),('getup',9.),('die_back',.62),('die_fwd',.72)]
    sit=F(lie=.3,hips_=(0,-.40,-.10),hips=(-34,6,0),spine=(26,10,4),chest=(12,6,0),head=(10,-14,0),uparm_l=(34,0,30),uparm_r=(-20,0,-20),forearm_l=(-10,0,0),forearm_r=(-40,0,0),thigh_l=(-64,0,16),shin_l=(82,0,0),thigh_r=(-58,0,-14),shin_r=(74,0,0),foot_l=(-10,0,0),foot_r=(-10,0,0))
    squat=B(hips_=(-.02,-.25,-.06),hips=(34,0,0),spine=(26,-8,0),chest=(10,0,0),head=(-36,6,0),uparm_l=(-30,0,10),uparm_r=(-10,0,-20),forearm_l=(-10,0,0),leg_l_=(0,0,.05),leg_r_=(0,0,-.10,24))
    keyed(c,'getup',g('getup',1.6),[(0,back),(.12,back),(.55,sit,'ease'),(.95,squat,'ease'),(g('getup',1.6),B(),'ease')])
    d1=B(hips_=(.01,-.06,-.04),hips=(-6,0,0),spine=(-14,10,6),chest=(-6,0,0),head=(-22,14,0),uparm_l=(-24,0,34),uparm_r=(-20,0,-30),forearm_l=(-30,0,0),forearm_r=(-20,0,0),leg_l_=(0,0,-.04),**jw(26)); d2=F(lie=.3,hips_=(0,-.26,-.06),hips=(-44,8,4),spine=(6,6,6),head=(-10,20,0),uparm_l=(-46,0,40),uparm_r=(-40,0,-44),forearm_l=(-20,0,0),forearm_r=(-20,0,0),thigh_l=(-54,0,10),shin_l=(84,0,0),thigh_r=(-36,0,-10),shin_r=(64,0,0),**jw(20))
    dead=F(hips_=(0,-.42,-.02),hips=(-90,10,0),spine=(-2,6,10),chest=(2,6,0),head=(-2,42,8),hand_l_=(.36,.035,-.50),hand_r_=(-.36,.045,-.08),aim_r=(-.5,.03,.8),thigh_l=(-34,0,22),shin_l=(62,0,0),thigh_r=(-4,0,-10),shin_r=(8,0,0),foot_l=(22,0,0),foot_r=(28,0,0),**jw(16)); dland=F(hips_=(0,-.42,-.02),hips=(-93,8,0),spine=(-6,4,8),head=(-16,30,4),uparm_l=(-20,0,60),uparm_r=(-12,0,-44),forearm_l=(-20,0,0),forearm_r=(-20,0,0),thigh_l=(-46,0,18),shin_l=(66,0,0),thigh_r=(-18,0,-10),shin_r=(26,0,0),**jw(22))
    keyed(c,'die_back',1.5,[(0,B()),(.16,d1,'snap'),(.48,d2,'in'),(.72,dland,'in'),(1.0,dead,'out'),(1.5,dead)])
    k1=B(hips_=(0,-.10,.02),spine=(28,-10,0),chest=(12,0,0),head=(18,-10,0),uparm_l=(-46,0,-14),uparm_r=(-18,0,-10),forearm_l=(-70,0,0),leg_r_=(0,0,-.03),**jw(18)); kn=F(lie=.3,hips_=(0,-.27,.02),hips=(8,-4,0),spine=(18,-8,-4),chest=(8,0,0),head=(26,-12,0),uparm_l=(-20,0,4),uparm_r=(-6,0,-12),forearm_l=(-50,0,0),forearm_r=(-14,0,0),thigh_l=(-14,0,8),shin_l=(100,0,0),thigh_r=(-6,0,-8),shin_r=(92,0,0),foot_l=(20,0,0),foot_r=(20,0,0),**jw(14))
    fd=F(hips_=(0,-.42,.06),hips=(84,-8,0),spine=(-4,0,-6),chest=(-6,0,0),head=(-14,-54,-6),hand_l_=(.30,.04,.56),hand_r_=(-.34,.05,.16),aim_r=(-.5,.02,.8),thigh_l=(-16,0,14),shin_l=(20,0,0),thigh_r=(0,0,-10),shin_r=(2,0,0),foot_l=(56,0,0),foot_r=(62,0,0),**jw(12)); fl=F(hips_=(0,-.40,.05),hips=(78,-6,0),spine=(4,0,-4),chest=(0,0,0),head=(-26,-40,-4),hand_l_=(.28,.10,.50),hand_r_=(-.33,.10,.22),thigh_l=(-16,0,12),shin_l=(46,0,0),thigh_r=(0,0,-10),shin_r=(24,0,0),foot_l=(30,0,0),foot_r=(30,0,0))
    keyed(c,'die_fwd',1.6,[(0,B()),(.18,k1,'snap'),(.52,kn,'in'),(.66,kn,'out'),(.95,fl,'in'),(1.12,fd,'out'),(1.6,fd)])
    # flight: the run again, but thrown forward, arms wild, looking back
    run=next(k for k in c.clips if k['name']=='run'); s2=dict(st); s2['pose']={**st.get('pose',{})}
    fr=[]; n=len(run['fr'])
    for r in (0,1,2):
        for i in range(n-1): fr.append((r*(n-1)+i,run['fr'][i]))
    fr.append((3*(n-1),run['fr'][-1])); L=len(fr)-1; out=[]
    for i,p in fr:
        q=copy_pose(p); u=i/L; w=wave(u*3); q.rot('spine',10,0,0); q.rot('uparm_l',-46+30*w,0,34); q.rot('uparm_r',-46-30*w,0,-34); q.rot('forearm_l',-30,0,0); q.rot('forearm_r',-30,0,0); lk=ease((u-.30)/.12)*(1-ease((u-.62)/.12)); q.rot('chest',0,22*lk,0); q.rot('head',-14+4*wave(u*6),44*lk,0)
        if J: q.rot('jaw',10+8*max(0,wave(u*4)),0,0)
        out.append(q)
    c.clips.append(dict(name='flee',dur=run['dur']*3*.86,loop=True,speed=run['speed']/.86,n=len(out),fr=out,ev={'step':0.}))
    bl=B(hips_=(0,-.045,-.03),spine=(6,-12,0),chest=(2,-6,0),head=(-4,16,0),hand_r_=g('guard',(-.12,.60,.29)),aim_r=g('guardaim',(.80,.55,.12)),hand_l_=g('guard2',(.13,.52,.22)),leg_r_=(0,0,-.08),leg_l_=(0,0,.05)); keyed(c,'block',.45,[(0,B()),(.16,bl,'snap'),(.45,bl)])
    def talk(P,t,u):
        a=.5-.5*math.cos(2*math.pi*u); b=max(0,wave(u*2)); d=max(0,wave(u*2,.5)); m=max(0,wave(u*13)*.6+wave(u*9,.2)*.6)*(.35+.65*max(0,wave(u*3,.1)>-.5)); stand(P,st); P.rot('spine',4*b,8*wave(u),2*wave(u*2)); P.rot('chest',2*d,5*wave(u,.1),0); P.rot('head',5*wave(u*3)-3,10*wave(u*2,.2),7*wave(u*2)); 
        if J: P.rot('jaw',13*m,0,0)
        P.rot('uparm_l',-34*b-12*d,0,12*b); P.rot('forearm_l',-52*b-24*d+8*wave(u*6)*b,0,0); P.rot('hand_l',0,0,24*wave(u*4)*b); P.rot('uparm_r',-10*d,0,-6*d); P.rot('forearm_r',-18*d,0,0); P.move('hips',.012*H*wave(u),-.006*H*(1+wave(u*2)),0); P.foot('leg_l'); P.foot('leg_r')
    clip(c,'talk',4.4,talk,True,fps=FPS)
def swing_clips(c,st,reach=.10,T1=1.0,T2=1.15,jaw=22):
    """two sword attacks for the right hand: a falling cut from the shoulder and a flat back-and-forth slash or a thrust. hit = when it lands"""
    B=lambda **k:pose(st,**k); J='jaw' in c.bi; jw=(lambda a:{'jaw':(a,0,0)}) if J else (lambda a:{}); r=reach
    keyed(c,'atk1',T1,[(0,B()),(.36*T1,B(hips_=(-.015,-.01,-.05),hips=(0,-10,0),spine=(-12,-22,-4),chest=(-4,-12,0),head=(4,26,0),uparm_r=(-128,0,-26),forearm_r=(-58,0,0),hand_r=(-14,0,0),uparm_l=(-34,0,8),forearm_l=(-34,0,0),leg_l_=(0,.04,.02,-8),leg_r_=(0,0,-.05),**jw(jaw*.4)),'ease'),(.42*T1,B(hips_=(-.015,-.01,-.055),hips=(0,-11,0),spine=(-14,-24,-4),chest=(-4,-13,0),head=(4,28,0),uparm_r=(-132,0,-26),forearm_r=(-62,0,0),hand_r=(-16,0,0),uparm_l=(-34,0,8),forearm_l=(-34,0,0),leg_l_=(0,.035,.04,-8),leg_r_=(0,0,-.05),**jw(jaw*.6)),'lin'),
        (.54*T1,B(hips_=(.01,-.07,r*.9),hips=(4,12,0),spine=(22,18,2),chest=(8,12,0),head=(-20,-22,0),uparm_r=(-40,0,12),forearm_r=(-10,0,0),hand_r=(26,0,0),uparm_l=(16,0,14),forearm_l=(-26,0,0),leg_l_=(0,0,r*1.8),leg_r_=(0,0,-.05,18),**jw(jaw)),'snap'),(.68*T1,B(hips_=(.01,-.075,r*.85),hips=(4,14,0),spine=(26,24,2),chest=(8,14,0),head=(-22,-26,0),uparm_r=(-14,0,26),forearm_r=(-10,0,0),hand_r=(30,0,0),uparm_l=(18,0,14),forearm_l=(-26,0,0),leg_l_=(0,0,r*1.8),leg_r_=(0,0,-.05,18),**jw(jaw*.5)),'out'),(T1,B(),'ease')],events={'hit':round(.50*T1,3)})
    keyed(c,'atk2',T2,[(0,B()),(.36*T2,B(hips_=(0,-.05,-.04),hips=(0,14,0),spine=(6,34,0),chest=(0,16,0),head=(-6,-40,0),uparm_r=(-62,0,44),forearm_r=(-54,0,0),hand_r=(0,0,20),uparm_l=(10,0,20),forearm_l=(-30,0,0),leg_r_=(0,.03,.02),leg_l_=(0,0,-.03),**jw(jaw*.3)),'ease'),(.42*T2,B(hips_=(0,-.055,-.045),hips=(0,16,0),spine=(6,37,0),chest=(0,18,0),head=(-6,-44,0),uparm_r=(-62,0,48),forearm_r=(-56,0,0),hand_r=(0,0,20),uparm_l=(10,0,20),forearm_l=(-30,0,0),leg_r_=(0,.03,.04),leg_l_=(0,0,-.03),**jw(jaw*.4)),'lin'),
        (.56*T2,B(hips_=(-.01,-.06,r*.7),hips=(0,-14,0),spine=(14,-26,0),chest=(4,-16,0),head=(-14,34,0),uparm_r=(-66,0,-40),forearm_r=(-6,0,0),hand_r=(10,0,-10),uparm_l=(20,0,26),forearm_l=(-30,0,0),leg_r_=(0,0,r*1.6),leg_l_=(0,0,-.05,14),**jw(jaw)),'snap'),(.72*T2,B(hips_=(-.01,-.06,r*.7),hips=(0,-18,0),spine=(14,-34,0),chest=(4,-20,0),head=(-14,42,0),uparm_r=(-46,0,-62),forearm_r=(-10,0,0),hand_r=(10,0,-10),uparm_l=(24,0,28),forearm_l=(-30,0,0),leg_r_=(0,0,r*1.6),leg_l_=(0,0,-.05,14),**jw(jaw*.4)),'out'),(T2,B(),'ease')],events={'hit':round(.51*T2,3)})
def finish(c):
    """call after build(), before export: lays fallen bodies on the floor"""
    for q in getattr(c,'_lay',[]): settle(c,*q[:2],every=q[2] if len(q)>2 else False)
