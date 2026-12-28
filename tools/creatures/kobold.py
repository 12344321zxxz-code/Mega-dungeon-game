"""Kobold of the night work crews. Rulebook: small dog-like man, scaly rust-brown skin, no hair. Never attacks first; grovels, trades, repairs things. Ours: a mason's man with an apron, a trowel, a bucket of mortar and very anxious eyes."""
from creatures.goblins import *
from creatures.heads import _maker,fangs
def dog(L=1.,W=1.,size=1.,off=(0,-.045,.015),form=None):
    """short-muzzled dog skull, big wet eyes set to the front, for human(warp=..)"""
    ld={'nose':(0,.078,.196),'nose_l':(.017,.072,.184),'bridge':(.005,.104,.128),'glabella':(0,.142,.090),'brow_l':(.040,.152,.082),'brow_out_l':(.070,.136,.050),'lip_up':(0,.046,.192),'lip_low':(0,.032,.180),'lipup_l':(.028,.046,.164),'corner_l':(.050,.040,.084),'liplow_l':(.026,.030,.152),
        'chin':(0,.004,.166),'jawtip':(0,-.006,.138),'throat':(0,-.024,.045),'jaw_l':(.056,.010,.010),'cheekbone_l':(.066,.090,.062),'cheek_l':(.064,.056,.044),'temple_l':(.078,.118,.026),'forehead_l':(.026,.176,.042),'crown':(0,.186,-.012),'side_l':(.068,.148,-.018),'occiput':(0,.118,-.104),'ear_top_l':(.076,.140,-.012),'ear_out_l':(.080,.112,-.018),'earlobe_l':(.072,.084,-.014)}
    def f(a):
        q=sym(a); d=ell(a,(0,.108,-.012),(.074,.082,.092)); d=smin(d,chain(a,[(0,.098,.055),(0,.076,.120),(0,.066,.168)],[.055,.038,.029],.02),.03); d=smin(d,chain(q,[(.020,.158,.050),(.052,.150,.056),(.072,.128,.036)],[.018,.0155,.012],.01),.012)
        d=smin(d,ell(q,(.050,.070,.040),(.030,.032,.044)),.02); d=smin(d,chain(a,[(0,.022,.050),(0,.018,.110),(0,.020,.158)],[.042,.031,.021],.02),.010); d=smin(d,ell(a,(0,.084,.188),(.017,.013,.013)),.006); d=smax(d,-chain(q,[(.0075,.083,.204),(.014,.080,.194)],[.0042,.0032],.003),.003)
        d=smin(d,cap(a,(0,.050,-.020),(0,-.080,-.070),.050,.058),.04); return d if form is None else form(a,d)
    w=_maker(ld,f,(.040,.120,.078),.0275,20,(0,.030,-.006),(0,-.006,.140),W,L,off,.946*size)
    w.lip=lambda u,low=False:w.at(np.sign(u)*np.interp(abs(u),[0,.4,1],[.003,.024,.046]),.034 if low else .044,np.interp(abs(u),[0,.4,1],[.184,.162,.092])); return w
