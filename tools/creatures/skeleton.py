"""The dead of the gatehouse: human bones, long in damp earth, brown as tea, with the last of their mail and surcoats, and something blue-black burning in the eye holes."""
from creatures.gear import *
from creatures.clips2 import *
from creatures.skel import skull_sdf,_teeth
def bonep(seed=0,base_='#8c7550',dark='#3f2b19',edge='#bfae86',moss='#3d4426',extra=None):
    def f(p,n,k):
        l=nrml(lum(photo(p,n,'bone_old',.22))); a=nz(p,7,seed)+.5*nz(p,23,seed+2); r=mix(base_,dark,step(-.28,.42,a+.25*(-n[:,1]))*.85)*l[:,None]
        st=step(.05,.45,noise3(p*[42,4,42]+seed)); r=mix(r,'#2a1a10',st*.40); r=mix(r,edge,step(.12,.7,k.cav+.2*nz(p,50,seed))*.55); r=mix(r,'#17100a',np.clip(-k.cav*1.1,0,1)*.75+.35*(k.ao<.4)); r=mix(r,moss,step(.18,.5,nz(p,6,seed+8)+.25*n[:,1])*.45); r=r*(1+.16*nz(p,70,seed))[:,None]
        g=.17+.08*nz(p,30,seed)
        return extra(p,n,k,r,g) if extra else (np.clip(r,0,1),np.clip(g,.05,.4))
    return f
def boneb(p): f1,f2,_=worley(p*[55,24,55]); return .0009*nz(p,46)+.0007*step(.10,.02,f2-f1)*-1
def lb(a,b,r,h1,h2,bow=(0,0,0),flat=1.,flatdir=None):
    """one long bone: shaft that narrows in the middle, swelling ends. h1,h2 = [(offset, radius)] knobs at the two ends"""
    a,b=A(a,float),A(b,float); u=b-a; L=np.linalg.norm(u); u/=L; bow=A(bow,float)
    def f(p):
        t=np.clip((p-a)@u/L,0,1); c=a+(t*L)[:,None]*u+np.sin(t*np.pi)[:,None]*bow; v=p-c; d=np.linalg.norm(v,axis=1)
        if flatdir is not None: w=v@unit(flatdir); d=np.sqrt(np.maximum(d*d+w*w*(flat*flat-1),0))
        R=r*(.80+.75*np.abs(2*t-1)**2.6); d=d-R; e=np.maximum(0,np.abs((p-a)@u-L/2)-L/2); d=np.maximum(d,e*1.0-r*.3)
        for o,q in h1: d=smin(d,np.linalg.norm(p-(a+A(o)),axis=1)-q,r*.9)
        for o,q in h2: d=smin(d,np.linalg.norm(p-(b+A(o)),axis=1)-q,r*.9)
        return (d+.0010*noise3(p*60))*.8
    return f
def phal(chain_,rs,n=6):
    """finger bones: separate little bones along a line of joints"""
    M=Mesh()
    for (a,b),r in zip(zip(chain_[:-1],chain_[1:]),rs): a,b=A(a),A(b); u=b-a; t=A([.03,.12,.30,.55,.80,.92,.985]); R=A([.75,1.12,.80,.66,.80,1.10,.70])*r; M+=tube('x',a+t[:,None]*u,R,n)
    return M
