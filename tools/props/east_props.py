"""Things of the east zone. python3 tools/props/east_props.py [id ...]   needs bpy only to read the brigand (body of the knight)"""
from beds import *
import pl, scipy.ndimage as ND
from scipy.spatial import cKDTree
pl.info=lambda *a:None                                                                       # the shared list props.json stays as it is
from pl import _vn
sm=smin
def un(*a): return np.minimum.reduce(a)
# ================================================================ the knight of St. Ras
def frame(d,f): d=unit(d); f=A(f,float); f=unit(f-d*(f@d)); return np.stack([np.cross(d,f),d,f],1)
def posed():
    """points on the surface of the brigand's clothes, kneeling"""
    f='/tmp/east_body.npz'
    if os.path.exists(f): z=np.load(f); return z['P'],z['N'],z['J']
    import bpy,scipy.sparse as sp,scipy.sparse.csgraph as cg
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{ROOT}/game/assets/creatures/brigand.glb'); o=bpy.data.objects['brigand']; ar=[x for x in bpy.data.objects if x.type=='ARMATURE'][0]; g=lambda v:A([v[0],v[2],-v[1]])
    me=o.data; me.calc_loop_triangles(); V=A([g(v.co) for v in me.vertices]); F=A([t.vertices for t in me.loop_triangles]); names=[x.name for x in o.vertex_groups]; W=np.zeros((len(V),len(names)))
    for v in me.vertices:
        for q in v.groups: W[v.index,q.group]=q.weight
    _,inv=np.unique(np.round(V,4),axis=0,return_inverse=True); inv=inv.ravel(); E=np.vstack([F[:,:2],F[:,1:]]); _,l=cg.connected_components(sp.coo_matrix((np.ones(len(E)),(inv[E[:,0]],inv[E[:,1]])),shape=(inv.max()+1,)*2),False); l=l[inv]
    n=np.bincount(l); bad=set()
    for i in np.where(n>19)[0]:
        s=l==i; w=W[s].mean(0); top=names[int(w.argmax())]
        if top[:4]=='hand' or (top=='hips' and w.max()>.95 and n[i]<330) or (top in('jaw','head') and n[i]<90): bad.add(i)   # weapons, purse, hands, teeth
    keep=~np.isin(l,list(bad))&(n[l]>19)
    H={b.name:g(b.head_local) for b in ar.data.bones}; H['toe_l']=H['foot_l']+A([.02,-.05,.16]); H['toe_r']=H['foot_r']+A([-.02,-.05,.16])
    R={}; J={}; I=np.eye(3); bend=lambda x,y=0,z=0:R3(x,y,z)
    R['hips']=bend(4,4); J['hips']=A([0,.515,-.07])
    def fk(b,p,r): J[b]=J[p]+R[p]@(H[b]-H[p]); R[b]=r
    fk('spine','hips',bend(10,3)); fk('chest','spine',bend(17,1)); fk('neck','chest',bend(30,0)); fk('head','neck',bend(47,-3,2)); fk('jaw','head',R['head'])
    def aim(b,c,to,f0,f1): R[b]=frame(to-J[b],f1)@frame(H[c]-H[b],f0).T; J[c]=J[b]+R[b]@(H[c]-H[b])
    def ik(b,c,e,to,pole):
        a,l2=np.linalg.norm(H[c]-H[b]),np.linalg.norm(H[e]-H[c]); d=to-J[b]; L=min(np.linalg.norm(d),(a+l2)*.995); d=unit(d); x=(a*a-l2*l2+L*L)/(2*L); h=math.sqrt(max(a*a-x*x,0)); p=A(pole,float); p=unit(p-d*(p@d)); return J[b]+d*x+p*h
    for s in 'lr': fk('thigh_'+s,'hips',I); fk('uparm_'+s,'chest',I)
    k=ik('thigh_l','shin_l','foot_l',A([.185,.085,.42]),(.10,1,.7)); aim('thigh_l','shin_l',k,(0,0,1),(.05,1,.3)); aim('shin_l','foot_l',A([.185,.085,.42]),(0,0,1),(.1,0,1)); aim('foot_l','toe_l',J['foot_l']+A([.04,-.05,.16]),(0,1,0),(0,1,.2))
    aim('thigh_r','shin_r',A([-.165,.075,.055]),(0,0,1),(0,.2,1)); aim('shin_r','foot_r',A([-.13,.115,-.45]),(0,0,1),(0,-1,0)); aim('foot_r','toe_r',J['foot_r']+A([0,-.07,-.12]),(0,1,0),(0,.8,-.5))
    for s,sg in(('l',1),('r',-1)):
        w=A([sg*.052-.02,.885,.385 if sg>0 else .40]); k=ik('uparm_'+s,'forearm_'+s,'hand_'+s,w,(sg*1.,-.55,-.25)); aim('uparm_'+s,'forearm_'+s,k,(sg*.4,0,-1),(sg*.6,.2,-1)); aim('forearm_'+s,'hand_'+s,w,(0,1,0),(0,1,0)); J['wrist_'+s]=J['hand_'+s]
    X=np.zeros_like(V); tot=np.zeros(len(V))
    for i,nm in enumerate(names):
        b=nm if nm in R else ('head' if nm.startswith('eye') else 'forearm_'+nm[-1] if nm.startswith('hand') else 'hips'); m=W[:,i:i+1]; X+=m*((V-H[b])@R[b].T+J[b]); tot+=m[:,0]
    X/=tot[:,None]; q=np.random.default_rng(3); T=X[F[keep[F].all(1)]]; ar_=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); c=q.choice(len(T),900000,p=ar_/ar_.sum()); u=q.random((900000,2)); s=u.sum(1)>1; u[s]=1-u[s]; t=T[c]; P=t[:,0]+(t[:,1]-t[:,0])*u[:,:1]+(t[:,2]-t[:,0])*u[:,1:]
    JJ=A([J[n] for n in JN]); np.savez(f,P=P.astype(np.float32),N=R['chest'],J=JJ); return P,R['chest'],JJ
