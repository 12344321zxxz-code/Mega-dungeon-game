"""The mason for the real level: finds every flat piece of masonry in the solids of build.py and lays single stones on it.
python3 tools/level/mason.py [gate|east|west|wild ...]  -> game/assets/level/stones_<zone>.bin/json   (then tools/pack.sh <zone> makes the detail levels)
Hand-made parts of a zone live in zones/<zone>.py: stones(h), SKIP, BANDS, solids(add), FIRES. See zones/README.md.
The solids stay as they are: they carry shadows, collision and stored light, and seen from the front they are the mortar behind the stones."""
import sys,os,json,math,time
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,f'{H}/../look']
import build as B, stones as T, frames
from stones import sbox,Polygon,Point,unary_union,polys
from shapely.geometry import MultiPolygon
from shapely import affinity
OUT=B.OUT; rng=T.rng
# ---------------------------------------------------------------- how each kind of building is laid
S=dict(
 gate =dict(mat='front',floor='floor',zones=[(1.35,(.55,.80),(.8,1.6))],ch=(.30,.48),ln=(.45,1.10),out=.042,joint=.024,chip=.9,r=.024,mix=.12,step=.17,depth=.10),
 gin  =dict(mat='gin',floor='floor',zones=[(1.0,(.55,.80),(.8,1.5))],ch=(.24,.42),ln=(.35,.95),out=.034,joint=.022,chip=.7,mix=.16,step=.16,depth=.09),
 prison=dict(mat='stone',floor='floor',zones=[(1.2,(.95,1.2),(1.0,1.9))],ch=(.32,.50),ln=(.5,1.2),out=.034,joint=.020,chip=.7,mix=.10,step=.13,depth=.09),
 cut  =dict(mat='hewn',floor='hewnf',ch=(.55,1.1),ln=(.7,1.9),out=.060,joint=.006,chip=.5,r=.045,mix=.18,step=.13,depth=.09,flat=2.2,fl=(.7,2.4)),
 base =dict(mat='rubble',floor=None,zones=[(.8,(.42,.60),(.5,1.1))],ch=(.16,.34),ln=(.22,.66),out=.040,joint=.026,chip=.6,mix=.24,step=.16,depth=.08),
 ruin =dict(mat='front',floor='front',ch=(.34,.34),ln=(.45,1.0),out=.040,joint=.026,chip=1.2,r=.030,mix=.10,step=.18,depth=.09),
 dress=dict(mat='front',floor='front',ch=(.4,.6),ln=(.6,1.2),out=.030,joint=.012,chip=.8,r=.026,step=.11,depth=.08,mix=0),
 shrine=dict(mat='shrine',floor='shrine',zones=[(.7,(.62,.70),(.8,1.4))],ch=(.36,.44),ln=(.6,1.15),out=.022,joint=.012,chip=.7,r=.016,mix=.03,step=.13,depth=.08))
S.update(black=dict(mat='black',floor='black',ch=(9,9),ln=(9,9),out=.004,joint=.004,chip=.8,r=.03,step=.14,depth=.05),
 boards=dict(wood='wood'),beam=dict(wood='timber'))
