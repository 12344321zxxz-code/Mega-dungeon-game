"""Rock and ground of the canyon as one solid, from the traced map. Writes chunk meshes to a compact binary."""
import numpy as np,cv2,sys,os,json,time
from scipy import ndimage as ND
from skimage import measure
sys.path.insert(0,os.path.dirname(__file__)); from layout import *
OUT=os.path.join(os.path.dirname(__file__),'../../game/assets/level')
MAPS=os.environ.get('MAPS','/home/claude/work/maps')
R=float(os.environ.get('RES','.4')); X0,X1,Y0,Y1,Z0,Z1=-44,236,-8,68,-46,138
# ---------- 2D: signed distance to the canyon floor edge, on a 0.25 m grid
G=.25; nx,nz=int((X1-X0)/G),int((Z1-Z0)/G)
def floor_mask():
    m=np.zeros((nz,nx),np.uint8); k=902/1624
    def one(fn,ox,hide):
        g=cv2.imread(f'{MAPS}/{fn}',0); rock=((g>118)&(g<150)).astype(np.uint8)
        rock=cv2.morphologyEx(rock,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
        for a in hide: cv2.rectangle(rock,(int(a[0]*k),int(a[1]*k)),(int(a[2]*k),int(a[3]*k)),1,-1)
        rock=cv2.morphologyEx(rock,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); rock=cv2.morphologyEx(rock,cv2.MORPH_OPEN,np.ones((25,25),np.uint8))
        f=cv2.resize((1-rock)*255,(int(90/G),int(90/G)),interpolation=cv2.INTER_AREA)>127; i=int((ox-X0)/G); j=int((0-Z0)/G); m[j:j+f.shape[0],i:i+f.shape[1]]|=f
    one('p22-000.png',0,[(0,0,1624,372),(0,0,484,1624)]); one('p18-001.png',90,[(0,0,1100,318),(0,1405,1160,1624),(60,1380,340,1624),(700,250,900,322),(780,1400,900,1624)])
    pt=lambda L,f:np.array([[int((f(*p)[0]-X0)/G),int((f(*p)[1]-Z0)/G)] for p in L])     # west half: the edge read off the map by hand, rooms touch it there
    cv2.fillPoly(m,[pt([(487,640),(500,580),(560,535),(640,500),(727,458),(775,442),(900,425),(1035,400),(1135,388),(1400,370),(1640,378),(1640,1318),(1350,1330),(1280,1315),(1240,1285),(1180,1225),(1080,1190),(950,1145),(800,1085),(660,1035),(560,960),(500,900),(487,860)],W)],1)
    m=m.copy(); q=lambda x,z:(int((x-X0)/G),int((z-Z0)/G))
    cv2.fillPoly(m,[np.array([q(*E(1165,205)),q(*E(1624,120)),q(196,-6),q(214,-24),q(X1+2,-40),q(X1+2,X1),q(214,112),q(196,96),q(*E(1624,1508)),q(*E(1165,1465))])],1)
    n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=4); return (l==l[q(60,45)[1],q(60,45)[0]])
F=floor_mask(); D=ND.distance_transform_edt(~F)*G-ND.distance_transform_edt(F)*G; D=ND.gaussian_filter(D,2.2)
cv2.imwrite('/tmp/floor.png',(F*255).astype(np.uint8))
rng=np.random.default_rng(4)
def vnoise(shape,cell,seed,oct=3):
    """smooth value noise on a 3D/2D grid; cell = size in samples"""
    r=np.random.default_rng(seed); out=0; a=1; tot=0; cell=np.array(cell,float)
    for o in range(oct):
        n=[int(np.ceil(s/c))+4 for s,c in zip(shape,cell)]; g=r.standard_normal(n).astype(np.float32)
        co=[np.arange(s,dtype=np.float32)/c+1 for s,c in zip(shape,cell)]
        z=ND.zoom(g,[c_ for c_ in [1]*len(n)],order=1) if False else None
        v=g
        for ax,q in enumerate(co):
            i=np.floor(q).astype(int); f=(q-i); f=f*f*(3-2*f); sh=[1]*v.ndim; sh[ax]=-1; v=np.take(v,i,ax)*(1-f.reshape(sh))+np.take(v,i+1,ax)*f.reshape(sh)
        out=out+a*v; tot+=a; a*=.5; cell=np.maximum(cell/2,1.01)
    return (out/tot).astype(np.float32)