JN=['hips','spine','chest','neck','head','uparm_l','forearm_l','wrist_l','uparm_r','forearm_r','wrist_r','thigh_l','shin_l','foot_l','toe_l','thigh_r','shin_r','foot_r','toe_r']
def knight():
    P,Rc,JJ=posed(); J=dict(zip(JN,JJ)); print({k:v.round(2).tolist() for k,v in J.items()})
    lo,hi=A([-.80,-.03,-.86]),A([.72,1.36,.72]); h=.0095; n=np.ceil((hi-lo)/h).astype(int)+1; ax=[lo[i]+np.arange(n[i])*h for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); T_=cKDTree(P); D=np.concatenate([T_.query(c.reshape(-1,3),distance_upper_bound=.10,workers=2)[0].astype(np.float32) for c in np.array_split(G,24)]).reshape(n); D=np.minimum(D,.10)-.013
    lb,_=ND.label(D>0); D=np.where(lb==lb[0,-1,0],D,-np.abs(D)-.002); D=ND.gaussian_filter(D,.55)
    def bodyf(p): return ND.map_coordinates(D,((p-lo)/h).T,order=1,mode='nearest')
    def shell(p,c,r,R,t=.012,cut=None):                                                     # a curved plate: outer skin of an ellipsoid
        q=(p-A(c))@R; d=np.abs(sd_ellipsoid(q,(0,0,0),r))-t
        return d if cut is None else smax(d,cut(q),.008)
    def cloak(p):
        y=np.clip(p[:,1],0,1.12); t=np.clip(y/1.06,0,1); zc=-.10+.27*np.clip((y-.35)/.72,0,1)**1.2; bx=np.interp(t,[0,.12,.45,.75,.90,1.],[.47,.41,.335,.285,.215,.12]); bz=np.interp(t,[0,.12,.45,.75,.90,1.],[.66,.58,.36,.235,.18,.11]); x=p[:,0]/bx; z=(p[:,2]-zc)/bz; a=np.arctan2(x,-z); r=np.hypot(x,z)
        fold=(.075*np.sin(a*7.+1.3*np.sin(y*3.1)+.6)+.040*np.sin(a*13.+y*2.3+2.)+.020*np.sin(a*23.-y*4))*(1-t)**.55*1.15; d=(np.abs(r-1-fold)-.045*(1+.5*(1-t)))*np.minimum(bx,bz)*.86; edge=(np.abs(a)-(1.86-.22*t+.10*np.sin(y*9+np.sign(a))))*bx*.8; return smax(smax(d,edge,.02),p[:,1]-1.045,.02)
    def pool(p):                                                                            # cloth that lies on the stone
        a=np.arctan2(p[:,0],-(p[:,2]+.12)); r=np.hypot(p[:,0]/.56,(p[:,2]+.12)/.70); e=1+.10*np.sin(a*5+1)+.07*np.sin(a*11+2); return smax((r-e)*.45,p[:,1]-(.030+.022*np.sin(a*9+r*14)+.018*noise3(p*A([9,0,9]))),.02)
    kl,kr=J['shin_l'],J['shin_r']
    def armour(p):
        d=np.full(len(p),9.)
        c=J['chest']+Rc@A([0,.13,.075]); q=(p-c)@Rc; bp=sd_ellipsoid(q,(0,0,0),(.178,.215,.118))-.010*np.exp(-(q[:,0]/.018)**2)*(q[:,2]>0); bp=smax(bp,-(q[:,1]+.17),.01); d=sm(d,bp,.012)      # breastplate with a ridge
        for sg,s in((1,'l'),(-1,'r')):
            u=J['uparm_'+s]; e=J['forearm_'+s]; w=J['wrist_'+s]; F_=frame(u-e,(0,0,1))
            for o,rr in((.035,.092),(-.012,.086),(-.055,.078)): c=u+F_[:,1]*o+A([sg*.006,.0,0]); d=sm(d,shell(p,c,(rr,rr*.80,rr*1.06),F_,.009,lambda q:-(q[:,1]+.012)),.004)        # shoulders: three lames
            F2=frame(w-e,(0,1,0)); d=sm(d,shell(p,e,(.062,.058,.064),F2,.008),.006); d=sm(d,cap(p,e+(w-e)*.18,e+(w-e)*.86,.050,.041),.012); d=sm(d,shell(p,e+(w-e)*.84,(.060,.030,.060),F2,.007),.006)      # elbow, forearm, cuff
        d=sm(d,sd_ellipsoid(p,kl+A([0,.012,.018]),(.082,.080,.078)),.012); d=sm(d,shell(p,kl+A([.0,.012,.0]),(.105,.052,.090),frame(kl-J['thigh_l'],(0,1,0)),.007),.008); d=sm(d,cap(p,kl+A([0,-.06,.010]),J['foot_l']+A([0,.03,.0]),.071,.056),.014); d=sm(d,sd_ellipsoid(p,kr+A([0,.02,.02]),(.080,.082,.078)),.012)
        d=sm(d,cap(p,kl+A([0,-.05,.085]),J['foot_l']+A([0,.05,.062]),.010,.008),.012); return sm(d,smax(cap(p,J['foot_l']+A([0,-.045,-.02]),J['toe_l']+A([.01,.0,.03]),.052,.034),-p[:,1],.01),.02)
    sx,sz=-.018,.455
    def sword(p):
        q=p-A([sx,0,sz]); bl=smax(np.abs(q[:,0])*.93+np.abs(q[:,2])*1.6-(.033-.004*q[:,1]),q[:,1]-.60,.004); g=cap(p,(sx-.135,.612,sz),(sx+.135,.612,sz),.017,.017); g=sm(g,un(sd_sphere(p,(sx-.137,.612,sz),.024),sd_sphere(p,(sx+.137,.612,sz),.024)),.008); return un(bl,g,cap(p,(sx,.60,sz),(sx,.80,sz),.019,.017),sd_ellipsoid(p,(sx,.832,sz),(.036,.034,.026)))
    def hands(p):
        d=np.full(len(p),9.)
        for sg,s,top in((1,'l',0.),(-1,'r',.040)):                                          # one hand over the other on the pommel
            w=J['wrist_'+s]; c=A([sx+sg*.012,.878+top,sz-.022]); d=sm(d,cap(p,w,c+A([sg*.02,.0,-.03]),.034,.032),.02); d=sm(d,sd_ellipsoid((p-c)@ry(-sg*.42),(0,0,0),(.047,.022,.052)),.015)
            for i in range(4): a=c+A([-sg*(-.030+.021*i),.004-.002*i*i*.5,.030-.004*abs(i-1.3)]); b=a+A([-sg*.012,-.012,.036]); e=b+A([-sg*.004,-.040,.010]); d=sm(d,un(cap(p,a,b,.0135,.0125),cap(p,b,e,.0125,.0105)),.0045)
            d=sm(d,cap(p,c+A([sg*.03,-.004,-.01]),c+A([sg*.034,-.04,.03]),.014,.011),.008)
        return d
    hc=A([-.50,0,.30])
    def helm(p):                                                                            # an old closed helm with a cross on its face, set down on the stone
        q=(p-hc)@ry(-.5); r=np.hypot(q[:,0],q[:,2]*.88); y=q[:,1]; prof=np.interp(y,[0,.02,.16,.23,.275,.30],[.128,.122,.118,.108,.080,.02]); d0=smax(smax((r-prof)*.9,y-.292,.02),-y,.004); fr=-q[:,2]; d=un(d0,smax(np.abs(q[:,0])-.012,smax(d0-.010,fr,.004),.004)); d=un(d,smax(smax(np.abs(y-.165)-.011,d0-.010,.004),fr,.004)); d=smax(d,-smax(smax(np.abs(y-.188)-.0065,np.abs(np.abs(q[:,0])-.052)-.034,.002),fr,.003),.002)
        for i in range(3): d=smax(d,-cap(q,(.052,.10-.030*i,.0),(.052,.10-.030*i,.2),.0055,.0055),.002)
        return d
    base=lambda p:smax(np.maximum(np.abs(p[:,0]+.06)-.60,np.abs(p[:,2]+.06)-.70)+.012*noise3(p*7),np.abs(p[:,1]+.012)-.016,.012)
    Rh=R3(47,-3,2); hj=J['head']
    def face(p):                                                                            # brow, nose, closed eyes, a short beard
        q=(p-hj)@Rh-A([0,0,.021]); w=sym(q); d=cap(w,(.004,.060,.104),(.046,.056,.086),.0105,.008); d=sm(d,cap(q,(0,.050,.106),(0,.006,.130),.0085,.0125),.008); d=sm(d,cap(w,(.006,.004,.122),(.015,.004,.114),.008,.007),.006); d=sm(d,ell(w,(.031,.036,.094),(.0165,.0095,.011)),.005); d=sm(d,ell(w,(.040,.006,.088),(.024,.022,.020)),.012); b=ell(q,(0,-.046,.086),(.046,.046,.040)); b=b+.004*np.sin(q[:,1]*190+9*np.abs(q[:,0])*20); d=sm(d,b,.010); return smax(sm(d,cap(w,(0,-.017,.120),(.026,-.028,.108),.006,.005),.004),-(cap(w,(0,-.027,.128),(.017,-.030,.120),.0035,.002)),.003)
    CH=[(A(c),r) for c,r in(((-.155,.61,.46),.030),((.30,1.0,.05),.030),((.185,.60,.50),.022),((-.60,.27,.33),.026),((-.42,.05,-.50),.05),((.46,.05,-.42),.035),((.10,.0,.60),.05),((-.35,.72,-.18),.03))]
    def f(p):
        d=sm(bodyf(p),armour(p),.008); d=sm(d,face(p),.007); d=sm(d,cloak(p),.014); d=sm(d,pool(p),.03); d=un(d,sword(p)); d=sm(d,hands(p),.005); d=un(d,helm(p)); d=sm(d,base(p),.010)
        for c,r in CH: d=smax(d,-(np.linalg.norm(p-c,axis=1)-r+.35*r*noise3(p*40)),.006)
        return d+.0018*noise3(p*21)+.0009*noise3(p*55)
    def paint(p,n,k):
        g=noise3(p*310); g2=noise3(p*170+5); c=mix('#a9a69c','#8d8a82',.5+1.2*nz(p,5,1)); c=mix(c,'#4c4a48',step(.42,.56,g)*.55); c=mix(c,'#cfccc2',step(.35,.55,g2)*.6); c=mix(c,'#a98f80',step(.45,.6,noise3(p*120+9))*.25)
        up=np.clip(n[:,1],0,1); rain=step(.10,.45,noise3(p*A([13,1.1,13])+3))*(1-up); c=mix(c,'#5c5a50',rain*.42); cav=np.clip(-k.cav,0,1); c=mix(c,'#37352d',np.clip(cav*1.1,0,1)*.75); li=step(.12,.34,nz(p,7,4)+.16*up-.05)*step(-.25,.25,nz(p,45,6)); c=mix(c,'#7d7c58',li*.55); ye=step(.30,.42,nz(p,11,8)+.10*up)*step(-.1,.2,nz(p,60,2)); c=mix(c,'#a88a3e',ye*.60); gr=step(.0,.35,.30-p[:,1]+.25*nz(p,6,9))*step(-.2,.3,nz(p,30,3)); c=mix(c,'#4a4d2c',gr*.55)
        return c*np.clip(.55+.5*k.ao,.4,1.05)[:,None],.10+.05*(g2>.3)
    HB=os.environ.get('HEAD'); BX=((-.20,.86,.0),(.20,1.32,.50),.0060,9000) if HB else ((-.74,-.028,-.84),(.66,1.32,.70),.0085,30000)
    def b(k): k.part('st',f,*BX,paint,bump=lambda p:.0010*noise3(p*150)+.0016*noise3(p*66)-.0016*step(.25,.62,noise3(p*24+2)),focus=[((0,1.05,.32),.16,6),((-.02,.88,.45),.10,3),((-.5,.15,.3),.2,1.6)])
    s=solid('east_knight',b,1.4,2048,'solid'); s['q']=(88,90,86); save('/tmp/east/head' if HB else 'east_knight',[s],'kneeling knight of white granite, helm beside him')
