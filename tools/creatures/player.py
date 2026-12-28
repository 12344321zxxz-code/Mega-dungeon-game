"""The player's own body as the camera sees it: both arms from the shoulder, the right leg for the kick, arming sword, iron lantern, flask.
All poses are written in view coordinates: X right, Y up, D away from the eye, metres. The file is exported with the eye at the origin, looking along -Z."""
from creatures.brigand import *
from creatures.handpose import *
from creatures.clips2 import _R
from scipy.interpolate import Akima1DInterpolator,PchipInterpolator
from scipy.spatial.transform import RotationSpline
def player_arms():
    c=Creature('player_arms','Player','player',tex=2048,mass=80); H=1.80; c.radius=.3
    pt=human(c,H=H,gender=1,age=.52,muscle=.70,weight=.52,armdown=52,elbow=16,stance=3,toeout=6,curl=.06,tris=-1,skindetail=0.,skin='middleage_lightskinned_male_diffuse',fpose={'r':closer(.0142,along=.001,tilt=4,name='sword'),'l':closer(.0092,along=-.002,tilt=4,name='ring')})
    J=pt['J']; nm,W0=c._raw; ni={n:i for i,n in enumerate(nm)}; X=c._hum['X']; C0=(pt['eye_l']+pt['eye_r'])/2*[0,1,1]+A([0,0,.015]); c.cam=C0; V=lambda x,y,d:C0+A([-x,y,d])
    # finger bones, weights straight from the full rig
    FB=[]
    for s,q in (('l','L'),('r','R')):
        for i in range(1,6):
            for u in (1,2,3): n=f'f{i}{u}_{s}'; a,b=J[f'finger{i}-{u}.{q}']; c.bone(n,'hand_'+s if u==1 else f'f{i}{u-1}_{s}',a,b,.008,skin=False); FB.append((n,ni[f'finger{i}-{u}.{q}'],'hand_'+s))
    WW=np.pad(c._hum['W'],((0,0),(0,len(c.bones)-c._hum['W'].shape[1])))
    for n,i,h in FB: WW[:,c.bi[n]]=W0[:,i]; WW[:,c.bi[h]]-=W0[:,i]
    WW=np.clip(WW,0,None); WW/=WW.sum(1)[:,None]+1e-9; c._hum['W']=WW; sk=c.parts[0]; src=sk['src']; F=sk['F']
    # how far out on hand and fingers every point is: >0 = under the glove
    def glove(p):
        g=np.full(len(p),9.); d0=np.full(len(p),9.)
        for s,q in (('l','L'),('r','R')):
            wr=c.h('hand_'+s); kn=np.mean([J[f'finger{i}-1.{q}'][0] for i in (3,4)],0); fw=unit(kn-wr); ns=np.linalg.norm(p-(wr+kn)/2,axis=1)<.16; gg=(p-wr)@fw+.026
            for i in range(1,6):
                u=2 if i==1 else 1; a=J[f'finger{i}-{u}.{q}'][0]; b=J[f'finger{i}-{u+1}.{q}'][0]; e=J[f'finger{i}-3.{q}'][1]; L=np.linalg.norm(b-a); dv=unit(b-a); dseg=np.minimum(sd_capsule(p,a,b,0),np.minimum(sd_capsule(p,b,J[f'finger{i}-3.{q}'][0],0),sd_capsule(p,J[f'finger{i}-3.{q}'][0],e,0))); mine=np.ones(len(p),bool)
                for o in range(1,6):
                    if o!=i:
                        for z in (1,2,3): mine&=dseg<=sd_capsule(p,*J[f'finger{o}-{z}.{q}'],0)+1e-9
                t=(p-a)@dv; nearb=np.minimum(sd_capsule(p,b,J[f'finger{i}-3.{q}'][0],0),sd_capsule(p,J[f'finger{i}-3.{q}'][0],e,0))<sd_capsule(p,a,b,0)-.0015; cut_=np.where(nearb,-.004-.3*np.abs(t-L*.8),L*(.80 if i>1 else .62)-t); gg=np.where(mine&(dseg<.019)&(t>-.004),np.minimum(gg,cut_),gg)
            g=np.where(ns,gg,g)
        return np.where(g>8,-1.,g)
    fw_r=np.abs(X[:,0]); gx=glove(X); fore=lambda p:np.max([((p-c.h('forearm_'+s))@unit(c.h('hand_'+s)-c.h('forearm_'+s)))/np.linalg.norm(c.h('hand_'+s)-c.h('forearm_'+s))*(np.linalg.norm(p-c.h('hand_'+s),axis=1)<.4) for s in 'lr'],0)
    keep=(WW[:,[c.bi[n] for n in ['hand_l','hand_r']+[f[0] for f in FB]]].sum(1)>.02)&(gx<.006); k=keep[src][F].any(1); hx=np.isin(F,np.where(np.linalg.norm(X[src]-c.h('hand_l'),axis=1)<9)[0]).all(1); F=F[k&hx]; u,inv=np.unique(F,return_inverse=True)
    sk.update(name='skin',V=sk['V'][u],F=inv.reshape(-1,3),N=sk['N'][u],WW=WW[src[u]],uv0=sk['uv0'][u],vcav=sk['vcav'][u],src=src[u],reuv=True,dens=1.75,shade=.6)
    tips=[(t,d,s) for s in 'lr' for t,d,_ in pt['tips_'+s]]; joints=[(J[f'finger{i}-{z}.{q}'][0],q) for q in 'LR' for i in range(2,6) for z in (2,3)]
    def skinp(p,n,k):
        s=mix(k.skin,'#9c6c50',.35); s=s*.80; f=k.form; a,b=nz(p,38,3),nz(p,110,4); s=mix(s,'#8a4434',step(.0,.5,a)*.30); s=mix(s,'#b98a6a',step(.1,.6,-a+.4*b)*.25)
        for q,_ in joints: d=np.linalg.norm(p-q,axis=1); s=mix(s,'#94503c',np.exp(-(d/.013)**2)*.35)
        nail=np.zeros(len(p))
        for t,d,sd in tips:
            q=p-t; al=q@d; ce=c._gp[sd][0]; o=unit(t-ce); up=unit(o-d*(o@d)); si=np.cross(d,up); h=q@up; w=np.abs(q@si); nl=step(-.0165,-.0150,al)*step(.0035,.0015,al)*step(.0070,.0058,w)*step(.0005,.0022,h)*(np.linalg.norm(q,axis=1)<.022); nail=np.maximum(nail,nl); s=mix(s,'#1e140e',nl*np.clip(step(-.0012,.0010,al)+step(.0050,.0062,w),0,1)*.85+0*nl)
        s=mix(s,mix('#b08a76','#8c6654',.5+b),nail*.55); cr=np.clip(-k.cav,0,1); s=mix(s,'#3c241a',cr*.55); di=step(.05,.55,nz(p,30,8)+.5*cr); s=mix(s,'#2e2219',di*.45); return np.clip(s,0,1),np.clip(.27+.10*b+.25*nail-.12*di,.05,.8)
    def skinb(p): f1,f2,_=worley(p*A([1,1,1])*620); wr=np.abs(noise3(p*150)); return .00022*np.clip((f2-f1)*2,0,1)+.00030*np.clip(wr*3,0,1)+.0004*nz(p,70)
    sk['paint']=skinp; sk['bump']=skinb
    # half-finger gloves
    LG=leather('#3d2c1f','#150e09',71,size=.14,gloss=.30,dirt='#241a12')
    def gp(p,n,k): r,g=LG(p,n,k); e=glove(p); r=mix(r,'#8a6e4c',step(.0032,.0022,np.abs(e-.0045))*(np.sin(p@A([1500.,1300,1700]))>-.2)*.7); w=np.clip(k.form[:,1] if hasattr(k,'form') else 0*g,0,1); r=mix(r,'#6e5238',np.clip(.8*w+.8*np.clip(k.cav,0,1),0,1)*.45); return r,np.clip(g+.05,.08,.5)
    dress(c,'gloves',lambda p,n,w:glove(p),off=.0021,smooth=1,paint=gp,tris=2150,thick=.0016,bump=lambda p:.0009*crease(p,42,5,(1,1,1))+.0003*nz(p,240)); 
    # sleeves of oiled leather, linen cuffs, a strap
    SL=leather('#4d3524','#1a110a',72,size=.24,gloss=.30,dirt='#231910'); el=c.h('forearm_l')
    def sp(p,n,k): r,g=SL(p,n,k); t=fore(p); bd=step(.560,.566,t)*step(.632,.626,t); r=mix(r,'#24170f',bd*.8); r=mix(r,'#0c0705',(step(.007,.002,np.abs(t-.562))+step(.007,.002,np.abs(t-.630)))*.8); r=mix(r,'#120b07',step(.012,.004,np.abs(t-.845))*.8); r=mix(r,'#8a6e4c',step(.006,.003,np.abs(t-.815))*(np.sin(p@A([700.,900,800]))>0)*.6); return r,g
    ua=lambda p:sym(p)[:,0]-c.h('uparm_l')[0]
    dress(c,'sleeves',lambda p,n,w:np.minimum(np.minimum((.865-fore(p))*.25,ua(p)+.012),(w(['uparm_l','uparm_r','forearm_l','forearm_r','hand_l','hand_r','chest'])-.7)*.1),off=.0125,smooth=16,push=lambda p,n:.0055*crease(p,13,3,(1,1,1))+.003*step(.80,.865,fore(p)),paint=sp,tris=1950,thick=.0035,bump=lambda p:.0032*crease(p,26,3,(1,1,1))+.0016*(lambda t:step(.557,.566,t)*step(.635,.626,t))(fore(p))+.0005*nz(p,150),dens=.82)
    CP=cloth('#8a8068','#4a4232',73,'cloth_linen',.06,dirt='#3a2e20')
    dress(c,'cuffs',lambda p,n,w:np.minimum((fore(p)-.80)*.25,.0-0*p[:,0]+(1.015+.012*np.sin(p@A([90.,70,110]))-fore(p))*.25),off=.0068,smooth=6,push=lambda p,n:.0032*crease(p,30,6,(1,1,1)),paint=CP,tris=620,thick=.002,bump=lambda p:.0016*crease(p,55,6,(1,1,1))+.0002*nz(p,300),dens=1.)
    # leg
    ky=c.h('shin_r')[1]; hy=c.h('hips')[1]; R_=['thigh_r','shin_r']
    dress(c,'trousers',lambda p,n,w:np.minimum(np.minimum(p[:,1]-(ky-.16),-p[:,0]-.012),np.minimum(hy-.02-p[:,1],(w(['thigh_r','shin_r'])-.55)*.1)),off=.014,smooth=12,push=lambda p,n:.012*crease(p,7,5),paint=cloth('#4a4133','#1f1a13',75,'cloth_linen',.10,dirt='#2a2117',hem=ky-.1,hemh=.35,patches=((pt['surf'](c.h('shin_r')+A([0,.02,.2])),(.06,.07),'#5f4d3a'),)),tris=600,dens=.36,bump=lambda p:.006*crease(p,12,5))
    BL=leather('#463020','#170e08',76,size=.26,dirt='#33281b',gloss=.28)
    def bp(p,n,k): r,g=BL(p,n,k); so=step(-.6,-.85,n[:,1])*step(.02,.008,p[:,1]); r=mix(r,'#1c140d',step(.016,.012,p[:,1])*.7); hn=np.sin(p[:,0]*330)*np.sin(p[:,2]*330)>.72; r=mix(r,'#6e675a',so*hn*.8); r=mix(r,'#3a2e20',so*step(-.1,.4,nz(p,20,3))*.6); return r,g
    boots(c,ky-.075,bp,sides=('r',),tris=900,res=.006); c.parts[-1]['dens']=.55
    # sword
    G,ax,f,pn=c._gp['r']; e=unit(f-ax*(f@ax)); c.bone('sword_b','hand_r',G,G+ax*.1,.01,skin=False); s0=.060; BLN=.78; rg=np.random.default_rng(8)
    side=np.cross(ax,e); xs=np.r_[0,.02,np.linspace(.06,.66,12),.70,.735,.762,.775,BLN]; w=np.interp(xs,[0,.4,.66,.735,.762,.775,BLN],[.0245,.0205,.0170,.0118,.0070,.0036,.0004]); th=np.interp(xs,[0,.5,.735,BLN],[.0030,.0025,.0020,.0004]); fu=np.interp(xs,[0,.02,.48,.56,1],[.0066,.0066,.0050,0,0]); Vb,Fb=[],[]
    for i,(x,a,t,q) in enumerate(zip(xs,w,th,fu)):
        n1,n2=[(rg.random()<.42)*rg.uniform(.0004,.0014)*(.04<x<.72) for _ in range(2)]; o=G+ax*(s0+x); g_=.55 if q>0 else 1.; qq=max(q,.0008)
        Vb+=[o+e*(a-n1),o+e*(qq*1.25)+side*t,o+e*qq*.6+side*t*g_,o-e*qq*.6+side*t*g_,o-e*(qq*1.25)+side*t,o-e*(a-n2),o-e*(qq*1.25)-side*t,o-e*qq*.6-side*t*g_,o+e*qq*.6-side*t*g_,o+e*(qq*1.25)-side*t]
    n=10
    for i in range(len(xs)-1):
        for j in range(n): a_,b_=i*n+j,i*n+(j+1)%n; Fb+=[[a_,b_,b_+n],[a_,b_+n,a_+n]]
    Vb,Fb=A(Vb),A(Fb); T_=Vb[Fb]; mid=T_.mean(1); cen=G+ax*((mid-G)@ax)[:,None]; 
    if (np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0])*(mid-cen)).sum()<0: Fb=Fb[:,::-1]
    def steel(p,n,k):
        x=(p-G)@ax-s0; y=np.abs((p-G)@e); hw=np.interp(x,xs,w); ed=step(.0052,.0030,hw-y); q=np.stack([x*9,(p-G)@e*260,(p-G)@side*50],1); sc=noise3(q*3.1); g1=noise3(np.stack([x*14,y*900,p[:,0]*0],1)); h=nz(np.stack([x*7,y*60,x*0],1),1.,5)+.5*nz(np.stack([x*30,y*200,x*0],1),1.,6)
        r=mix('#77756f','#9b9992',np.clip(.5+.5*h+.18*sc,0,1)); r=mix(r,'#5b5852',step(.25,.7,h)*.5); r=mix(r,'#d4d2ca',ed*(.75+.25*g1)); fl=(y<np.interp(x,[0,.48,.56],[.0062,.0048,0])); r=mix(r,'#4d4942',fl*.45); ru=step(.34,.62,nz(np.stack([x*22,y*160,((p-G)@side>0)*7.],1),1.,9)+.25*(x<.05)); r=mix(r,mix('#6e3f22','#3a2114',.5+sc),ru*.75*(1-ed)); ln=(np.abs(noise3(np.stack([x*55+y*900,x*4,y*0],1)))<.035)*(noise3(np.stack([x*6,y*0,x*0+3],1))>.05); r=mix(r,'#c4c2ba',ln*.5); k.metal=.62*(1-ru*.8); return np.clip(r,0,1),np.clip(.60+.16*ed-.35*ru-.10*h-.12*fl,.1,.85)
    c.mesh('blade',Mesh().add('x',Vb,Fb,np.zeros((len(Vb),2))),steel,rigid='sword_b',dens=1.5,crease=24,bump=lambda p:.00012*noise3(np.stack([(p-G)@ax*60,(p-G)@e*700,(p-G)@side*300],1)))
    gi=iron('#6d6a63','#5e3a22',.18,81); sq=lambda x,a,b:[G+ax*(x+a*z1)+e*0+side*b*z2 for z1,z2 in ((1,1),(1,-1),(-1,-1),(-1,1))]
    M=Mesh(); gv=[]; ys=[-.098,-.094,-.055,-.016,0,.016,.055,.094,.098]; hh=[.0042,.0056,.0050,.0058,.0085,.0058,.0050,.0056,.0042]; tt=[.0040,.0054,.0052,.0064,.0092,.0064,.0052,.0054,.0040]; dr=[.0035,.003,.001,0,0,0,.001,.003,.0035]
    for y,h_,t_,d_ in zip(ys,hh,tt,dr): o=G+ax*(s0-.004+d_)+e*y; gv+=[o+ax*h_+side*t_*.62,o+ax*h_*.55+side*t_,o-ax*h_*.55+side*t_,o-ax*h_+side*t_*.62,o-ax*h_-side*t_*.62,o-ax*h_*.55-side*t_,o+ax*h_*.55-side*t_,o+ax*h_-side*t_*.62]
    gf=[[i*8+a,i*8+(a+1)%8,(i+1)*8+(a+1)%8] for i in range(8) for a in range(8)]+[[i*8+a,(i+1)*8+(a+1)%8,(i+1)*8+a] for i in range(8) for a in range(8)]+[[0,a+1,a] for a in range(1,7)]+[[64,64+a,64+a+1] for a in range(1,7)]
    gv,gf=A(gv),A(gf); T_=gv[gf]; md=T_.mean(1); ce=G+ax*(s0-.003)+e*((md-G)@e)[:,None]*.9; gf=gf if (np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0])*(md-ce)).sum()>0 else gf[:,::-1]; c.mesh('guard',Mesh().add('x',gv,gf,np.zeros((len(gv),2))),gi,rigid='sword_b',dens=1.4,crease=40,bump=lambda p:.0002*nz(p,260))
    Rg=np.stack([e,ax,-side],1); hp=[(.0118,.0095),(.0136,.0112),(.0142,.0118),(.0146,.0122),(.0142,.0118),(.0132,.0110),(.0126,.0104)]; ysg=np.linspace(-.062,s0-.010,7); V_,F_=[],[]
    for (a,b),y in zip(hp,ysg):
        for j in range(14): z=j*2*np.pi/14; V_.append(G+ax*y+e*a*math.cos(z)+side*b*math.sin(z))
    F_=[[i*14+j,i*14+(j+1)%14,(i+1)*14+(j+1)%14] for i in range(6) for j in range(14)]+[[i*14+j,(i+1)*14+(j+1)%14,(i+1)*14+j] for i in range(6) for j in range(14)]; V_,F_=A(V_),A(F_); T_=V_[F_]; md=T_.mean(1); F_=F_ if (np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0])*(md-(G+ax*((md-G)@ax)[:,None]))).sum()>0 else F_[:,::-1]
    sp_=lambda p:np.abs(np.sin(((p-G)@ax)*2*np.pi/.0085*.5+np.arctan2((p-G)@side,(p-G)@e)*.5)); HL=leather('#33231a','#0f0906',82,size=.08,gloss=.34)
    c.mesh('grip',Mesh().add('x',V_,F_,np.zeros((len(V_),2))),lambda p,n,k:(lambda r:(r[0]*(.55+.45*np.clip(sp_(p)*1.6,0,1))[:,None],r[1]))(HL(p,n,k)),rigid='sword_b',dens=1.2,bump=lambda p:.0011*np.clip(sp_(p)*1.5,0,1),crease=80)
    pm=lathe('x',[(0,-.0085),(.0085,-.0085),(.0125,-.0068),(.0190,-.0068),(.0225,-.0030),(.0225,.0030),(.0190,.0068),(.0125,.0068),(.0085,.0085),(0,.0085)],18).map(lambda v:v@np.stack([e,side,ax],1).T+G-ax*.0835); T_=np.vstack([v[f] for v,f,_ in pm.parts.values()]); pm=pm if (np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0])*(T_.mean(1)-(G-ax*.0835))).sum()>0 else pm.flip(); c.mesh('pommel',pm,gi,rigid='sword_b',dens=1.4,crease=35,bump=lambda p:.0002*nz(p,260))
    c.bone('blade_base','sword_b',G+ax*s0,G+ax*(s0+.1),.01,skin=False); c.bone('blade_tip','sword_b',G+ax*(s0+BLN),G+ax*(s0+BLN+.05),.01,skin=False)
    # lantern: hangs from the wrapped ring, frame: x along the grip, y up
    GL,al,fl,pl=c._gp['l']; Lx=unit(al*[1,0,1]); Ly=A([0,1.,0]); RL=np.stack([Lx,Ly,np.cross(Lx,Ly)],1); c.bone('lantern_b','hand_l',GL,GL-Ly*.1,.01,skin=False); L=lambda m:m.map(lambda v:v@RL.T+GL); FI=iron('#3b3834','#5a3a24',.30,91); rr=.041
    def fix(m): return m
    ring=[(rr*math.sin(t),-rr+rr*math.cos(t),0) for t in np.linspace(math.radians(52),math.radians(308),22)]; c.mesh('l_ring',L(tube('x',ring,.0034,7)),FI,rigid='lantern_b',dens=1.5); wr_=[(rr*math.sin(t),-rr+rr*math.cos(t),0) for t in np.linspace(math.radians(-58),math.radians(58),11)]; c.mesh('l_wrap',L(tube('x',wr_,[.0058,.0078,.0088,.0090,.0092,.0092,.0092,.0090,.0088,.0078,.0058],9)),leather('#4a3322','#170f09',92,size=.06,gloss=.3),rigid='lantern_b',dens=1.4,bump=lambda p:.0006*np.abs(np.sin(((p-GL)@Lx)*900)))
    y0=-2*rr; hexr=lambda pr,seg=6:lathe('x',pr,seg); c.mesh('l_loop',L(tube('x',[(0,y0-.0035+.009*math.cos(t)-.006,.009*math.sin(t)) for t in np.linspace(0,2*np.pi,13)],.0026,6,cap=False)+hexr([(.0045,0),(.0045,.008),(.002,.010)],8).move(0,y0-.030,0)),FI,rigid='lantern_b',dens=1.4)
    yt=y0-.028; c.mesh('l_cap',L(hexr([(.050,-.040),(.053,-.040),(.053,-.0365),(.040,-.028),(.0265,-.020),(.0225,-.0175),(.0225,-.0085),(.0265,-.0070),(.020,-.0015),(.0045,.0025),(0,.003)],12).move(0,yt,0)),FI,rigid='lantern_b',dens=1.3,crease=34,bump=lambda p:.0004*nz(p,170))
    yb=yt-.040; hb=.098; M=Mesh()
    for i in range(6): t=i*np.pi/3+.26; M+=tube('x',[(.0455*math.cos(t),yb+.001,.0455*math.sin(t)),(.0455*math.cos(t),yb-hb*.5,.0455*math.sin(t)),(.0455*math.cos(t),yb-hb-.001,.0455*math.sin(t))],[.0032,.0027,.0032],6)
    M+=tube('x',[(.0465*math.cos(t),yb-hb*.52,.0465*math.sin(t)) for t in np.linspace(0,2*np.pi,19)],.0022,5,cap=False); c.mesh('l_bars',L(M),FI,rigid='lantern_b',dens=1.3)
    c.mesh('l_base',L(hexr([(0,-.022),(.040,-.022),(.050,-.0185),(.054,-.012),(.054,-.004),(.0505,0),(.036,0),(.034,-.002),(0,-.002)],12).move(0,yb-hb,0)),FI,rigid='lantern_b',dens=1.3,crease=34,bump=lambda p:.0004*nz(p,170)); gc=GL+Ly*(yb-hb*.5)
    def candle(p,n,k): d=(p-GL)[:,1]-(yb-hb+.034); return mix('#b89a62','#e8b868',step(-.03,.0,d)),.35,np.clip(.55+d*16,.05,.9)
    c.mesh('l_candle',L(lathe('x',[(.0165,-.002),(.0155,.020),(.0150,.034),(.0110,.0355),(.004,.0325),(0,.032)],12).move(0,yb-hb,0)+tube('x',[(0,yb-hb+.031,0),(.0008,yb-hb+.040,.0004)],.0011,4)),candle,rigid='lantern_b',dens=1.); fy=yb-hb+.038
    c.mesh('l_flame',L(lathe('x',[(0,0),(.0042,.003),(.0064,.010),(.0058,.017),(.0034,.026),(.0012,.034),(0,.038)],9).move(0,fy,0)),lambda p,n,k:(lambda h:(ramp(np.clip(h/.038,0,1),'#5a60c0','#ff9a30','#ffd070','#ffe9b0','#ffc060'),.05,np.clip(.35+h*60,.3,1)))((p-GL)[:,1]-fy),rigid='lantern_b',dens=.8,shade=0)
    c.mesh('l_glass',L(lathe('x',[(.0425,0),(.0425,hb)],18,cap=False).move(0,yb-hb,0)),lambda p,n,k:(np.tile(col('#ffcf8a'),(len(p),1)),.8),rigid='lantern_b',dens=.1); c.bone('flame','lantern_b',GL+Ly*(fy+.016),GL+Ly*(fy+.05),.01,skin=False); lb=yb-hb-.022
    # flask, held by the neck, belly below the little finger
    c.bone('flask_b','hand_l',GL,GL-al*.1,.01,skin=False); Rk=np.stack([np.cross(-al,fl),-al,fl],1); Rk[:,2]=np.cross(Rk[:,0],Rk[:,1]); K=lambda m:m.map(lambda v:v@Rk.T+GL)
    c.mesh('f_body',K(lathe('x',[(0,-.052),(.0085,-.052),(.0112,-.049),(.0095,-.044),(.0090,-.020),(.0092,.030),(.012,.042),(.026,.056),(.0345,.076),(.0360,.098),(.031,.122),(.020,.131),(0,.133)],16)),lambda p,n,k:(lambda y:(lambda r:(mix(r[0],tint(photo(p,n,'copper',.05),'#8a6a48',.6),step(.004,-.004,y-.034)),np.where(y<.034,.5,r[1])))(leather('#5a3c26','#1c110a',95,size=.12,gloss=.34)(p,n,k)))((p-GL)@(-al)),rigid='flask_b',dens=.9,crease=40,bump=lambda p:.0004*nz(p,150))
    c.view=dict(V=V,lb=lb); player_clips(c,V,G,ax,e,GL,al,fl); return c
