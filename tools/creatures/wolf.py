"""Hunters of the den: a lean grey wolf and the mountain lion that is only sometimes home. One builder, two animals: every bone, muscle and colour comes from its own table."""
from creatures.quad import *
def hunter(id,name,K):
    cat=K['cat']; c=Creature(id,name,'animals','den',K['hp'],tex=2048,mass=K['mass']); J=K['J']; c.radius=K['radius']; quad_bones(c,J,K['H']); hd=A(J['head']); ey=A(J['eye']); HS=K['hs']; E0=A(K['earbase']); th0,sh0=A(J['thigh']),A(J['uparm'])
    def headf(p):
        a=(p-hd)/HS; q=sym(a)
        if not cat:
            d=ell(a,(0,.016,.030),(.058,.056,.080)); d=smin(d,ell(q,(.044,-.016,.020),(.036,.050,.060)),.02); d=smin(d,chain(a,[(0,.010,.080),(0,.000,.150),(0,-.003,.218)],[.045,.0345,.0275],.01),.022); d=smin(d,chain(a,[(0,-.016,.100),(0,-.018,.208)],[.038,.0265],.01),.012)
            d=smin(d,chain(q,[(.018,.052,.078),(.040,.036,.090)],[.013,.010],.01),.012); d=smax(d,-ell(q,(.046,.024,.104),(.011,.009,.013)),.006); d=smin(d,ell(a,(0,.004,.247),(.0155,.0135,.012)),.004); d=smax(d,-chain(q,[(.006,.004,.262),(.012,.002,.254)],[.0034,.0026],.002),.002)
            j=chain(a,[(0,-.038,.020),(0,-.045,.120),(0,-.041,.205)],[.036,.0215,.0135],.015); mo=smax(ell(a,(0,-.0325,.170),(.05,.0026,.098)),.085-a[:,2],.004)
        else:
            d=ell(a,(0,.020,.020),(.070,.066,.080)); d=smin(d,ell(q,(.050,-.014,.030),(.036,.044,.050)),.02); d=smin(d,chain(a,[(0,.016,.070),(0,.000,.110),(0,-.008,.140)],[.046,.036,.031],.01),.020); d=smin(d,ell(q,(.021,-.017,.136),(.027,.022,.026)),.008)
            d=smin(d,chain(q,[(.016,.050,.076),(.040,.042,.076)],[.014,.012],.01),.012); d=smax(d,-ell(q,(.042,.026,.096),(.013,.011,.014)),.006); d=smin(d,ell(a,(0,.006,.163),(.0165,.012,.010)),.004); d=smax(d,-chain(q,[(.006,.004,.176),(.012,.003,.168)],[.0032,.0026],.002),.002)
            j=chain(a,[(0,-.042,.020),(0,-.050,.090),(0,-.046,.135)],[.040,.028,.020],.015); mo=smax(ell(a,(0,-.0355,.115),(.05,.0026,.075)),.060-a[:,2],.004)
        d=smin(d,j,.003); return smax(d,-mo,.0025)*HS
    ML=(-.0325,.085,.170,.098) if not cat else (-.0355,.060,.115,.075)
    def earl(p,m):
        a=((p-hd)/HS-E0*[m,1,1])@R3(*[v*(1 if i==0 else m) for i,v in enumerate(K['earrot'])]); L,W=K['earsize']; t=np.clip(a[:,1]/L,0,1); w=W*((1-t**1.6) if not cat else np.sqrt(np.clip(1-(t*.98)**2.4,0,1)))+.002; d=np.maximum(np.hypot(a[:,0]/w,a[:,2]/(w*.62))-1,-1)*w*.62; d=smax(d,np.abs(a[:,1]-L*.45)-L*.56,.006); return smax(d,-(np.hypot(a[:,0]/(w*.74),(a[:,2]-w*.50)/(w*.62))-1)*w*.5,.003)*HS
    g_=K['girth']
    def leg(p,m):
        q=p*[m,1,1]; P=lambda n:A(J[n]); s,u,f,h,t=P('sh'),P('uparm'),P('forearm'),P('hand'),P('toe'); r=lambda *v:[x*g_ for x in v]
        d=chain(q,[s+[.012,-.03,0],u,f],r(.058,.056,.047),.03); d=smin(d,ell(q,(u*.55+f*.45)+[.004,.03,-.02],A([.042,.095,.075])*g_),.03); d=smin(d,chain(q,[f,f*.6+h*.4,h,t+[0,.012,-.02]],r(.045,.036,.0275,.0275),.02),.02); d=smin(d,ell(q,f+[.0,.015,-.035],A([.022,.030,.024])*g_),.015)
        pw=K['paw']; w=ell(q,t+[0,.006,-.005],A([.036,.030,.048])*pw)
        for i in range(4): x=(i-1.5)*.0165*pw; w=smin(w,ell(q,t+[x,-.006,.040*pw-.55*abs(x)],A([.0112,.0185,.022])*pw),.005)
        d=smin(d,w,.012)
        a,k,o,b=P('thigh'),P('shin'),P('foot'),P('btoe'); e=chain(q,[a+[0,.0,.01],a*.5+k*.5,k],r(.092,.082,.056),.03); e=smin(e,ell(q,a*.55+o*.10+k*.35+[0,.03,-.05],A([.045,.12,.075])*g_),.03); e=smin(e,chain(q,[k,k*.6+o*.4+[0,0,-.012],o],r(.052,.040,.0225),.02),.02); e=smin(e,ell(q,o+[0,.006,-.010],A([.018,.026,.018])*g_),.012); e=smin(e,chain(q,[o,b*.55+o*.45,b+[0,.012,-.02]],r(.0240,.0225,.0260),.015),.01)
        w=ell(q,b+[0,.004,-.005],A([.032,.027,.044])*pw)
        for i in range(4): x=(i-1.5)*.0150*pw; w=smin(w,ell(q,b+[x,-.007,.036*pw-.55*abs(x)],A([.0102,.0170,.020])*pw),.005)
        e=smin(e,w,.012); return smax(np.minimum(d,e),-p[:,1]+.001,.004)
    tail=[A(v) for v in J['tail']]; ts_=list(spline([tail[0]+A([0,-.005,.05])]+tail[1:],12))
    def body(p):
        d=None
        for ce,r,k in K['mass_']: x=ell(p,ce,r); d=x if d is None else smin(d,x,k)
        d=smin(d,chain(p,K['neck_'][0],K['neck_'][1],.04),.05); return smin(d,chain(p,ts_,np.interp(np.linspace(0,1,12),np.linspace(0,1,len(K['tailr'])),K['tailr']),.02),.045)
    fl=flowfield(c,side=.55); fur=K['fur']
    def sdf(p):
        d=smin(body(p),np.minimum(leg(p,1),leg(p,-1)),.035); near=np.linalg.norm(p-(hd+A([0,0,.08])),axis=1)<.27; h=np.full(len(p),9.)
        if near.any(): h[near]=smin(headf(p[near]),np.minimum(earl(p[near],1),earl(p[near],-1)),.008)
        d=smin(d,h,.028); s=step(hd[2]+.08,hd[2]-.08,p[:,2])*step(.18,.45,p[:,1]); return d-fur*s*(1+.6*noise3(p*[24,13,24])+.4*noise3(p*[52,26,52]+4))
    my,mz0,_,_=ML; c.jawdef=(hd+A([0,my,mz0-.045])*HS,hd+A([0,my,mz0+.03])*HS,.003,'head')
    def skinbits(p,n,k,r,g):
        a=(p-hd)/HS; nz_=.247 if not cat else .164; no=step(.0025,-.0015,ell(a,(0,.005,nz_),(.0185,.0160,.015))); r=mix(r,mix('#141110','#2a2422',.5+nz(p,120)) if not cat else mix('#4a302b','#261815',.5+nz(p,120)),no); g=np.where(no>.5,.6,g)
        mo=ell(a,(0,my,ML[2]),(.055,.0052,ML[3]+.004)); lip=step(.0042,.0008,np.abs(mo))*(a[:,2]>mz0); r=mix(r,'#0f0b0a',lip*.9); ins=(mo<.0004)&(a[:,2]>mz0); r=mix(r,mix('#7a3c3a','#3a1516',.5+nz(p,60)+.8*step(mz0+.05,mz0,a[:,2])),ins*1.); g=np.where(ins,.6,g)
        q=sym(p); e=np.linalg.norm((q-ey)/[1.2,.85,1.],axis=1); r=mix(r,'#0b0908',step(.0165*HS,.0105*HS,e)*.95); ie=0*e
        for m in (1,-1): v=((p-hd)/HS-E0*[m,1,1])@R3(*[x*(1 if i==0 else m) for i,x in enumerate(K['earrot'])]); L,W=K['earsize']; ie=np.maximum(ie,step(W*.80,W*.5,np.abs(v[:,0])/(np.clip(1-v[:,1]/L,.05,1)))*(v[:,2]>-.002)*(v[:,1]>.006)*(v[:,1]<L)*(np.abs(v[:,2])<W*1.2))
        r=mix(r,K['earin'],ie*.6); r=mix(r,'#1a1614',step(-.5,-.8,n[:,1])*step(.02,.008,p[:,1])); d=step(.14,.01,p[:,1])*(.4+nz(p,12,9)); r=mix(r,'#3a3024',np.clip(d,0,1)*.4); return np.clip(r,0,1),g
    colour=lambda p,n:K['colour'](p,n,(p-hd)/HS)
    P,B=fur_paint(c,fl,colour,f=K['ff'],h=K['fh'],gloss=.17,extra=skinbits,clump=K['clump']); bm=lambda p:B(p)*(1-.8*np.clip(step(.10,.15,((p-hd)/HS)[:,2])*(p[:,1]>.4)+step(.10,.04,p[:,1]),0,1))
    lo=A([-.24,-.01,min(t[2] for t in tail)-.10]); hi=A([.24,K['H']+.30,J['nose'][2]+.10]); c.part('body',sdf,lo,hi,.0068,7000,P,bump=bm,focus=[(hd+A([0,0,.08])*HS,.145*HS,7),(hd+A([0,.10,0])*HS,.08,3),((0,.03,J['toe'][2]),.13,1.6)],p=3.4)
    at=lambda x,y,z:hd+A([x,y,z])*HS
    for s,m in (('l',1),('r',-1)): e=ey*[m,1,1]; c.eye(s,.0118*HS,iris=K['iris'],white='#2a1c10',pupil='round',psize=.36,isize=.95,look=(m*(.45 if cat else .55),.02,.8),pos=e-A([m*.0085,.001,.0070])*HS,veins=0.,glow=.06); c.parts[-1]['shade']=.2
    T,T2=Mesh(),Mesh(); tp=lambda p,n,k:(mix('#d2c6a0','#6a5432',np.clip(.3+.8*nz(p,80)-.5*k.cav,0,1)),.5); zf=.214 if not cat else .138; x0=.0125 if not cat else .0150
    for m in (1,-1):
        T+=tube('x',[at(m*x0,my+.006,zf),at(m*x0*1.05,my-.004,zf+.003),at(m*x0*.96,my-.0175,zf-.003)],A([.0040,.0036,.0005])*HS,5); T2+=tube('x',[at(m*x0*.80,my-.007,zf-.006+.012),at(m*x0*.88,my+.003,zf+.009),at(m*x0*.9,my+.014,zf+.008)],A([.0036,.0031,.0005])*HS,5)
        for i in range(4): z=zf-.028-.019*i*(1 if not cat else .6); x=x0+.004*(i+1); T+=tube('x',[at(m*x*.94,my+.006,z),at(m*x*.94,my-.0075,z)],A([.0044,.0008])*HS,4); T2+=tube('x',[at(m*x*.9,my-.008,z+.006),at(m*x*.9,my+.006,z+.006)],A([.0040,.0008])*HS,4)
    c.mesh('teeth_up',T,tp,rigid='head',dens=1.4); c.mesh('teeth_low',T2,tp,rigid='jaw',dens=1.4); c.mesh('tongue',tube('x',[at(0,my-.012,mz0+.0),at(0,my-.007,(mz0+zf)/2),at(0,my-.008,zf-.012)],A([.014,.0155,.008])*HS,7,flat=.45),lambda p,n,k:(mix('#93504e','#4a2024',.4+nz(p,60)),.55),rigid='jaw')
    cl=lambda p,n,k:(mix('#2a251f','#6a5f4e',np.clip(.35+.9*nz(p,60),0,1)),.4); pw=K['paw']; ct=K['clawlen']; paw_claws(c,([A(J['toe'])+[(i-1.5)*.0165*pw,-.008,.056*pw-.55*abs((i-1.5)*.0165*pw)] for i in range(4)],ct,.0036),([A(J['btoe'])+[(i-1.5)*.0150*pw,-.009,.050*pw-.55*abs((i-1.5)*.0150*pw)] for i in range(4)],ct*.9,.0034),cl)
    if K['cards']:
        n,L,w=K['cards']; fur_cards(c,'body',sdf,fl,colour,n,lambda p,q:K['where'](p,q)*step(hd[2]+.06*HS,hd[2]+.02*HS,p[:,2])*step(.13,.22,p[:,1])*(np.linalg.norm(sym(p)-(hd+(E0+[.006,.05,0])*HS),axis=1)>.062*HS),L,np.full(n,w),seed=5,lift=K['lift'],curl=.22)
    hunter_clips(c,K); return c