# ================================================================ rabbit on the stump
def rabbit():
    def f(p):
        w=sym(p); d=ell(p,(0,.105,-.045),(.062,.078,.092)); d=smin(d,ell(p,(0,.125,.030),(.046,.058,.052)),.03); d=smin(d,ell(w,(.046,.062,-.050),(.030,.058,.062)),.014); d=smin(d,cap(w,(.050,.014,-.075),(.052,.012,.025),.014,.012),.012); d=smin(d,chain(w,[(.024,.10,.055),(.024,.045,.066),(.024,.010,.080)],[.021,.012,.011],.01),.015)
        h=ell(p,(0,.196,.070),(.032,.034,.044)); h=smin(h,ell(p,(0,.184,.105),(.020,.020,.022)),.016); d=smin(d,h,.028); e=ell((w-A([.017,.262,.036]))@rx(-.28)@rz(.16),(0,0,0),(.0135,.050,.0085)); e=smax(e,-ell((w-A([.017,.266,.043]))@rx(-.28)@rz(.16),(0,0,0),(.008,.038,.006)),.003); d=smin(d,e,.008); return smin(d,sd_sphere(p,(0,.075,-.135),.026),.012)+.0016*noise3(p*90)
    def pt(p,n,k):
        c=mix('#7a6248','#4a3826',.5+1.2*nz(p,14,1)); c=c*(.72+.5*noise3(p*A([260,90,260])))[:,None]; bel=step(.055,.01,p[:,1])*.5+step(-.3,-.8,n[:,1])*.6; c=mix(c,'#b9ab93',np.clip(bel,0,1)); c=mix(c,'#d8d0c0',step(.03,.018,np.linalg.norm(p-A([0,.075,-.142]),axis=1))); c=mix(c,'#8d5d4c',(step(.012,.004,np.abs(np.abs(p[:,0])-.017))*step(.235,.25,p[:,1])*step(.2,.7,n[:,2]))*.55); w=sym(p); e=np.linalg.norm(w-A([.0275,.203,.083]),axis=1); c=mix(c,'#9a8668',step(.0135,.010,e)*.35); c=mix(c,'#0a0807',step(.0085,.0070,e)); return c,np.where(e<.008,.9,.05)
    s=solid('east_rabbit',lambda k:k.part('r',f,(-.10,-.005,-.17),(.10,.33,.14),.0042,2600,pt,bump=lambda p:.0012*noise3(p*A([330,120,330]))),.4,512,'solid'); s['P']=s['P']-A([0,s['P'][:,1].min(),0]); save('east_rabbit',[s])
