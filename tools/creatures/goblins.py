"""Goblins of the gatehouse. Rulebook facts: small, ugly, chalky to livid skin, eyes red and shining in the dark; survivors of a massacre, poor, ragged, armed with what they found."""
from creatures.anim import *
from creatures.human import _region,_lap,base
from creatures.gear import *
from creatures.clips2 import *
from creatures.clips2 import _R
LR=lambda n,v:{n.replace('#',q):v for q in 'lr'}
EX='expression/units/caucasian/'
@lru_cache(1)
def earness():
    """0..1 how far each vertex of the ear stands off the skull, and the skull point below it"""
    from creatures.human import harmonic; b=base(); V=b['V']*.1; L,dg=_lap(b['f_body'],len(V)); m=_region('ears')&(dg[:,0]>1); Y=harmonic(V,m,L,dg); d=np.linalg.norm(V-Y,axis=1)*m; return d/d.max(),Y
def gob_shape(ear=.19,eard=(.92,.30,-.46),earw=1.0,nose=.030,nosed=(0,-.62,1.),noser=.020,droop=.0,thin=.35):
    """long ears and nose pulled out of the human head: one skin. ear, nose in metres (at 1.75 m size, before the head scale)"""
    def f(X,V0,k,N):
        X=X.copy(); t,Y=earness(); t=np.clip((t-.22)/.78,0,1)*step(.072,.050,V0[:,2]); sd=np.sign(V0[:,0]); up=np.clip((V0[:,1]-.690)/.070,0,1.1); s=np.clip(t*(.25+.85*up),0,1)*(t>0); d=unit(eard); d=np.stack([d[0]*sd,np.full(len(X),d[1]),np.full(len(X),d[2])],1)
        X+=d*(ear*k*s**1.35)[:,None]; X[:,1]-=droop*ear*k*s**3; X[:,1]+=(earw-1)*k*(V0[:,1]-.72)*np.clip(t*1.5,0,1)*(1-s); s=s/s.max(); hi=s>.45
        for q in (1,-1):                              # the end narrows to a point
            j=hi&(sd==q); o=np.average(X[j],axis=0,weights=s[j]**6); ax_=d[j]; v=X[j]-o; al=(v*ax_).sum(1)[:,None]*ax_; X[j]=o+al+(v-al)*(1-.88*((s[j]-.45)/.55)**1.3)[:,None]
        c=A([0,.7020,.1660]); r=np.linalg.norm((V0-c)/[1.,1.05,1.15],axis=1); w=np.exp(-(r/noser)**2)*(V0[:,1]>.68)*(V0[:,2]>.11); X+=w[:,None]*unit(nosed)*nose*k; X[:,0]*=1-thin*w
        return X
    return f
def gob_skin(c,base_='#666a60',warm='#7a4238',cold='#4d5862',dark='#26231f',pale='#8f8f80',seed=0,liv=.8,extra=None):
    """chalky livid hide: chalk on the ridges, cold bruised grey in the flats, sore red at nose, ears, eyelids, knuckles and knees, dirt in every wrinkle"""
    def paint(p,n,k):
        q=p/c.H*1.24; pt=c.pts; l=lum(cv2_blur(k.skin)); l=np.clip(l/(l.mean()+1e-6),.72,1.25); f=k.form; r=np.tile(col(base_),(len(p),1))
        a,b,d=nz(q,5,seed),nz(q,14,seed+2),nz(q,38,seed+6); r=mix(r,cold,step(-.20,.50,a+.5*b)*.75*liv); r=mix(r,warm,step(.02,.5,nz(q,7,seed+5)+.35*b)*.38); r=mix(r,pale,step(.0,.55,nz(q,8,seed+13)+.6*np.clip(f[:,1],-.5,1)+.25*d)*.55)
        near=lambda x,R:np.exp(-(np.linalg.norm(p-x,axis=1)/(R*c.H/1.24))**2); hot=near(pt['nose'],.040)*.75+.55*sum(near(c.h(b_+s_),.045) for b_ in('forearm_','shin_') for s_ in 'lr')+.6*sum(near(np.mean(pt['knuckles_'+s_],0),.035) for s_ in 'lr')+.55*sum(near(x[0],.022) for s_ in 'lr' for x in pt['tips_'+s_])
        W=c._earw(p); hot=hot+.75*W; r=mix(r,mix(warm,'#8a2f28',.35),np.clip(hot*(.75+.6*b),0,.8)); eye=sum(near(pt['eye_'+s_]+[0,.0,.006],.036) for s_ in 'lr'); r=mix(r,mix('#4a2030','#2a1a24',.5+b),np.clip(eye*1.15,0,.82)); r=mix(r,'#5a2a2a',near(pt['mouth'],.024)*.6*(n[:,2]>.1))
        fo=np.clip(-k.cav*.7-.55*f[:,1]-.25*f[:,0],0,1); r=mix(r,mix(warm,dark,.7),fo*.80); r=r*(1+.20*np.clip(f[:,1],0,1)+.10*np.clip(f[:,2],0,1))[:,None]
        v=1-np.abs(nz(q*[1,.6,1],15,seed+9,3))*12; r=mix(r,'#343a55',np.clip(v,0,1)*step(-.15,.35,nz(q,6,seed+4))*.42)
        f1,_,i=worley(q*95); sp=(i>.80)*step(.42,.18,f1); r=mix(r,np.where((i>.90)[:,None],col('#4a2a26'),col('#8f8a76')),sp*.6); r=r*(.72+.30*l)[:,None]*(1+.10*d)[:,None]
        dirt=step(.02,.50,nz(q,9,seed+7)+.60*step(.26,.02,q[:,1])-.35*k.cav+.25*sum(near(c.t('hand_'+s_),.06) for s_ in 'lr')); r=mix(r,'#2c2419',dirt*.62); g=.24+.10*nz(q,30,seed)-.10*dirt+.10*near(pt['nose'],.03)+.10*eye
        if extra: r,g=extra(p,n,k,r,g)
        return np.clip(r,0,1),np.clip(g,.05,.95)
    return paint
