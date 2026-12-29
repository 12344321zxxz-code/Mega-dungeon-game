"""Pall, curtain, tribe cloth, rags. python3 tools/props/cloths.py [id ...]"""
from pl import *
S0=1024
def bump_small(u,v,seed,f=9.,h=.004,ani=(1,.6)): return .45*h*creases(u,v,f*.8,seed,ani)
def slit(u,v,a,b,w):
    """a tear from a (open, w wide) to b (closed): >0 outside of it"""
    a,b=A(a,float),A(b,float); d=b-a; L=np.linalg.norm(d); d/=L; t=((u-a[0])*d[0]+(v-a[1])*d[1])/L; e=np.abs(-(u-a[0])*d[1]+(v-a[1])*d[0]+min(.012,w*.35)*np.sin(t*11)); q=e-w*np.clip(1-t,0,1)**.7; return np.where((t>-.1)&(t<1),q,np.maximum(q,(np.maximum(-.1-t,t-1))*L))
def finish(id,c,mat,dye,note,origin,seed=0,S=S0,thick=.004,occ=None,fade=.5,dirt=.6,low=None,moth=(24,5),stains=3,fr=.035,wind=None,paint=None,crease=(9.,.004),rough=.95,skip=None,wavy=True,extra=(),fr_dens=1.,droop=.5,ao_r=.35,smn=1.,lod=None,fkeep=1.):
    wm,hm=c.wm,c.hm; f=c.f; ny,nx=f['U'].shape; T=c.P[c.F]; tri=T if occ is None else np.vstack([T,occ]); sub=2; P,N=f['X'][::sub,::sub].reshape(-1,3),f['N'][::sub,::sub].reshape(-1,3); a1=occl(P,N,tri,ao_r,48,.006); a2=occl(P,-N,tri,ao_r,48,.006); ao=np.maximum(a1,a2*.9).reshape(f['U'][::sub,::sub].shape) if occ is None else a1.reshape(f['U'][::sub,::sub].shape)
    fs=.095; h=int(round(S*(1-fs))); u,v=grid_uv(S,wm,hm,h); R=lambda q:cv2.resize(np.asarray(q,np.float32),(S,h),interpolation=cv2.INTER_LINEAR); ao=np.clip(R(cv2.GaussianBlur(ao,(0,0),.8)),0,1); curv=np.clip(R(f['curv'])*2.2,-1,1); y=R(f['X'][...,1]); D=c.D(u.ravel(),v.ravel()).reshape(u.shape); lw=None if low is None else np.clip((low-y)/low+.25*n2(u,v,6,seed+31),0,1)**1.5
    C=old_cloth(u,v,dye,seed,fade,dirt,curv,ao,lw,np.clip(D,0,1),stains,wm=wm,hm=hm); hb=bump_small(u,v,seed+3,crease[0],crease[1]); cr=np.clip(hb/crease[1]/.45-.45,0,1); C=C*(1+.10*cr)[...,None]
    if paint: C,hb=paint(C,hb,u,v,curv,ao)
    al=np.ones(u.shape)
    if moth: H=holes(u,v,moth[0],seed,wm,hm,(.003,.011),moth[1]); al=(H>0)*1.; C=C*(1-.35*np.exp(-np.clip(H,0,1)/.006))[...,None]
    tc=C[(D>.0)&(D<.08)].mean(0) if ((D>0)&(D<.08)).any() else C.reshape(-1,3).mean(0); C_,M_,O_=pack_cloth(C,hb,(wm/S,hm/h),np.clip(.25+.75*ao,0,1),np.full(u.shape,rough),al,fs,tc,seed,S,fr_dens=fr_dens)
    U=np.stack([c.UV[:,0]/wm,c.UV[:,1]/hm*(1-fs)],1); P,N,U,F=two(c.P,c.N,U,c.F,thick) if thick else (c.P,c.N,U,c.F); w=lambda p:np.zeros(len(p)) if wind is None else np.clip(wind(p),0,1); col=cloth_cols(len(P),wm,hm/(1-fs),w(P))
    q=fringe(c.P,c.N,c.UV,c.F,fr,droop,seed,skip,strip=(0,1-fs+.002,1,1),keep=fkeep) if fr else None
    if q: P=np.vstack([P,q[0]]); N=np.vstack([N,q[1]]); U=np.vstack([U,q[2]]); F=np.vstack([F,q[3]+len(col)]); col=np.vstack([col,cloth_cols(len(q[0]),0,0,w(q[0]))])
    s=surf(mat,P,N,U,F,C_,M_,O_,col); save(id,[s]+list(extra),note,origin); return s
