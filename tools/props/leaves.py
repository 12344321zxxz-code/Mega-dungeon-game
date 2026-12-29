"""Autumn leaves of maple, oak and elm: painted leaves, a litter tile made of them, drifts against a wall, a thin scatter. python3 tools/props/leaves.py"""
from beds import *
def outline(kind,g):
    """polygon of a leaf, stalk at (0,0), tip at (0,1), and its veins"""
    if kind=='maple':                                         # five pointed lobes
        L=[(-128,.50),(-62,.80),(0,1.0),(62,.80),(128,.50)]; c=A([0,.40]); P=[]; V=[]; half=[]
        for i,(a,r) in enumerate(L):
            a=math.radians(a+g.normal(0,4)); r=r*.60*g.uniform(.93,1.07); d=A([math.sin(a),math.cos(a)]); s=A([d[1],-d[0]]); V.append((c*.55 if abs(a)>2 else c*.5,c+d*r*.93)); w=.14*(r/.6)
            for t,k in ((.40,1.0),(.52,1.45),(.60,.80),(.78,1.0),(.83,.42)): half.append((i,-1,t,k*w,d,s,r))
            seq=[(.40,1.05),(.55,1.55),(.61,.88),(.78,1.05),(.84,.40)]; P+=[c+d*r*t-s*w*k for t,k in seq]+[c+d*r]+[c+d*r*t+s*w*k for t,k in seq[::-1]]
            if i<4: b=(a+math.radians(L[i+1][0]))/2; P.append(c+A([math.sin(b),math.cos(b)])*.17)
        P.append(c+A([.10,-.27])); P.append(A([0,.10])); P.append(c+A([-.10,-.27])); return A(P),[(A([0,.0]),c)]+[(c*1.,v[1]) for v in V]
    t=np.linspace(0,1,64)
    if kind=='oak': w=.30*np.sin(np.pi*np.clip(t*.93+.03,0,1))**.75*(.35+.75*t)*(1+.42*np.sin(t*2*np.pi*4.2+g.uniform(0,1)))*1.15; w=w*np.clip((1.02-t)/.16,0,1)**.6; w[0]=0
    else: w=.31*np.sin(np.pi*t**.85)**.82*(1+.09*((t*17)%1)); w[0]=w[-1]=0
    b=.05*np.sin(t*np.pi)*g.normal(0,1); l=np.stack([b-w*g.uniform(.9,1.1),.10+.90*t],1); r=np.stack([b+w,.10+.90*t+.012],1); V=[(A([0,0]),A([b[32],.55])),(A([b[32],.55]),A([b[-1],.98]))]; n=5 if kind=='oak' else 9
    for i in range(n): k=int(8+i*48/n); q=min(63,k+int(7 if kind=='oak' else 9)); V+=[(A([b[k],.1+.9*t[k]]),A([b[q]-w[q]*.88,.1+.9*t[q]])),(A([b[k],.1+.9*t[k]]),A([b[q]+w[q]*.88,.1+.9*t[q]]))]
    return np.vstack([l,r[::-1]]),V
PAL=dict(gold=((186,132,42),(150,92,30)),rust=((150,72,28),(104,44,22)),brown=((112,78,48),(74,50,32)),red=((128,44,26),(86,34,22)),green=((108,108,44),(150,120,44)),tan=((150,116,74),(110,80,50)))
LEAVES=[('maple','gold'),('maple','rust'),('maple','red'),('maple','brown'),('oak','rust'),('oak','brown'),('oak','tan'),('oak','gold'),('elm','gold'),('elm','brown'),('elm','green'),('elm','tan'),('maple','gold'),('elm','rust'),('oak','brown'),('maple','green')]
def leaf(kind,colr,S,seed):
    """one leaf, S pixels: rgb, alpha, height"""
    g=np.random.default_rng(seed); ss=3; W=S*ss; P,V=outline(kind,g); s=W*.90; f=lambda q:np.stack([W/2+q[:,0]*s*(1 if kind!='maple' else 1.),W*.965-q[:,1]*s*(1 if kind!='maple' else .98)],1); al=np.zeros((W,W),np.uint8); cv2.fillPoly(al,[np.round(f(P)*8).astype(np.int32)],255,cv2.LINE_AA,3); ln=lambda im,a,b,w,v:cv2.line(im,tuple(int(z) for z in f(a[None])[0]),tuple(int(z) for z in f(b[None])[0]),v,w,cv2.LINE_AA); cv2.line(al,tuple(int(z) for z in f(A([[0,-.02]]))[0]),tuple(int(z) for z in f(A([[0,.2]]))[0]),255,max(2,int(W*.012)))
    ve=np.zeros((W,W),np.float32)
    for i,(a,b) in enumerate(V): ln(ve,a,b,max(1,int(W*(.011 if i<2 or kind=='maple' else .006))),1.)
    if kind=='maple':
        for a,b in V[1:]:
            for t in np.linspace(.3,.8,4): p=a+(b-a)*t; d=(b-a); q=A([d[1],-d[0]]); [ln(ve,p,p+(d*.22+k*q*.20*(1-t*.5)),max(1,int(W*.004)),.6) for k in(-1,1)]
    y,x=np.mgrid[0:W,0:W]/W; c0,c1=[A(c)/255 for c in PAL[colr]]; n1=n2(x,y,3,seed); n_=n2(x,y,13,seed+1); ed=cv2.GaussianBlur((al>0).astype(np.float32),(0,0),W*.030); C=mx(c0,c1,.35+1.2*n1+.6*(1-ed)*1.4); C=C*(1+.16*n_+.10*n2(x,y,60,seed+2))[...,None]; spots=np.clip(n2(x,y,22,seed+3)*4-1.1,0,1); C=mx(C,A([.16,.10,.06]),spots*.7); vb=cv2.GaussianBlur(ve,(0,0),W*.002); C=mx(C,C*1.28+.03,vb*.75); C=C*(1-.22*np.clip(cv2.GaussianBlur(ve,(0,0),W*.012)*2.2-vb,0,1))[...,None]
    ho=(n2(x,y,9,seed+5)>.33)&(cv2.GaussianBlur(ve,(0,0),W*.01)<.1); al=np.where(ho&(g.random()<.5),0,al).astype(np.uint8); m=cv2.erode(al,np.ones((3,3),np.uint8)); hgt=np.clip(.55+n1*1.2-.5*vb,0,1); d=lambda q:cv2.resize(q.astype(np.float32),(S,S),interpolation=cv2.INTER_AREA); C=d(C)*.84; l_=lumi(C)[...,None]; return np.clip(l_+(C-l_)*.84,0,1),d(al/255.),d(hgt)
