"""The mason for the real level: finds every flat piece of masonry in the solids of build.py and lays single stones on it.
python3 tools/level/mason.py [only=GATE,...]  -> game/assets/level/stones.bin/json   (then game/look/pack.tscn makes the detail levels)
The solids stay as they are: they carry shadows, collision and stored light, and seen from the front they are the mortar behind the stones."""
import sys,os,json,math,time
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,f'{H}/../look']
import build as B, stones as T
from stones import sbox,Polygon,Point,unary_union,polys
from shapely.geometry import MultiPolygon
from shapely import affinity
OUT=B.OUT; rng=T.rng
# ---------------------------------------------------------------- how each kind of building is laid
S=dict(
 gate =dict(mat='front',floor='floor',zones=[(1.35,(.55,.80),(.8,1.6))],ch=(.30,.48),ln=(.45,1.10),out=.042,joint=.024,chip=.9,r=.024,mix=.12,step=.13,depth=.10),
 gin  =dict(mat='gin',floor='floor',zones=[(1.0,(.55,.80),(.8,1.5))],ch=(.24,.42),ln=(.35,.95),out=.034,joint=.022,chip=.7,mix=.16,step=.12,depth=.09),
 prison=dict(mat='stone',floor='floor',zones=[(1.2,(.95,1.2),(1.0,1.9))],ch=(.32,.50),ln=(.5,1.2),out=.034,joint=.020,chip=.7,mix=.10,step=.13,depth=.09),
 cut  =dict(mat='hewn',floor='hewnf',ch=(.55,1.1),ln=(.7,1.9),out=.060,joint=.006,chip=.5,r=.045,mix=.18,step=.13,depth=.09,flat=2.2,fl=(.7,2.4)),
 base =dict(mat='rubble',floor=None,zones=[(.8,(.42,.60),(.5,1.1))],ch=(.16,.34),ln=(.22,.66),out=.040,joint=.026,chip=.6,mix=.28,step=.13,depth=.08),
 ruin =dict(mat='front',floor='front',ch=(.34,.34),ln=(.45,1.0),out=.040,joint=.026,chip=1.2,r=.030,mix=.10,step=.14,depth=.09),
 dress=dict(mat='front',floor='front',ch=(.4,.6),ln=(.6,1.2),out=.030,joint=.012,chip=.8,r=.026,step=.11,depth=.08,mix=0),
 shrine=dict(mat='shrine',floor='shrine',zones=[(.7,(.62,.70),(.8,1.4))],ch=(.36,.44),ln=(.6,1.15),out=.022,joint=.012,chip=.7,r=.016,mix=.03,step=.13,depth=.08))
S['black']=None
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
BANDS=[]        # (id, test(centre,normal), v0, v1): the binding rope
def lay(mat,m,k):
    for n,o,u,v,q in patches(mat,m,k):
        x0,y0,x1,y1=q.bounds; c=np.array(q.representative_point().coords[0]); p=o+c[0]*u+c[1]*v+.03*n
        st=S['gin'] if mat=='gate' and inside_gate(p) else S[mat]
        if st is None: continue
        f=fm(o,u,v,n); kw={a:st[a] for a in('out','joint','chip','r','step','depth','flat') if a in st}; stat[mat]=stat.get(mat,0)+q.area
        if n[1]>.92:                                                                          # floors, tops of walls
            if p[1]<LOW-.05 or not st['floor']: continue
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
    open(f'{OUT}/{name}.bin','wb').write(bl); json.dump(meta,open(f'{OUT}/{name}.json','w')); print('stones',sum(len(l) for l in T.G.values()),'cells',len(meta),'tris',tot,'MB',len(bl)>>20,{m:sum(len(i[3]) for i in l) for m,l in T.G.items()})
# the rope: hall of the dungeon and the passage that leads to it
BANDS+=[(lambda p,n:p[0]<27.5 and 38<p[2]<52 and abs(n[1])<.05 and -.1<p[1]<7,1.62,2.06,.0,.10)]
def main():
    t=time.time(); only=[a[5:].split(',') for a in sys.argv if a.startswith('only=')]; only=only[0] if only else None
    for mat,m,k in B.PARTS:
        if mat in S and (only is None or mat in only) and not m.is_empty(): lay(mat,m,k)
    try: import dressing_stone; dressing_stone.lay(T,B)                                       # what is added by hand, room by room
    except ImportError: pass
    write(); print({a:round(b) for a,b in stat.items()},'m2',round(time.time()-t),'s')
if __name__=='__main__': main()