def kobold():
    c=Creature('kobold','Kobold mason','kobolds','night',3,tex=2048,mass=17); H=.95; c.radius=.22; w=dog(W=1.04,size=1.36,off=(0,-.040,.012)); k=H/1.24
    from creatures.heads import reptile_skin
    def ex(p,n,q,r,g):
        e=np.minimum(np.linalg.norm(p-w.eye(1),axis=1),np.linalg.norm(p-w.eye(-1),axis=1))/(w.er*w.k); r=mix(r,tint(r,'#6a4632',1.)*.95,.45); r=mix(r,'#2a1712',step(1.75,1.10,e)*.75); no=np.exp(-(np.linalg.norm(p-w.at(0,.084,.196),axis=1)/(.017*w.k))**2); r=mix(r,'#1c1210',np.clip(no*1.4,0,1)); g=g+.4*no; mz=step(.12,.17,(p[:,2]-w.hd[2])/w.k)*(p[:,1]<w.at(0,.075,0)[1]); r=mix(r,'#a08058',mz*.35)
        lime=step(.12,.42,nz(p,11,40)+.35*np.exp(-(np.minimum(np.linalg.norm(p-c.t('hand_l'),axis=1),np.linalg.norm(p-c.t('hand_r'),axis=1))/.10)**2)+.2*step(.25,.05,p[:,1])-.12); r=mix(r,'#a39c8c',lime*.55); return r,np.clip(g,.05,.8)
    c.H=H; pt=human(c,H=H,gender=1,age=.62,muscle=.22,weight=.26,hunch=26,neckf=24,armdown=58,elbow=26,stance=5,toeout=12,curl_l=.95,curl_r=1.,skin='old_lightskinned_male_diffuse',tris=7600,skindetail=.25,warp=w,
        prop={'head':(1.62,1.62),'neck':(.95,1.12),'torso':(1.0,.96),'uparm':(.98,.95),'forearm':(1.10,.98),'hand':1.30,'finger':(1.0,1.05),'thigh':(.82,1.02),'shin':(.86,1.0),'foot':1.38},face={'stomach/stomach-pregnant-incr':.6,'torso/torso-scale-horiz-decr':1.,**LR('armslegs/#-upperarm-shoulder-muscle-decr',1.),**LR('eyes/#-eye-height1-incr',1.3),**LR('eyes/#-eye-height2-incr',1.4),**LR('eyes/#-eye-height3-incr',1.3)},disp=lambda p,n:bony(c,p,n,.6))
    PS,BS=reptile_skin(c,'#5e4030','#937a5c','#2a1b14','#77492f',lip='#50302a',size=.0082,seed=5,wet=.18,bands=.30,extra=ex); c.parts[0].update(paint=PS,bump=BS)
    hy=c.h('hips')[1]; ky=c.h('shin_l')[1]; ch=c.h('chest'); nk=c.h('neck'); hz=c.h('hips')[2]; sh=c.h('uparm_l'); hd=w.hd; cs=torso_surf(c); k_=w.k
    fangs(c,w,7,(.0040,.002),r=.0036,big=(.0,.15,1.5),low=.35,gap=.45,seed=3)
    for s,m in (('l',1),('r',-1)): c.eye(s,w.er*w.k*.97,iris='#7a4a14',white='#cbb894',pupil='round',psize=.52,isize=.86,look=(m*.22,.16,.95),pos=w.eye(m),veins=.35)
    # soft hanging ears with bones
    for s,m in (('l',1),('r',-1)):
        e0,e1,e2=w.at(m*.058,.158,-.012),w.at(m*.108,.158,-.028),w.at(m*.142,.092,-.018); c.bone('ear_'+s,'head',e0,e2,.03,skin=False)
        def earf(p,e0=e0,e1=e1,e2=e2): n_=unit(np.cross(e1-e0,e2-e0)); d=chain(p,[e0,e1*.72+(e0+e2)*.14,e2],[.018*k_,.027*k_,.007*k_],.012*k_); h=np.abs((p-e1)@n_+.0035*np.sin((p[:,1]-e1[1])*60)*1.)-.0042*k_; return smax(d,h,.004*k_)
        lo=np.minimum(np.minimum(e0,e1),e2)-.04; hi=np.maximum(np.maximum(e0,e1),e2)+.04; c.part('earflap_'+s,earf,lo,hi,.0035,420,lambda p,n,q:PS(p,n,type('K',(),dict(cav=q.cav,ao=q.ao,up=q.up,form=np.zeros((len(p),3)),skin=None))()),bones=['head','ear_'+s],p=2.4,bump=BS,flesh=True)
    # clothes: a patched shirt without sleeves, leather apron, rope belt, kerchief
    SP=cloth('#6c6654','#312c22',31,'cloth_linen',.10,hem=hy-.08,hemh=.15,stain='#8a8474')
    dress(c,'shirt',lambda p,n,w_:np.minimum(np.minimum(np.minimum(nk[1]+.004-p[:,1],p[:,1]-(hy+.01)),sh[0]+.030-np.abs(p[:,0])-.012*rnd(p,26,2)),(w_(['hips','spine','chest','neck','uparm_l','uparm_r'])-.6)*.1),off=.012,smooth=24,push=lambda p,n:.006*crease(p,9,6),paint=SP,tris=900,thick=.004,bump=lambda p:.004*crease(p,14,6))
    dress(c,'breeches',lambda p,n,w_:np.minimum(np.minimum(hy+.03-p[:,1],p[:,1]-(ky-.02+.03*rnd(p,26,8))),(w_(['hips','spine','thigh_l','thigh_r','shin_l','shin_r'])-.5)*.1),off=.010,push=lambda p,n:.007*crease(p,9,5),paint=cloth('#463d31','#1e1812',32,'cloth_linen',.10,hem=ky,hemh=.2,stain='#6e6858'),tris=700,bump=lambda p:.004*crease(p,14,5))
    AP=leather('#6b4a30','#2a1a10',33,patches=[(cs([.045,ch[1]-.05,.3],.02),(.024,.022),'#8a6a48'),(A([-.05,hy-.03,hz+.12]),(.026,.024),'#54453a')],hem=hy-.12,dirt='#665e50',gloss=.20)
    dress(c,'bib',lambda p,n,w_:np.minimum(np.minimum(np.minimum(ch[1]+.085*k*1.2-p[:,1],p[:,1]-(hy+.02)),.072+.10*np.maximum(0,ch[1]-p[:,1])-np.abs(p[:,0])),np.minimum(p[:,2]-(ch[2]-.0),(w_(['hips','spine','chest'])-.6)*.1)),off=.024,smooth=24,push=lambda p,n:.004*crease(p,7,9),paint=AP,tris=520,thick=.005,bump=lambda p:.003*crease(p,12,9)+.0007*nz(p,80))
    skirt(c,'apron',hy+.040,lambda t:hy-.150-.012*math.cos(t*3)-.008*math.sin(t*13),off=.016,flare=.16,paint=AP,folds=.006,nf=5,thick=.005,slit=lambda t,y:abs(t)>1.12+.05*math.sin(y*60),grid=(50,12),tris=420,bump=lambda p:.003*crease(p,12,9)+.0007*nz(p,80))
    bp=belt(c,hy+.040,off=.016,h=.012,rope=True,name='rope',paint=ropep); 
    for m in (1,-1): c.mesh(f'strap{m}',tube('x',spline([cs([m*.060,ch[1]+.080*k*1.2,.3],.024),cs([m*.064,nk[1]+.03,nk[2]-.01],.013),cs([m*.045,ch[1]+.05,-.3],.020),cs([-m*.03,hy+.10,-.3],.020),bp[14]+[-m*.03,0,0]],12),.0062,5,flat=.45),leather('#4a3220','#1a100a',3),bones=['chest','spine','hips'],p=3)
    nm_=nk*.72+c.t('neck')*.28; na=unit(c.t('neck')-nk)
    dress(c,'kerchief',lambda p,n,w_:np.minimum(np.minimum(.017+.030*step(.0,.06,p[:,2]-nm_[2])-np.abs((p-nm_)@na+.012*step(.0,.06,p[:,2]-nm_[2])),.105-np.linalg.norm(p-nm_,axis=1)),(w_(['neck','chest','head'])-.7)*.1),off=.013,smooth=8,push=lambda p,n:.006*crease(p*[1,3,1],12,3)+.003*rnd(p,30,4),paint=cloth('#7a3528','#34150f',34,'cloth_linen',.08),tris=380,thick=.005,bump=lambda p:.004*crease(p*[1,3,1],16,3))
    # trowel in the right hand
    o,ax,f=c.grip('r'); ax=ax if ax[2]>0 else -ax; up=unit(np.cross(ax,np.cross(A([0,1.,0]),ax))); sd=np.cross(ax,up); c.mesh('t_grip',tube('x',[o-ax*.050,o-ax*.046,o,o+ax*.036,o+ax*.040],[.006,.0105,.0115,.0095,.006],8),wood('#7a5a38','#33210f',ax,5),rigid='hand_r'); c.mesh('t_neck',tube('x',[o+ax*.038,o+ax*.058,o+ax*.070-up*.012,o+ax*.092-up*.014],[.0042,.0040,.0040,.0050],6),iron('#77736c','#6a3c20',.25,3),rigid='hand_r')
    B0=o+ax*.086-up*.0155; pts=[B0+sd*.026,B0+ax*.100,B0-sd*.026]; V=A([p+up*z for z in (.0014,-.0014) for p in pts]); F=[[0,1,2],[3,5,4]]+[t for i in range(3) for j in [(i+1)%3] for t in ([i,i+3,j],[j,i+3,j+3])]; T_=V[A(F)]; vv=np.einsum('ij,ij->i',T_[:,0]-V.mean(0),np.cross(T_[:,1]-V.mean(0),T_[:,2]-V.mean(0))).sum(); F=F if vv>0 else [x[::-1] for x in F]
    ip=iron('#8a877e','#6a3c20',.15,4); c.mesh('t_blade',Mesh().add('x',V,F,np.zeros((6,2))),lambda p,n,q:(lambda a:(mix(a[0],'#a8a294',step(-.05,.3,nz(p,40,3))*.6),a[1]))(ip(p,n,q)),rigid='hand_r',dens=1.6)
    # bucket hanging from the left hand: its own bone, kept upright by the clips
    o2,ax2,f2=c.grip('l'); by=o2-A([0,.030,0]); c.bone('bucket','hand_l',o2,by-A([0,.17,0]),.04,skin=False); br,bh=.058,.115; bt=by-A([0,.055,0]); R_=np.stack([unit(ax2*[1,0,1]),A([0,1.,0]),np.cross(unit(ax2*[1,0,1]),[0,1.,0])],1)
    place=lambda m:m.map(lambda v:v@R_.T+bt-A([0,bh,0])); WB=wood('#6e5438','#2c1d10',(0,1,0),7); staves=lambda p,n,q:(lambda th,a:(a[0]*(1-.55*step(.12,.02,np.abs(((th*14/(2*np.pi))%1)-.5)*2))[:,None],a[1]))(np.arctan2((p-bt)[:,2],(p-bt)[:,0]),WB(p,n,q))
    c.mesh('bucket',place(lathe('x',[(0,0),(br*.84,0),(br*.90,bh*.33),(br,bh),(br*.90,bh),(br*.84,bh*.80)],14,cap=False)),staves,rigid='bucket'); c.mesh('mortar',place(lathe('x',[(br*.89,bh*.80),(br*.5,bh*.86),(0,bh*.90)],12,cap=False)),lambda p,n,q:(mix('#8f8a7e','#57534a',.5+nz(p,50)),.25),rigid='bucket')
    for y_ in (.16,.74): c.mesh(f'hoop{y_}',place(lathe('x',[(br*(.86+.14*y_)+.0005,bh*(y_-.05)),(br*(.86+.14*y_)+.0035,bh*(y_-.045)),(br*(.86+.15*y_)+.0035,bh*(y_+.045)),(br*(.86+.15*y_)+.0005,bh*(y_+.05))],14,cap=False)),iron('#5a554d','#6a3c20',.5,5),rigid='bucket')
    c.mesh('bail',place(tube('x',[(br*math.cos(a)*1.02,bh*.90+(.055+.030+bh*.1)*math.sin(a),0) for a in np.linspace(0,math.pi,11)],.0028,5)),iron('#5a554d','#6a3c20',.4,6),rigid='bucket')
    kobold_clips(c,o2); return c