def cv2_blur(x): return x
def earfn(c):
    """how far out on an ear a point is"""
    from scipy.spatial import cKDTree; t,_=earness(); X=c._hum['X']; bv=np.unique(c._hum['F']); tr=cKDTree(X[bv]); return lambda p:np.clip(t[bv[tr.query(p)[1]]]*1.3,0,1)
def ears_teeth_hair(c,seed=0,hair=60,L=.10,col_='#1c1a18',crown=False,fang=14):
    c._earw=earfn(c); pt=c.pts; V0=base()['V']*.1; pt['nose']=c._hum['X'][np.argmin(np.linalg.norm(V0-A([0,.7020,.1660]),axis=1)+9*(~np.isin(np.arange(len(V0)),base()['f_body'])))].copy(); g=np.random.default_rng(seed); hd=c.h('head'); X=c._hum['X']; bv=np.unique(c._hum['F']); N=c._hum['N']; k=c.H/1.24; P,D=[],[]; q=X[bv]; e=c._earw(q); up=q[:,1]-pt['eye_l'][1]; back=pt['eye_l'][2]-q[:,2]
    ok=(c._hum['W'][bv][:,c.bi['head']]>.9)&(e<.05)&(back>.085*k)&(up>(-.030*k))&(up<(.30 if crown else .075)*k); j=bv[ok]; j=g.choice(j,min(hair,len(j)),replace=False); P=X[j]; D=N[j]*.55+A([0,-.8,-.55])+g.normal(0,.16,(len(j),3)); tuft(c,P,D,L*k*g.uniform(.6,1.15,len(j)),.040*k,lambda p:np.tile(col(col_),(len(p),1)),row=1,seed=seed,curl=.25)
    M=Mesh(); mo=pt['mouth']                                  # a few crooked teeth over the lower lip
    for i in range(fang):
        u=(i+.5)/fang*2-1; 
        if g.random()<.35: continue
        s_=c.pts['surf'](mo+A([u*.034*k,.004*k,.02*k-abs(u)*.018*k])); low=g.random()<.55; h=(.010+.007*g.random())*k*(1.5 if .35<abs(u)<.6 else 1)*(1 if low else -1); b=s_-A([0,0,.006*k])-A([0,.004*k*np.sign(h),0]); M+=tube('x',[b,b+A([u*.002,h*.5,.003*k]),b+A([u*.003,h,.0045*k])],[.0036*k,.0030*k,.0005],5)
    c.mesh('fangs',M,lambda p,n,k_:(mix('#b3a06a','#4a3416',np.clip(.35+.7*nz(p,90,seed),0,1)),.45),rigid='jaw',dens=1.)
def wart_bump(p): f1,_,i=worley(p*95); g1,g2,_=worley(p*[420,300,420]); return .0011*(i>.80)*step(.5,.1,f1)+.00010*np.clip((g2-g1)*2,0,1)+.0005*nz(p,90)
def bony(c,p,n,k=1.,belly=.0):
    """starved: ribs, collar bones, spine knobs, knees and elbows, hollow flanks"""
    H=c.H/1.75; oc,R=c.frame('chest'); a=to_local(p,oc,R)/H; x=np.abs(a[:,0]); d=0*x; rib=np.sin((a[:,1]*150-x*46+np.abs(a[:,2])*20)); d+=.0036*rib*step(.03,.07,x)*step(.17,.14,x)*step(-.13,-.08,a[:,1])*step(.13,.07,a[:,1])*step(-.35,.1,n[:,2]+.6)
    d+=.007*np.exp(-(a[:,0]/.012)**2)*step(-.2,-.7,n[:,2])*(.55+.45*np.cos(p[:,1]/H*170))*step(-.45,-.35,a[:,1])*step(.26,.18,a[:,1])
    for s in 'lr':
        for b,r,h in (('shin_',.045,.010),('forearm_',.034,.008)): d+=h*np.exp(-(np.linalg.norm(p-c.h(b+s),axis=1)/H/r)**2)
        for b,q,h in (('thigh_',.5,-.008),('uparm_',.5,-.005),('shin_',.35,-.004)): d+=h*np.exp(-(np.linalg.norm(p-c.at(b+s,q),axis=1)/H/.09)**2)
    return d*H*k
def fighter(c,st):
    people_clips(c,st,hunch=24,neckf=20); swing_clips(c,st,reach=.13)