# ================================================================ gifts for the bear, small finds
def wineskin():
    def f(p):
        d=ell(p,(0,.062,0),(.115,.062,.090)); d=smin(d,chain(p,[(.09,.07,.0),(.16,.066,.01),(.205,.052,.018)],[.045,.024,.017],.02),.03); d=smax(d,-p[:,1]+.002,.02); d=d-.004*np.exp(-((p[:,2]-.02*np.sin(p[:,0]*14))/.006)**2)*(p[:,1]>.05); d=smin(d,cap(p,(.205,.052,.018),(.232,.048,.021),.013,.015),.004); return d+.004*noise3(p*17)+.0015*noise3(p*50)
    def pt(p,n,k): c=c_leather(p,n,A([.185,.050,.042]),A([.070,.022,.020]),2); c=mix(c,'#7a5c3a',step(.205,.212,p[:,0])*.9); c=mix(c,'#8c6a48',step(.12,.4,k.cav)*.35); return c*(1-.4*np.clip(-k.cav,0,1))[:,None],.34
    def b(k):
        k.part('w',f,(-.13,-.005,-.11),(.25,.14,.11),.0055,1700,pt); m=tube('x',[(.19,.075,.018),(.14,.115,-.02),(.02,.135,-.06),(-.10,.10,-.05),(-.17,.02,-.02),(-.20,.006,.06),(-.10,.006,.13)],.006,5); k.mesh('strap',m,lambda p,n,c:(mix('#4a2f1c','#2a1a10',.5+nz(p,20)),.2))
    save('east_wineskin',[solid('east_wineskin',b,.4,512,'solid')])