LOW=-.18            # stones below this are not laid
def patches(mat,m,k):
    """flat pieces: (normal, origin, u axis, v axis, polygon). small leftovers are returned as area only"""
    me=m.to_mesh(); V=np.array(me.vert_properties[:,:3],float); F=np.array(me.tri_verts); e=V[F]; n=np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]); a=np.linalg.norm(n,axis=1); ok=a>1e-7; F,n,a=F[ok],n[ok]/a[ok][:,None],a[ok]; c=V[F].mean(1)
    if 'inside' in k: b=k['inside']; s=((c>np.array(b[:3]))&(c<np.array(b[3:]))).all(1); F,n,c,a=F[s],n[s],c[s],a[s]
    for (px,pz),(dx,dz) in k.get('caps',()):
        hit=(abs((c[:,0]-px)*dx+(c[:,2]-pz)*dz)<.12)&(abs(n[:,0]*dx+n[:,2]*dz)>.9)&(np.hypot(c[:,0]-px,c[:,2]-pz)<2.4); F,n,c,a=F[~hit],n[~hit],c[~hit],a[~hit]
    d=(n*c).sum(1); key=np.round(np.hstack([n*40,d[:,None]*50])).astype(int); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); R=[]
    for g in range(inv.max()+1):
        I=np.where(inv==g)[0]
        if a[I].sum()/2<.05: continue
        nn=(n[I]*a[I][:,None]).sum(0); nn/=np.linalg.norm(nn)
        if abs(nn[1])>.92: u=np.array([1.,0,0]); v=np.cross(nn,u); v/=np.linalg.norm(v); u=np.cross(v,nn)
        else: u=np.cross([0,1.,0],nn); u/=np.linalg.norm(u); v=np.cross(nn,u)
        o=nn*(d[I]*a[I]).sum()/a[I].sum(); P=V[F[I]]; Q=np.stack([(P-o)@u,(P-o)@v],-1)
        o2=0.
        if abs(nn[1])<=.92: # v = height above y 0 where the wall is upright, so that courses of neighbours agree
            o2=-o[1]/v[1] if abs(v[1])>1e-6 else 0; Q[...,1]-=o2; o=o+v*o2
        g_=unary_union([Polygon(t).buffer(2e-3,join_style=2) for t in Q if abs((t[1,0]-t[0,0])*(t[2,1]-t[0,1])-(t[1,1]-t[0,1])*(t[2,0]-t[0,0]))>1e-7]).buffer(-2e-3,join_style=2)
        for q in polys(g_):
            if q.area>.03: R.append((nn,o,u,v,q.simplify(.004).buffer(0)))
    return R
def fm(o,u,v,n): return lambda a,b,z:o+np.asarray(a)[:,None]*u+np.asarray(b)[:,None]*v+np.asarray(z)[:,None]*n
def inside_gate(p):
    g=B.GATE; return g['x0']+.05<p[0]<g['x1']-.05 and g['z0']+.05<p[2]<g['z1']-.05 and p[1]<g['roof']-.02
stat={}
SKIP=[]         # places where the hand-made file lays its own stones: ('box',x0,y0,z0,x1,y1,z1) or ('wall',axis,where,tolerance,polygon in (x or z, y))
def take(q,sk,n,o,u,v):
    if sk[0]=='box':
        c=np.array([[sk[1+3*a],sk[2+3*b],sk[3+3*d]] for a in(0,1) for b in(0,1) for d in(0,1)],float)-o; h=c@n
        if h.min()>.12 or h.max()<-.12: return q
        return q.difference(MultiPolygon([]).union(__import__('shapely').MultiPoint(np.stack([c@u,c@v],1)).convex_hull))
    ax=0 if sk[1]=='x' else 2; k=2-ax                                                         # 'x': a wall that looks along x, its polygon is (z,y)
    if abs(n[ax])<.9 or abs((o[ax] if abs(n[ax])>.99 else o[ax])-sk[2])>sk[3]: return q
    g=sk[4]; return q.difference(g if u[k]>0 else affinity.scale(g,-1,1,origin=(0,0)))