def goblin():
    c=Creature('goblin','Goblin','goblins','G3',5,tex=2048,mass=28); H=1.24
    P=gob_skin(c,seed=1)
    pt=human(c,H=H,gender=1,age=.78,muscle=.62,weight=.22,hunch=24,neckf=20,armdown=54,elbow=20,stance=7,toeout=16,curl_l=.42,curl_r=1.,skin='old_lightskinned_male_diffuse',
        prop={'head':(1.52,1.52),'neck':(1.05,1.05),'torso':(.92,1.02),'uparm':(1.10,.92),'forearm':(1.20,1.05),'hand':1.32,'finger':(1.18,.92),'thigh':(.92,.98),'shin':(.95,.95),'foot':1.34},
        face={'nose/nose-hump-incr':1.0,'nose/nose-point-down':1.0,'nose/nose-scale-depth-incr':1.1,'nose/nose-scale-vert-incr':.8,'nose/nose-width1-incr':.5,'chin/chin-prominent-incr':1.,'chin/chin-triangle':1.0,'chin/chin-prognathism-incr':.6,'mouth/mouth-scale-horiz-incr':1.5,'mouth/mouth-angles-down':.7,**LR('cheek/#-cheek-bones-incr',1.4),**LR('cheek/#-cheek-volume-decr',1.1),'forehead/forehead-trans-backward':1.1,'forehead/forehead-scale-vert-decr':.8,'forehead/forehead-nubian-incr':.6,'head/head-scale-vert-decr':.7,'head/head-invertedtriangular':.7,**LR('eyes/#-eye-scale-incr',1.25),**LR('eyes/#-eye-corner2-up',.8),**LR('eyes/#-eye-bag-incr',1.),'eyebrows/eyebrows-angle-down':1.2,'eyebrows/eyebrows-trans-forward':1.2,EX+'eyebrows-left-down':.9,EX+'eyebrows-right-down':.9,'stomach/stomach-pregnant-incr':.35,**LR('ears/#-ear-shape-pointed',1.),**LR('ears/#-ear-scale-incr',1.),**LR('ears/#-ear-wing-incr',.6)},
        skindetail=.45,tris=7700,deform=gob_shape(),paint=P,bump=wart_bump,mouth=.10,disp=lambda p,n:bony(c,p,n))
    pt=c.pts; ears_teeth_hair(c,1); hy=c.h('hips')[1]; ky=c.h('shin_l')[1]; ch=c.h('chest'); nk=c.h('neck'); hz=c.h('hips')[2]; sh=c.h('uparm_l'); k=H/1.24
    for s in 'lr': c.eye(s,pt['eye_r_']*.99,pos=pt['eye_'+s],iris='#d81c0c',white='#7a2018',pupil='slit',psize=.34,isize=.86,glow=.9,veins=.9)
    # clothes: rag breeches, a jerkin of patched leather, a rope, wound shins
    rg=lambda p,n,w:np.minimum(np.minimum(hy+.045-p[:,1],p[:,1]-(ky+.012+.05*rnd(p,20,3))),(w(['hips','spine','thigh_l','thigh_r','shin_l','shin_r'])-.5)*.1)
    dress(c,'breeches',rg,off=.013,push=lambda p,n:.010*crease(p,7,1)+.004*rnd(p,12)+.008*step(ky+.10,ky+.02,p[:,1]),paint=cloth('#575240','#28241b',2,'cloth_linen',.11,hem=ky,hemh=.30,patches=(((.075,hy-.10,hz+.06),(.030,.034),'#7a5a48'),)),tris=1100,bump=lambda p:.006*crease(p,11,1))
    def jk(p,n,w):
        th=np.arctan2(p[:,0],p[:,2]-hz); top=np.minimum(nk[1]-.012-p[:,1]+.35*np.maximum(0,-p[:,2]+nk[2]-.02),sh[0]+.004-np.abs(p[:,0])-.016*rnd(p,18,1)); v=np.where(p[:,2]>ch[2],np.abs(p[:,0]+.006)-.75*np.maximum(0,p[:,1]-(ch[1]+.025)),9.); return np.minimum(np.minimum(np.minimum(top,p[:,1]-(hy+.030)),v),(w(['hips','spine','chest','neck','thigh_l','thigh_r','uparm_l','uparm_r'])-.6)*.1)
    JP=leather('#58432f','#1f150d',1,patches=[(pt['surf']([.080,ch[1]-.035,.12]),(.034,.030),'#86704e'),(pt['surf']([-.080,hy+.10,.10]),(.028,.040),'#3f3630'),(pt['surf']([.03,ch[1]+.03,-.15]),(.046,.036),'#6f4a34'),(A([.09,hy-.03,.10]),(.03,.03),'#6a5a44')],hem=hy-.12)
    dress(c,'jerkin',jk,off=.021,smooth=28,push=lambda p,n:.009*crease(p,6,4)+.003*rnd(p,9),paint=JP,tris=1500,thick=.007,bump=lambda p:.004*crease(p,10,4)+.0009*nz(p,70))
    skirt(c,'jerkin_low',hy+.052,lambda t:hy-.085+.045*math.sin(t*2.3+.5)+.028*math.sin(t*7+1)+.016*math.sin(t*17),off=.030,flare=.16,paint=JP,folds=.008,nf=6,thick=.007,slit=lambda t,y:abs(t-.06)<.10+.9*max(0,hy+.02-y),bump=lambda p:.004*crease(p,10,4)+.0009*nz(p,70))
    bp=belt(c,hy+.050,off=.027,h=.016,rope=True,name='rope',paint=ropep,tilt=.008); o=bp[1]; c.mesh('knot',tube('x',[o+[.0,0,.004],o+[.006,-.03,.014],o+[.0,-.085,.010]],[.0075,.0065,.0075],6)+tube('x',[o+[-.004,0,.004],o+[-.014,-.03,.012],o+[-.018,-.062,.008]],[.0075,.006,.007],6)+sphere('x',.011,8,6).move(*(o+[0,-.011,.004])),ropep,rigid='hips')
    pouch(c,bp[21]+[0,-.012,0],unit(bp[21]*[1,0,1]-[0,0,hz]),.055)
    wraps(c,'shin_l',.42,.93,5,w=.026,off=.0075,paint=cloth('#6f654f','#3a3022',4,'cloth_linen',.09),seed=1); wraps(c,'shin_r',.50,.93,4,w=.027,off=.0075,paint=cloth('#6e6652','#30281e',5,'cloth_linen',.09),seed=2); wraps(c,'forearm_r',.45,.93,4,w=.020,paint=cloth('#7a5a48','#352418',6,'cloth_linen',.09),seed=3)
    # short sword: a broken longer blade ground to a new point, cord grip
    o,ax,fw=c.grip('r'); ax=ax if ax[2]>0 else -ax; side=unit(np.cross(ax,np.cross(fw,ax))); c.mesh('blade',blade(o+ax*.052,ax,fw,[(0,.017,.017,.0040),(.05,.0175,.017,.0040),(.11,.0165,.0150,.0038),(.118,.0165,.0110,.0036),(.126,.0165,.0155,.0036),(.20,.0160,.0160,.0034),(.262,.0120,.0165,.0032),(.27,.0150,.0162,.0032),(.31,.0135,.0135,.0028),(.352,.001,.004,.0008)]),iron('#7d7a72','#6e3f22',.42,2),rigid='hand_r',dens=1.3)
    c.mesh('guard',blade(o+ax*.046-side*0,fw,ax,[(-.042,.004,.004,.0035),(-.03,.0055,.0055,.0050),(0,.0065,.0065,.0085),(.03,.0055,.0055,.0050),(.047,.004,.0045,.0035)]),iron('#4e4a44','#5e3720',.6,3),rigid='hand_r'); c.mesh('grip',tube('x',[o+ax*q for q in np.linspace(-.058,.046,12)],[.0108+.0012*(i%2) for i in range(12)],8),leather('#3a281a','#120b06',2),rigid='hand_r'); c.mesh('pommel',sphere('x',.0145,8,6).move(0,-.0145,0).move(*(o-ax*.066)),iron('#5a554d','#5e3720',.5,4),rigid='hand_r')
    st=dict(pose={'hips@':(0,-.055,-.015),'hips':(8,0,0),'spine':(10,0,0),'head':(-12,0,0),'jaw':(3,0,0)},arm_l=(16,20,46),arm_r=(12,16,38),breath=1.6,sway=3,twitch=.5,stride=.40,step=.86,waddle=6,bob=.018,swing=20,lean=8,runlean=16,runstep=.50,lift=.07)
    c.radius=.26; fighter(c,st)
    def itch(P,t,u):                                          # scratches the back of its head, sniffs, looks round fast
        stand(P,st); k=ease((t-.5)/.4)*(1-ease((t-2.0)/.4)); s=wave(t*5.5)*k; l=ease((t-2.7)/.14)*(1-ease((t-3.5)/.16)); r=ease((t-3.6)/.14)*(1-ease((t-4.4)/.3)); sn=max(0,wave(t*3.2))*ease((t-2.8)/.2)*(1-ease((t-4.5)/.2)); P.move('hips',.012*wave(u),-.010*k,0); P.rot('spine',4*k,-6*k+10*l-10*r,5*k); P.rot('head',10*k-10*sn-4*l,14*k+44*l-46*r,16*k+3*s); P.rot('jaw',8*k,0,0); P.rot('uparm_l',-96*k,0,52*k+4*s); P.rot('forearm_l',(-86+9*s)*k,0,0); P.rot('hand_l',10*s,0,0); P.rot('chest',1.5*wave(u*3)); P.foot('leg_l'); P.foot('leg_r')
    clip(c,'idle2',5.,itch,True)
    return c