def pall_red():
    # the cloth is a long one (2.5 x 2.6), thrown over the head half (-x) and pulled off to the front (+z)
    wm,hm=2.50,2.58; X0,Z0=-1.84,-.96
    top=lambda p:sd_box(p,(0,.90,0),(1.288,.118,1.058),.03); sdf=lambda p:np.minimum(np.minimum(top(p),sd_box(p,(0,.4,0),(1.13,.41,.93),.03)),np.minimum(sd_box(p,(0,.13,0),(1.43,.14,1.22),.02),p[:,1]))
    g=np.random.default_rng(3)
    def D(u,v):
        e=.030*n2(u,v,2.3,4)+.022*n2(u,v,9,5)+.010*n2(u,v,30,6); d=np.minimum(np.minimum(u,wm-u),np.minimum(v,hm-v))+e-.02
        for a,b,w in (((.86,hm+.02),(.92,2.06),.06),((1.55,hm+.02),(1.50,2.22),.04),((2.12,hm+.02),(2.02,1.80),.10),((-.02,.62),(.52,.70),.06),((-.02,1.62),(.40,1.52),.09),((wm+.02,.9),(2.0,.84),.05)): d=np.minimum(d,slit(u,v,a,b,w)+e*.5)
        d=np.minimum(d,np.hypot(u-(wm+.05),v-(hm+.05))-.52+e*2.2); d=np.minimum(d,np.hypot(u-.02,v-hm)-.30+e*2); return d
    def place(u,v): # a little more cloth than space: three flat folds run over the slab and end as hanging folds at the front, some more at the side
        w=np.clip((v-1.2)/.6,.45,1); s=np.clip((.75-u)/.3,0,1); f=step(1.95,2.35,v)*(1-s); return np.stack([X0+u*.915-(u-1.25)*.13*f,1.075+(.040*w*(1-f))*np.sin(u*2*np.pi/.44+.5*np.sin(v*1.7)+.6)+.034*s*np.sin(v*2*np.pi/.40+.8),Z0+v*.965+.02*np.sin(u*3)+.050*f*np.sin(u*2*np.pi/.27+.9)],1)
    c=Cloth(wm,hm,.022,D,place,2); q=c.X.reshape(-1,3); 
    c.X=c.X@ry(math.radians(-5)).T
    # ruck it up first: squeeze from two sides while it falls, so that real folds lie on the slab
    c.V[...,1]=-.3
    c.run(4.,sdf,((-2.4,-.1,-1.7),(1.6,1.6,2.4)),bend=1.5e-6,damp=.994,mu=.95,thick=.013); c.V[:]=0; c.run(1.,sdf,((-2.4,-.1,-1.7),(1.6,1.6,2.4)),bend=1.5e-6,damp=.97,mu=.95,thick=.013)
    # the hanging part falls in calm folds: deeper towards the hem, none at the edge of the slab
    fo=lambda t,s:(.5+.5*np.sin(2*np.pi*(t/.235+.16*np.sin(t*5.1+s)+.13*np.sin(t*11.3+s*2)))**1)**1.25
    P=c.X; dp=np.clip((.93-P[...,1])/.42,0,1)**.8; f1=dp*step(1.03,1.07,P[...,2])*step(-1.42,-1.22,P[...,0]); f2=dp*step(1.26,1.30,-P[...,0])*step(1.22,1.02,P[...,2]); c.X[...,2]+=f1*.072*fo(c.u,.4); c.X[...,0]-=f2*.066*fo(c.v,1.9)
    c.surface(2,4600)
    occ=np.vstack([tri_box((-1.28,.79,-1.05),(1.28,1.005,1.05)),tri_box((-1.13,0,-.93),(1.13,.79,.93)),tri_box((-3,-.02,-3),(3,0,3))]); hem=lambda v:0
    def paint(C,h,u,v,curv,ao):                              # a woven border, nearly gone: two dull gold lines, and what is left of a rope pattern between them
        wv=n2(u,v,8,41)+.6*n2(u,v,30,42); keep=np.clip(.72+1.2*wv-np.clip(curv,0,1)*.5,0,1); k=np.zeros(u.shape)
        for e in (hm-v+.01*n2(u,v,1.5,44),u+.01*n2(u,v,1.5,45)): k=np.maximum(k,np.clip((.034-np.abs(e-.150))/.004,0,1)*.85); k=np.maximum(k,np.clip((.005-np.abs(e-.205))/.003,0,1)*.7); k=np.maximum(k,np.clip((.005-np.abs(e-.095))/.003,0,1)*.7)
        k=k*keep; return mx(C,A([.55,.385,.165])*(.55+.45*ao)[...,None]*(1+.2*n2(u,v,120,43)-.12*np.clip(n2(u,v,5,46)*2,0,1))[...,None],k),h+k*.0010
    finish('pall_red',c,'cloth_wool',A([150,51,40])/255,'torn madder-red pall for a slab 2.56 x 2.10 m, top at y 1.01; hangs over the front (+z) and the -x end','floor centre of the tomb',7,thick=.006,occ=occ,fade=.34,dirt=.50,low=.75,moth=(34,6),stains=4,paint=paint,fr=.04)
