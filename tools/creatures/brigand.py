"""Brigand of the copse: an ordinary man gone bad. Quilted gambeson that has seen other owners, hood and mantle, turned boots, a longsword he looks after."""
from creatures.goblins import *
def hoodpart(c,paint,off=.020,face=(.082,.100,.150),fz=-.055,peak=(.045,-.150),low=-.17,wide=.21,tris=2400,k=None,seed=0,res=.0062):
    """a cloth hood with shoulder cape, sculpted round the real head"""
    from scipy.spatial import cKDTree; pt=c.pts; hd=c.h('head'); k=k or c.H/1.75; X=c._hum['X']; N=c._hum['N']; bv=np.unique(c._hum['b']['f_body']); ea=earness()[0]; bv=bv[ea[bv]<.05]; W=c._hum['W'][bv]; bv=bv[W[:,[c.bi[x] for x in('head','neck','chest','uparm_l','uparm_r')]].sum(1)>.6]; tr=cKDTree(X[bv]); ey=((pt['eye_l']+pt['eye_r'])/2-hd)/k; cr=(pt['crown']-hd)/k; er=(pt['ear_l']-hd)/k
    def ssd(p): d_,i=tr.query(p,k=14); i=bv[i]; w=1/(d_**2+1e-6); w/=w.sum(1)[:,None]; return (w*np.einsum('nkj,nkj->nk',p[:,None]-X[i],N[i])).sum(1)
    def f(p):
        q=(p-hd)/k; up=step(-.10,.02,q[:,1]); d=ssd(p)/k-(off+.012*(1-up)); d=smin(d,ell(q,(0,cr[1]-peak[0],ey[2]+peak[1]),(.050,.050,.065)),.06); d=smin(d,cap(q,(0,cr[1]-.09,ey[2]-.15),(0,-.03,-.075),.055,.080),.06); d=smin(d,ell(sym(q),(.055,-.075,-.015),(.080,.050,.085)),.05)
        d=smin(d,ell(sym(q),(er[0]-.010,er[1]-.008,er[2]-.004),(.034,.056,.046)),.03); d=d+.0070*crease(p,9,7+seed)*step(.16,.0,q[:,1])+.003*rnd(p,12,2+seed); d=np.abs(d)-.0046
        op=np.hypot(q[:,0]/face[0],(q[:,1]-ey[1]+.030)/np.where(q[:,1]>ey[1]-.030,face[1],face[2]))-1.; op=smax(op*.09,-(q[:,2]-ey[2]-fz),.02); d=smax(d,-op,.004)
        d=smax(d,-(q[:,1]-low+.20*np.maximum(0,np.abs(q[:,0])-.08)+.010*rnd(p,14,9+seed)-.02*step(.0,.08,q[:,2])),.004); return smax(d,np.abs(q[:,0])-wide-.012*rnd(p,13,3+seed),.004)*k*.8
    c.part('hood',f,hd+A([-.29,-.27,-.27])*k,hd+A([.29,.32,.24])*k,res,tris,paint,bones=['head','neck','chest'],flesh=False,p=4,bump=lambda p:.0007*nz(p,130),crease=70)