def build_bones(c,P,seed=0,gone=(),snap={},skw=dict(nose=-1.2),gape=.10,miss=()):
    """all bones from the joints of human(): each one rigid. returns at(skull point)"""
    g=np.random.default_rng(seed+3); J=c.pts['J']; X=c._hum['X'][np.unique(c._hum['F'])]; M=lambda n,m,b,**k:c.mesh(n,m,P,rigid=b,bump=boneb,**{'crease':75,**k}); Pt=lambda n,f,lo,hi,res,t,b,**k:c.part(n,f,lo,hi,res,t,P,rigid=b,flesh=False,bump=boneb,jaw=False,crease=75,**k); H=c.H/1.72
    ey=(c.pts['eye_l']+c.pts['eye_r'])/2; so=ey+A([0,.004,-.062])*H; at=lambda v:so+A(v,float)*H; sf=lambda p:skull_sdf((p-so)/H,0.,False,seed=seed,**skw)*H*.9
    Pt('skull',sf,so-A([.09,.092,.125])*H,so+A([.09,.13,.12])*H,.0036,2700,'head',dens=1.5,focus=[(so+A([0,-.01,.06])*H,.075,4)])
    T=_teeth('x',0.,False,seed,n=13); M('teeth_up',T.map(lambda v:v*[.93,1,1]*H+so),'head',dens=1.6)
    hj=A([0,-.022,-.006]); Rj=rx(gape); jf=lambda v:at((A(v)-hj)@Rj.T+hj)
    def jaw(p):
        v=((p-so)/H-hj)@Rj+hj; w=sym(v); m=chain(w,[(.0545,-.024,-.012),(.0530,-.074,.000),(.034,-.102,.046),(.0,-.110,.068)],[.0065,.0105,.0110,.0125],.010); m=smin(m,cap(w,(.0535,-.040,.010),(.0525,-.022,.026),.006,.0035),.008); m=smin(m,ell(w,(.009,-.113,.071),(.012,.010,.009)),.008); m=smax(m,-ell(v,(0,-.09,.02),(.030,.05,.034)),.006); r2=np.sqrt((w[:,0]/.0265)**2+((w[:,2]-.034)/.0375)**2); return smin(m,smax((np.abs(r2-1)-.15)*.03,np.abs(w[:,1]+.0955)-.007,.003),.004)*H*.9
    Pt('jaw',jaw,at((-.08,-.150,-.04)),at((.08,.0,.10)),.0036,700,'jaw',dens=1.4)
    T=_teeth('x',0.,True,seed+1,n=13); v,f,u=T.parts['x']; k_=v[:,1]<-.078; ok=k_[f].all(1); M('teeth_low',Mesh().add('x',v,f[ok],u).map(lambda q:at(((q*[.93,1,1])-hj)@Rj.T+hj)),'jaw',dens=1.6)
    # spine
    sp=[J[n][0] for n in ('spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03')]+[at((0,-.030,-.035))]; hz=c.h('hips'); tb=J['upperleg01.L'][0]; pv=A([0,tb[1],tb[2]]); sp=[pv+A([0,.065,-.055])*H]+[q+A([0,0,-.012])*H for q in sp[1:]]; S=spline(sp,25); Tn=np.gradient(S,axis=0); Tn/=np.linalg.norm(Tn,axis=1)[:,None]; G={}; yc=c.h('chest')[1]; yn=c.h('neck')[1]; ys=c.h('spine')[1]
    for i in range(24):
        q=(S[i]+S[i+1])/2; h=np.linalg.norm(S[i+1]-S[i])*.41; k=np.interp(i,[0,5,16,18,23],[.0240,.0215,.0150,.0115,.0110])*H; X_=A([1.,0,0]); Z=np.cross(X_,Tn[i]); B=np.stack([X_,Tn[i],Z],1); b='hips' if q[1]<ys-.02 else 'spine' if q[1]<yc else 'chest' if q[1]<yn-.005 else 'neck'; sl=np.interp(i,[0,6,17,23],[.2,.55,1.,.4])
        m=lathe('x',[(k*.93,-h),(k,-h*.75),(k*.76,0),(k,h*.75),(k*.93,h)],8,cap=True).map(lambda v:v@B.T+q); m+=tube('x',[q-Z*k*.6,q-Z*(k+.012*H),q-Z*(k+.026*H)-Tn[i]*.012*sl*H,q-Z*(k+.034*H)-Tn[i]*.026*sl*H],[k*.42,.0060*H,.0052*H,.0036*H],5,flat=.6)
        if i<20: m+=tube('x',[q-X_*(k+.020*H)-Z*(.020*H),q-X_*k*.6-Z*.010*H,q-Z*.012*H,q+X_*k*.6-Z*.010*H,q+X_*(k+.020*H)-Z*(.020*H)],A([.0045,.0055,.006,.0055,.0045])*H,5)
        G[b]=G.get(b,Mesh())+m
    for b,m in G.items(): M('vert_'+b,m,b)
    # rib cage on an ellipse that fits the trunk
    y1=J['clavicle.L'][0][1]-.008*H; y0=yc-.030*H if yc<y1-.24*H else y1-.27*H; tx=lambda y:X[(np.abs(X[:,1]-y)<.02)&(np.abs(X[:,0])<.165*H)]; zf=lambda y:(tx(y)[:,2].max(),tx(y)[:,2].min()); m=Mesh(); N=12; ends=[]
    wd=np.interp(np.arange(N)/11,[0,.12,.35,.65,.85,1],[.058,.094,.122,.134,.128,.112])*H
    sz=lambda y:np.interp(y,S[:,1],S[:,2]); tilt=(sz(y1)-sz(y0))/(y1-y0)
    for i in range(N):
        u=i/11; ys_=y1-(y1-y0)*u*.96+.010*H; zb=sz(ys_)-.012*H; dep=np.interp(u,[0,.2,.5,.8,1],[.092,.135,.170,.172,.150])*H; dr=np.interp(u,[0,.3,1],[.030,.062,.080])*H; fe=1. if i<7 else [.94,.90,.84,.60,.42][i-7]; w_=[]
        for sd in (1,-1):
            if (i,sd) in gone: continue
            n_=13; ph=np.linspace(math.radians(184),math.radians(184-172*fe*(snap.get((i,sd),1))),n_); t=(math.radians(184)-ph)/math.radians(172); xz=wd[i]*np.sin(np.clip(ph,0,np.pi))**.86*sd; xz=xz+sd*.012*H*np.exp(-(t/.04)**2); z=zb+dep*(.5-.5*np.cos(np.pi-ph)*1.0)-.022*H*np.sin(np.clip(t/.25,0,1)*np.pi); y=ys_-dr*np.sin(np.clip(t*1.22,0,1)*np.pi/2)+(.055*H*np.clip((t-.80)/.20,0,1)**1.2*(i>1))+tilt*0*(z-zb)+.003*g.normal(); V=np.stack([xz,y,z+tilt*0],1); r=np.interp(t,[0,.06,.2,.8,1],[.0062,.0080,.0068,.0070,.0058])*H*(np.linspace(1,.5,n_) if (i,sd) in snap else 1)
            m+=tube('x',V,r,6,cap=True,flat=.62); ends.append((i,sd,V[-1]))
    st=[e[2] for e in ends if e[0]<7]; a=np.mean([e[2] for e in ends if e[0]==0] or [A([0,y1,sz(y1)+.09])],0)*[0,1,1]; b_=np.mean([e[2] for e in ends if e[0]==6] or [a-[0,.18,-.03]],0)*[0,1,1]; f_=A([0,0,.004]); m+=tube('x',[a+f_+[0,.024*H,-.006],a+f_,a*.72+b_*.28+f_,a*.3+b_*.7+f_,b_+f_-[0,.006,0],b_+f_-[0,.045*H,.004]],A([.017,.021,.0135,.016,.013,.004])*H,7,flat=.5); M('ribcage',m,'chest')
    for sd,s in ((1,'l'),(-1,'r')):
        q=s.upper(); Sh=J['upperarm01.'+q][0]; E=J['lowerarm01.'+q][0]; W=J['wrist.'+q][0]; cl=J['clavicle.'+q][0]; mm=lambda x,y,z:A([sd*x,y,z])*H; ac=Sh+mm(.002,.030,-.006); sn=a+mm(.022,.018,.004)
        m=tube('x',spline([sn,sn*.62+ac*.38+mm(0,.004,.022),sn*.25+ac*.75+mm(0,.010,-.004),ac],9),A([.0115,.0085,.0070,.0064,.0062,.0064,.0072,.0088,.0095])*H,7,flat=.8); M('clavicle_'+s,m,'chest')
        a_=A([sd*.062*H,y1+.004,sz(y1)-.042*H]); i_=A([sd*.078*H,y1-.155*H,sz(y1-.15*H)-.050*H]); gl=Sh+mm(-.020,.0,-.006)
        def scap(p,a_=a_,i_=i_,gl=gl,ac=ac):
            n_=unit(np.cross(i_-a_,gl-a_)); d=sd_tri(p,a_,i_,gl)-.0036*H; d=np.maximum(d,-1); d=smin(d,chain(p,[a_,i_],[.0050*H,.0062*H]),.006*H); d=smin(d,np.linalg.norm(p-gl,axis=1)-.0145*H,.012*H); d=smin(d,chain(p,[a_*.75+i_*.25,(a_*.8+i_*.2)*.45+ac*.55+A([0,.006,-.016])*H,ac],[.0042*H,.0070*H,.0090*H],.004),.007*H); return d*.8
        lo=np.minimum(np.minimum(a_,i_),np.minimum(gl,ac))-.03; hi=np.maximum(np.maximum(a_,i_),np.maximum(gl,ac))+.03; Pt('scapula_'+s,scap,lo,hi,.0042,420,'chest')
        if s+'arm' not in miss:
            bx=lambda *Q:(np.min(Q,0)-.05,np.max(Q,0)+.05); u=unit(W-E); x=unit(np.cross(u,[0,0,1]))*sd; x=x if x[0]*sd>0 else -x
            Pt('humerus_'+s,lb(Sh+mm(.004,-.004,0),E,.0108*H,[((-sd*.014*H,.006*H,0),.0215*H),((sd*.010*H,.000,.004*H),.0145*H)],[(x*.017*H,.0125*H),(-x*.019*H,.0120*H),((0,.004*H,.004*H),.0115*H)]),*bx(Sh,E),.0042,420,'uparm_'+s)
            Pt('ulna_'+s,lb(E-x*.008*H-u*.012*H,W-x*.013*H,.0072*H,[((0,.004*H,-.010*H),.0125*H),((0,-.010*H,.006*H),.0100*H)],[((0,0,0),.0085*H)],bow=-x*.004*H),*bx(E,W),.0036,300,'forearm_'+s); Pt('radius_'+s,lb(E+x*.013*H+u*.014*H,W+x*.010*H,.0076*H,[((0,0,0),.0118*H)],[((0,0,0),.0130*H),(-x*.008*H,.0095*H)],bow=x*.007*H),*bx(E,W),.0036,300,'forearm_'+s)
            m=Mesh(); kn=[J[f'finger{i}-1.{q}'][0] for i in range(1,6)]; pw=np.mean(kn[1:],0)
            for i in range(1,6):
                js=[J[f'finger{i}-{j}.{q}'][0] for j in (1,2,3)]+[J[f'finger{i}-3.{q}'][1]]; ba=W+(js[0]-W)*.30+(kn[i-1]-pw)*.28; m+=phal([ba]+js,A([.0062,.0052,.0046,.0040] if i>1 else [.0066,.0060,.0054,.0044])*H*(1. if 1<i<5 else .92))
            for (f1,f2) in ((.10,-.45),(.10,.05),(.11,.5),(.21,-.55),(.22,-.15),(.22,.22),(.21,.6)): o=W+(pw-W)*f1+(kn[1]-kn[4])*f2*.34; m+=sphere('x',.0080*H,6,4).move(0,-.008*H,0).move(*o)
            M('handbones_'+s,m,'hand_'+s,dens=1.1)
        Hp=J['upperleg01.'+q][0]; K=J['lowerleg01.'+q][0]; An=J['foot.'+q][0]; bx=lambda *Q:(np.min(Q,0)-.07,np.max(Q,0)+.07)
        Pt('femur_'+s,lb(Hp+mm(.034,-.030,0),K+mm(0,.014,0),.0138*H,[(mm(-.034,.030,0),.0235*H),(mm(-.018,.016,0),.0120*H),(mm(.006,.006,-.004),.0175*H)],[(mm(.020,-.002,-.008),.0190*H),(mm(-.020,-.002,-.008),.0195*H),(mm(0,.002,.012),.0150*H)],bow=(0,0,.010*H)),*bx(Hp,K),.0050,560,'thigh_'+s)
        Pt('tibia_'+s,lb(K-A([0,.020*H,0])+mm(-.004,0,0),An+mm(-.006,.006,0),.0128*H,[(mm(.020,0,0),.0175*H),(mm(-.018,0,0),.0180*H),(mm(0,-.018,.016),.0110*H)],[(mm(-.008,-.006,.002),.0170*H),(mm(-.016,-.018,0),.0105*H)],flat=1.0),*bx(K,An),.0048,460,'shin_'+s); Pt('fibula_'+s,lb(K+mm(.028,-.040,-.014),An+mm(.022,-.014,-.004),.0056*H,[((0,0,0),.0100*H)],[((0,0,0),.0118*H)]),*bx(K,An),.0036,220,'shin_'+s); M('patella_'+s,sphere('x',.0185*H,8,5).move(0,-.0185*H,0).scale(1,1.05,.6).move(*(K+mm(-.002,.014,.036))),'thigh_'+s)
        m=Mesh(); fz=unit((J['toe2-1.'+q][0]-An)*[1,0,1]); fx=A([fz[2],0,-fz[0]]); G_=lambda x,y,z:A([An[0],0,An[2]])+fx*x*H+A([0,y*H,0])+fz*z*H
        m+=tube('x',[G_(0,.020,-.062),G_(0,.026,-.052),G_(0,.034,-.030),G_(0,.046,-.004),G_(0,.050,.012)],A([.012,.021,.021,.020,.014])*H,8)+tube('x',[An+[0,-.018*H,-.012*H],An+[0,-.022*H,.008*H],G_(-sd*.004,.050,.036)],A([.019,.022,.016])*H,8)
        for i in range(1,6):
            js=[J[f'toe{i}-{j}.{q}'][0] for j in ((1,2) if i==1 else (1,2,3))]+[J[f'toe{i}-{2 if i==1 else 3}.{q}'][1]]; js=[v*[1,0,1]+[0,max(.009*H,v[1]*.75),0] for v in js]; ba=G_(0,.046,.048)*.72+js[0]*.28+A([(js[0]-J['toe3-1.'+q][0])[0]*.35,0,0]); ba[1]=.040*H; m+=phal([ba]+js,A([.0100,.0085,.0070] if i==1 else [.0066,.0050,.0044,.0040])*H)
        for x,z in ((-.018,.040),(0,.046),(.016,.044),(-.014,.022),(.014,.022)): m+=sphere('x',.0125*H,7,5).move(0,-.0125*H,0).move(*G_(x,.045,z))
        M('footbones_'+s,m,'foot_'+s)
    def pel(p):
        q=sym((p-pv)/H*[1/(tb[0]/H/.088),1,1]); x,y,z=q.T; ce=A([.0,.055,.075]); w=np.abs(np.linalg.norm((q-ce)/[1.0,.92,.86],axis=1)-.135)-.0062; rim=y-(.125-7*(x-.095)**2); w=smax(smax(w,rim,.01),.02-x+(.02-y)*.3,.01); w=smax(w,-(y+.03),.02); w=smax(w,z-.062,.01); w=smin(w,chain(q,[(.052,.108,-.045),(.092,.128,-.010),(.122,.100,.035),(.118,.068,.060)],[.0085,.0090,.0090,.0085],.005),.008)
        sac=chain((p-pv)/H,[(0,.10,-.052),(0,.03,-.078),(0,-.045,-.062)],[.036,.030,.010],.01); hol=ell(q,(.014,.055,-.105),(.006,.006,.02)); d=smin(w,smax(sac,-hol,.003)+.002*np.sin(p[:,1]*180),.016); d=smin(d,sd_sphere(q,(.088,.0,.005),.030),.014); d=smax(d,-sd_sphere(q,(.112,-.004,.012),.022),.004)
        d=smin(d,chain(q,[(.085,.004,.02),(.045,-.012,.060),(.004,-.022,.068)],[.012,.0095,.012]),.01); return smin(d,chain(q,[(.086,-.01,.0),(.064,-.075,-.012),(.044,-.068,.022),(.012,-.030,.062)],[.016,.016,.0095,.0095]),.01)*H*.8
    Pt('pelvis',pel,pv-A([.18,.11,.13])*H,pv+A([.18,.17,.10])*H,.0055,900,'hips'); return at,S