def hunter_clips(c,K):
    cat=K['cat']; S=c.H/1.15; Sv=lambda *v:tuple(x*S for x in v); st=dict(pose=K['pose']); B=lambda **k:qpose(st,**k); F=lambda **k:qpose(st,plant=False,**k); nt=len([b for b in c.bones if b['n'].startswith('tail')]); tl=lambda P,x,y:[P.rot(f'tail{i+1}',x if i==0 else x*.35,y*(1+.4*i),0) for i in range(nt)]
    def ears(P,b): [P.rot('ear_'+s,-b*.55,m*b*.4,m*b*.35) for s,m in (('l',-1),('r',1))]                    # b>0 laid back
    def idle(P,t,u):
        w,b=wave(u),wave(u*3); base_(P,st); P.move('hips',.012*S*w,-.004*S*(1+b),0); P.rot('spine',.7*b,2*w,0); P.rot('chest',-1.1*b,2*w,0); P.rot('neck',1.5*b,8*wave(u,.2),0); P.rot('head',2*wave(u*2,.3),12*wave(u,.22),3*w); P.rot('jaw',(1.5+1.5*b) if not cat else 1.5*max(0,b)); k=max(0,wave(u*2,.6))**14; ears(P,-8*k); tl(P,2*b,(9 if cat else 5)*wave(u*(2 if cat else 1))); plant4(P)
    clip(c,'idle',4.4,idle,True)
    def idle2(P,t,u):                                     # head low, weight forward, growls; the lion lashes its tail
        k=ease(t/.6)*(1-ease((t-3.6)/.7)); g=wave(t*12)*k; base_(P,st); P.move('hips',.02*S*wave(u*2)*k,-.05*S*k,.03*S*k); P.rot('hips',4*k); P.rot('chest',7*k,5*wave(u*2)*k,0); P.rot('neck',15*k,-6*wave(u*2)*k,0); P.rot('head',-15*k+.8*g,6*wave(u*2)*k,2*wave(u*2)); P.rot('jaw',8*k+.8*g); ears(P,46*k); tl(P,(-14 if cat else 10)*k,(26 if cat else 4)*wave(t*1.1)*k); plant4(P,dict(leg_fl=Sv(0,0,.09*k)+(0,),leg_br=Sv(0,0,-.05*k)+(0,)))
    clip(c,'idle2',4.3,idle2,True)
    ph=dict(leg_bl=0.,leg_fl=.76,leg_br=.5,leg_fr=.26); W=K['walk']
    def wk(P,u):
        a=2*math.pi*u; P.move('hips',.012*S*math.sin(a),-.028*S-.010*S*math.cos(2*a+.6),0); P.rot('hips',1.2*math.sin(2*a),4*math.cos(a),-3*math.sin(a)); P.rot('spine',0,-4*math.cos(a),1.5*math.sin(a)); P.rot('chest',-1.5*math.sin(2*a+1.),-4*math.cos(a),2.5*math.cos(a+.3)); P.rot('neck',W[4]+2*math.sin(2*a+1.2),3*math.cos(a),0); P.rot('head',W[5]-2*math.sin(2*a+1.),2*math.cos(a),0); P.rot('jaw',0 if cat else 4); tl(P,2*math.sin(2*a),7*math.sin(a))
        for s in 'lr': P.rot('shoulder_'+s,-14*math.cos(2*math.pi*(u+ph['leg_f'+s]-.30)+math.pi*1.6),0,0)
    quad_gait(c,'walk',W[0],ph,W[1],W[2],W[3],st,wk,roll=20,hind=.6)
    pr=dict(leg_br=0.,leg_bl=.90,leg_fr=.54,leg_fl=.42); R=K['run']
    def rn(P,u):
        a=2*math.pi*u; g=math.cos(a-.4); P.move('hips',0,-.030*S+.045*S*math.sin(a+.9),.04*S*math.sin(a)); P.rot('hips',8*math.sin(a+.2)+4*g,2*math.sin(a),0); P.rot('spine',-13*g-2); P.rot('chest',-11*g-4*math.sin(a+.2),0,2*math.sin(a)); P.rot('neck',12+4*g-8*math.sin(a+.2)); P.rot('head',-8+4*g-2*math.sin(a)); P.rot('jaw',12); ears(P,40); tl(P,-26+8*math.sin(a),4*math.sin(a))
        for s in 'lr': P.rot('shoulder_'+s,-24*math.cos(2*math.pi*(u+pr['leg_f'+s]-.2)),0,0)
    quad_gait(c,'run',R[0],pr,R[1],R[2],R[3],st,rn,roll=22,froll=56,hind=.35)
    def sniff(P,t,u):
        k=ease(t/.7)*(1-ease((t-3.2)/.7)); n=wave(t*4)*k; base_(P,st); P.move('hips',0,-.05*S*k,.03*S*k); P.rot('chest',16*k,6*wave(u*2)*k,0); P.rot('neck',44*k+1.5*n,16*wave(u*2)*k,0); P.rot('head',-8*k+2*n,8*wave(u*2,.1)*k,0); tl(P,0,5*wave(u*2)); plant4(P,dict(leg_fl=Sv(0,0,.10*k)+(0,),leg_fr=Sv(0,0,-.06*k)+(0,)))
    clip(c,'sniff',4.,sniff,True)
    def eat(P,t,u):
        ch=max(0,wave(u*8)); tg=max(0,wave(u*2,.6))**6; base_(P,st); P.move('hips',0,-.06*S,.03*S); P.rot('chest',20,4*wave(u),0); P.rot('neck',48-10*tg,6*wave(u),0); P.rot('head',-4-14*tg+3*ch,10*wave(u*2)*tg,14*wave(u)); P.rot('jaw',14*ch+3); ears(P,16*tg); tl(P,4,4*wave(u)); plant4(P,dict(leg_fl=Sv(.02,0,.13)+(0,),leg_fr=Sv(-.02,0,-.03)+(0,)))
    clip(c,'eat',4.,eat,True)
    if not cat:
        def howl(P,t,u): k=ease(t/.8)*(1-ease((t-3.3)/.8)); o=ease((t-.7)/.3)*(1-ease((t-3.1)/.3)); base_(P,st); P.rot('chest',-8*k); P.rot('neck',-26*k+1.2*wave(t*2)*o,0,0); P.rot('head',-36*k,3*wave(t*.7)*k,0); P.rot('jaw',17*o); ears(P,40*k); tl(P,6*k,0); plant4(P)
        clip(c,'howl',4.2,howl,events={'howl':.9})
    else:
        def roar(P,t,u): k=ease(t/.35)*(1-ease((t-1.6)/.5)); o=snap((t-.35)/.12)*(1-ease((t-1.35)/.25)); base_(P,st); P.move('hips',0,-.09*S*k,-.05*S*k); P.rot('chest',8*k); P.rot('neck',6*k,3*wave(t*7)*o,0); P.rot('head',-14*k,2*wave(t*9)*o,3*wave(t*5)*o); P.rot('jaw',38*o); ears(P,58*k); tl(P,-10*k,20*wave(t*1.6)*k); plant4(P)
        clip(c,'roar',2.1,roar,events={'roar':.4})
    # leap and bite: crouch, off the ground, teeth
    keyed(c,'atk1',1.05,[(0,B()),(.36,B(body=Sv(0,-.20,-.16),hips=(5,0,0),chest=(6,0,0),neck=(-6,0,0),head=(0,0,0),jaw=(10,0,0),ear_l=(-24,0,0),ear_r=(-24,0,0))),(.54,F(body=Sv(0,.10,.24),hips=(-16,0,0),spine=(-6,0,0),chest=(4,0,0),neck=(14,0,0),head=(-14,0,0),jaw=(36,0,0),uparm_l=(-46,0,6),uparm_r=(-52,0,-6),forearm_l=(-34,0,0),forearm_r=(-26,0,0),thigh_l=(38,0,0),thigh_r=(32,0,0),shin_l=(-26,0,0),shin_r=(-26,0,0),foot_l=(30,0,0),foot_r=(30,0,0),tail1=(-20,0,0)),'snap'),(.61,F(body=Sv(0,.06,.26),hips=(-10,0,0),spine=(-4,0,0),chest=(6,0,0),neck=(22,0,0),head=(-8,0,8),jaw=(2,0,0),uparm_l=(-40,0,6),uparm_r=(-46,0,-6),forearm_l=(-16,0,0),forearm_r=(-10,0,0),thigh_l=(34,0,0),thigh_r=(28,0,0),shin_l=(-20,0,0),shin_r=(-20,0,0),foot_l=(30,0,0),foot_r=(30,0,0)),'lin'),(.76,B(body=Sv(0,-.13,.12),hips=(4,0,0),chest=(8,0,0),neck=(12,-14,0),head=(-4,-12,-12),jaw=(3,0,0)),'in'),(1.05,B())],events={'hit':.56})
    if cat: keyed(c,'atk2',.95,[(0,B()),(.28,B(body=Sv(-.04,-.06,-.12),hips=(-14,5,0),spine=(-6,10,0),chest=(-6,12,6),neck=(6,-10,0),head=(2,-12,0),jaw=(16,0,0),ear_l=(-26,0,0),ear_r=(-26,0,0),leg_fl_=Sv(.20,.62,.12)+(40,))),(.40,B(body=Sv(.05,-.08,.16),hips=(-2,-7,0),spine=(4,-14,0),chest=(6,-18,-6),neck=(-6,18,0),head=(-6,16,0),jaw=(32,0,0),leg_fl_=Sv(-.20,.38,.46)+(10,)),'snap'),(.54,B(body=Sv(.05,-.11,.13),spine=(6,-14,0),chest=(8,-18,-6),neck=(-4,18,0),head=(-8,16,0),jaw=(12,0,0),leg_fl_=Sv(-.24,.08,.30)+(0,)),'out'),(.95,B())],events={'hit':.38})
    else: keyed(c,'atk2',.8,[(0,B()),(.24,B(body=Sv(0,-.08,-.14),chest=(6,0,0),neck=(-10,12,0),head=(6,8,0),jaw=(12,0,0),ear_l=(-24,0,0),ear_r=(-24,0,0))),(.35,B(body=Sv(0,-.05,.20),chest=(5,0,0),neck=(22,-6,0),head=(-18,0,0),jaw=(38,0,0),leg_fl_=Sv(0,0,.18)+(0,)),'snap'),(.41,B(body=Sv(0,-.06,.20),chest=(6,0,0),neck=(24,-8,0),head=(-12,0,8),jaw=(2,0,0),leg_fl_=Sv(0,0,.18)+(0,)),'lin'),(.54,B(body=Sv(0,-.10,.02),chest=(4,-6,0),neck=(16,-22,0),head=(-6,-16,-16),jaw=(3,0,0),leg_fl_=Sv(0,0,.18)+(0,))),(.8,B())],events={'hit':.37})
    quad_react(c,st,.85); h=next(k for k in c.clips if k['name']=='hit_l'); c.clips.append({**h,'name':'hit'})
    legs=dict(uparm_l=(-16,0,-10),forearm_l=(-10,0,0),uparm_r=(8,0,-4),forearm_r=(-22,0,0),hand_l=(26,0,0),hand_r=(30,0,0),thigh_l=(8,0,-16),shin_l=(-10,0,0),foot_l=(14,0,0),thigh_r=(-18,0,-4),shin_r=(12,0,0),foot_r=(16,0,0))
    side=F(body=Sv(.06,-.55,0),hips=(0,0,91),spine=(4,0,0),chest=(4,0,-4),neck=(14,0,6),head=(4,0,4),jaw=(13,0,0),**legs)
    keyed(c,'die',1.9,[(0,B()),(.16,B(body=Sv(.03,-.05,-.08),neck=(-20,16,0),head=(-16,12,8),jaw=(32,0,0)),'snap'),(.48,B(body=Sv(-.04,-.18,0),hips=(3,-4,-6),chest=(12,-4,0),neck=(16,-14,0),head=(10,-10,-8),jaw=(18,0,0),leg_fr_=Sv(0,0,-.14)+(0,),leg_fl_=Sv(.05,0,.08)+(0,))),(.92,F(body=Sv(.05,-.48,0),hips=(3,0,70),spine=(4,0,4),chest=(4,0,2),neck=(12,0,10),head=(4,0,4),jaw=(16,0,0),**{**legs,'uparm_l':(-24,0,10),'thigh_l':(-6,0,8)}),'in'),(1.08,F(body=Sv(.06,-.55,0),hips=(0,0,95),spine=(4,0,0),chest=(4,0,-6),neck=(10,0,-2),head=(2,0,-4),jaw=(15,0,0),**{**legs,'uparm_l':(-18,0,2),'thigh_l':(4,0,-4)}),'out'),(1.35,side),(1.9,side)])
    def sleep(P,t,u):                                     # lies on its belly, head down on the paws
        b=wave(u*2); base_(P,st); P.move('hips',0,-K['lie'],0); P.rot('hips',2,0,7); P.rot('spine',2+b,-10,0); P.rot('chest',3-1.4*b,-12,0); P.rot('neck',30+b,-16,0); P.rot('head',-14,-12,-8); P.rot('jaw',0); ears(P,8*max(0,wave(u*3))**14); tl(P,-34 if not cat else -30,30); P.foot('leg_fl',*Sv(-.02,.0,.34)); P.foot('leg_fr',*Sv(-.03,.0,.26)); fl_=.215 if not cat else .185; [P.foot(l,m*.035,-fl_*.27,fl_*1.12,-62,0,pole=(m*.35,-.25,1)) for l,m in (('leg_bl',1),('leg_br',-1))]
    clip(c,'sleep',7.,sleep,True); c._lay=[('die',.90,1),('sleep',0.,'trunk')]