@lru_cache(1)
def atlas(S=256):
    im=np.zeros((S*4,S*4,4)); hh=np.zeros((S*4,S*4))
    for i,(k,c) in enumerate(LEAVES): r,a,h=leaf(k,c,S,100+i*7); q=(slice(i//4*S,(i//4+1)*S),slice(i%4*S,(i%4+1)*S)); fill=r[a>.6].mean(0); r=np.where(a[...,None]>.35,r,fill); im[q]=np.dstack([r,a]); hh[q]=h
    return im,hh
WT=A([9,9,3.5,10,9,12,7,4,6,11,1.6,7,7,7,11,1.2]); WT=WT/WT.sum()
@lru_cache(1)
def litter(S=1024,M=.80,n=950,seed=3):
    """tile of leaves lying on each other, M metres: colour, normal, occlusion"""
    g=np.random.default_rng(seed); im,hh=atlas(); B=im.shape[0]//4; C=np.full((S,S,3),.11)*A([1.25,1.,.75]); H=np.zeros((S,S)); AO=np.ones((S,S)); yy,xx=np.mgrid[0:S,0:S]
    for i in range(n):
        k=g.choice(16,p=WT); sz=g.uniform(.070,.115)*(1 if LEAVES[k][0]!='elm' else .78)/M*S; a=g.uniform(0,2*np.pi); T=int(sz*1.5); th=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])*B/sz; o=np.array([B/2,B/2])-th@np.array([T/2,T/2]); Mx=np.hstack([th,o[:,None]]); q=im[k//4*B:(k//4+1)*B,k%4*B:(k%4+1)*B]; r=cv2.warpAffine(q,Mx,(T,T),flags=cv2.INTER_AREA|cv2.WARP_INVERSE_MAP,borderValue=(0,0,0,0)); h=cv2.warpAffine(hh[k//4*B:(k//4+1)*B,k%4*B:(k%4+1)*B],Mx,(T,T),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP); x,y=g.integers(0,S,2); ix=(np.arange(T)+x)%S; iy=(np.arange(T)+y)%S; G=np.ix_(iy,ix); al=np.clip(r[...,3]*1.4-.2,0,1); sh=cv2.GaussianBlur(al,(0,0),T*.035); tx,ty=g.normal(0,.35,2); tl=(np.linspace(-.5,.5,T)[None]*tx+np.linspace(-.5,.5,T)[:,None]*ty); br=g.uniform(.62,1.12)*(.55+.45*i/n); C[G]=C[G]*(1-.55*sh)[...,None]*(1-al)[...,None]+(r[...,:3]*br*(1+tl*.5)[...,None])*al[...,None]; H[G]=H[G]*(1-al)+(i/n*.6+.25*h+.35*tl+.2)*al; AO[G]=np.clip(AO[G]*(1-.5*sh)*(1-al)+al,0,1)
    n_=nmap(np.pad(H,8,mode='wrap')*.011,(M/S,M/S),.8)[8:-8,8:-8]; f=lambda q:cv2.resize(q.astype(np.float32),(S,S)); return b8(C),b8(n_*.5+.5),b8(np.dstack([.3+.7*AO,np.full((S,S),.86),np.zeros((S,S))]))
def cards(pts,up,seed=0,curl=(.25,.9),size=(.075,.115),shade=None,lift=.004):
    """single leaves, 3 x 3 points each, folded along the middle and rolled up at the tip"""
    g=np.random.default_rng(seed); P,N,U,F,C=[],[],[],[],[]
    for i,(p,n) in enumerate(zip(pts,up)):
        k=g.choice(16,p=WT); s=g.uniform(*size)*(1 if LEAVES[k][0]!='elm' else .78); n=unit(A(n)+g.normal(0,.22,3)); a=g.uniform(0,2*np.pi); t=unit(np.cross(n,[math.cos(a),.01,math.sin(a)])); b=np.cross(n,t); w=.5*s; cv=g.uniform(*curl); fo=g.uniform(-.1,.8); sg=1 if g.random()<.72 else -1; o=len(P); tw=g.normal(0,.35)
        for j,v in enumerate((0,.55,1.)):
            for q in (-1,0,1):
                h=sg*(cv*s*(v-.45)**2*1.4+fo*.22*s*abs(q)*(.5+v*.6)+tw*q*(v-.5)*.25*s)+(.28*cv*s if sg<0 else 0); c=A(p)+t*(q*w)+b*((v-.5)*s*(1-.10*cv))+n*(h+lift); P.append(c); m=unit(n-t*q*sg*fo*.35-b*sg*cv*(v-.45)*1.6); N.append(m); U.append([(k%4+.5+q*.485)/4,(k//4+.985-v*.97)/4]); sh=1 if shade is None else shade[i]; C.append([sh*(.72 if q==0 and sg>0 else 1.),0,0])
        for j in range(2):
            for q in range(2): a_=o+j*3+q; F+=[[a_,a_+1,a_+4],[a_,a_+4,a_+3]]
    P=A(P); P[:,1]=np.maximum(P[:,1],.003); F=A(F); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); fl=(fn*A(N)[F[:,0]]).sum(1)<0; F[fl]=F[fl][:,::-1]; im=b8(atlas()[0]); return surf('still_leaf',P,A(N),A(U),F,im,alpha=True,col=A(C))
def drift(id,seed,L,H0,D0,n,note,corner=False):
    """mound against a wall at z=0, spreads to +z"""
    g=np.random.default_rng(seed)
    def H(X,Z):
        e=np.clip(1-(np.abs(X)/(L/2))**2.6,0,1); pr=(.62+.38*np.sin(X/L*7+seed)+.25*n2(X,Z*0,1.6/L,seed))*e**.7; dz=D0*(.45+.55*e)*(1+.22*np.sin(X/L*9+seed*2)); q=np.clip(1-Z/np.maximum(dz,.05),0,1); h=H0*np.clip(pr,.0,1.3)*q**1.15
        if corner: h=np.maximum(h,H0*1.05*np.clip(1-(X+L/2)/.75,0,1)**1.15*np.clip(1-Z/(D0*1.2),0,1)**1.15)
        return np.maximum(h*(1+.25*n2(X,Z,7,seed+1)),0)+.004*n2(X,Z,24,seed+2)*(h>.01)
    hf=HF((-L/2-.1,-.0),(L/2+.1,D0*1.35),.025,H); m=hf_mesh(hf,520,litter(),.80,.010,'litter'); X,N=[],[]
    while len(X)<n:
        if g.random()<.70: x,z=g.uniform(-L/2,L/2),abs(g.normal(0,D0*.42))+.02
        else: x,z=g.normal(0,L*.42),D0*(.55+abs(g.normal(0,.42)))
        if abs(x)>L*.62 or z>D0*2.0: continue
        if len(X)>n*.8: z=D0*g.uniform(.7,1.9); x=g.uniform(-L*.6,L*.6)
        h=hf.at(A([x]),A([z]))[0] if z<D0*1.35 else 0; e=.02; gx=(hf.at(A([x+e]),A([z]))[0]-hf.at(A([x-e]),A([z]))[0])/(2*e); gz=(hf.at(A([x]),A([z+e]))[0]-hf.at(A([x]),A([max(0,z-e)]))[0])/(2*e); X.append([x,max(h,0),max(z,.035)]); N.append(unit([-gx,1,-gz]))
    sh=A([1. if p[1]>.02 else .92 for p in X]); save(id,[m,cards(X,N,seed,shade=sh)],note,'floor at the wall, middle; wall at z 0, spreads to +z')
def leaves_flat():
    g=np.random.default_rng(8); n=95; c=[(0,0,.42),(.42,.25,.20),(-.45,-.2,.24)]; P=[]
    for i in range(n): x,z,r=c[g.choice(3,p=[.6,.2,.2])]; P.append([np.clip(x+g.normal(0,r*.62),-.8,.8),.001+.004*(i%3),np.clip(z+g.normal(0,r*.62),-.75,.75)])
    save('leaves_flat',[cards(P,np.tile([0,1.,0],(n,1)),5,curl=(.15,.9))],'thin scatter of single leaves')
ALL=[lambda:drift('drift_a',4,2.1,.17,.55,210,'leaf drift against a wall, 2.2 m'),lambda:drift('drift_b',9,1.55,.20,.50,170,'leaf drift against a wall, 1.6 m'),lambda:drift('drift_c',15,1.15,.17,.62,150,'leaf drift for a corner (wall also at the -x end), 1.2 m',True),leaves_flat]
if __name__=='__main__':
    for f in ALL: f()