def ironp(rust=.55,seed=0):
    def pt(p,n,k): r=step(-.05,.35,nz(p,9,seed)+rust-.5+.3*np.clip(-k.cav,0,1)); c=mix(mix('#5e6062','#35373a',.5+nz(p,20,seed)),mix('#4e2a18','#2c1a12',.5+1.3*nz(p,40,seed+2)),r); return mix(c,'#8e9092',step(.25,.6,k.cav)*(1-r)*.6),.5-.38*r
    return pt
def helmet():
    def f(p):
        r=np.hypot(p[:,0],p[:,2]*.90); y=p[:,1]; o=np.sqrt((r/.118)**2+((y-.055)/.135)**2)-1; d=np.abs(o*.115)-.0035; d=smax(d,-(y-.05),.003); br=smax(np.abs(y-(.052-.30*(r-.115)))-.0032,np.maximum(r-.180,.108-r),.003); d=smin(d,br,.006); d=smin(d,smax(np.abs(p[:,0])-.007,np.abs(o*.115)-.0075+(y<.05)*.1,.003),.004); d=d+.010*np.exp(-(np.linalg.norm(p-A([.075,.13,.05]),axis=1)/.030)**2); return d+.0010*noise3(p*40)
    s=solid('east_helmet',lambda k:k.part('h',f,(-.19,-.01,-.21),(.19,.20,.21),.0046,2600,ironp(.62,3)),.5,512,'solid'); s['P']=s['P']-A([0,s['P'][:,1].min(),0]); save('east_helmet',[s])