def mailb(c,s=.0085):
    """rows of rings, bump and holes. runs round the body"""
    oz=c.h('chest')[2]
    def rings(p):
        th=np.arctan2(p[:,0],p[:,2]-oz); u=th*.155/s; v=p[:,1]/(s*.72); row=np.floor(v); a=(u+.5*(row%2))%1-.5; b=v%1-.5; return np.exp(-((np.hypot(a*1.02,b*.80)-.40)/.13)**2)
    return rings
def skeleton():
    c=Creature('skeleton','Skeleton','undead','G2',8,gore='bone',tex=2048,mass=30); H=1.74; c.radius=.30
    human(c,H=H,gender=1,age=.6,muscle=.12,weight=.05,hunch=9,neckf=10,armdown=62,elbow=14,stance=4,toeout=12,curl_l=.42,curl_r=1.,tris=0,prop={'neck':(1.05,.8)}); body_=c.parts[0]; c.parts.clear(); c.pts['N'],c.pts['surf']
    P=bonep(1); at,S=build_bones(c,P,1,gone=((9,-1),(3,1)),snap={(6,-1):.62,(8,1):.55,(10,1):.7}); k=H/1.74; hy=c.h('hips')[1]; ch=c.h('chest'); nk=c.h('neck'); sh=c.h('uparm_l'); hz=c.h('hips')[2]
    # cold fire deep in the sockets
    gl=lambda a,b,e:(lambda p,n,q:(np.tile(col(a),(len(p),1)),.05,np.full(len(p),e)))
    for s,m in (('l',1),('r',-1)):
        e=at((m*.0300,.0008,.050)); c.mesh('fire_'+s,sphere('x',.0062,8,6).move(0,-.0062,0).move(*e),lambda p,n,q:(np.tile(col('#8f9bff'),(len(p),1)),.05,np.full(len(p),1.)),rigid='head',shade=0)
        c.mesh('halo_'+s,sphere('x',.0168,10,6).move(0,-.0168,0).scale(1.05,.92,.5).move(*(e+A([0,0,-.006]))),lambda p,n,q,e=e:(lambda d:(mix('#3a35ff','#05040c',step(.004,.0165,d)),.05,np.clip(1.15-d/.0170,0,1)))(np.hypot((p-e)[:,0],(p-e)[:,1])),rigid='head',shade=0)
    c.mesh('dark',sphere('x',.052,12,8).move(0,-.052,0).scale(1,.9,1.15).move(*at((0,.030,-.010))),lambda p,n,q:(np.tile(col('#07060a'),(len(p),1)),.05),rigid='head',shade=0)
    # what is left of the mail: over the left shoulder and the chest, eaten away on the right
    rg=mailb(c); mb=lambda p:.0016*rg(p)
    def mp(p,n,q):
        r_=rg(p); h=nrml(lum(photo(p,n,'iron_rust',.2))); a=nz(p,9,3)+.4*nz(p,30,4); r=mix(mix('#4c443c','#6b3d20',step(-.2,.3,a)),'#9a5426',step(.15,.6,a)*.6)*h[:,None]; r=mix('#0b0807',r,np.clip(.12+1.0*r_,0,1)); q.metal=.35*r_*(a<0); return r,.12+.22*r_*(a<0)
    def mr(p,n,w):
        x=p[:,0]; hole=.10+1.7*nz(p,5.5,21)+.45*nz(p,17,22)+.95*step(-.02,.10,x)*step(ch[1]-.02,ch[1]+.10,p[:,1])-1.1*step(.03,-.08,x)*step(ch[1]+.19,ch[1]+.10,p[:,1]); low=p[:,1]-(ch[1]-.04+.06*nz(p*[1,.01,1],9,5)-.10*step(.0,.12,x)+.03*rnd(p,24,2)); return np.minimum(np.minimum(np.minimum(hole*.03,low),nk[1]-.005-p[:,1]+.4*np.maximum(0,nk[2]-p[:,2])),np.minimum(sh[0]+.075-np.abs(x)+.03*rnd(p,20,7),(w(['chest','spine','uparm_l','uparm_r','neck'])-.7)*.1))
    dress(c,'mail',mr,off=.010,smooth=16,push=lambda p,n:.008*crease(p,7,3),paint=mp,tris=1500,thick=.004,bump=mb)
    # belt, the front and back rag of a surcoat
    RP=cloth('#4c3b33','#1f1612',21,'cloth_linen',.12,dirt='#1a130d',hem=hy-.45,hemh=.5,stain='#2a1612'); bot=lambda t:hy-.36-.10*math.cos(t*2+.4)-.05*math.sin(t*7+1)-.035*math.sin(t*17+2)
    skirt(c,'surcoat',hy+.055,bot,off=.012,flare=.10,paint=RP,folds=.016,nf=9,thick=.003,slit=lambda t,y:(min(abs(t-.05),abs(abs(t)-math.pi))>.50+.16*math.sin(y*40)+.12*math.sin(y*17+t)) or (math.sin(t*13+3)*math.sin(y*31+t*5)>.93),bump=lambda p:.005*crease(p,9,8))
    bp=belt(c,hy+.052,off=.010,h=.034,name='belt',paint=leather('#3a281b','#130c08',4),thick=.005); bu=A([0,hy+.052,bp[0][2]+.008]); c.mesh('buckle',ringm(bu,(0,.05,1),.022,.0036,10,5),iron('#5a4a38','#6b3d20',.6,2),rigid='hips')
    o,ax,fw=c.grip('r'); ax=ax if ax[2]>0 else -ax; L=.76; e=[(0,.024,.024,.0048),(.10,.0235,.023,.0046),(.22,.0225,.0200,.0044),(.235,.0225,.0165,.0042),(.25,.0220,.0210,.0042),(.42,.0205,.0200,.0040),(.52,.0165,.0195,.0038),(.535,.0190,.0190,.0038),(.66,.0165,.0160,.0032),(.72,.0110,.0110,.0026),(L,.0006,.0006,.0008)]
    c.mesh('blade',blade(o+ax*.070,ax,fw,e),iron('#6f675c','#6e3a1e',.62,5),rigid='hand_r',dens=1.2); c.mesh('guard',tube('x',[o+ax*.058+fw*x+ax*y for x,y in ((-.095,.012),(-.085,.006),(0,0),(.085,.006),(.095,.012))],[.0062,.0072,.0088,.0072,.0062],7),iron('#4a443c','#5e3318',.7,6),rigid='hand_r')
    c.mesh('grip',tube('x',[o+ax*t for t in np.linspace(-.060,.054,9)],[.0110+.0008*(i%2) for i in range(9)],8),leather('#2c1f16','#0e0906',7),rigid='hand_r'); c.mesh('pommel',sphere('x',.0195,10,7).move(0,-.0195,0).scale(1,1,.7).move(*(o-ax*.076)),iron('#4a443c','#5e3318',.6,8),rigid='hand_r')
    st=dict(pose={'hips@':(0,-.020,0),'spine':(3,0,0),'head':(2,0,0)},arm_l=(6,10,14),arm_r=(4,12,20),breath=0.,sway=1.6,twitch=0.,look=.6,stride=.52,step=1.24,limp=.35,waddle=3.5,bob=.016,swing=12,lean=4,runlean=9,runstep=.74,lift=.075)
    people_clips(c,st,hunch=9,neckf=10,getup=2.2); swing_clips(c,st,reach=.11,T1=1.25,T2=1.35,jaw=26)
    def still(P,t,u):                                      # dead still, then a jerk of the head, the jaw drops and snaps shut
        stand(P,st); j=snap((t-1.6)/.10)*(1-ease((t-3.6)/.5)); r=wave(t*14)*(ease((t-1.55)/.05)*(1-ease((t-1.9)/.2))); q=ease((t-2.4)/.25)*(1-snap((t-3.1)/.07)); P.rot('head',-3*j+2*r,30*j+3*r,14*j); P.rot('jaw',20*q); P.rot('spine',0,6*j,1.2*r); P.rot('forearm_r',-6*j); P.foot('leg_l'); P.foot('leg_r')
    clip(c,'idle2',5.,still,True)
    def rise(P): pass
    return c
ALL=[skeleton]