class H:
    """what a zone file gets: the mason T, the solids B, and helpers that lay and make room at the same time"""
    T=T; B=B; np=np; math=math
    @staticmethod
    def face(ax,where,side):
        """wall coordinates -> world. ax 'x': wall looks along x, a = z; ax 'z': wall looks along z, a = x. side: +1/-1 direction into the open"""
        return (lambda a,y,z:np.stack(np.broadcast_arrays(where+side*np.asarray(z),y,a),1)) if ax=='x' else (lambda a,y,z:np.stack(np.broadcast_arrays(a,y,where+side*np.asarray(z)),1))
    @staticmethod
    def floor(y): return lambda a,b,z:np.stack(np.broadcast_arrays(a,y+np.asarray(z),b),1)
    @classmethod
    def frame(k,mat,ax,where,side,c,w,h,r=0.,wid=.32,out=.06,depth=.30,n=None,key=.08):
        """dressed frame around an opening: jambs, and a ring of wedge stones (r>0) or a lintel. Put frames.skip(...) with the same numbers into SKIP"""
        f=k.face(ax,where,side); m=max(1,round(h/.48))
        for s in(-1,1):
            for i in range(m): ww=wid*(1.35 if (i+(s>0))%2 else 1.); a=c+s*w/2; T.stone(mat,sbox(*sorted((a,a+s*ww))[:1],h*i/m,sorted((a,a+s*ww))[1],h*(i+1)/m),f,depth=depth,out=out,r=.026,step=.13)
        if r>0: T.arch(mat,c,h,w/2,r,wid,f,n=n or max(7,int(w*4)|1),out=out,depth=depth,key=key,r=.026)
        else: T.stone(mat,sbox(c-w/2-wid*.9,h,c+w/2+wid*.9,h+wid),f,depth=depth,out=out*1.2,r=.03,step=.13)
    @classmethod
    def skip(k,ax,where,c,w,h,r=0.,wid=.32,tol=.3): return frames.skip(ax,where,c,w,h,r,wid,tol)
BANDS=[]        # (test(point,normal), y0, y1, offset, crack): the binding rope, carved band around a room
ZONES=dict(gate=(153.6,999),east=(84,153.6),west=(-99,84)); X=(-999,999)
def lay(mat,m,k):
    for n,o,u,v,q in patches(mat,m,k):
        x0,y0,x1,y1=q.bounds; c=np.array(q.representative_point().coords[0]); p=o+c[0]*u+c[1]*v+.03*n
        if not X[0]<=p[0]<X[1]: continue
        st=S['gin'] if mat=='gate' and inside_gate(p) else S[mat]
        if st is None: continue
        if 'wood' in st:                                                                      # planks and beams: every side one piece, grain along its length
            if min(x1-x0,y1-y0)<.03 or q.area<.02: continue
            f=fm(o,u,v,n); long=x1-x0>y1-y0; f2=(lambda a,b,z,f=f:f(b,a,z)) if long else f; g=Polygon([(b,a) for a,b in q.exterior.coords]) if long else q
            T.stone(st['wood'],g.buffer(.002),f2,depth=.012,r=.007 if st['wood']=='wood' else .016,joint=.001,out=.002,step=.30,chip=.12,flat=.12); continue
        f=fm(o,u,v,n); kw={a:st[a] for a in('out','joint','chip','r','step','depth','flat') if a in st}; stat[mat]=stat.get(mat,0)+q.area
        for sk in SKIP: q=take(q,sk,n,o,u,v)
        if q.is_empty: continue
        if n[1]>.92:                                                                          # floors, tops of walls
            if p[1]<LOW-.05 or not st['floor']: continue
            for q in polys(q):
              x0,y0,x1,y1=q.bounds
              if q.area<.03: continue
              if min(x1-x0,y1-y0)<.95: T.wall(st['floor'],q.buffer(.02,join_style=2),f if x1-x0>=y1-y0 else (lambda a,b,z,f=f:f(b,a,z)),ch=(9,9),ln=st['ln'],mix=0,**kw) if x1-x0>=y1-y0 else T.wall(st['floor'],Polygon([(b,a) for a,b in q.buffer(.02,join_style=2).exterior.coords]),lambda a,b,z,f=f:f(b,a,z),ch=(9,9),ln=st['ln'],mix=0,**kw)
              else: lo,hi=st.get('fl',(.42,1.9)); kk=dict(kw,out=.012 if mat!='cut' else .02,joint=.024 if mat!='cut' else .006,r=.016,flat=.5,chip=.7); T.slabs(st['floor'],q,f,lo=lo,hi=hi,**kk)
            continue
        if n[1]<-.97:                                                                         # flat ceilings under stone
            if min(x1-x0,y1-y0)>.3: T.wall(st['mat'],q,f,ch=(.4,.7),ln=(.7,1.4),**dict(kw,out=.02,mix=0) if False else dict(kw,out=.02))
            continue
        q=(q if q.is_valid else q.buffer(0)).intersection(sbox(-999,LOW if abs(n[1])<.3 else -99,999,999))
        for q in polys(q):
            x0,y0,x1,y1=q.bounds; w,h=x1-x0,y1-y0
            if q.area<.03 or min(w,h)<.05: continue
            g=q.buffer(.022,join_style=2)
            if w<1.0 and h<.62 or mat=='dress' and w<1.9 and h<.75: T.stone(st['mat'],g,f,**kw); continue
            if .10<abs(n[1]) and h<1.7 and n[1]<0:                                            # one facet of a vault: straight courses
                T.wall(st['mat'],g,f,ch=(h/max(1,round(h/.42)),)*2,ln=st['ln'],mix=0,**kw); continue
            zones=st.get('zones') if y0<.6 else None; bands=[b for b in BANDS if b[0](p,n) and w>.5 and y0<b[1] and y1>b[2]]
            if bands:
                _,b0,b1,off,crack=bands[0]; g=g.difference(sbox(-999,b0,999,b1)); s=q.intersection(sbox(-999,b0+.05,999,b1-.05))
                for r in polys(s): a0,_,a1,_=r.bounds; (a1-a0>.25) and T.band('stone',a0,a1,b0,b1,f,relief=.05,cell=.016,off=off-a0*0+a0,crack=crack)
            T.wall(st['mat'],g,f,ch=st['ch'],ln=st['ln'],zones=zones,mix=st.get('mix',0),**kw)