# ------------------------------------------------------------------------------------------------ clips
def frame2(a,f): a=unit(a); f=A(f,float); f=unit(f-a*(f@a)); return np.stack([a,f,np.cross(a,f)],1)
def track(keys,n):
    """keys {name:[(t,value),...]} -> smooth curve"""
    pass
class Arm:
    """one arm written as a path of the grip: place G, direction the thumb side points to (blade), direction of the knuckles, shoulder shift, elbow direction"""
    def __init__(s,keys): s.k=[(k+({},))[:5] if len(k)<5 else k for k in keys]
    def at(s,T):
        K=s.k; t=A([k[0] for k in K]); P=A([k[1] for k in K],float); Fr=[frame2(k[2],k[3]) for k in K]; so=A([k[4].get('so',(0,0,0)) for k in K],float); po=A([k[4].get('po',s.pole) for k in K],float); ex={x:A([k[4].get(x,0.) for k in K],float) for x in ('open','point')}
        if len(K)==1: return P[0],Fr[0],so[0],po[0],{x:v[0] for x,v in ex.items()}
        T=min(max(T,t[0]),t[-1]); I=(lambda v:(Akima1DInterpolator if len(K)>4 else PchipInterpolator)(t,v)(T)); 
        R=_R.from_matrix(np.stack(Fr)); Rm=RotationSpline(t,R)(T).as_matrix() if len(K)>2 else R[0].as_matrix()@_R.from_rotvec((R[0].inv()*R[1]).as_rotvec()*ease((T-t[0])/(t[1]-t[0]))).as_matrix(); i=max(0,min(len(K)-2,int(np.searchsorted(t,T,side='right'))-1)); L=(lambda v:PchipInterpolator(t,v)(T)); return I(P) if s.ends else L(P),Rm,L(so),L(po),{x:float(L(v)) for x,v in ex.items()}
    ends=True