def curtain_blue():
    wm,hm=1.56,1.98; nail=[(.05,.03),(.42,.045),(.80,.03),(1.17,.05),(1.51,.03)]
    def D(u,v):
        e=.012*n2(u,v,3,14)+.012*n2(u,v,14,15)+.006*n2(u,v,40,16); d=np.minimum(np.minimum(u,wm-u),np.minimum(v,hm-v-.10*(u/wm)-.05*np.sin(u*5)))+e*np.clip(v*3,.25,1)
        for a,b,w in (((.44,hm+.02),(.48,1.46),.035),((1.12,hm+.02),(1.06,1.60),.05),((wm+.01,1.1),(1.38,1.06),.03)): d=np.minimum(d,slit(u,v,a,b,w)+e*.4)
        return d
    # nailed closer together than the cloth is wide: it sags between the nails and falls in folds
    nx_=np.interp(np.linspace(0,1,50),[0,1],[0,1]); 
    def place(u,v): x=(u-wm/2)*.72; return np.stack([x,-v*.99,.055+.045*np.sin(u*2*np.pi/.19+.8*np.sin(v*2.2))*np.clip(.35+v,0,1)+.02*np.sin(u*13+v*2)],1)
    c=Cloth(wm,hm,.020,D,place,5); wall=lambda p:p[:,2]+.0
    for (a,b) in nail: c.pin_at(a,b,.024)
    c.run(4.5,wall,((-1,-2.4,-.3),(1,.3,.5)),bend=4e-5,damp=.996,mu=.3,wind=(.25,0,.5),thick=.012); c.V[:]=0; c.run(.8,wall,((-1,-2.4,-.3),(1,.3,.5)),bend=4e-5,damp=.97,mu=.4,thick=.012); c.surface(2,3000)
    P1=[(.20,.60,.30,.27,4,'walnut'),(.98,1.12,.26,.34,-7,'grey'),(.62,1.52,.22,.20,9,'linen')]
    def paint(C,h,u,v,curv,ao):
        for x,y,w,l,an,dy in P1:
            a=math.radians(an); du,dv=u-x-w/2,v-y-l/2; X=du*math.cos(a)+dv*math.sin(a); Y=-du*math.sin(a)+dv*math.cos(a); wob=.006*np.sin(Y*40)+.005*np.sin(X*47); q=np.minimum(w/2-np.abs(X)+wob,l/2-np.abs(Y)+wob); k=np.clip(q/.0018,0,1); pc=old_cloth(u+.37,v+.21,A(DYE[dy])*(.9 if dy!='linen' else .75),int(x*90),.55,.62,curv,ao,None,None,1,wm=wm,hm=hm)
            C=mx(C*(1-.35*np.exp(-np.clip(-q,0,1)/.006)*(q<0))[...,None],pc,k); h=h+k*.0016+.0012*np.exp(-((q-.004)/.004)**2)
            t=np.where((w/2-np.abs(X))<(l/2-np.abs(Y)),Y,X); st=(np.abs(q-.008)<.0085)&((t/.021)%1<.23); st&=(np.sin(t*7+x*9)>-.86); C=np.where(st[...,None],A([.50,.45,.34])*(.8+.2*ao)[...,None],C); h=h+st*.0012-.0010*((np.abs(q-.017)<.003)&((t/.021)%1<.3))
        d=np.full(u.shape,9.)
        for a,b in nail: d=np.minimum(d,np.hypot(u-a,(v-b)-.03*0)); r=np.hypot(u-a,(v-b-.05)*.35); C=mx(C,A([.20,.10,.05]),np.exp(-(r/.012)**2)*.6*(v>b-.01))
        hm_=np.exp(-((v-.018)/.004)**2); return C*(1-.25*hm_)[...,None],h-hm_*.001
    # hand-made nails
    m=Mesh(); g=np.random.default_rng(3)
    for a,b in nail:
        j=int(round(b/c.s)); i=int(round(a/c.s)); p=c.X[j,i]; k=Mesh()+lathe('x',[(.0005,.012),(.008,.010),(.0085,.006),(.004,.004),(.004,-.03)],7,cap=False); m+=k.map(lambda q:q@A([[1,0,0],[0,0,1],[0,-1,0]]).T@R3(g.uniform(-12,12),g.uniform(-14,14),0).T+p+A([0,0,.004]))
    from creatures.gear import iron
    nl=solid('curtain_nails',lambda k:k.mesh('n',m,iron('#4a4138','#6b3d20',.7,2)),.12,128)
    finish('curtain_blue',c,'cloth_wool','woad','patched traveller cloak in faded woad blue, nailed up over an opening 1.1 m wide; moves a little in the wind','top middle, nails at y 0, wall behind at z 0',21,thick=.004,fade=.62,dirt=.60,moth=(16,4),stains=3,wind=lambda p:np.clip(-p[:,1]/1.98,0,1)**1.4*.55,paint=paint,fr=.03,skip=lambda p,uv:uv[1]<.12,extra=[nl],ao_r=.25)