def boots(c,top,paint,off=.021,tris=800,res=.0065,sides=('l','r')):
    """turned leather boots, sculpted over the real feet: round toe, flat sole, slack folds at the ankle"""
    from scipy.spatial import cKDTree; X=c._hum['X']; N=c._hum['N']; bv=np.unique(c._hum['b']['f_body']); H=c.H/1.77
    for s,m in (('l',1),('r',-1)):
        if s not in sides: continue
        w=c._hum['W'][bv][:,[c.bi['shin_'+s],c.bi['foot_'+s]]].sum(1); q=bv[(w>.5)&(X[bv,1]>.055*H)]; tr=cKDTree(X[q]); An=c.h('foot_'+s); toe=max((t for t,_ in c.pts['toes_'+s]),key=lambda v:v[2]); fd=unit((toe-An)*[1,0,1]); L=np.linalg.norm((toe-An)*[1,0,1]); g=An*[1,0,1]; sx=A([fd[2],0,-fd[0]])
        def f(p,tr=tr,q=q,g=g,sx=sx,fd=fd,L=L,m=m):
            d_,i=tr.query(p,k=10); i=q[i]; w=1/(d_**2+1e-6); w/=w.sum(1)[:,None]; d=(w*np.einsum('nkj,nkj->nk',p[:,None]-X[i],N[i])).sum(1)-off
            v=np.stack([(p-g)@sx,p[:,1],(p-g)@fd],1); lw=step(.20*H,.13*H,p[:,1]); d=smax(d,np.where(lw>0,np.maximum(np.abs(v[:,0])-.050*H,np.maximum(v[:,2]-L*.72,-v[:,2]-.066*H))-(1-lw)*.10,-9.),.012); d=smax(d,.050*H-p[:,1],.01); sh=chain(v,[(0,.036*H,-.026*H),(0,.040*H,.40*L),(.003*m*H,.032*H,L-.030*H)],[.043*H,.047*H,.041*H],.02); d=smin(d,sh,.03*H); d=d+.0055*crease(p*[1,1.7,1],11,4)*step(.09,.16,p[:,1])
            d=smax(d,-p[:,1]+.001,.004); return smax(d,p[:,1]-top-.010*np.sin(p[:,2]*45+m),.004)*.85
        lo=np.minimum(An,toe)*[1,0,1]-[.11,.01,.12]; c.part('boot_'+s,f,lo,np.maximum(An,toe)*[1,0,1]+[.11,top+.04,.09],res,tris,paint,bones=['shin_'+s,'foot_'+s,'thigh_'+s],flesh=False,p=5,bump=lambda p:.003*crease(p*[1,1.8,1],16,4)*step(.05,.12,p[:,1])+.0005*nz(p,90),crease=65)
def covered(c,p):
    q=sym(p); el,wr=c.h('forearm_l'),c.h('hand_l'); nk=c.h('neck'); arm=(q[:,0]>c.h('uparm_l')[0]*.9)&(p[:,1]>c.h('hips')[1]-.35); return np.where(arm,(wr-q)@unit(wr-el)>.075,p[:,1]<nk[1]-.045)