def seg_field(P,X,Z):
    """distance in plan to a line with heights, and the height at the nearest point"""
    best=np.full(X.shape,1e9,np.float32); hy=np.zeros(X.shape,np.float32)
    for a,b in zip(P[:-1],P[1:]):
        d=np.array([b[0]-a[0],b[1]-a[1]]); L=d@d; u=np.clip(((X-a[0])*d[0]+(Z-a[1])*d[1])/L,0,1); q=np.hypot(X-a[0]-u*d[0],Z-a[1]-u*d[1]); h=a[2]+u*(b[2]-a[2]); k=q<best; best[k]=q[k]; hy[k]=h[k]
    return best,hy
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def main():
    t0=time.time(); xs=np.arange(X0,X1,R,np.float32); zs=np.arange(Z0,Z1,R,np.float32); ys=np.arange(Y0,Y1,R,np.float32); sh=(len(ys),len(zs),len(xs)); print('grid',sh,np.prod(sh)/1e6,'M')
    X2,Z2=np.meshgrid(xs,zs); d2=ND.map_coordinates(D,[(Z2-Z0)/G,(X2-X0)/G],order=1).astype(np.float32)
    n1=vnoise(sh[1:],(18/R,18/R),1); n2=vnoise(sh[1:],(6/R,6/R),2); n3=vnoise(sh[1:],(40/R,40/R),3)
    # ground: gentle, a little higher at the walls, dry hollow at the pool
    ground=.12*n1+.05*n2+np.clip(d2+7,0,9)**2*.012
    for (x,z,r) in [(27,45,5),(154,46.5,9),(171,46.5,9),(154.5,26,6),(133.5,18.6,4),(136.5,77.4,4),(41.4,24.8,4),(154,32,5),(154,61,5),(102,30,10)]: w=np.exp(-((X2-x)**2+(Z2-z)**2)/(r*r)); ground=ground*(1-w)
    px,pz,pa,pb=POOL; e=np.sqrt(((X2-px)/pa)**2+((Z2-pz)/np.where(Z2>pz,pb*1.4,pb))**2); ground=ground-np.clip(1.12-e,0,1)**.8*5.5*(e<1.12)
    gate=(X2>150)&(X2<175)&(Z2>10)&(Z2<83); ground=np.where(gate,ground*.4,ground); ground=np.where((X2>155.2)&(X2<170.4)&(Z2>24.8)&(Z2<68.2),-.35,ground)
    # cliff: which height does the rock face have at a distance from the floor edge
    base=np.where(d2>0,2.15*d2,0); trail=[(*seg_field(P,X2,Z2),w) for P,w in [(TRAIL,1.25),(TRAIL2,1.15)]+[(P,1.1) for P in RAMPS]]
    print('2d',round(time.time()-t0)); np.save('/tmp/hc.npy',np.stack([X2,Z2,d2])); verts=0; out=[]
    warp=vnoise(sh,(5/R,9/R,9/R),7,3); fine=vnoise(sh,(1.6/R,3.2/R,3.2/R),8,2); bed=vnoise((sh[0],1,1),(2.2/R,1,1),9,2); print('noise',round(time.time()-t0))
    V=np.empty(sh,np.float32); cr=vnoise(sh[1:],(3.2/R,3.2/R),12,2); cr=np.clip(np.abs(cr)*-3.2+.75,-.35,1.)          # upright cracks and buttresses
    top=60+5*n3+2*n1
    # large broken planes (look plan 2): every point belongs to the nearest seed; each cell stands forward or back and is tilted
    from scipy.spatial import cKDTree
    def seeds(size,stretch,seed,tl):
        r=np.random.default_rng(seed); hi=np.array([(X1-X0)/size+4,(Y1-Y0+.35*(X1-X0)+.2*(Z1-Z0))/stretch/size+4,(Z1-Z0)/size+4]); lo=np.array([X0/size-2,(Y0-.35*-X0*0+.35*X0+.2*Z0)/stretch/size-2,Z0/size-2]); n=int(np.prod(hi)); p=lo+r.uniform(0,1,(n,3))*hi; return cKDTree(p),p,r.uniform(-1,1,n).astype(np.float32),r.normal(0,tl,(n,3)).astype(np.float32),size,stretch
    big,small=seeds(5.8,1.9,5,.8),seeds(2.1,1.6,6,.5)
    def cell(T,M,y):
        t,p,h,tl,size,st=T; q=np.stack([X2[M]+n1[M]*1.2,(y+.35*X2[M]+.2*Z2[M]+n1[M]*.8)/st,Z2[M]+n3[M]*1.4],1)/size; d,i=t.query(q,k=2,workers=-1); return h[i[:,0]]+((q-p[i[:,0]])*tl[i[:,0]]).sum(1),d[:,1]-d[:,0]
    # the walls follow the height lines of the maps (contours.py); outside the gate, beyond the maps, an even slope
    import contours; ed=F&~ND.binary_erosion(F); ej,ei=np.where(ed); ek=(ei*G+X0<186); edge=np.stack([ei[ek]*G+X0,ej[ek]*G+Z0],1)[::3]; hc=contours.height(X2,Z2,edge); wb=np.clip((X2-168)/14,0,1); wb=wb*wb*(3-2*wb)
    for q,kind,h,v,y in ROOMS.values():                              # rock must cover every room, also right behind the entrance
        if y<3: g=(X2>q[0]-1.6)&(X2<q[2]+1.6)&(Z2>q[1]-1.6)&(Z2<q[3]+1.6)&(d2>.9); hc=np.where(g,np.maximum(hc,h+v+y+2.6),hc)
    hc=ND.gaussian_filter(hc,.8)
    d3=np.where(d2<=0,d2,np.maximum(hc,.6*np.clip(d2,0,3))/2.15*(1-wb)+d2*wb); old=0.
    for i,y in enumerate(ys):
        # beds of limestone: hard bands stand forward, soft bands sit back
        per=8.3; q_=y+3.4*n3+1.3*n1; ph=(q_/per)%1.; amp=np.clip(.12+.5*n1+.4*n3,0,.55); band=np.where(ph<.72,ph/.72*.35,.35+(ph-.72)/.28*.65); hq=(np.floor(q_/per)+ph*(1-amp)+band*amp)*per-(q_-y)
        dy=d3-np.maximum(hq,0)/2.15 # >0 inside rock at this height, before noise
        rough=np.clip(y/6,0.15,1); low=np.clip(1-seg_field(TRAIL[:4],X2,Z2)[0]/3.2,0,1) if i==0 else low   # no buttress on the first steps of the trail
        rock=low*(2.2 if y>-.5 else 0)-(dy*.9)+(warp[i]*.55+fine[i]*.20+cr*.30)*rough      # negative = solid
        M=(np.abs(rock)<3.4)&(d2>-6)&(d2<46)
        if M.any() and y>-1: a_,ea=cell(big,M,y); b_,eb=cell(small,M,y); rock[M]+=(-np.clip(a_,-1.8,1.8)*1.9-b_*.36+np.clip(1-ea/.12,0,1)**2*1.1+np.clip(1-eb/.10,0,1)**2*.22)*rough
        g=y-ground
        v=smin(rock,g,.5)
        v=smax(v,(y-top)*.7,3.)
        for q,h,w in trail:                                             # cut a walking ledge, and fill under it
            near=q<w+4
            if near.any():
                fill=np.maximum(q-(w+.35)-np.clip(h-y,0,30)*.42,y-h)+.12*fine[i]; cut=np.maximum(q-w,np.maximum(h-y,y-h-3.0)); v=np.where(near|(q<w+12),np.minimum(v,fill),v); v=np.maximum(v,-cut*1.0)
        V[i]=v
    print('solid',round(time.time()-t0))
    def box(lo,hi): return tuple(slice(max(int((a-o)/R)-1,0),max(int((b-o)/R)+3,0)) for a,b,o in ((lo[1],hi[1],Y0),(lo[2],hi[2],Z0),(lo[0],hi[0],X0)))
    def grid(s): return np.meshgrid(ys[s[0]],zs[s[1]],xs[s[2]],indexing='ij')
    def carve(s,f): V[s]=np.maximum(V[s],-f)
    for x,y,z,r,h in CAVES:       # flat-ish floor, domed roof
        s=box((x-r*1.6,y-1.5,z-r*1.6),(x+r*1.6,y+h+2,z+r*1.6)); Y,Z,X=grid(s); wob=warp[s]*.55+fine[s]*.3
        f=np.maximum((np.sqrt(((X-x)/r)**2+((Z-z)/r)**2+(np.maximum(Y-y,0)/h)**2)-1)*min(r,h)+wob,y+.10*fine[s]-Y); carve(s,f)
    for T in TUNNELS:
        for a,b in zip(T[:-1],T[1:]):
            a,b=np.array(a),np.array(b); r=max(a[3],b[3]); lo=np.minimum(a,b)-r-1.5; hi=np.maximum(a,b)+r+1.5; s=box(lo,hi); Y,Z,X=grid(s); dd=(b-a)[:3]; u=np.clip(((X-a[0])*dd[0]+(Y-a[1])*dd[1]+(Z-a[2])*dd[2])/(dd@dd),0,1)
            rr=a[3]+u*(b[3]-a[3]); cy=a[1]+u*dd[1]; f=np.sqrt((X-a[0]-u*dd[0])**2+(Z-a[2]-u*dd[2])**2+((Y-cy)*.95)**2)-rr+warp[s]*.25+fine[s]*.15; f=np.maximum(f,(cy-1.3)+.08*fine[s]-Y); carve(s,f)
    m=.55
    def carve_box(x0,z0,x1,z1,y0,y1,ang=0,cx=0,cz=0):
        rad=max(x1-x0,z1-z0); s=box((min(x0,cx-rad if ang else x0)-2,y0-2,min(z0,cz-rad if ang else z0)-2),(max(x1,cx+rad if ang else x1)+2,y1+2,max(z1,cz+rad if ang else z1)+2)); Y,Z,X=grid(s)
        if ang: c_,s_=np.cos(ang),np.sin(ang); X,Z=cx+(X-cx)*c_+(Z-cz)*s_,cz-(X-cx)*s_+(Z-cz)*c_
        f=np.maximum.reduce([x0-X,X-x1,y0-Y,Y-y1,z0-Z,Z-z1]); carve(s,f)
    for k,(q,kind,h,v,y) in ROOMS.items(): carve_box(q[0]-m,q[1]-m,q[2]+m,q[3]+m,y-m,y+h+v+m)
    a=np.pi/4; cx,cz=W10['c']; carve_box(cx-W10['hw']-m,cz-W10['hl']-m,cx+W10['hw']+m,cz+W10['hl']+m,-m,W10['h']+m,a,cx,cz)
    for p,q in (W10_IN,W10_OUT):
        mx,mz=(p[0]+q[0])/2,(p[1]+q[1])/2; L=np.hypot(q[0]-p[0],q[1]-p[1])/2+1.2; an=np.arctan2(q[1]-p[1],q[0]-p[0]); carve_box(mx-L,mz-1.5-m,mx+L,mz+1.5+m,-m,2.7+m,an,mx,mz)
        if p==W10_IN[0]: carve_box(mx-L-3,mz-1.5-m,mx+L+3,mz+1.5+m,0,2.7+m,an,mx,mz)   # the way in from the open: level with the ground, no ditch
    carve_box(5.4,19.9,9.6,24.1,-7.5,.5)   # the pit in W16
    carve_box(9.0,42.0,15.0,48.0,-8,1)   # the shaft of the spiral stair
    print('carved',round(time.time()-t0)); np.save('/tmp/V.npy',V.astype(np.float16)) if os.environ.get('SAVE') else None
    # ---------- mesh by chunks, near (0.4 m) and far (0.8 m); plus a blocker sunk 1 m into the rock, which tells the engine what is hidden
    gg=lambda q:ND.map_coordinates(D,[(q[:,2]-Z0)/G,(q[:,0]-X0)/G],order=1)
    full=V
    def mesh(V,R,C,file,iso=0.,over=0):
        sh=V.shape; meta=[]; blob=bytearray(); tri=0
        for a in range(0,sh[0]-1,C*3):
            for b in range(0,sh[1]-1,C):
                for c_ in range(0,sh[2]-1,C):
                    lo=[max(a-2,0),max(b-2,0),max(c_-2,0)]; hi=[min(a+C*3+3,sh[0]),min(b+C+3,sh[1]),min(c_+C+3,sh[2])]; v=V[lo[0]:hi[0],lo[1]:hi[1],lo[2]:hi[2]]
                    if v.min()>iso or v.max()<iso: continue
                    P,Fc,N,_=measure.marching_cubes(v,iso,gradient_direction='ascent'); cen=P[Fc].mean(1)+lo
                    keep=(cen[:,0]>=a)&(cen[:,0]<a+C*3)&(cen[:,1]>=b-over)&(cen[:,1]<b+C+over)&(cen[:,2]>=c_-over)&(cen[:,2]<c_+C+over); Fc=Fc[keep]
                    if not len(Fc): continue
                    if over:                                                                    # the coarse rock keeps the light and shade of the fine one
                        q=(P+lo)*2; l0=np.maximum(np.floor(q.min(0)).astype(int)-3,0); h0=np.minimum(np.ceil(q.max(0)).astype(int)+4,full.shape); fv=ND.gaussian_filter(full[l0[0]:h0[0],l0[1]:h0[1],l0[2]:h0[2]],.9); gr=np.stack(np.gradient(fv),-1); N=np.stack([ND.map_coordinates(gr[...,k],(q-l0).T,order=1,mode='nearest') for k in range(3)],-1)
                    else: gr=np.stack(np.gradient(ND.gaussian_filter(v,.8)),-1); N=np.stack([ND.map_coordinates(gr[...,k],P.T,order=1) for k in range(3)],-1)
                    N=N; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
                    P=(P+lo)*R+[Y0,Z0,X0]; w=P[:,[2,0,1]]; n=N[:,[2,0,1]]; vis=~((gg(w)>38)|((w[:,1]<-7))); Fc=Fc[vis[Fc].all(1)]
                    if not len(Fc): continue
                    u,inv=np.unique(Fc,return_inverse=True); w=w[u].astype(np.float32); n=n[u].astype(np.float32); w-=n*(.16 if over else 0); Fc=inv.reshape(-1,3)[:,::-1].astype(np.uint32)
                    meta.append(dict(nv=len(w),ni=int(Fc.size),o=len(blob),lv=a//(C*3),cx=(c_+C/2)*R+X0,cz=(b+C/2)*R+Z0,lo=w.min(0).tolist(),hi=w.max(0).tolist())); blob+=w.tobytes()+n.tobytes()+Fc.tobytes(); tri+=len(Fc)
        open(f'{OUT}/{file}.bin','wb').write(blob); json.dump(meta,open(f'{OUT}/{file}.json','w')); print(file,'chunks',len(meta),'tris',tri,round(time.time()-t0),'s')
    mesh(V,R,50,'terrain'); mesh(ND.gaussian_filter(V,.45)[::2,::2,::2],R*2,25,'terrain_far',0.,1); deep=ND.maximum_filter(V,7)[::5,::5,::5]; mesh(deep,R*5,10,'blocker',0.)
    # height of the open ground, for plants and props (metres, 0.5 m grid)
    H=np.full(sh[1:],np.nan,np.float32); air=V>0; colm=np.argmax(~air[::-1],0); H=ys[len(ys)-1-colm]; i=np.clip(len(ys)-1-colm,0,len(ys)-2); v0=np.take_along_axis(V,i[None],0)[0]; v1=np.take_along_axis(V,i[None]+1,0)[0]; H=H+np.clip(v0/(v0-v1+1e-9),0,1)*R
    H.astype(np.float32).tofile(f'{OUT}/height.bin'); json.dump(dict(x0=X0,z0=Z0,r=R,nx=sh[2],nz=sh[1]),open(f'{OUT}/height.json','w')); d2.astype(np.float32).tofile(f'{OUT}/edge.bin')
if __name__=='__main__': main()