def wolf():
    J=dict(hips=(0,.690,-.40),spine=(0,.715,-.20),chest=(0,.705,.04),neck=(0,.720,.28),head=(0,.845,.50),nose=(0,.840,.775),jaw=(0,.815,.55),chin=(0,.800,.73),ear=(.046,.925,.50),eartip=(.066,1.00,.495),eye=(.0405,.873,.612),
        sh=(.058,.765,.20),uparm=(.085,.560,.315),forearm=(.096,.445,.165),hand=(.086,.150,.195),toe=(.090,.034,.255),thigh=(.072,.655,-.42),shin=(.104,.440,-.275),foot=(.084,.215,-.555),btoe=(.090,.034,-.455),tail=[(0,.70,-.56),(0,.60,-.70),(0,.45,-.77),(0,.31,-.79)],
        r=dict(hips=.12,spine=.12,chest=.14,neck=.10,head=.08,ear=.025,shoulder=.055,uparm=.055,forearm=.038,hand=.034,thigh=.075,shin=.042,foot=.030,tail=.035))
    def colour(p,n,a):
        m=nz(p,4.5,3)+.45*nz(p,14,4); y=p[:,1]+.06*m; back=step(.66,.76,y)*(p[:,2]<.62); pale=step(.56,.42,y); lo=mix(mix('#3a3631','#2a2724',.5+m),'#6e6455',pale); hi=mix(mix('#87807a','#80756a',.5+m),'#b0a798',pale); lo=mix(lo,'#100f0f',back*.85); hi=mix(hi,'#4e4a48',back*.75)
        ck=step(.0,-.025,a[:,1]+.25*np.maximum(0,.05-a[:,2]))*(a[:,2]>-.03)*(p[:,1]>.70); mz=step(.08,.12,a[:,2])*step(.022,.0,a[:,1]-.3*np.maximum(0,.16-a[:,2])); w=np.maximum(ck,mz)*(p[:,2]>.5); lo=mix(lo,'#8a8274',w*.8); hi=mix(hi,'#cdc4b4',w*.8); br=step(.02,.05,a[:,1])*(a[:,2]>.09)*(p[:,2]>.5); lo=mix(lo,'#3a342e',br*.6); hi=mix(hi,'#6e6458',br*.5)
        tt=step(.42,.33,p[:,1])*(p[:,2]<-.68); lo=mix(lo,'#0c0b0b',tt*.9); hi=mix(hi,'#2a2624',tt*.9); leg=step(.40,.30,p[:,1])*(p[:,2]>-.68); lo=mix(lo,'#6a5c48',leg*.6); hi=mix(hi,'#a0937f',leg*.6); return lo,hi
    def where(p,n): d=p[:,1]; ruff=2.4*np.exp(-((p[:,2]-.38)/.12)**2)*(d>.50); ch=1.6*np.exp(-(np.linalg.norm(p-A([0,.52,.30]),axis=1)/.13)**2); tail=4.*(p[:,2]<-.60); bel=1.6*step(.56,.48,d)*(d>.36)*(np.abs(p[:,2])<.3); but=1.6*np.exp(-(np.linalg.norm(sym(p)-A([.07,.52,-.50]),axis=1)/.10)**2); return .5+ruff+ch+tail+bel+but+.8*step(.74,.80,d)
    return hunter('wolf','Grey wolf',dict(cat=0,hp=11,mass=42,H=.82,radius=.34,J=J,hs=1.02,earbase=(.044,.058,.0),earrot=(-6,20,-17),earsize=(.078,.034),girth=.94,paw=.98,clawlen=.020,fur=.010,
        mass_=[((0,.605,.130),(.112,.172,.230),0),((0,.700,.150),(.080,.090,.200),.05),((0,.640,-.130),(.098,.118,.240),.07),((0,.660,-.38),(.096,.112,.150),.06),((0,.590,.290),(.105,.120,.085),.05)],neck_=([(0,.665,.24),(0,.765,.39),(0,.840,.49)],[.128,.108,.076]),tailr=[.040,.050,.055,.022],
        colour=colour,ff=330,fh=.0015,clump=34,earin='#8a7768',iris='#c08a28',cards=(1250,lambda p:np.where(p[:,2]<-.60,.10,np.interp(p[:,2],[-.6,.2,.38,.50,.55],[.060,.060,.085,.055,.030]))*np.interp(p[:,1],[.2,.4],[.45,1.]),.042),where=where,lift=.24,pose={'neck':(6,0,0),'head':(4,0,0),'jaw':(-7,0,0),'tail1':(6,0,0)},walk=(.92,.62,.075,.62,10,-4),run=(.48,1.05,.15,.30),lie=.42))