def brigand():
    c=Creature('brigand','Brigand','people','surface',6,tex=2048,mass=78); H=1.77; c.radius=.32; g=np.random.default_rng(3)
    def face(p,n,k):
        pt=c.pts; s=k.skin.copy(); near=lambda x,r:np.exp(-(np.linalg.norm(p-x,axis=1)/r)**2); f=k.form; s=mix(s,'#8a5a44',.22); s=mix(s,'#a0503c',np.clip(near(pt['nose'],.022)*.5+.35*sum(near(pt['eye_'+q]+[.02*m,-.045,-.005],.028) for q,m in(('l',1),('r',-1))),0,.6))
        up_=pt['nose'][1]; b=step(up_-.004,up_-.022,p[:,1])*step(c.h('neck')[1]+.02,c.h('neck')[1]+.055,p[:,1])*(np.linalg.norm(p-c.h('head'),axis=1)<.20)*step(pt['ear_l'][2]-.005,pt['ear_l'][2]+.02,p[:,2]); lip=near(pt['mouth'],.017)*step(.012,.004,np.abs(p[:,1]-pt['mouth'][1])); b=b*(1-lip); s=mix(s,'#241a14',b*np.clip(.62+.6*nz(p,120),0,.9))
        for q,m in (('l',1),('r',-1)): e=pt['eye_'+q]; x=(p-e)*[m,1,1]; br=np.exp(-((x[:,1]-.020-.10*x[:,0]+3.5*x[:,0]**2)/.0052)**2)*step(-.024,-.014,x[:,0])*step(.034,.022,x[:,0])*(n[:,2]>-.2)*(p[:,2]>c.h('head')[2]); s=mix(s,'#1e150f',np.clip(br*(.9+.8*nz(p,190)),0,.92)); s=mix(s,'#4a2c28',near(e+[0,-.012,.006],.016)*.45)
        sc=c.pts['eye_r']+A([-.012,-.028,.0]); u=(p-sc)@unit([.25,1,0]); v=(p-sc)@unit([1,-.25,0]); scar=np.exp(-((v+.004*np.sin(u*90))/.0022)**2)*step(.034,.026,np.abs(u))*(p[:,2]>sc[2]-.02); s=mix(s,'#b8806e',scar*.8)
        s=s*(1-.35*np.clip(-k.cav,0,1)-.20*np.clip(-f[:,1],0,1))[:,None]; d=step(.05,.5,nz(p,8,3)+.35*step(1.0,.8,p[:,1])-.3*k.cav); s=mix(s,'#33261b',d*.42); gl=.26+.08*nz(p,60)-.1*d; return np.clip(s*.86,0,1),np.clip(gl,.05,.5)
    pt=human(c,H=H,gender=1,age=.60,muscle=.66,weight=.48,hunch=8,neckf=9,armdown=56,elbow=16,stance=5,toeout=10,curl_l=.40,curl_r=1.,skin='middleage_lightskinned_male_diffuse',tris=5600,skindetail=1.,paint=face,hide=lambda p:covered(c,p),
        prop={'hand':1.04,'neck':(.96,1.08)},face={'nose/nose-hump-incr':.9,'nose/nose-width2-incr':.6,'nose/nose-scale-horiz-incr':.4,'chin/chin-width-incr':.6,'chin/chin-cleft-incr':.5,'mouth/mouth-angles-down':.6,**LR('cheek/#-cheek-bones-incr',.7),**LR('cheek/#-cheek-volume-decr',.7),**LR('eyes/#-eye-bag-incr',.7),**LR('eyes/#-eye-height2-decr',.5),'eyebrows/eyebrows-trans-down':.7,'eyebrows/eyebrows-trans-forward':.6,EX+'eyebrows-left-down':.6,EX+'eyebrows-right-down':.5,'forehead/forehead-nubian-incr':.4})
    hy=c.h('hips')[1]; ky=c.h('shin_l')[1]; ch=c.h('chest'); nk=c.h('neck'); hz=c.h('hips')[2]; sh=c.h('uparm_l'); cs=torso_surf(c); hd=c.h('head'); mo=pt['mouth']
    for s in 'lr': c.eye(s,pt['eye_r_']*.985,pos=pt['eye_'+s],iris='#5a5a44',white='#c9bfae',pupil='round',psize=.36,isize=.60,veins=.45)
    # beard and stray hair
    X=c._hum['X']; bv=np.unique(c._hum['F']); N=c._hum['N']; q=X[bv]; ok=(q[:,1]<mo[1]-.006-.25*0+.30*np.maximum(0,np.abs(q[:,0])-.030))&(q[:,1]>c.h('head')[1]-.035)&(c._hum['W'][bv][:,[c.bi['head'],c.bi['jaw']]].sum(1)>.6)&(q[:,2]>pt['ear_l'][2]+.012)&(np.linalg.norm((q-mo)/[1.6,.75,1.],axis=1)>.0165)&(N[bv][:,1]<.75)&(q[:,2]<pt['nose'][2]-.012); j=g.choice(bv[ok],min(260,ok.sum()),replace=False); tuft(c,X[j]-N[j]*.002,N[j]*.42+A([0,-1.,.1])+g.normal(0,.10,(len(j),3)),g.uniform(.009,.018,len(j)),.017,lambda p:np.tile(col('#30231a'),(len(p),1)),row=0,seed=4,curl=.2,seg=2)
    # breeches, boots
    dress(c,'hose',lambda p,n,w:np.minimum(np.minimum(hy+.06-p[:,1],p[:,1]-(ky-.13)),(w(['hips','spine','thigh_l','thigh_r','shin_l','shin_r'])-.5)*.1),off=.012,smooth=10,push=lambda p,n:.010*crease(p,6,5),paint=cloth('#4b4236','#1f1a14',41,'cloth_linen',.10,hem=.3,hemh=.45,patches=((c.pts['surf']([.10,ky+.04,.2]),(.05,.055),'#5f4d3a'),)),tris=900,bump=lambda p:.007*crease(p,10,5))
    BL=leather('#4a3322','#1a110a',42,hem=.0,dirt='#3a2f22',gloss=.27)
    def BP(p,n,k): r,gl=BL(p,n,k); so=step(.016,.012,p[:,1]); r=mix(r,'#1c140d',so*.7+.8*step(.0035,.001,np.abs(p[:,1]-.017))); return r,gl
    boots(c,ky-.085,BP)
    # gambeson: quilted channels, long sleeves, skirt to the middle of the thigh
    oz=ch[2]
    zb=(cs([0,ch[1],.4],0)[2]+cs([0,ch[1],-.4],0)[2])/2; SG=[(c.h('uparm_l'),c.h('forearm_l')),(c.h('forearm_l'),c.h('hand_l'))]
    def quilt(p):
        """0 in the seams, 1 on the padded channels: upright on the trunk, along the arm on the sleeves"""
        arm=np.abs(p[:,0])>sh[0]+.012; q=sym(p); th=np.arctan2(p[:,0]/.165,(p[:,2]-zb)/.120); a=np.abs(np.sin(th*11+.25*np.sin(p[:,1]*9))); up_=np.linalg.norm(q-(SG[0][0]+SG[0][1])/2,axis=1)<np.linalg.norm(q-(SG[1][0]+SG[1][1])/2,axis=1); b=np.zeros(len(p))
        for i,(s0,s1) in enumerate(SG): D=unit(s1-s0); X_=unit(np.cross(D,[0,0,1])); Z_=np.cross(X_,D); v=q-s0; k_=up_==(i==0); b[k_]=np.abs(np.sin(np.arctan2(v@Z_,v@X_)*4))[k_]
        return np.minimum(np.where(arm,b,a)*1.9,1)**.6
    GB=lambda p:.0026*quilt(p)+.0055*crease(p,8,8)+.0004*nz(p,120)
    base_=cloth('#665d49','#332c20',43,'cloth_linen',.13,dirt='#2c2317',hem=hy-.26,hemh=.35,stain='#4a2a1c',patches=[(cs([.09,ch[1]+.02,.3],.024),(.045,.05),'#6a5a44'),(cs([-.10,hy+.10,.3],.024),(.05,.04),'#54503c'),(cs([-.05,ch[1]+.05,-.4],.024),(.06,.05),'#71583c')])
    def GP(p,n,k): r,gl=base_(p,n,k); z=quilt(p); r=r*(.80+.20*z)[:,None]; r=mix(r,'#2c2418',step(.05,.5,nz(p*[1,.7,1],3.4,16)+.3*step(ch[1],hy-.2,p[:,1]))*.45); return r,gl
    el=c.h('forearm_l'); wr=c.h('hand_l')
    def gr(p,n,w):
        q=sym(p); cuff=(wr-q)@unit(wr-el)-.045; v=np.where(p[:,2]>oz,.0,1.); return np.minimum(np.minimum(np.minimum(nk[1]+.020-p[:,1],np.where(np.abs(p[:,0])>sh[0]+.01,9.,p[:,1]-(hy+.045))),np.where(np.abs(p[:,0])>sh[0],cuff,9.)),(w(['hips','spine','chest','neck','uparm_l','uparm_r','forearm_l','forearm_r'])-.6)*.1)
    dress(c,'gambeson',gr,off=.026,smooth=44,push=lambda p,n:.004*crease(p,7,8),paint=GP,tris=2100,thick=.008,bump=GB)
    skirt(c,'gambeson_low',hy+.066,lambda t:hy-.245+.012*math.sin(t*5+1),off=.028,flare=.16,paint=GP,folds=.007,nf=7,thick=.010,slit=lambda t,y:abs(t)<.02+.45*max(0,hy+.0-y) or abs(abs(t)-math.pi)<.35*max(0,hy-.03-y),bump=GB,grid=(48,8),tris=900)
    bp=belt(c,hy+.072,off=.030,h=.040,name='belt',paint=leather('#3c2617','#140c07',44),thick=.005,n=36); bu=A([0,hy+.072,bp[0][2]+.008]); c.mesh('buckle',ringm(bu,(0,.05,1),.026,.0036,10,5),iron('#7a7468','#6b3d20',.25,2),rigid='hips'); c.mesh('tongue',tube('x',[bu+[.018,0,.002],bu+[.03,-.02,.004],bu+[.036,-.12,.004],bu+[.034,-.19,.0]],[.016,.016,.015,.008],6,flat=.25),leather('#3c2617','#140c07',44),bones=['hips','thigh_l'],p=3)
    pouch(c,bp[29]+[0,-.022,0],unit(bp[29]*[1,0,1]-[0,0,hz]),.075)
    sb=bp[8]+A([.012,-.02,0]); sd=unit(A([.12,-.86,-.42])); SL=.80; c.mesh('scabbard',blade(sb,sd,[0,0,1.],[(0,.030,.030,.012),(.02,.029,.029,.011),(SL*.6,.025,.025,.009),(SL*.94,.018,.018,.007),(SL,.004,.004,.003)]),leather('#33241a','#0f0a06',45),rigid='hips'); c.mesh('chape',blade(sb+sd*(SL-.07),sd,[0,0,1.],[(0,.0215,.0215,.0095),(.055,.0185,.0185,.0085),(.078,.004,.004,.004)]),iron('#7a7468','#6b3d20',.3,3),rigid='hips')
    hoodpart(c,cloth('#3f2c25','#1a120e',46,'cloth_tweed',.13,dirt='#231a12',hem=sh[1]-.08,hemh=.14),seed=3)
    for s in 'lr': wraps(c,'forearm_'+s,.60,.96,4,w=.034,off=.026 if 0 else .022,paint=leather('#3d2a1c','#140d08',47),seed=7,name='bracer_'+s)
    o,ax,fw=c.grip('r'); ax=ax if ax[2]>0 else -ax; L=.90; c.mesh('blade',blade(o+ax*.068,ax,fw,[(0,.0265,.0265,.0046),(.25,.0240,.0240,.0042),(.5,.0210,.0210,.0038),(.75,.0165,.0165,.0032),(.86,.0095,.0095,.0024),(L,.0006,.0006,.0006)]),iron('#9a9890','#6e3f22',.10,5),rigid='hand_r',dens=1.2)
    c.mesh('guard',tube('x',[o+ax*(.058+y)+fw*x for x,y in ((-.112,.014),(-.10,.006),(0,0),(.10,.006),(.112,.014))],[.0060,.0070,.0090,.0070,.0060],7),iron('#6a665e','#5e3318',.3,6),rigid='hand_r'); c.mesh('grip',tube('x',[o+ax*t for t in np.linspace(-.120,.054,12)],[.0120+.0008*(i%2)-.002*(i<4) for i in range(12)],8),leather('#2c1d14','#0e0805',7),rigid='hand_r'); c.mesh('pommel',sphere('x',.0225,10,7).move(0,-.0225,0).scale(1,1,.65).move(*(o-ax*.140)),iron('#6a665e','#5e3318',.3,8),rigid='hand_r')
    st=dict(pose={'hips@':(0,-.028,0),'hips':(2,0,0),'spine':(3,0,0),'head':(-3,0,0)},arm_l=(6,12,22),arm_r=(12,12,30),breath=1.5,sway=2.2,twitch=.12,stride=.66,step=1.06,waddle=3,bob=.017,swing=15,lean=3,runlean=12,runstep=.66,lift=.07)
    people_clips(c,st,hunch=8,neckf=9); swing_clips(c,st,reach=.12,T1=1.08,T2=1.2,jaw=14)
    def edge(P,t,u):                                       # looks along the blade, spits, looks round
        stand(P,st); k=ease((t-.4)/.6)*(1-ease((t-2.6)/.5)); r=ease((t-3.4)/.4)*(1-ease((t-5.2)/.5)); sp=max(0,1-abs(t-3.15)/.12); P.move('hips',.018*wave(u),-.006*(1+wave(u*3)),0); P.rot('chest',-1.4*wave(u*3)); P.rot('spine',2*k,-6*k+10*r,0); P.rot('uparm_r',-24*k,0,8*k); P.rot('forearm_r',-34*k,0,0); P.rot('head',10*k+12*sp,-16*k+34*r,4*k); P.rot('jaw',9*sp); 
        if k>0: point_weapon(P,unit(A([0,0,1.])*(1-k)*0+A([.30,1.0,.35])*k+(P.world('hand_r')[0]@ax)*(1-k)))
        P.rot('uparm_l',-26*k,0,-14*k); P.rot('forearm_l',-50*k); P.foot('leg_l'); P.foot('leg_r')
    clip(c,'idle2',6.,edge,True)
    return c
ALL=[brigand]