def torso_surf(c):
    from scipy.spatial import cKDTree; X=c._hum['X']; W=c._hum['W'][:,[c.bi['chest'],c.bi['spine'],c.bi['hips']]].sum(1); bv=np.unique(c._hum['F']); bv=bv[W[bv]>.7]; tr=cKDTree(X[bv]*[1,1.6,1]); N=c._hum['N']
    def f(p,off): i=bv[tr.query(A(p,float)*[1,1.6,1])[1]]; return X[i]+N[i]*off
    return f
def set_world(P,b,R,pos):
    """puts a bone at an absolute place"""
    q=P.c.B(b); Rp,Pp=P.world(q['p']); P.R[b]=Rp.T@R; P.T[b]=Rp.T@(A(pos,float)-Pp)-P.base[b]
def goblin_b():
    """the watcher: squat, flat-nosed, underbite, long hanging ears, moss-coloured hood, copper ring in the nose, a short bow of yew"""
    c=Creature('goblin_b','Goblin archer','goblins','G3',5,tex=2048,mass=31); H=1.17; c.radius=.27
    P=gob_skin(c,base_='#4f5545',warm='#6e3836',cold='#43434f',pale='#74765c',dark='#1e1b18',seed=11)
    pt=human(c,H=H,gender=1,age=.70,muscle=.72,weight=.52,hunch=28,neckf=22,armdown=54,elbow=20,stance=9,toeout=20,curl_l=1.,curl_r=.55,skin='old_lightskinned_male_diffuse2',tris=7300,skindetail=.45,
        prop={'head':(1.58,1.62),'neck':(.92,1.25),'torso':(.95,1.12),'uparm':(1.12,1.05),'forearm':(1.24,1.15),'hand':1.36,'finger':(1.10,1.0),'thigh':(.80,1.02),'shin':(.84,1.02),'foot':1.42},
        face={'nose/nose-scale-horiz-incr':1.6,'nose/nose-flaring-incr':1.4,'nose/nose-nostrils-width-incr':1.2,'nose/nose-hump-decr':.8,'nose/nose-curve-concave':1.,'nose/nose-scale-depth-incr':.7,'nose/nose-width3-incr':1.2,'chin/chin-prognathism-incr':1.7,'chin/chin-width-incr':1.2,'chin/chin-prominent-incr':.8,'mouth/mouth-scale-horiz-incr':1.9,'mouth/mouth-lowerlip-volume-incr':1.2,'mouth/mouth-angles-down':1.5,**LR('cheek/#-cheek-bones-incr',1.6),**LR('cheek/#-cheek-volume-incr',.6),'head/head-round':.8,'head/head-scale-vert-decr':1.,'head/head-scale-horiz-incr':.7,'forehead/forehead-trans-backward':.6,'forehead/forehead-scale-vert-decr':1.,**LR('eyes/#-eye-scale-incr',.9),**LR('eyes/#-eye-bag-incr',1.5),**LR('eyes/#-eye-corner2-down',.6),'eyebrows/eyebrows-trans-forward':1.,EX+'eyebrows-left-down':.6,EX+'eyebrows-right-down':.6,'stomach/stomach-pregnant-incr':.7,**LR('ears/#-ear-shape-pointed',1.),**LR('ears/#-ear-scale-incr',1.1),**LR('ears/#-ear-lobe-incr',1.)},
        deform=gob_shape(ear=.20,eard=(1.,-.02,-.30),nose=.014,nosed=(0,-.25,1.),noser=.024,droop=.55,thin=0.),paint=P,bump=wart_bump,mouth=.06,disp=lambda p,n:bony(c,p,n,.6))
    ears_teeth_hair(c,7,hair=26,L=.07,fang=12); hy=c.h('hips')[1]; ky=c.h('shin_l')[1]; ch=c.h('chest'); nk=c.h('neck'); hz=c.h('hips')[2]; sh=c.h('uparm_l'); k=H/1.24; hd=c.h('head'); el=c.h('forearm_l')
    for s in 'lr': c.eye(s,pt['eye_r_']*.99,pos=pt['eye_'+s],iris='#d8300c',white='#6a2418',pupil='slit',psize=.34,isize=.86,glow=.9,veins=.9)
    cop=lambda p,n,k_:(mix(tint(photo(p,n,'copper',.05),'#b5693a',.5),'#4a7a62',step(.15,.5,nz(p,90)-.5*k_.cav)*.4)*(1-.3*np.clip(-k_.cav,0,1))[:,None],.62); ns=pt['nose']
    c.mesh('ring',ringm(ns+[0,-.024*k,-.010*k],(0,.25,1),.0165*k,.0028*k,16,6),cop,rigid='head',dens=1.6)
    # clothes
    dress(c,'breeches',lambda p,n,w:np.minimum(np.minimum(hy+.05-p[:,1],p[:,1]-(ky-.035+.05*rnd(p,20,8))),(w(['hips','spine','thigh_l','thigh_r','shin_l','shin_r'])-.5)*.1),off=.013,push=lambda p,n:.010*crease(p,7,5)+.004*rnd(p,12,3),paint=cloth('#4a3f33','#1f1913',12,'cloth_linen',.10,hem=ky,hemh=.25),tris=900,bump=lambda p:.006*crease(p,11,5))
    TP=cloth('#6a6147','#2c281c',13,'cloth_sack',.10,hem=hy-.12,hemh=.18,stain='#3a2418',patches=[(pt['surf']([-.07,ch[1]-.06,.14]),(.034,.038),'#7d5b48'),(pt['surf']([.09,hy+.09,.06]),(.03,.026),'#50583c')])
    def tun(p,n,w):
        out=np.abs(p[:,0])-sh[0]; sl=.6*(el[0]-sh[0])-out-.02*rnd(p,24,2); return np.minimum(np.minimum(np.minimum(nk[1]+.012-p[:,1],p[:,1]-(hy+.03)-9*(w(['uparm_l','uparm_r'])>.5)*0),sl),(w(['hips','spine','chest','neck','uparm_l','uparm_r'])-.6)*.1)
    dress(c,'tunic',tun,off=.017,smooth=28,push=lambda p,n:.010*crease(p,6,6)+.004*rnd(p,10,1),paint=TP,tris=1250,thick=.004,bump=lambda p:.006*crease(p,10,6)+.0006*nz(p,120))
    skirt(c,'tunic_low',hy+.052,lambda t:hy-.115+.022*math.sin(t*3+1)+.018*math.sin(t*9)+.014*math.sin(t*19),off=.026,flare=.22,paint=TP,folds=.011,nf=8,thick=.004,slit=lambda t,y:abs(abs(t)-1.6)<.9*max(0,hy-.03-y),bump=lambda p:.005*crease(p,10,6),seed=2)
    bp=belt(c,hy+.052,off=.022,h=.026,name='belt'); buck=A([0,hy+.052,bp[0][2]+.006]); c.mesh('buckle',ringm(buck,(0,.1,1),.018,.0032,8,5),cop,rigid='hips')
    # hood: cut from the skin of head and shoulders, ears through slits
    ey=(pt['eye_l']+pt['eye_r'])/2; fc=A([0,ey[1]-.012*k,ey[2]]); ew=c._earw
    er=(pt['ear_l']-hd)/k; HP=cloth('#3f4630','#191b12',14,'cloth_tweed',.10,dirt='#2a2116',hem=sh[1]-.05,hemh=.1); cr=(pt['crown']-hd)/k; ek=(ey-hd)/k
    from scipy.spatial import cKDTree
    X_=c._hum['X']; N_=c._hum['N']; bv=np.unique(c._hum['F']); W_=c._hum['W'][bv]; bv=bv[(W_[:,[c.bi[x] for x in('head','neck','chest','uparm_l','uparm_r')]].sum(1)>.6)&(ew(X_[bv])<.02)]; tr=cKDTree(X_[bv])
    def skinsd(p): d_,i=tr.query(p,k=6); i=bv[i]; w=1/(d_**2+1e-6); w/=w.sum(1)[:,None]; return (w*np.einsum('nkj,nkj->nk',p[:,None]-X_[i],N_[i])).sum(1)
    def hood(p):
        q=(p-hd)/k; s_=sym(q); up=step(-.10,.02,q[:,1]); d=skinsd(p)/k-(.022+.010*(1-up)); d=smin(d,ell(q,(0,cr[1]-.045,ek[2]-.185),(.050,.050,.070)),.06); d=smin(d,cap(q,(0,cr[1]-.09,ek[2]-.17),(0,-.03,-.085),.055,.080),.06); d=smin(d,ell(s_,(.055,-.070,-.020),(.075,.050,.080)),.05)
        d=d+.0060*crease(p,11,7)*step(.16,.0,q[:,1])+.003*rnd(p,14,2); d=np.abs(d)-.0042
        op=np.hypot(q[:,0]/.088,(q[:,1]-ek[1]+.030)/np.where(q[:,1]>ek[1]-.030,.092,.135))-1.; op=smax(op*.09,-(q[:,2]-ek[2]+.085),.02); d=smax(d,-op,.004)     # face
        d=smax(d,-cap(s_,(.075,ek[1]-.030,er[2]+.004),(.26,ek[1]-.045,er[2]-.03),.050,.10),.004)                                                       # ear slits
        d=smax(d,-(q[:,1]+.165+.22*np.maximum(0,np.abs(q[:,0])-.08)+.012*rnd(p,16,9)-.02*step(.0,.08,q[:,2])),.004); d=smax(d,np.abs(q[:,0])-.205-.02*rnd(p,15,3),.004); return d*k*.8
    c.part('hood',hood,hd+A([-.27,-.24,-.26])*k,hd+A([.27,.31,.22])*k,.0050,2600,HP,bones=['head','neck','chest'],flesh=False,p=4,bump=lambda p:.0007*nz(p,150),crease=70)
    wraps(c,'forearm_l',.30,.95,5,w=.022,off=.006,paint=leather('#4a3423','#170f09',4),seed=5); wraps(c,'shin_r',.45,.92,4,w=.026,off=.007,paint=cloth('#5a5240','#2a2418',15,'cloth_linen',.09),seed=6)
    # bow in the left hand; the middle of the string and one arrow have bones of their own
    o,ax,f=c.grip('l'); ax=ax if ax[1]>0 else -ax; fw=unit(f-ax*(f@ax)); L=.36*k; bw=[o+ax*L*t+fw*(.035-.13*abs(t)**1.8+.05*max(0,abs(t)-.82)*4)*k*1.4 for t in np.linspace(-1,1,17)]; c.mesh('bow',tube('x',bw,[.0045+.0080*(1-abs(t)**1.6) for t in np.linspace(-1,1,17)],7),wood('#7a5a36','#2e1d10',ax,3),rigid='hand_l'); c.mesh('bowgrip',tube('x',[bw[6],bw[8],bw[10]],[.0145,.0155,.0145],8),leather('#38261a','#120b06',5),rigid='hand_l')
    a0,a1=bw[0]*.97+bw[1]*.03,bw[-1]*.97+bw[-2]*.03; md=(a0+a1)/2; c.bone('string','hand_l',md,md-fw*.03,.01,skin=False); SP=lambda p,n,k_:(mix('#b5a684','#5a4c34',nz(p,200)+.3),.1)
    for nm,e in (('string_a',a0),('string_b',a1)):
        c.mesh(nm,tube('x',[e+(md-e)*t for t in (0,.5,1)],.0016,4),SP,bones=['hand_l','string'],dens=.5); c.parts[-1]['strw']=(e,md)
    # quiver on the back
    qa=pt['surf'](A([-.05,ch[1]-.05,-.3]))+A([0,0,-.052]); qb=qa+A([-.080,.215,.050])*k; d=unit(qb-qa); c.mesh('quiver',tube('x',[qa-d*.05,qa-d*.045,qa,qa+(qb-qa)*.5,qb,qb-d*.004,qb-d*.05],[.004,.026,.030,.033,.037,.032,.028],10,cap=False),leather('#5a3c26','#1c110a',8),rigid='chest'); g=np.random.default_rng(3); M=Mesh(); Fl=Mesh()
    cs=torso_surf(c); strap=[qb+A([.01,.0,.02]),cs([-.080,nk[1]+.05,ch[2]-.02],.030),cs([-.075,ch[1]+.12,.3],.030),cs([-.02,ch[1]+.05,.3],.027),cs([.05,ch[1]-.04,.3],.026),cs([.3,ch[1]-.08,.0],.026),cs([.05,ch[1]-.09,-.3],.026),qa]; c.mesh('strap',tube('x',spline(strap,26),.0085,6,flat=.4),leather('#432c1b','#150d07',9),bones=['chest','spine'],p=3)
    def arrow(e,d_,L_):
        d_=unit(d_); u=unit(np.cross(d_,[.3,.2,1])); v=np.cross(d_,u); m=tube('x',[e,e-d_*L_],.0033,5); fl=Mesh()
        for a in (0,2.1,4.2): w=u*math.cos(a)+v*math.sin(a); q=[e-d_*.012,e-d_*.075,e-d_*.070+w*.014,e-d_*.018+w*.018]; [fl.add('x',A(q)+np.cross(d_,w)*.0006*z,([[0,1,2],[0,2,3]] if z>0 else [[0,2,1],[0,3,2]]),np.zeros((4,2))) for z in (1,-1)]
        return m,fl
    for i in range(4): j=A([g.uniform(-.014,.014),0,g.uniform(-.014,.014)]); m,fl=arrow(qb+d*(.075+.02*g.random())+j,d+j*1.5,.12); M+=m; Fl+=fl
    AP=wood('#8a7048','#3a2a18',d,6); FP=lambda p,n,k_:(mix('#6e6a60','#2a2620',nz(p,60)+.5),.1); c.mesh('arrows',M,AP,rigid='chest',dens=.6); c.mesh('flights',Fl,FP,rigid='chest',dens=1.)
    AL=.40*k; ae=qb+d*.085; c.bone('arrow','chest',ae,ae-d*AL,.01,skin=False); m,fl=arrow(ae,d,AL); c.mesh('arrow1',m,AP,rigid='arrow',dens=.6); c.mesh('arrow1f',fl,FP,rigid='arrow'); c.mesh('arrowhead',blade(ae-d*(AL-.004),-d,[1,0,0.],[(0,.003,.003,.003),(.004,.009,.009,.003),(.034,.0008,.0008,.0005)]),iron('#6a665e','#5e3720',.4,6),rigid='arrow')
    st=dict(pose={'hips@':(0,-.050,-.01),'hips':(8,0,0),'spine':(10,0,0),'head':(-14,0,0),'jaw':(2,0,0)},arm_l=(20,18,40),arm_r=(6,16,30),breath=1.8,sway=4,twitch=.3,stride=.36,step=.90,waddle=9,bob=.016,swing=16,lean=8,runlean=15,runstep=.50,lift=.06)
    people_clips(c,st,hunch=28,neckf=22,guard=(-.02,.52,.27),guardaim=(.5,.6,.4),guard2=(.03,.64,.30)); B=lambda **k_:pose(st,**k_)
    T=1.9; back=(-.10,.86,-.17); side=dict(hips=(0,-34,0),spine=(-6,-22,0),chest=(0,-10,0),head=(6,62,0)); aimh=(.035,.725,.43)
    def aimp(rx,ry,rz,hips_=(0,-.01,-.01),**k_): return B(hips_=hips_,**side,hand_l_=aimh,hand_r_=(rx,ry,rz),leg_r_=(-.02,0,-.12),leg_l_=(.02,0,.08),**k_)
    keyed(c,'atk1',T,[(0,B()),(.36,B(hips_=(0,0,0),spine=(-6,-14,0),head=(0,16,0),hand_r_=back,uparm_l=(-20,0,0)),'ease'),(.46,B(hips_=(0,0,0),spine=(-6,-14,0),head=(0,16,0),hand_r_=back,uparm_l=(-24,0,0))),(.80,aimp(-.01,.71,.30)),(1.18,aimp(-.105,.735,.055,jaw=(8,0,0)),'out'),(1.34,aimp(-.11,.735,.05,jaw=(8,0,0)),'lin'),(1.40,aimp(-.17,.73,-.03,jaw=(16,0,0)),'snap'),(1.55,aimp(-.17,.71,-.03)),(T,B())],events={'hit':1.36,'shoot':1.36,'draw':.8})
    k_=c.clips[-1]
    for i,p in enumerate(k_['fr']):                           # bow upright, string to the fingers, arrow from the quiver to the string, then away
        t=i/(k_['n']-1)*T; w=ease((t-.40)/.35)*(1-ease((t-1.55)/.3)); hl=p.world('hand_l'); hr=p.world('hand_r'); fing=hr[1]+hr[0]@(c._grips['r'][0]+c._grips['r'][2]*.02-c.h('hand_r'))
        if w>0:                                            # bow plane: up axis vertical, back of the bow towards the target
            tgt=unit(A([.12,.0,1.])); tx=np.cross(A([0,1.,0]),tgt); up=np.cross(tgt,unit(tx)); Rw=np.stack([np.cross(up,tgt),up,tgt],1)@np.stack([np.cross(ax,fw),ax,fw],1).T; Rc=hl[0]; Rm=Rc@_R.from_rotvec(_R.from_matrix(Rc.T@Rw).as_rotvec()*w).as_matrix(); p.R['hand_l']=p.world('forearm_l')[0].T@Rm; hl=p.world('hand_l')
        gp=hl[1]+hl[0]@(o-c.h('hand_l')); m0=hl[1]+hl[0]@(md-c.h('hand_l')); dl=ease((t-.72)/.10) if t<1.36 else 0.
        if t>=.72 and t<1.37: set_world(p,'string',hl[0],m0*(1-dl)+fing*dl)
        if .40<=t<1.37: nock=fing; dr=unit(gp+hl[0]@ax*.012-nock); q=ease((t-.44)/.32); dq=unit(-(p.world('chest')[0]@d)*(1-q)+dr*q); v=np.cross(-d,dq); Ra=_R.from_rotvec(unit(v)*math.atan2(np.linalg.norm(v),-d@dq)).as_matrix(); set_world(p,'arrow',Ra,nock+dq*.0)
        elif 1.37<=t<1.44: dr=A([.10,.02,1.]); v=np.cross(-d,unit(dr)); Ra=_R.from_rotvec(unit(v)*math.atan2(np.linalg.norm(v),-d@unit(dr))).as_matrix(); set_world(p,'arrow',Ra,gp+dr*(t-1.36)*22)
    keyed(c,'atk2',1.05,[(0,B()),(.38,B(hips_=(0,-.02,-.04),hips=(0,16,0),spine=(-8,26,0),head=(0,-30,0),uparm_l=(-110,0,30),forearm_l=(-50,0,0),leg_r_=(0,.03,.02),jaw=(10,0,0))),(.44,B(hips_=(0,-.02,-.04),hips=(0,17,0),spine=(-9,28,0),head=(0,-32,0),uparm_l=(-114,0,30),forearm_l=(-54,0,0),leg_r_=(0,.03,.04),jaw=(14,0,0)),'lin'),(.56,B(hips_=(0,-.07,.09),hips=(0,-14,0),spine=(24,-22,0),head=(-18,24,0),uparm_l=(-46,0,-20),forearm_l=(-10,0,0),leg_r_=(0,0,.20),leg_l_=(0,0,-.05,16),jaw=(24,0,0)),'snap'),(.70,B(hips_=(0,-.07,.09),hips=(0,-16,0),spine=(26,-28,0),head=(-18,28,0),uparm_l=(-24,0,-34),forearm_l=(-10,0,0),leg_r_=(0,0,.20),leg_l_=(0,0,-.05,16),jaw=(10,0,0)),'out'),(1.05,B())],events={'hit':.53})
    def peer(P,t,u):                                          # stretches up, shades its eyes, listens, picks its nose ring
        stand(P,st); k=ease((t-.4)/.5)*(1-ease((t-2.6)/.4)); r=ease((t-3.1)/.3)*(1-ease((t-4.4)/.35)); P.move('hips',0,.030*k-.01*r,0); P.rot('hips',-6*k); P.rot('spine',-10*k+4*r,18*wave(t*.42)*k,0); P.rot('head',4*k+8*r,30*wave(t*.42+.05)*k-8*r,6*r+3*wave(t*2)*r)
        if k>0: H_=P.world('head'); P.ik('arm_r',P.world('hand_r')[1]*(1-k)+(H_[1]+H_[0]@(A([-.085,.105,.17])*k_s))*k,pole=(-1,-.2,.1),end=(-60*k,0,60*k))
        if r>0: H_=P.world('head'); P.ik('arm_r',P.world('hand_r')[1]*(1-r)+(H_[1]+H_[0]@(ns-c.h('head')+A([-.05,-.07,.05+.006*wave(t*3)])))*r,pole=(-1,-.5,.1),keep=False)
        P.foot('leg_l',0,0,0,10*k); P.foot('leg_r',0,0,0,10*k)
    k_s=k; clip(c,'idle2',5.,peer,True)
    return c
ALL=[goblin,goblin_b]