def write(C=3.5,name='stones'):
    bl=bytearray(); meta=[]; tot=0
    for mat,l in T.G.items():
        cells={}
        for it in l: c=it[0].mean(0); s=C if mat not in('front','shrine') else 7.; cells.setdefault((int(c[0]//s),int(c[2]//s),int(c[1]//4.1)),[]).append(it)
        for k,q in cells.items():
            o=0; P=[];N=[];K=[];F=[];W=[]
            for p,n,c,f,u in q: P.append(p);N.append(n);K.append(c);F.append(f+o);W.append(u); o+=len(p)
            P=np.vstack(P).astype(np.float32);N=np.vstack(N).astype(np.float32);K=np.vstack(K);F=np.vstack(F).astype(np.uint32);W=np.vstack(W).astype(np.float32); K=np.concatenate([np.clip(K*255,0,255),np.full((len(K),1),255)],1).astype(np.uint8)
            meta.append(dict(mat=mat,nv=len(P),ni=int(F.size),o=len(bl))); bl+=P.tobytes()+N.tobytes()+K.tobytes()+W.tobytes()+F.tobytes(); tot+=len(F)
    open(f'{OUT}/{name}.tmp','wb').write(bl); os.replace(f'{OUT}/{name}.tmp',f'{OUT}/{name}.bin'); json.dump(meta,open(f'{OUT}/{name}.json','w')); print('stones',sum(len(l) for l in T.G.values()),'cells',len(meta),'tris',tot,'MB',len(bl)>>20,{m:sum(len(i[3]) for i in l) for m,l in T.G.items()})
def main():
    global X
    t=time.time(); want=[a for a in sys.argv[1:] if a in('gate','east','west','wild')] or ['gate','east','west','wild']
    for z in want:
        T.G.clear(); T.rng=np.random.default_rng(sum(map(ord,z))); globals()['rng']=T.rng; mod=B.zone(z); SKIP[:]=getattr(mod,'SKIP',[]); BANDS[:]=getattr(mod,'BANDS',[]); X=ZONES.get(z,(0,0))
        for k_,v_ in getattr(mod,'STYLE',{}).items(): S[k_]=dict(S.get(k_) or {},**v_)
        if z in ZONES:
            for mat,m,k in B.PARTS:
                if mat in S and not m.is_empty(): lay(mat,m,k)
        if hasattr(mod,'stones'): mod.stones(H)
        if T.G: write(name='stones_'+z); print(z,round(time.time()-t),'s')
if __name__=='__main__': main()