class RArm(Arm): pole=(.55,-1.,-.35)
class LArm(Arm): pole=(-.60,-1.,-.25)
RI=((.235,-.225,.43),(-.12,.68,.72),(-.10,-.72,.69)); LI=((-.285,-.045,.53),(.90,.10,.05),(.10,-.30,.95))
OFFR=((.30,-.72,.26),(-.05,.70,.70),(0,-.7,.7)); OFFL=((-.34,-.70,.26),(.9,.1,.05),(.1,-.3,.95))
def player_clips(c,V,G0,ax,e0,GL,al,fl):
    MV=A([-1.,1,1]); C0=c.cam; stat={}
    def off(n,F): return F
    def put(P,sd,g,Fr,so,po,ex,t=0.):
        g0,a0,f0=(G0,ax,e0) if sd=='r' else (GL,al,fl); hn,fn,un='hand_'+sd,'forearm_'+sd,'uparm_'+sd; Gc=C0+g*MV; R=frame2(Fr[:,0]*MV,Fr[:,1]*MV)@frame2(a0,f0).T; Rh=R; rest=c.h(hn); reach=np.linalg.norm(c.h(fn)-c.h(un))+np.linalg.norm(rest-c.h(fn))-.004; S0=c.h(un)+so*MV; ud=unit(rest-c.h(fn))
        for it in range(3):
            W=Gc-Rh@(g0-rest); S=S0.copy(); d=W-S; L=np.linalg.norm(d)
            if L>reach: S=S+d*(1-reach/L)
            P.T[un]=S-c.h(un); P.R.pop(un,None); P.R.pop(fn,None); P.ik('arm_'+sd,W,pole=po*MV,keep=False); Rf=P.world(fn)[0]; F=Rf@ud; f=R@f0; th=math.degrees(math.acos(np.clip(F@unit(f),-1,1)))
            lim=42. if sd=='r' else 60.; dl=min(30.,max(0,th-lim)); v=np.cross(unit(f),F); Rh=_R.from_rotvec(unit(v)*math.radians(dl)).as_matrix()@R if dl>0 else R
        stat[sd]=max(stat.get(sd,0),th-dl); rel=Rf.T@Rh; q=_R.from_matrix(rel).as_quat(); tw=2*math.atan2(q[:3]@ud,q[3]); tw=(tw+math.pi)%(2*math.pi)-math.pi; P.R[fn]=P.R[fn]@_R.from_rotvec(ud*tw*.55).as_matrix(); Rf=P.world(fn)[0]; P.R[hn]=Rf.T@Rh
        if sd=='r': P.R['sword_b']=Rh.T@R
        return Rh,Gc
    hinge={}
    for s,q in (('l','L'),('r','R')):
        J=c.pts['J']
        for i in range(1,6):
            j1,j2,j3,e=[J[f'finger{i}-1.{q}'][0],J[f'finger{i}-2.{q}'][0],J[f'finger{i}-3.{q}'][0],J[f'finger{i}-3.{q}'][1]]; h=np.cross(unit(j2-j1),unit(e-j3)); hinge[s,i]=unit(h)
    def opened(P,k,which=(1,2,3,4,5),s='l'):
        for i in which:
            for u,d in zip((1,2,3),(46,60,38) if i>1 else (10,22,20)): P.R[f'f{i}{u}_{s}']=_R.from_rotvec(hinge[s,i]*math.radians(-d*k)).as_matrix()
    HID=A([0,-1.3,-.9])
    def build(name,T,R,L,loop=False,ev=None,add=None,flask=None,lant=None,leg=None,speed=0.,fps=60):
        """flask/lant(t)->True while it is in the hand"""
        n=max(2,int(round(T*fps))+1); fr=[]; g_=[]; pts=[]; stat.clear()
        for i in range(n):
            t=i/(n-1)*T; P=Pose(c); d=add(t,i/(n-1)) if add else {}; r=R.at(t); l=L.at(t); rr=lambda k:_R.from_euler('xyz',d.get(k,(0,0,0)),degrees=True).as_matrix()
            put(P,'r',r[0]+A(d.get('r',(0,0,0))),rr('rr')@r[1],r[2]+A(d.get('r',(0,0,0)))*.6,r[3],r[4]); Rh,Gc=put(P,'l',l[0]+A(d.get('l',(0,0,0))),rr('lr')@l[1],l[2]+A(d.get('l',(0,0,0)))*.6,l[3],l[4]); g_.append((Rh,Gc)); 
            if l[4].get('open'): opened(P,l[4]['open'])
            if l[4].get('point'): opened(P,l[4]['point'],(1,2)); 
            if leg: leg(P,t)
            fr.append(P)
        # the lantern swings behind the hand like a pendulum
        dt=1/480.; ts=np.linspace(0,T,n); gx=np.stack([g for _,g in g_]); cyc=4 if loop else 1; th=np.zeros(2); om=np.zeros(2); out=np.zeros((n,2)); f_=PchipInterpolator(ts,gx); acc=f_.derivative(2); vel=f_.derivative(1); N_=int(T/dt)
        for cy in range(cyc):
            pv=vel(0.)
            for k in range(N_+1):
                t=min(T,k*dt); v=vel(t); a=np.clip((v-pv)/dt,-14,14); pv=v; dr=-a[[0,2]]/.20; om+=(dr-9.81/.20*np.sin(th)-5.5*om)*dt; th=np.clip(th+om*dt,-.9,.9); i=int(round(t/T*(n-1))); out[i]=th
        env=np.ones(n) if loop else np.clip((T-ts)/(.30*T),0,1)
        for i,P in enumerate(fr):
            # when the hand is busy the lantern hangs at the belt, just out of the picture, so its light goes on
            Rh,Gc=g_[i]; t=ts[i]; x=Rh@al; x=unit(x*[1,0,1]); x0=unit(al*[1,0,1]); yaw=math.atan2(x0[2],x0[0])-math.atan2(x[2],x[0]); yaw=(yaw+math.pi)%(2*math.pi)-math.pi; Ry=_R.from_rotvec([0,yaw,0]).as_matrix(); o=out[i]*env[i]; Rs=_R.from_rotvec([-o[1],0,o[0]]).as_matrix(); on=lant is None or lant(t); hw=P.world('hand_l')
            set_world(P,'lantern_b',Rs@Ry,Gc if on else C0+A([.32,-.60,.24])); fl_=flask is not None and flask(t); 
            if not fl_: set_world(P,'flask_b',I3,C0+HID+[.3,0,0])
        c.clips.append(dict(name=name,dur=T,loop=loop,speed=speed,n=n,fr=fr,ev=ev or {})); print(f'  {name}: wrist r {stat.get("r",0):.0f} l {stat.get("l",0):.0f}')
    r0=(0,*RI); l0=(0,*LI); RA=RArm([r0]); LA=LArm([l0]); at=lambda t,q,**k:(t,*q,k)
    build('idle',3.6,RA,LA,True,add=lambda t,u:dict(r=(.0022*wave(u),.0050*wave(u,.1),.002*wave(u)),l=(-.002*wave(u,.1),.0055*wave(u,.02),0),rr=(1.1*wave(u,.25),.6*wave(u),.9*wave(u,.4)),lr=(0,0,1.*wave(u))),fps=30)
    build('walk',1.0,RA,LA,True,add=lambda t,u:dict(r=(.012*wave(u),-.004-.010*abs(math.sin(2*math.pi*u)),.008*wave(u,.2)),l=(.012*wave(u),-.004-.011*abs(math.sin(2*math.pi*u+.3)),-.010*wave(u,.2)),rr=(2.4*wave(u*2,.1),1.5*wave(u),2.2*wave(u,.15)),lr=(0,3*wave(u),1.6*wave(u))),ev=dict(step=0.,step2=.5),speed=1.6,fps=30)
    RR=((.245,-.225,.38),(-.30,.86,.40),(-.05,-.42,.90)); build('run',.64,RArm([(0,*RR)]),LArm([(0,(-.300,-.095,.46),*LI[1:])]),True,add=lambda t,u:dict(r=(.030*wave(u),-.012+.022*wave(u*2,.05),.045*wave(u,.2)),l=(.026*wave(u),-.012+.022*wave(u*2,.10),-.045*wave(u,.2)),rr=(6*wave(u*2,.2),4*wave(u),5*wave(u,.1)),lr=(4*wave(u*2),5*wave(u),3*wave(u))),ev=dict(step=0.,step2=.32),speed=4.6,fps=30)
    build('lower',.30,RArm([r0,at(.30,OFFR)]),LArm([l0,at(.30,OFFL)])); build('raise',.35,RArm([at(0,OFFR),at(.35,RI)]),LArm([at(0,OFFL),at(.35,LI)]))
    # cuts: (time, place, blade direction, knuckles)
    LB=lambda T,q=(-.36,-.17,.42):LArm([l0,(.35*T,q,LI[1],LI[2]),(.6*T,q,LI[1],LI[2]),at(T,LI)]); E1=((-.17,-.235,.40),(-.62,.72,.30),(-.45,-.62,.65)); L1=((-.40,-.24,.36),(.88,.1,.0),(.1,-.3,.95))
    Lout=LArm([l0,(.20,*L1),(.62,*L1)]); Lin=LArm([(0,*L1),(.30,*L1),at(.62,LI)])
    P2=dict(po=(.30,-1.,-.45))
    build('slash_r',.62,RArm([r0,(.10,(.345,-.015,.36),(.46,.84,-.28),(.10,.26,.96),dict(so=(.03,.02,-.03))),(.17,(.350,.000,.46),(.66,.72,.22),(-.42,.12,.90),dict(so=(.02,.02,.04))),(.24,(.12,-.08,.53),(-.26,.68,.69),(-.86,-.50,.17),dict(so=(-.07,.0,.12))),(.29,(-.09,-.16,.51),(-.80,.20,.57),(-.58,-.56,-.60),dict(so=(-.12,-.02,.12))),(.37,(-.25,-.235,.43),(-.97,-.12,.22),(-.06,-.75,-.20),dict(so=(-.13,-.02,.08))),(.62,*E1,dict(so=(-.08,0,.05)))]),Lout,ev=dict(hit=.24))
    build('slash_l',.62,RArm([(0,*E1,dict(so=(-.08,0,.05))),(.09,(-.25,-.17,.39),(-.80,.60,-.06),(-.20,-.20,.96),dict(so=(-.12,0,.03),**P2)),(.16,(-.13,-.11,.48),(-.60,.70,.38),(.40,-.10,.90),dict(so=(-.08,.0,.08),**P2)),(.22,(.08,-.09,.54),(.12,.80,.58),(.94,-.28,.18),dict(so=(-.02,.0,.10),**P2)),(.28,(.27,-.11,.49),(.76,.52,.38),(.55,-.72,-.20),dict(so=(.03,0,.05))),(.37,(.385,-.165,.41),(.90,.42,.08),(.20,-.60,.45),dict(so=(.04,0,.0))),(.62,*RI)]),Lin,ev=dict(hit=.22))
    build('chop',.70,RArm([r0,(.12,(.21,.06,.34),(.03,.93,-.36),(0,.35,.93),dict(so=(.0,.05,-.02))),(.20,(.18,.09,.43),(-.02,.97,.20),(0,-.18,.98),dict(so=(-.02,.06,.03))),(.28,(.11,-.10,.54),(-.10,.58,.81),(0,-.82,.58),dict(so=(-.06,0,.12))),(.35,(.07,-.24,.50),(-.16,-.05,.98),(0,-.98,-.05),dict(so=(-.07,-.04,.10))),(.45,(.08,-.27,.45),(-.18,-.08,.97),(0,-.98,-.08),dict(so=(-.05,-.04,.06))),(.70,*RI)]),LB(.70),ev=dict(hit=.28))
    HW=((.335,.055,.31),(.34,.62,-.70),(.10,.74,.66)); Hs=dict(so=(.05,.04,-.07)); L2=((-.36,-.12,.46),(.90,.12,.05),(.1,-.3,.95))
    build('heavy_wind',.45,RArm([r0,(.18,(.33,-.06,.34),(.20,.97,.05),(-.05,.0,1.),dict(so=(.02,.0,-.03))),(.38,(.340,.060,.305),(.34,.60,-.72),(.10,.74,.66),Hs),(.45,*HW,Hs)]),LArm([l0,(.45,*L2)]))
    build('heavy_hit',.75,RArm([(0,*HW,Hs),(.055,(.37,.12,.34),(.42,.88,-.10),(.0,.12,.99),dict(so=(.03,.04,.0))),(.11,(.30,.06,.48),(.36,.90,.24),(-.45,-.06,.89),dict(so=(-.02,.03,.08))),(.16,(.10,-.08,.56),(-.24,.72,.65),(-.80,-.56,.20),dict(so=(-.08,.0,.17))),(.22,(-.12,-.20,.53),(-.80,.0,.60),(-.52,-.72,-.42),dict(so=(-.14,-.03,.15))),(.32,(-.27,-.33,.42),(-.92,-.38,.10),(-.20,-.70,-.20),dict(so=(-.15,-.04,.10))),(.44,(-.26,-.34,.40),(-.93,-.30,.12),(-.25,-.70,.20),dict(so=(-.13,-.03,.08))),(.75,*RI)]),LArm([(0,*L2),(.14,(-.42,-.25,.34),*LI[1:]),(.45,(-.42,-.25,.34),*LI[1:]),at(.75,LI)]),ev=dict(hit=.16))
    BU=((.285,-.215,.44),(-.95,.16,.26),(.24,-.05,.97)); LBk=((-.40,-.22,.40),*LI[1:])
    build('block_up',.14,RArm([r0,(.14,*BU,dict(so=(.0,.0,.03)))]),LArm([l0,(.14,*LBk)])); build('block_hit',.30,RArm([(0,*BU,dict(so=(.0,.0,.03))),(.05,(.305,-.245,.36),(-.90,.32,.10),(.12,.02,.99)),(.11,(.290,-.205,.42),(-.95,.12,.28),(.24,-.05,.97)),(.18,(.290,-.225,.43),(-.94,.19,.23),(.24,-.05,.97)),(.30,*BU,dict(so=(.0,.0,.03)))]),LArm([(0,*LBk),(.06,(-.41,-.25,.36),*LI[1:]),(.30,*LBk)]),ev=dict(hit=0.))
    # kick: hip pushed forward, knee up, sole forward, down again
    an0,hi0=c.h('foot_r'),c.h('thigh_r'); tk=[0,.10,.17,.22,.27,.40,.55,.70]; ak=PchipInterpolator(tk,A([(.13,-1.45,.0),(.12,-.86,.24),(.08,-.40,.48),(.045,-.265,.76),(.045,-.275,.755),(.09,-.62,.46),(.12,-1.05,.22),(.13,-1.45,.0)])); hk=PchipInterpolator(tk,A([(.10,-.86,-.06),(.10,-.78,-.02),(.09,-.70,.05),(.08,-.64,.06),(.08,-.64,.06),(.09,-.74,.04),(.10,-.82,-.03),(.10,-.86,-.06)])); pk=PchipInterpolator(tk,A([10,20,-25,-78,-78,-40,0,10.]))
    def leg(P,t):
        h=C0+hk(t)*MV; a=C0+ak(t)*MV; P.T['thigh_r']=h-hi0; P.ik('leg_r',a,pole=A([-.10,1.,.35]),end=(float(pk(t)),0,0))
    build('kick',.70,RArm([r0,(.12,(.36,-.18,.40),(.10,.88,.45),(-.05,-.42,.90)),(.22,(.43,-.15,.33),(.42,.88,.20),(.05,-.20,.98),dict(so=(.05,.02,-.04))),(.34,(.42,-.17,.34),(.36,.90,.24),(.05,-.22,.97)),(.70,*RI)]),LArm([l0,(.12,(-.40,-.09,.44),*LI[1:]),(.22,(-.46,-.05,.38),*LI[1:]),(.34,(-.45,-.07,.39),*LI[1:]),at(.70,LI)]),ev=dict(hit=.22),leg=leg)
    # throw: the lantern goes to the belt out of sight, the hand comes over with the stone, open at the release
    TB=((-.46,.02,.10),(.30,.55,-.78),(-.2,.80,.55)); build('throw',.50,RArm([r0,(.12,(.27,-.24,.40),*RI[1:]),(.20,(.29,-.26,.36),*RI[1:]),(.50,*RI)]),LArm([l0,(.07,(-.42,-.08,.30),(.70,.45,-.55),(-.1,.55,.80),dict(so=(-.05,0,-.05))),(.12,(-.47,.05,.17),(.45,.60,-.66),(-.05,.75,.66),dict(so=(-.06,.03,-.06))),(.20,(-.17,.055,.55),(.72,.62,.28),(-.10,-.32,.94),dict(so=(.05,.05,.12),open=1.)),(.27,(-.05,-.17,.58),(.80,.10,.58),(.10,-.85,.50),dict(so=(.08,0,.12),open=.8)),(.36,(-.32,-.48,.36),(.88,.1,.2),(.1,-.4,.9),dict(open=.2)),(.50,*LI)]),ev=dict(hit=.20,release=.20),lant=lambda t:t<.10 or t>.35)
    build('hurt',.30,RArm([r0,(.05,(.255,-.275,.36),(-.02,.80,.60),(-.08,-.60,.79)),(.12,(.245,-.250,.40),(-.10,.72,.68),RI[2]),(.30,*RI)]),LArm([l0,(.05,(-.31,-.135,.43),(.88,.22,.08),(.08,-.32,.94)),(.12,(-.29,-.105,.47),*LI[1:]),(.30,*LI)]),add=lambda t,u:dict(rr=(5*math.exp(-t*14)*math.sin(t*70),0,0),lr=(0,0,6*math.exp(-t*14)*math.sin(t*64))))
    build('use',.50,RA,LArm([l0,(.13,(-.20,-.09,.56),(.80,.42,.05),(.12,-.12,.98),dict(so=(.02,0,.08),point=.5)),(.23,(-.11,-.075,.66),(.72,.62,.05),(.12,-.06,.99),dict(so=(.05,.01,.16),point=1.)),(.30,(-.11,-.08,.655),(.72,.62,.05),(.12,-.06,.99),dict(so=(.05,.01,.16),point=1.)),(.50,*LI)]),ev=dict(hit=.24))
    # drink: neck of the flask in the fist, thumb side towards the mouth
    FD=(-.05,-.75,.30); build('drink',1.20,RArm([r0,(.35,(.27,-.27,.40),*RI[1:]),(.85,(.27,-.27,.40),*RI[1:]),(1.2,*RI)]),LArm([l0,(.18,(-.36,-.50,.34),(.80,.40,.20),(.10,-.3,.95)),(.26,(-.30,-.56,.34),(.40,.85,.10),(.55,-.2,.80)),(.40,(-.15,-.115,.44),(.10,.95,-.20),(.80,.10,.58),dict(so=(.04,0,.04))),(.50,(-.09,-.135,.36),(.08,.55,-.82),(.86,.25,.40),dict(so=(.06,.01,.02))),(.62,(-.055,-.165,.285),(.05,-.25,-.96),(.90,.35,-.05),dict(so=(.07,.02,.0))),(.82,(-.055,-.150,.28),(.05,-.58,-.81),(.90,.32,-.18),dict(so=(.07,.03,.0))),(.96,(-.16,-.36,.34),(.30,.80,-.45),(.75,.1,.55)),(1.04,(-.32,-.56,.34),(.75,.45,.1),(.2,-.3,.9)),(1.20,*LI)]),ev=dict(sip=.62),lant=lambda t:t<.22 or t>1.02,flask=lambda t:.22<=t<=1.02)
