"""Four-legged animals with fur: skeleton, fur paint that follows the lie of the hair, fur cards, gaits and clips. The animals themselves are in bear.py and wolf.py."""
from creatures.gear import *
from creatures.clips2 import *
from creatures.clips2 import _R
LEGS=('leg_fl','leg_fr','leg_bl','leg_br')
def rows(v): return v/(np.linalg.norm(v,axis=1)[:,None]+1e-9)
def quad_bones(c,J,H):
    """J: joint name -> point (left side). hips spine chest neck head | sh uparm forearm hand toe | thigh shin foot btoe | tail points | ears"""
    c.H=H; p=lambda n:A(J[n],float); R=J['r']
    c.bone('hips',None,p('hips'),p('spine'),R['hips']); c.bone('spine','hips',p('spine'),p('chest'),R['spine']); c.bone('chest','spine',p('chest'),p('neck'),R['chest']); c.bone('neck','chest',p('neck'),p('head'),R['neck']); c.bone('head','neck',p('head'),p('nose'),R['head'])
    c.bone('jaw','head',p('jaw'),p('chin'),.04,skin=False)
    for s,m in (('l',1),('r',-1)):
        q=lambda n:p(n)*[m,1,1]
        c.bone('ear_'+s,'head',q('ear'),q('eartip'),R['ear']); c.bone('eye_'+s,'head',q('eye'),q('eye')+A([m*.6,0,.8])*.03,.02,skin=False)
        c.bone('shoulder_'+s,'chest',q('sh'),q('uparm'),R['shoulder']); c.bone('uparm_'+s,'shoulder_'+s,q('uparm'),q('forearm'),R['uparm']); c.bone('forearm_'+s,'uparm_'+s,q('forearm'),q('hand'),R['forearm']); c.bone('hand_'+s,'forearm_'+s,q('hand'),q('toe'),R['hand']); c.limb('leg_f'+s,'uparm_'+s,'forearm_'+s,'hand_'+s)
        c.bone('thigh_'+s,'hips',q('thigh'),q('shin'),R['thigh']); c.bone('shin_'+s,'thigh_'+s,q('shin'),q('foot'),R['shin']); c.bone('foot_'+s,'shin_'+s,q('foot'),q('btoe'),R['foot']); c.limb('leg_b'+s,'thigh_'+s,'shin_'+s,'foot_'+s)
    T=[A(v,float) for v in J['tail']]
    for i in range(len(T)-1): c.bone(f'tail{i+1}','hips' if i==0 else f'tail{i}',T[i],T[i+1],R['tail'])
def flowfield(c,side=.55,extra=None):
    """the way the hair lies: from the nose to the back, down the flanks, down the legs"""
    B=[]
    for b in c.bones:
        n=b['n']
        if n in('jaw',) or n.startswith('eye'): continue
        d=unit(b['t']-b['h']); d=-d if n in('head','neck','chest','spine','hips') else d; B.append((b['h'],b['t'],b['r'],d,n))
    def f(p):
        F=np.zeros((len(p),3)); W=np.zeros(len(p))
        for h,t,r,d,n in B:
            w=1/((np.maximum(sd_capsule(p,h,t,0),.1*r)/r)**3+1e-6); v=np.tile(d,(len(p),1)); 
            if n in('neck','chest','spine','hips'): a=h+(t-h)*np.clip(((p-h)@(t-h))/((t-h)@(t-h)),0,1)[:,None]; o=rows(p-a); v=v+A([0,-side,0])*np.clip(1.1-np.maximum(o[:,1],0)*1.3,0,1)[:,None]
            F+=v*w[:,None]; W+=w
        F=rows(F/W[:,None]); return rows(extra(p,F)) if extra else F
    return f
_D=rows(A([(1,0,0),(0,1,0),(0,0,1),(1,1,0),(1,-1,0),(1,0,1),(1,0,-1),(0,1,1),(0,1,-1),(1,1,1),(1,1,-1),(1,-1,1),(-1,1,1),(0,2,1),(0,2,-1),(0,1,2),(0,1,-2)],float))
def strands(p,F,f=230,s=11.,seed=0):
    """hair: streaks along the flow F, about -1..1"""
    w=np.abs(F@_D.T)**22+1e-9; w/=w.sum(1)[:,None]; o=np.zeros(len(p))
    for i,d in enumerate(_D):
        j=np.where(w[:,i]>.04)[0]
        if len(j): q=p[j]; q=q-(q@d)[:,None]*d*(1-1/s); o[j]+=w[j,i]*(noise3(q*f+seed+i*7.7)*.62+noise3(q*f*.38+seed+i*3.1)*.55)
    return o