def lion():
    J=dict(hips=(0,.640,-.46),spine=(0,.645,-.22),chest=(0,.625,.06),neck=(0,.645,.31),head=(0,.735,.50),nose=(0,.735,.685),jaw=(0,.690,.545),chin=(0,.680,.64),ear=(.054,.810,.50),eartip=(.074,.850,.495),eye=(.0415,.7650,.6030),
        sh=(.066,.690,.21),uparm=(.092,.505,.330),forearm=(.104,.390,.175),hand=(.094,.115,.205),toe=(.098,.036,.262),thigh=(.080,.590,-.48),shin=(.114,.390,-.325),foot=(.092,.185,-.610),btoe=(.098,.036,-.500),tail=[(0,.64,-.62),(0,.50,-.76),(0,.31,-.84),(0,.19,-.98),(0,.20,-1.14)],
        r=dict(hips=.13,spine=.12,chest=.14,neck=.09,head=.08,ear=.025,shoulder=.062,uparm=.062,forearm=.045,hand=.040,thigh=.085,shin=.050,foot=.036,tail=.030))
    def colour(p,n,a):
        m=nz(p,4.,3)+.4*nz(p,13,4); y=p[:,1]+.05*m; pale=.8*step(.56,.26,y)*(p[:,2]>-.62); back=step(.62,.72,y)*(p[:,2]<.5); lo=mix(mix('#55432f','#443526',.5+m),'#7c6e58',pale); hi=mix(mix('#94795c','#80664a',.5+m),'#b3a48a',pale); lo=mix(lo,'#3e2c1e',back*.6); hi=mix(hi,'#735840',back*.5)
        hd_=p[:,2]>.52; w=step(.0,-.02,a[:,1])*(a[:,2]>.02)*hd_; lo=mix(lo,'#a89a84',w*.85); hi=mix(hi,'#dcd0bc',w*.85); q=sym(a); mk=np.exp(-(np.linalg.norm((q-A([.036,-.004,.138]))/[1,1.3,1],axis=1)/.013)**2)*hd_; tt=(p[:,2]<-1.02); lo=mix(lo,'#0f0c0a',np.maximum(mk*.85,tt*.9)); hi=mix(hi,'#2a2018',np.maximum(mk*.8,tt*.85)); er=(a[:,1]>.075)*(n[:,2]<.1)*(p[:,2]>.42); lo=mix(lo,'#1a1410',er*.6); hi=mix(hi,'#3a2e24',er*.6); return lo,hi
    def where(p,n): d=p[:,1]; return .15+1.2*step(.46,.40,d)*(d>.30)*(np.abs(p[:,2])<.3)+1.*np.exp(-((p[:,2]-.42)/.09)**2)+.9*(p[:,2]<-1.0)+.5*step(.66,.70,d)
    return hunter('lion','Mountain lion',dict(cat=1,hp=15,mass=62,H=.74,radius=.36,J=J,hs=1.09,earbase=(.050,.058,.0),earrot=(-8,26,-30),earsize=(.046,.028),girth=1.08,paw=1.20,clawlen=.012,fur=.004,
        mass_=[((0,.540,.140),(.112,.150,.240),0),((0,.620,.150),(.085,.080,.200),.05),((0,.560,-.150),(.108,.122,.260),.07),((0,.595,-.44),(.105,.110,.160),.06),((0,.530,.300),(.110,.115,.085),.05)],neck_=([(0,.585,.27),(0,.665,.39),(0,.728,.49)],[.112,.092,.074]),tailr=[.036,.026,.024,.025,.022],
        colour=colour,ff=420,fh=.0009,clump=30,earin='#a08a78',iris='#a89a3a',cards=(420,lambda p:np.full(len(p),.034),.030),where=where,lift=.12,pose={'neck':(4,0,0),'head':(2,0,0),'jaw':(-10,0,0)},walk=(1.05,.64,.070,.64,8,-4),run=(.50,1.15,.15,.30),lie=.385))
ALL=[wolf,lion]