def coins():
    q=np.random.default_rng(5); m=Mesh()
    for i in range(30):
        a=q.uniform(0,6.28); r=abs(q.normal(0,.085)); y=.030*math.exp(-(r/.05)**2)*q.uniform(.2,1.); m+=lathe('x',[(0,0),(.0118,0),(.0125,.0008),(.0125,.0019),(.0112,.0024),(0,.0021)],9).rot(q.uniform(0,360),q.normal(0,16 if y>.006 else 3),q.normal(0,16 if y>.006 else 3)).move(r*math.cos(a),y+.0008,r*math.sin(a)*.8)
    pt=lambda p,n,k:(lambda v:(mix(mix('#8a4a26','#4b2614',.5+1.2*nz(p,60,1)),'#4e7a68',v*.7),.55-.4*v))(step(.12,.35,nz(p,34,4)))
    save('east_coins',[solid('east_coins',lambda k:k.mesh('c',m,pt),.25,256,'solid')])
def cloak():
    """a traveller's cloak, folded small by somebody who meant it, 0.36 m"""
    def f(p):
        d=np.full(len(p),9.); q=np.random.default_rng(4)
        for i in range(4): y=.016+.026*i; w=A([.180-.010*i,.0125,.125-.008*i]); o=(p-A([.006*(i%2)-.004*i,y+.006*np.sin(p[:,0].mean()*0+i),.005*i]))@ry(.05*(i-1.5)); d=smin(d,sd_box(o+A([0,1,0])*(.006*np.sin(o[:,0]*22+i*2)+.004*np.sin(o[:,2]*31+i))[:,None],(0,0,0),w,.011),.006)
        d=smin(d,smax(np.abs(np.hypot(p[:,2]-.118,p[:,1]-.055)-.047)-.009,np.maximum(np.abs(p[:,0])-.165,.10-p[:,2]),.006),.008); return d+.003*noise3(p*18)
    def pt(p,n,k): c=mix('#3f5a78','#25364a',.5+1.1*nz(p,7,1)); c=mix(c,'#7b7a6a',step(.1,.4,nz(p,13,5))*.30*np.clip(n[:,1],0,1)); return c*(.82+.22*noise3(p*A([420,420,420])))[:,None]*(1-.45*np.clip(-k.cav,0,1))[:,None],.05
    save('east_cloak',[solid('east_cloak',lambda k:k.part('c',f,(-.21,-.005,-.15),(.21,.14,.19),.0055,2200,pt),.45,512,'solid')])
