"""Closes a human() hand round something: finger by finger until the skin touches it, the thumb laid over the fingers; then the bent skin is relaxed so that knuckles keep their volume."""
import hashlib
from creatures.human import *
from creatures.human import _axrot,_vnorm,_lap,_under
from scipy.optimize import minimize
def closer(r=.0135,tilt=16.,along=.004,loose=0.,press=.0016,maxf=(88,108,72),thumb='over',spread=0.,push=0.,only=None,name=''):
    """a function for human(fpose=...): r radius of the handle, tilt = how far it runs slantwise through the palm (index side forward), along = metres it lies towards the fingers, loose = metres of air"""
    def fit(sd,V,W,hd,tl,ni,nm,par):
        key=hashlib.md5(repr((9,r,tilt,along,loose,press,maxf,thumb,spread,push,sd,V[::50].round(4).tolist())).encode()).hexdigest()[:16]; fn=os.path.join(CACHE,'grip_'+key+'.npz')
        j=lambda n:hd[ni[n+'.'+sd]]; t=lambda n:tl[ni[n+'.'+sd]]; k1,k5,wr=j('finger2-1'),j('finger5-1'),j('wrist'); km=(j('finger3-1')+j('finger4-1'))/2; fw=unit(km-wr); a0=unit(k1-k5); a0=unit(a0-fw*(a0@fw)); pn=np.cross(a0,fw); pn=pn if pn[1]<0 else -pn       # palm looks down in the base pose
        a=unit(a0*math.cos(math.radians(tilt))+fw*math.sin(math.radians(tilt))); hb=[i for i in range(len(nm)) if _under({'par':par},i,ni['wrist.'+sd])]; w=W[:,hb]; hv=np.where(w.sum(1)>.5)[0]; Vh=V[hv]; Wh=w[hv]/w[hv].sum(1)[:,None]; loc={h:k for k,h in enumerate(hb)}
        def lbs(R):
            wR,wP={},{}
            for i in sorted(hb,key=lambda i:depth(i)):
                p=par[i]
                if nm[i]=='wrist.'+sd: wR[i],wP[i]=I3,hd[i]; continue
                wR[i]=wR[p]@R.get(nm[i],I3); wP[i]=wP[p]+wR[p]@(hd[i]-hd[p])
            M=np.stack([wR[i] for i in hb]); T=np.stack([wP[i]-wR[i]@hd[i] for i in hb]); B=np.einsum('nb,bij->nij',Wh,M); return np.einsum('nij,nj->ni',B,Vh)+Wh@T,wR,wP
        def depth(i):
            d=0
            while par[i]>=0: i=par[i]; d+=1
            return d
        seg=lambda i,q:Wh[:,[loc[ni[f'finger{i}-{u}.{sd}']] for u in q]].sum(1); allf=sum(seg(i,(1,2,3)) for i in range(1,6)); palm=allf<.35
        C=km*1.; Cb=C+fw*along; q=Vh[palm]-Cb; ra=q-(q@a)[:,None]*a; near=(np.abs(q@a)<.035)&(np.abs(ra@np.cross(a,pn))<r*.8); h=(ra[near]@pn).max(); C=Cb+pn*(h+r-press+loose)
        dist=lambda P:(lambda q:np.linalg.norm(q-(q@a)[:,None]*a,axis=1))(P-C)
        if os.path.exists(fn): z=np.load(fn); R={n:z[f'R{i}'] for i,n in enumerate(z['n'])}; return R,(C,a,fw,pn)
        R={}; prev=None
        for i in (3,2,4,5):
            fd=unit(j(f'finger{i}-2')-j(f'finger{i}-1')); hx=unit(np.cross(fd,pn)); hx=hx if (_axrot(hx,30)@fd)@pn>0 else -hx; sp=_axrot(pn,spread*(3.4-i)*(1 if np.cross(pn,fd)@a0>0 else -1))
            mk=[seg(i,(1,))>.55,seg(i,(2,))>.6,seg(i,(3,))>.55]; mall=seg(i,(1,2,3))>.6
            def setf(v): [R.__setitem__(f'finger{i}-{u}.{sd}',_axrot(hx,x)@(sp if u==1 else I3)) for u,x in zip((1,2,3),v)]
            def cf(v):
                setf(np.clip(v,0,None)); P_=lbs(R)[0]; d=dist(P_); mid=[(P_[m_].mean(0)-C) for m_ in mk]; e=(max(0,r+.005-mid[1]@pn*.6-mid[1]@fw*.8)*1000)**2*.5+(max(0,r+.004-mid[2]@pn)*1000)**2*.5; e+=sum(wt*((np.percentile(d[m_],7)-(r-press*.6+loose))*1000)**2 for m_,wt in zip(mk,(.25,1.,1.))); e+=(np.clip(r-press*1.6-d[mall],0,None)*1000).sum()*3; e+=sum(max(0,x-mx)**2+max(0,-x)**2 for x,mx in zip(v,maxf))*.2+((v[2]-.62*v[1])/14)**2+sum(max(0,l-x)**2 for x,l in zip(v,(25,35,15)))*.15+(0 if prev is None else (((np.asarray(v)-prev)/9)**2).sum()); return e
            o=min((minimize(cf,s0,method='Powell',options=dict(maxiter=8,xtol=.5,ftol=1e-3)) for s0 in ((45,75,45),(65,95,55),(30,60,30))),key=lambda o:o.fun); setf(np.clip(o.x,0,None)); prev=o.x.copy()
        P,wR,wP=lbs(R); i=ni['finger3-2.'+sd]; ax_i=(wP[ni['finger2-2.'+sd]]-C)@a; ax_m=(wP[ni['finger3-2.'+sd]]-C)@a; others=(allf-seg(1,(1,2,3))>.5); tm=seg(1,(2,3))>.5; tip=seg(1,(3,))>.6; from scipy.spatial import cKDTree
        out_=P[others&(np.abs((P-C)@a-ax_i)<.012)]; top=(out_-C)@pn
        tgt=C+a*(ax_i*.55+ax_m*.45)+pn*(np.percentile(top,92)+.0085)+fw*(.004+push) if thumb=='over' else C+a*(ax_i+.010)+pn*(r+.007)+fw*.004
        tr=cKDTree(P[others]); No=None; td0=unit(t('finger1-3')-j('finger1-1')); x1=unit(np.cross(td0,pn)); x2=np.cross(x1,td0)
        def th(v):
            Q=dict(R); Q[f'finger1-1.{sd}']=_axrot(x1,v[0])@_axrot(x2,v[1])@_axrot(td0,v[2]); Q[f'finger1-2.{sd}']=_axrot(x1,v[3])@_axrot(x2,v[5]*.6); Q[f'finger1-3.{sd}']=_axrot(x1,v[4])@_axrot(x2,v[5]*.4); return Q
        ref=_axrot(x1,1.); 
        def cost(v,full=False):
            Q=th(v); X,wr_,wp=lbs(Q); tp=X[tip].mean(0); d=dist(X[tm]); pen=np.clip(r+.0005-d,0,None).sum()*40; dd,_=tr.query(X[tm]); pen+=np.clip(.0062-dd,0,None).sum()*28; e=((tp-tgt)**2).sum()*9e4+pen+sum((x/s)**2 for x,s in zip(v,(55,45,40,40,55,30)))*.9+.02*max(0,abs(v[4])-70)
            return e
        best=None
        for s0 in ((0,0,0,0,0,0),(25,25,0,25,25,0),(-25,25,0,-25,-25,0),(25,-25,0,25,25,0),(-25,-25,0,-25,-25,0),(30,0,40,30,40,20),(-30,0,-40,-30,-40,-20),(0,40,20,0,0,40),(0,-40,-20,0,0,-40)):
            o=minimize(cost,s0,method='Powell',options=dict(maxiter=14,xtol=.2,ftol=1e-3)); best=o if best is None or o.fun<best.fun else best
        R=th(best.x); print('  grip',name,sd,'thumb',best.x.round(0),'cost',round(best.fun,2)); np.savez(fn,n=A(list(R)),**{f'R{i}':v for i,v in enumerate(R.values())}); return R,(C,a,fw,pn)
    return fit

def mush(V0,X,F,mask,n=7,keep=1.):
    """delta mush: smooth the bent skin, then put the fine shape of the unbent skin back on"""
    L,dg=_lap(F,len(V0))
    def sm(Y):
        for _ in range(n): Y=np.where(dg>1,.5*Y+.5*(L@Y)/dg,Y)
        return Y
    A0,A1=sm(V0),sm(X); f=np.full(len(V0),0); f[F[:,0]]=F[:,1]; f[F[:,1]]=F[:,2]; f[F[:,2]]=F[:,0]
    def fr(Y): N=_vnorm(Y,F); T=Y[f]-Y; T=T-N*(T*N).sum(1)[:,None]; T/=np.linalg.norm(T,axis=1)[:,None]+1e-12; return np.stack([T,N,np.cross(T,N)],2)
    d=np.einsum('nji,nj->ni',fr(A0),V0-A0); Y=A1+np.einsum('nij,nj->ni',fr(A1),d)*keep; return X+(Y-X)*mask[:,None]