def branch_pole(L,r,seed,bend=.05):
    """crooked branch along x with stubs of cut twigs"""
    g=np.random.default_rng(seed); t=np.linspace(0,1,12); P=np.stack([(t-.5)*L,bend*np.sin(t*4.1+seed)*.7+bend*.35*np.sin(t*9+seed*2),bend*.5*np.sin(t*5.3+seed*3)],1); P[:,1]-=np.interp(0,P[:,0],P[:,1]); P[:,2]-=np.interp(0,P[:,0],P[:,2]); R=r*np.interp(t,[0,.3,1],[1.15,1,.72])*(1+.10*g.normal(size=12))
    kn=[]
    for k in range(4): u=g.uniform(.08,.92); p=A([np.interp(u,t,P[:,j]) for j in range(3)]); d=unit(A([.5*g.choice([-1,1]),g.normal(0,.5),g.normal(0,.5)])*[1,1,1]+A([0,g.choice([-1,1])*.8,.3])); kn.append((p,d,g.uniform(.03,.075)))
    def f(p):
        d=chain(p,P,R,.004)
        for q,e,l in kn: d=smin(d,sd_capsule(p,q,q+e*l,r*.55,r*.38),.012)
        s=np.clip(.0,0,1); return d+.0022*fbm(p*A([14,60,60]),3)+.0012*noise3(p*A([30,170,170]))
    return P,R,f
def thong(p0,r,seed,w=.006,turns=2,tail=.09):
    """hide string round a pole (axis x) at p0, knot at the front, two tails"""
    g=np.random.default_rng(seed); t=np.linspace(0,1,14*turns); a=t*2*math.pi*turns+1.2; m=Mesh()+tube('x',np.stack([p0[0]+(t-.5)*.022*turns,p0[1]+(r+w*.5)*np.cos(a),p0[2]+(r+w*.5)*np.sin(a)],1),w*.62,5,flat=.6)
    k=A(p0)+A([.004,-.006,r+w]); m+=sphere('x',w*1.35,7,5).move(0,-w*1.35,0).scale(1.2,.9,.9).move(*k)
    for s in (-1,1): q=[k,k+A([s*.010,-.012,.008]),k+A([s*.016+g.normal(0,.006),-tail*.5,.006]),k+A([s*.014+g.normal(0,.012),-tail*g.uniform(.8,1.3),g.normal(0,.006)])]; m+=tube('x',spline(q,8),np.linspace(w*.55,w*.35,8),4,flat=.5)
    return m