def checks(c):
    """nothing nearer than 12 cm, open sleeve ends never in the picture (70 degrees high, 21:9)"""
    nmp=[p['name'] for p in c.parts]; vis={}; C0=c.cam; vp=np.zeros(len(c.P),int); 
    for i in range(3): vp[c.F[:,i]]=c.partrng
    sl=vp==nmp.index('sleeves'); far=np.minimum(np.linalg.norm(c.P-c.h('uparm_l'),axis=1),np.linalg.norm(c.P-c.h('uparm_r'),axis=1)); end=sl&(np.abs(c.P[:,0])<abs(c.h('uparm_l')[0])+.02); tr=(vp==nmp.index('trousers'))&(c.P[:,1]>c.P[vp==nmp.index('trousers'),1].max()-.05)
    for k in c.clips:
        mn=9;ba=0;w=''
        for p in k['fr'][::2]:
            v,_=skin(c,p); q=v-C0; d=np.linalg.norm(q,axis=1); j=d.argmin(); 
            if d[j]<mn: mn=d[j]; w=nmp[vp[j]]
            for m in (end,tr): z=q[m]; f=(z[:,2]>.03)&(np.abs(z[:,1])<z[:,2]*.70)&(np.abs(z[:,0])<z[:,2]*1.64); ba=max(ba,int(f.sum()))
        print(f"  {k['name']}: nearest {mn:.3f} ({w}), open end points in view {ba}")
GROUPS=dict(arms=['skin','gloves','sleeves','cuffs'],leg=['trousers','boot_r'],sword=['blade','guard','grip','pommel'],lantern=['l_ring','l_wrap','l_loop','l_cap','l_bars','l_base','l_candle','l_flame','l_glass'],flask=['f_body'])
if __name__=='__main__':
    import sys,time; from creatures.glb import glb; t=time.time(); c=player_arms(); print('shape',round(time.time()-t))
    if '-g' not in sys.argv: c.build(); print({p['name']:int(x) for p,x in zip(c.parts,np.bincount(c.partrng,minlength=len(c.parts)))},len(c.F),'charts',c.ncharts,'texels/m',round(c.tpu)); checks(c); print(glb(c,groups=GROUPS,glass=('l_glass',),cam=c.cam))