def kid():
    """a young mountain goat on its side, opened by the beetle. head to -x, belly to +z"""
    def f(p):
        d=ell(p,(0,.085,0),(.215,.085,.120)); d=smin(d,ell(p,(.16,.085,-.01),(.095,.080,.100)),.03); d=smin(d,chain(p,[(-.17,.085,.0),(-.27,.085,.02),(-.335,.062,.05)],[.066,.045,.040],.02),.03); d=smin(d,chain(p,[(-.335,.060,.05),(-.385,.045,.090),(-.415,.036,.125)],[.046,.032,.021],.01),.012)
        d=smin(d,chain(p,[(-.13,.05,.06),(-.17,.030,.19),(-.10,.022,.29),(-.12,.018,.34)],[.040,.022,.014,.015],.01),.02); d=smin(d,chain(p,[(-.10,.10,.07),(-.05,.075,.20),(-.12,.030,.30),(-.15,.018,.33)],[.036,.021,.014,.015],.01),.02); d=smin(d,chain(p,[(.18,.05,.05),(.20,.036,.18),(.27,.022,.26),(.245,.016,.36)],[.050,.026,.014,.015],.01),.02); d=smin(d,chain(p,[(.19,.11,.05),(.12,.080,.18),(.20,.035,.27),(.16,.018,.37)],[.046,.026,.014,.015],.01),.02)
        for s,z in((1,.02),(-1,.06)): d=smin(d,chain(p,[(-.335,.098 if s>0 else .06,z-.01),(-.30,.125 if s>0 else .05,z-.035)],[.010,.004],.003),.004)
        d=smin(d,ell(p,(-.30,.095,.012),(.030,.012,.017)),.006); d=smin(d,cap(p,(.25,.09,-.02),(.285,.10,-.045),.016,.008),.01)
        hole=ell(p,(.02,.095,.125),(.115,.060,.070))+.018*noise3(p*26); d=smax(d,-hole,.008)
        x=np.abs(((p[:,0]+.07)/.030)%1-.5)*.030; rb=np.hypot(x,(np.abs(ell(p,(0,.085,0),(.205,.078,.112)))))-.0055; rb=smax(rb,np.maximum(np.abs(p[:,0]-.01)-.095,-(p[:,2]-.02)),.004); d=un(d,smax(rb,-(p[:,1]-.055),.004)); return smax(d,-p[:,1],.004)+.0014*noise3(p*70)
    def pt(p,n,k):
        c=mix('#a89c86','#6d5c46',step(-.1,.35,nz(p,6,2)+.25*(p[:,1]>.12))); c=c*(.72+.55*noise3(p*A([120,300,300])))[:,None]; c=mix(c,'#3a2c20',step(.03,.012,np.abs(p[:,2]-.35))*(p[:,1]<.05)*.8); hd=np.linalg.norm((p-A([.02,.095,.115]))/A([.135,.08,.085]),axis=1); w=step(1.12,.92,hd+.12*nz(p,22,3)); c=mix(c,mix('#4a100c','#1d0605',.5+1.4*nz(p,30,4)),w); rib=(hd<1.0)*(k.cav>.0)*step(.045,.06,p[:,1]); c=mix(c,'#b3a07e',rib*.7*w); st=step(1.7,1.1,hd+.2*nz(p,14,6))*(1-w); c=mix(c,'#4b1710',st*.65); return c*(1-.35*np.clip(-k.cav,0,1))[:,None],.08+.55*w
    save('east_kid',[solid('east_kid',lambda k:k.part('k',f,(-.45,-.005,-.16),(.32,.20,.40),.0062,4200,pt,bump=lambda p:.0012*noise3(p*A([140,360,360]))),.8,1024,'solid')])