def banner_gob():
    from creatures.gear import wood,leather
    wm,hm=.98,1.52; Pp,Rp,fp=branch_pole(1.34,.021,5,.045); tx=[(.06,.05),(.30,.035),(.53,.04),(.73,.03),(.93,.05)]; py=lambda x:np.interp(x,Pp[:,0],Pp[:,1]); pz=lambda x:np.interp(x,Pp[:,0],Pp[:,2])
    drop=.085
    def D(u,v):
        e=.018*n2(u,v,3,24)+.012*n2(u,v,11,25)+.006*n2(u,v,40,26); bot=hm-.05-.10*np.abs(np.sin(u*5.2+.6))-.10*(u/wm); d=np.minimum(np.minimum(u-.03*np.sin(v*3),wm-u-.05*np.sin(v*2.2+.4)**2),np.minimum(v-.02*np.sin(u*12)**2,bot-v))+e
        for a,b,w in (((.27,hm+.02),(.30,1.05),.045),((.66,hm+.02),(.62,1.18),.055),((wm+.01,.62),(.80,.60),.03)): d=np.minimum(d,slit(u,v,a,b,w)+e*.4)
        return d
    def place(u,v): x=(u-wm/2)*.90; return np.stack([x,py(x)-drop-v,pz(x)+.022*np.sin(u*2*np.pi/.26+v)+.02],1)
    c=Cloth(wm,hm,.020,D,place,9)
    for a,b in tx: c.pin_at(a,b,.022)
    wall=lambda p:p[:,2]+.055
    c.run(4,wall,((-1,-2.1,-.4),(1,.3,.5)),bend=9e-6,damp=.996,mu=.3,wind=(.2,0,.35),thick=.010); c.V[:]=0; c.run(.8,wall,((-1,-2.1,-.4),(1,.3,.5)),bend=9e-6,damp=.97,mu=.4,thick=.010); c.surface(2,2400)
    g=np.random.default_rng(12)
    def dabs(u,v,shape,seed,k=1.): return shape
    def paint(C,h,u,v,curv,ao):
        # warp of the sign by the hand: everything is a little off
        U=u+.012*n2(u,v,5,60); V=v+.012*n2(u,v,5,61); wob=.004*n2(u,v,26,62)
        def stroke(P,w):                                     # dragged finger / brush: width changes, ends run dry
            P=spline([(a,b,0) for a,b in P],26)[:,:2] if len(P)>2 else A(P,float); d=np.full(u.shape,9.); T=np.zeros(u.shape); n=len(P)-1
            for i in range(n):
                a,b=P[i],P[i+1]; e=b-a; t=np.clip(((U-a[0])*e[0]+(V-a[1])*e[1])/(e@e),0,1); q=np.hypot(U-a[0]-t*e[0],V-a[1]-t*e[1]); m=q<d; d=np.where(m,q,d); T=np.where(m,(i+t)/n,T)
            return w*(1.05-.35*T)+wob-d,T
        ink=np.full(u.shape,-9.); dry=np.zeros(u.shape); cx,cy=.485,.60
        def add(r):
            nonlocal ink,dry; q,T=r; dry=np.where(q>ink,T,dry); ink=np.maximum(ink,q)
        # the maw: a ring of crooked teeth that points inwards, open at the bottom, round one large hand
        Rg=lambda a:A([cx+(.305+.012*math.sin(a*3+1))*math.cos(a),cy-.03+(.325+.014*math.sin(a*2+2))*math.sin(a)])
        add(stroke([tuple(Rg(a)) for a in np.linspace(2.02,2.02+5.55,12)],.017)); add(stroke([tuple(Rg(a)) for a in np.linspace(1.36,1.62,3)],.014))
        def tooth(b,tip,w):
            nonlocal ink,dry; b,tip=A(b),A(tip); d=tip-b; L=np.linalg.norm(d); d/=L; t=((U-b[0])*d[0]+(V-b[1])*d[1])/L; e=np.abs(-(U-b[0])*d[1]+(V-b[1])*d[0]-.006*np.sin(t*3)); q=np.minimum(w*(1-np.clip(t,0,1))-e,np.minimum(t*L+.01,(1.02-t)*L))+wob*.7; dry=np.where(q>ink,.30+.35*t,dry); ink=np.maximum(ink,q)
        for a in np.linspace(2.2,7.35,15): a+=g.normal(0,.05); p=Rg(a); n=unit(A([cx,cy-.03])-p); tooth(p,p+n*g.uniform(.055,.115)+g.normal(0,.012,2),g.uniform(.017,.026))
        def hand(x,y,s,an,fl):
            a=math.radians(an); X=((U-x)*math.cos(a)+(V-y)*math.sin(a))*fl/s; Y=(-(U-x)*math.sin(a)+(V-y)*math.cos(a))/s; q=.034-np.hypot(X/1.0,(Y-.012)/1.12)
            for bx,tx_,ty,w in ((-.026,-.045,-.085,.0082),(-.009,-.014,-.104,.0086),(.009,.018,-.100,.0084),(.024,.046,-.078,.0076),(.030,.072,-.012,.0088)):
                b=A([bx,-.012 if ty<-.05 else .018]); e=A([tx_,ty])-b; t=np.clip(((X-b[0])*e[0]+(Y-b[1])*e[1])/(e@e),.12,1); q=np.maximum(q,w*(1+.18*np.sin(t*9))-np.hypot(X-b[0]-t*e[0],Y-b[1]-t*e[1]))
            return q*s,np.exp(-((X+.004)**2+(Y-.012)**2)/.016**2)
        q,hol=hand(cx+.005,cy+.0,1.45,-7,1); k=np.clip(q/.0035,0,1)*np.clip(1.0-.22*hol+.7*n2(u,v,24,90)+.4*n2(u,v,90,91),0,1); C=mx(C,A([.050,.042,.036]),k*.9)
        K=np.clip(ink/.0035,0,1); rub=np.clip(.80-.75*np.clip(dry-.45,0,1)*1.2+1.1*n2(u,v,13,63)+.6*n2(u,v,60,64)-.45*np.clip(curv,0,1),0,1); white=A([.60,.54,.42]); C=mx(C,white*(.72+.28*ao)[...,None]*(1+.10*n2(u,v,50,65))[...,None],K*rub*.82)
        for i in range(5):                                     # paint that ran
            x=cx+g.uniform(-.26,.26); y0=cy-.03+.32*math.sqrt(1-((x-cx)/.31)**2); L=g.uniform(.05,.17); k=np.exp(-((U-x-.004*np.sin(V*40))/.0035)**2)*(V>y0)*(V<y0+L); C=mx(C,white*.85,k*.55)
        # hand prints of the five who are left, in soot and red earth, each a different size
        for x,y,s,an,fl,co in ((.13,1.17,.86,-16,1,'k'),(.36,1.24,.98,6,-1,'k'),(.55,1.10,.55,-9,1,'k'),(.72,1.21,.80,14,1,'k'),(.88,1.12,.70,25,-1,'k')):
            q,hol=hand(x,y,s,an,fl); k=np.clip((q+wob*.5)/.003,0,1)*np.clip(.78-hol*.75+1.2*n2(u,v,30,70+int(x*99))+.5*n2(u,v,90,71),0,1); C=mx(C,A([.055,.045,.038]) if co=='k' else A([.26,.085,.045]),k*.85)
        return C,h+K*rub*.0004
    def b(k):
        k.part('pole',fp,(-.72,-.12,-.10),(.72,.12,.10),.0055,900,wood('#5b4630','#20160e',(1,0,0),3),bump=lambda p:.0012*noise3(p*A([40,260,260])))
        for i,(a,bb) in enumerate(tx): x=(a-wm/2)*.90; r=np.interp(x,Pp[:,0],Rp); m=thong((x,py(x),pz(x)),r,i,turns=2,tail=.07); j=int(round(bb/c.s)); ii=int(round(a/c.s)); q=c.X[j,ii]; m+=tube('x',spline([A([x-.004,py(x)-r,pz(x)+r*.6]),A([x,py(x)-r-.02,pz(x)+r*.7]),q+A([0,.004,.008]),q+A([0,-.012,.006])],7),.0032,4); m+=tube('x',spline([A([x+.006,py(x)-r,pz(x)-r*.6]),q+A([.004,.03,-.008]),q+A([.003,0,-.008]),q+A([0,-.012,.006])],7),.0032,4); k.mesh(f't{i}',m,leather('#5a3d26','#1f140c',i),dens=1.3)
    pole=solid('banner_pole',b,.6,512)
    finish('banner_gob',c,'cloth_wool','rust','goblin tribe cloth: a jaw in chalk, hand prints of the last five, tied to a crooked branch','middle of the pole, hangs down, face +z, wall about .06 behind',33,thick=.004,fade=.35,dirt=.70,moth=(14,4),stains=2,wind=lambda p:np.clip(-p[:,1]/1.6,0,1)**1.5*.30,paint=paint,fr=.03,extra=[pole],ao_r=.25)
ALL=[pall_red,curtain_blue,banner_gob]
if __name__=='__main__':
    for f in ALL:
        if len(sys.argv)<2 or f.__name__ in sys.argv[1:]: t=time.time(); f(); print('  ',f'{time.time()-t:.0f}s',flush=True)