def kobold_clips(c,o2):
    H=c.H; st=dict(pose={'hips@':(0,-.045,-.008),'hips':(9,0,0),'spine':(9,0,0),'head':(-16,0,0),'jaw':(2,0,0)},arm_l=(6,10,26),arm_r=(10,4,48),breath=1.7,sway=2.4,twitch=.4,stride=.27,step=.66,waddle=6,bob=.013,swing=9,lean=6,runlean=14,runstep=.40,lift=.045)
    people_clips(c,st,hunch=26,neckf=24,guard=(-.05,.66,.24),guardaim=(.75,.6,.2),guard2=(.07,.64,.25)); B=lambda **k:pose(st,**k)
    # self defence only: a scared poke with the trowel, a swing of the bucket
    keyed(c,'atk1',.9,[(0,B()),(.34,B(hips_=(0,-.02,-.06),spine=(-10,-16,0),head=(6,14,0),uparm_r=(20,0,-14),forearm_r=(-30,0,0),leg_r_=(0,0,-.05))),(.46,B(hips_=(0,-.05,.08),spine=(16,14,0),head=(-14,-12,0),uparm_r=(-64,0,8),forearm_r=(50,0,0),hand_r=(10,0,0),jaw=(18,0,0),leg_l_=(0,0,.14)),'snap'),(.56,B(hips_=(0,-.05,.07),spine=(16,14,0),head=(-14,-12,0),uparm_r=(-60,0,8),forearm_r=(46,0,0),hand_r=(10,0,0),jaw=(14,0,0),leg_l_=(0,0,.14))),(.9,B())],events={'hit':.45})
    keyed(c,'atk2',1.1,[(0,B()),(.42,B(hips_=(0,-.02,-.03),hips=(0,22,0),spine=(0,30,0),head=(0,-40,0),uparm_l=(34,0,30),leg_l_=(0,0,-.05))),(.58,B(hips_=(0,-.04,.05),hips=(0,-16,0),spine=(8,-34,0),head=(-8,36,0),uparm_l=(-70,0,-8),forearm_l=(10,0,0),jaw=(20,0,0),leg_r_=(0,0,-.05,14),leg_l_=(0,0,.06)),'snap'),(.70,B(hips_=(0,-.04,.05),hips=(0,-20,0),spine=(8,-42,0),head=(-8,44,0),uparm_l=(-56,0,-30),forearm_l=(6,0,0),jaw=(8,0,0),leg_r_=(0,0,-.05,14),leg_l_=(0,0,.06)),'out'),(1.1,B())],events={'hit':.55})
    def fidget(P,t,u):                                     # bows, looks over the shoulder, taps the bucket with the trowel
        stand(P,st); b=max(0,wave(u*2,.0))**3*(t<2.6); l=ease((t-2.7)/.18)*(1-ease((t-3.6)/.2)); r=ease((t-3.7)/.18)*(1-ease((t-4.6)/.3)); P.move('hips',.012*wave(u),-.02*b,-.01*b); P.rot('spine',22*b,8*l-8*r,0); P.rot('neck',8*b); P.rot('head',4*b,46*l-44*r,8*l-8*r); P.rot('jaw',8*max(0,wave(t*5))*b); P.rot('uparm_r',5*wave(t*3)*(1-b),0,0); P.rot('forearm_r',-10*b+6*wave(t*3)); [P.rot('ear_'+s,0,0,m*(-16*(l+r)+3*wave(t*2))) for s,m in (('l',1),('r',-1))]; P.foot('leg_l'); P.foot('leg_r')
    clip(c,'idle2',5.2,fidget,True)
    low=dict(hips_=(0,-.215,-.09),hips=(30,0,0),spine=(34,0,0),chest=(10,0,0),neck=(8,0,0),head=(-12,0,0)); KN=dict(leg_l_=(.01,0,.01,26),leg_r_=(-.01,0,-.04,30))
    down=lambda P,x,z,y=.228:P.ik('arm_l',A([x,y,z])*H,pole=(1,.1,-.5),keep=False)          # the bucket stands on the floor
    def cower(P,t,u):                                      # down on its haunches, trowel arm over the head, shivering, peeks up
        pk=ease((u-.35)/.08)*(1-ease((u-.62)/.08)); sh=wave(t*9)*.9+wave(t*13)*.5; stand(P,st); P.move('hips',.0,-.275*H,-.045*H); P.rot('hips',4); P.rot('spine',26-8*pk,sh,0); P.rot('chest',14); P.rot('neck',14-10*pk); P.rot('head',16-34*pk,1.5*sh+14*pk,3*wave(u*2)); P.rot('jaw',4+3*max(0,wave(t*9))); 
        Hp=P.world('head'); top=Hp[1]+Hp[0]@(c.t('head')-c.h('head')); P.ik('arm_r',top+A([-.01,.045-.03*pk,.05])*H,pole=(-1,.1,.4),keep=False); P.rot('forearm_r',0,1.5*sh,0); down(P,.25,.12); P.foot('leg_l',.02,0,.05,8); P.foot('leg_r',-.02,0,-.01,22); [P.rot('ear_'+s,0,0,m*(-26+2*sh)) for s,m in (('l',1),('r',-1))]
    clip(c,'cower',3.,cower,True)
    def grovel(P,t,u):                                     # on its knees, forehead to the floor, up, and again
        d=.5-.5*math.cos(2*math.pi*u*2); s0=dict(st); s0['pose']={}; stand(P,s0); P.move('hips',0,-.315*H,-.06*H); P.rot('hips',12+34*d); P.rot('spine',4+30*d); P.rot('neck',4+6*d); P.rot('head',-14+6*d); P.rot('jaw',9*max(0,wave(t*5.3))*(1-d)); hipR=12+34*d
        for s,m in (('l',1),('r',-1)): P.rot('thigh_'+s,-hipR-14+8*d,0,m*6); P.rot('shin_'+s,112-8*d); P.rot('foot_'+s,30)
        down(P,.27,.16); P.ik('arm_r',A([-.17,.30-.22*d,.24+.12*d])*H,pole=(-1,-.2,-.5),keep=False); point_weapon(P,unit(A([.3,.5-.5*d,.9])))
    clip(c,'grovel',4.,grovel,True)
    def work(P,t,u):                                       # squats at a low wall: dips the trowel, spreads, taps
        c1=u*2%1.; dip=ease(c1/.14)*(1-ease((c1-.20)/.14)); sp=ease((c1-.30)/.08)*(1-ease((c1-.78)/.12)); w=wave((c1-.34)*5)*sp*(c1<.62); tp=max(0,wave((c1-.62)*12))*(c1>.62)*(c1<.80); s0=dict(st,arm_l=(30,14,44)); stand(P,s0); P.move('hips',.02*wave(u),-.17*H-.01*dip,-.05*H); P.rot('hips',20); P.rot('spine',20+7*dip,16*dip-5*sp+4*w,0); P.rot('head',-14+10*dip-4*sp,12*dip+3*w,6*wave(u*2)); P.foot('leg_l',.01,0,.05,0); P.foot('leg_r',-.02,0,-.05,26)
        down(P,.25,.16); hb=P.world('hand_l')[1]; a=hb+A([-.02,-.03,.05])*H; b=A([-.10+.09*w,.36+.02*w-.012*tp,.36])*H; r=A([-.16,.34,.24])*H; g=r*(1-dip-sp)+a*dip+b*sp if dip+sp<=1 else a*(dip/(dip+sp))+b*(sp/(dip+sp)); P.ik('arm_r',g,pole=(-1,-.5,-.2),keep=False); point_weapon(P,unit(A([.25,-.75,.6])*dip+A([.25+.3*w,.25,.9])*(1-dip)))
    clip(c,'work',4.8,work,True,events={'scrape':.95,'tap':1.55})
    # the bucket hangs straight down whatever the hand does
    for k in c.clips:
        lie_=k['name'] in ('fall_back','getup','die_back','die_fwd'); q0=None
        for i,p in enumerate(k['fr']):
            R=p.world('hand_l')[0]; w=wave(i/max(1,k['n']-1)*(2 if k['loop'] else 1),.1)*(6 if k['name'] in('walk','run','flee') else 2.5); sw=70 if k['name']=='atk2' and .40<i/30<.75 else 0; tilt=0
            if lie_: y=p.world('hand_l')[1][1]; tilt=float(np.clip((.26*H-y)/(.16*H),0,1))*88
            p.R['bucket']=R.T@R3(w-sw*.8,0,tilt)
ALL=[kobold]