def slime():
    """a sheet of slime that hangs under a crate lid and runs down: drops, strings. top at y 0"""
    q=np.random.default_rng(8); B=[(q.uniform(-.24,.24),q.uniform(-.15,.15),q.uniform(.035,.080)) for _ in range(16)]
    def f(p):
        d=smax(np.hypot(p[:,0]/.30,p[:,2]/.19)-1+.25*noise3(p*A([9,0,9])),np.abs(p[:,1]+.008)-.012,.02)*.6
        for i,(x,z,r) in enumerate(B): l=.02+.10*((i*7)%5==0)+.03*((i*3)%4==0); d=smin(d,un(ell(p,(x,-.014,z),(r,.022,r*.9)),smin(cap(p,(x,-.01,z),(x+.004,-.02-l,z),r*.22,r*.10),sd_sphere(p,(x+.004,-.024-l,z),r*.19),.01)),.022)
        return smax(d,p[:,1],.004)
    save('east_slime',[solid('east_slime',lambda k:k.part('s',f,(-.36,-.20,-.25),(.36,.01,.25),.0085,3000,lambda p,n,k:(mix('#2c4a16','#5d7a22',.5+1.3*nz(p,12,1)),.9)),.6,256,'slime')])
def deer():
    """a doe, standing. the game moves legs and neck in the shader east_deer (hips y .62, neck root y .86 z .36)"""
    def f(p):
        w=sym(p); d=ell(p,(0,.74,-.02),(.135,.155,.40)); d=smin(d,ell(p,(0,.76,.27),(.115,.165,.17)),.05); d=smin(d,ell(p,(0,.78,-.30),(.130,.150,.18)),.05); d=smin(d,chain(p,[(0,.84,.34),(0,1.00,.47),(0,1.14,.53)],[.095,.060,.048],.03),.05)
        d=smin(d,chain(p,[(0,1.17,.53),(0,1.18,.60),(0,1.135,.71),(0,1.12,.75)],[.058,.052,.030,.024],.02),.025); e=ell((w-A([.085,1.235,.505]))@rz(-.95)@rx(.1),(0,0,0),(.022,.075,.012)); d=smin(d,e,.012)
        d=smin(d,chain(w,[(.075,.66,.27),(.070,.42,.275),(.068,.40,.27),(.068,.06,.27),(.068,.02,.29)],[.062,.030,.028,.016,.022],.012),.03); d=smin(d,chain(w,[(.080,.70,-.30),(.078,.48,-.25),(.075,.37,-.37),(.073,.06,-.34),(.073,.02,-.32)],[.095,.048,.028,.016,.022],.012),.03); return smin(d,cap(p,(0,.80,-.46),(0,.70,-.51),.024,.018),.02)+.0022*noise3(p*22)
    def pt(p,n,k):
        c=mix('#7a5232','#553820',.5+1.2*nz(p,5,1)); c=mix(c,'#3d2a1b',step(.86,.93,p[:,1])*step(.3,.0,p[:,2])*.45); c=mix(c,'#a58a66',np.clip(step(.66,.58,p[:,1])*step(.40,.55,p[:,1])*step(-.1,-.7,n[:,1])+step(1.13,1.09,p[:,1])*step(.60,.66,p[:,2])*.7,0,1)); c=mix(c,'#d6cab2',step(.055,.035,np.linalg.norm((p-A([0,.75,-.52]))*A([1,.7,1]),axis=1))); w=sym(p); e=np.linalg.norm(w-A([.046,1.19,.605]),axis=1); c=mix(c,'#0a0807',step(.018,.013,e)); c=mix(c,'#17110c',step(.022,.014,np.linalg.norm(p-A([0,1.125,.772]),axis=1))); c=mix(c,'#1b140e',step(.045,.03,p[:,1])); return c*(.84+.3*noise3(p*A([230,90,90])))[:,None],.06
    save('east_deer',[solid('east_deer',lambda k:k.part('d',f,(-.2,-.01,-.56),(.2,1.36,.80),.0095,3000,pt),1.4,512,'solid')])
if __name__=='__main__':
    D=dict(knight=knight,rabbit=rabbit,wineskin=wineskin,helmet=helmet,coins=coins,cloak=cloak,kid=kid,slime=slime,deer=deer)
    for a in sys.argv[1:] or D: D[a]()