def fur_paint(c,flow,colour,f=230,h=.0022,gloss=.20,extra=None,clump=26,seed=0):
    """colour(p,n)->(under, tip) colours. returns paint, bump"""
    memo={}
    def hair(p):
        q=memo.get(len(p)); F=q[1] if q is not None and np.abs(p[::97]-q[0]).max()<.012 else None      # the same points again, moved by a hair: same flow
        if F is None: F=np.vstack([flow(x) for x in np.array_split(p,max(1,len(p)//400000))]); memo.clear(); memo[len(p)]=(p[::97].copy(),F)
        F=F; return strands(p,F,f,seed=seed),strands(p,F,clump,4.,seed+5)
    def bump(p): a,b=hair(p); return h*a+h*2.6*b
    def paint(p,n,k):
        a,b=hair(p); lo,hi=colour(p,n); t=np.clip(.42+.75*a+.55*b+.35*np.clip(k.cav,-1,1),0,1); r=mix(lo,hi,t); r=r*(1-.35*np.clip(-k.cav,0,1))[:,None]*(.80+.25*np.clip(.5+b,0,1.2))[:,None]; g=np.clip(gloss+.12*a+.08*b,.04,.5)
        return extra(p,n,k,r,g) if extra else (np.clip(r,0,1),g)
    return paint,bump
def fur_cards(c,part,sdf,flow,colour,n,where,L,w,seed=0,lift=.30,curl=.35,seg=2,row=0):
    """hair cards standing off the skin. where(p,n)->0..1 how likely; L(p)->length"""
    q=next(x for x in c.parts if x['name']==part); V,F=c._shape(q); g=np.random.default_rng(seed); T=V[F]; cr=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(cr,axis=1); m=T.mean(1); fn=cr/(ar[:,None]+1e-12); pr=ar*np.clip(where(m,fn),0,None); pr/=pr.sum(); i=g.choice(len(F),n,p=pr); a,b=g.random(n),g.random(n); s=a+b>1; a,b=np.where(s,1-a,a),np.where(s,1-b,b); P=T[i,0]+(T[i,1]-T[i,0])*a[:,None]+(T[i,2]-T[i,0])*b[:,None]
    vn=_vn(V,F); N=rows(vn[F[i,0]]*(1-a-b)[:,None]+vn[F[i,1]]*a[:,None]+vn[F[i,2]]*b[:,None]); D=flow(P); D=rows(D-N*(D*N).sum(1)[:,None]); D=rows(D+N*lift+g.normal(0,.10,(n,3))); W=c.weights(P,q)[2]
    def cf(p): lo,hi=colour(p,N); return mix(lo,hi,.55)
    tuft(c,P-N*.004,D,L(P)*g.uniform(.75,1.2,n),w,cf,row=row,seed=seed,curl=curl,nrm=N,seg=seg,wd=W)
def _vn(X,F):
    n=np.zeros_like(X,float); fn=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]])
    for k in range(3): np.add.at(n,F[:,k],fn)
    return n/(np.linalg.norm(n,axis=1)[:,None]+1e-12)
def paw_claws(c,front,back,mat,sides=(1,-1)):
    """front/back = [(x,y,z start), ...] claw roots of the LEFT paw, L, r"""
    for pts,L,r,b in ((*front,'hand_'),(*back,'foot_')):
        for s,m in (('l',1),('r',-1)):
            M=Mesh()
            for q in pts: a=A(q)*[m,1,1]; M+=tube('x',[a-[0,0,r*2],a+[0,.10*L,.35*L],a+[0,-.05*L,.75*L],a+[0,-.42*L,1.0*L]],[r*.9,r,r*.7,r*.08],5)
            c.mesh('claws_'+b+s,M,mat,rigid=b+s,dens=.9)
# ------------------------------------------------------------------------------------------------ movement
def plant4(P,ov={}):
    for l in LEGS: P.foot(l,*ov.get(l,(0,0,0)))
def qpose(st,plant=True,**k):
    """whole pose. body= (dx,dy,dz) of the hips in metres, leg_fl_=(dx,dy,dz,pitch) feet, everything else turns a bone"""
    def f(P):
        base_(P,st); late={}
        for b,v in k.items():
            if b=='body': P.move('hips',*v)
            elif b.endswith('_') : late[b[:-1]]=v
            else: P.rot(b,*v)
        if plant:
            for l in LEGS: P.foot(l,*late.get(l,(0,0,0)))
        else:
            for l,v in late.items(): P.foot(l,*v)
    return f
def base_(P,st):
    for b,v in st.get('pose',{}).items():
        if b=='body': P.move('hips',*v)
        else: P.rot(b,*v)
def quad_gait(c,name,T,phases,stride,lift,duty,st,over,roll=30,froll=40,n=1,hind=1.):
    def f(P,t,u):
        base_(P,st); over(P,u)
        for l,ph in phases.items():
            q=(u+ph)%1.; fr=l[4]=='f'; r=froll if fr else roll; S=stride
            if q<duty: v=q/duty; P.foot(l,0,0,S*(.5-v),pitch=r*.8*max(0,(v-.70)/.30)**1.4)
            else: v=(q-duty)/(1-duty); P.foot(l,0,lift*(1.25 if fr else hind)*math.sin(math.pi*v**.85)**1.0,S*(-.5+ease(v)),pitch=r*(.8*(1-v)**1.5+ (1.3 if fr else .5)*math.sin(math.pi*v)*(1-v)))
    clip(c,name,T,f,True,speed=stride/(duty*T),events={'step':0.,'step2':T/2})
def quad_react(c,st,k_=1.):
    B=lambda **k:qpose(st,**k); s=c.H*k_
    for nm,m in (('hit_l',-1),('hit_r',1)): keyed(c,nm,.55,[(0,B()),(.09,B(body=(-m*.05*s,-.04*s,-.05*s),hips=(0,m*4,m*6),spine=(0,m*7,m*4),chest=(0,m*6,0),neck=(8,m*16,0),head=(10,m*18,m*14),jaw=(14,0,0)),'snap'),(.55,B(),'ease')])
    keyed(c,'stagger',1.2,[(0,B()),(.12,B(body=(.04*s,-.07*s,-.12*s),hips=(-3,6,4),spine=(0,6,0),neck=(-12,-10,0),head=(-10,-14,8),jaw=(18,0,0),leg_bl_=(0,0,-.10*s)),'snap'),(.45,B(body=(-.05*s,-.09*s,-.08*s),hips=(-2,-6,-5),neck=(14,12,0),head=(10,14,-10),leg_bl_=(0,0,-.10*s),leg_fr_=(0,.02,-.08*s))),(.80,B(body=(.02*s,-.05*s,-.04*s),hips=(0,3,2),neck=(6,-6,0),head=(6,-8,4))),(1.2,B())])
