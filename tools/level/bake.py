"""Collect all solids on one voxel grid, bake the light, write the 3D textures and the ground mask."""
import numpy as np,json,os,sys,subprocess,cv2
sys.path.insert(0,os.path.dirname(__file__)); H=os.path.dirname(os.path.abspath(__file__)); OUT=f'{H}/../../game/assets/level'
os.environ['SAVE']='1'
from layout import *; import build as B
from terrain import X0,X1,Y0,Y1,Z0,Z1,R
MATN=dict(gate=3,ruin=3,shrine=3,mosaic=3,prison=3,cut=5,base=5,beam=4,boards=4,black=6)
def slices(m,sh,ys):
    b=m.bounding_box(); 
    for i,y in enumerate(ys):
        if y<b[1]-R or y>b[4]+R: continue
        c=m.rotate([90,0,0]).slice(float(y)) if False else None
        yield i,y
def raster(S,m,val,ys,sub=2):
    """fill the cells whose centre is in the solid; thin floors are kept by testing sub-heights"""
    r=m.rotate([90,0,0]); b=m.bounding_box()                                                  # y -> z, z -> -y
    for i,y in enumerate(ys):
        if y<b[1]-R*.5 or y>b[4]+R*.5: continue
        im=np.zeros(S.shape[1:],np.uint8)
        for dy in (-.13,0,.13):
            polys=r.slice(float(y+dy)).to_polygons()
            if not polys: continue
            t=np.zeros_like(im); cv2.fillPoly(t,[np.round(np.stack([(p[:,0]-X0)/R*16,(-p[:,1]-Z0)/R*16],1)).astype(np.int32) for p in polys],1,shift=4); im|=t
        S[i][im>0]=val
def main():
    V=np.load(os.environ.get('VOX','/home/claude/work/V.npy')); ys=np.arange(Y0,Y1,R); S=np.where(V<=0,1,0).astype(np.uint8); edge=np.fromfile(f'{OUT}/edge.bin',np.float32).reshape(S.shape[1:])
    for i,y in enumerate(ys):
        if y<1.0: S[i][(S[i]>0)&(edge<0)]=2
    # the gap between the carved rock and a room's own wall counts as wall
    room=np.zeros_like(S,bool); inner=np.zeros_like(S)
    for m in B.HOL: raster(inner,m,1,ys)
    def mark(x0,z0,x1,z1,y0,y1): room[int((y0-Y0)/R):int((y1-Y0)/R)+1,int((z0-Z0)/R):int((z1-Z0)/R)+1,int((x0-X0)/R):int((x1-X0)/R)+1]=True
    for q,k,h,v,y in ROOMS.values(): mark(q[0]-.7,q[1]-.7,q[2]+.7,q[3]+.7,-.9,h+v+.8)
    cx,cz=W10['c']; mark(cx-9,cz-9,cx+9,cz+9,-.9,4)
    face=edge>1.2
    for i in range(len(ys)): S[i][room[i]&(inner[i]==0)&face]=5; S[i][inner[i]>0]=0
    for mat,m,k in B.PARTS:
        if 'inside' in k: continue
        raster(S,m,MATN.get(mat,3),ys)
    L=json.load(open(f'{H}/../../game/data/lights.json'))
    for z in('gate','east','west','wild'): L['fires']+=getattr(B.zone(z),'FIRES',[])
    json.dump(L,open(f'{OUT}/lights.json','w')); P0=P=(-10.,-7.5,-12.); PR=1.0; n0=n=(204,52,116); reg=os.environ.get('REGION')   # REGION=x0,z0,x1,z1 bakes only that part again
    if reg: a=[float(v) for v in reg.split(',')]; i0,j0=max(0,int(a[0]-P[0])),max(0,int(a[1]-P[2])); i1,j1=min(n[0],int(a[2]-P[0])+1),min(n[2],int(a[3]-P[2])+1); P=(P0[0]+i0,P0[1],P0[2]+j0); n=(i1-i0,n0[1],j1-j0)
    hd=[S.shape[2],S.shape[0],S.shape[1],X0,Y0,Z0,R,*P,PR,*n,len(L['fires']),int(os.environ.get('RAYS','96'))]
    sk=L['sky_energy']; sun=np.array(L['sun']); sun=sun/np.linalg.norm(sun)
    env=[*sun,*(np.array(L['sun_color'])*L['sun_energy']),*(np.array(L['sky_zenith'])*sk),*(np.array(L['sky_horizon'])*sk)]
    fi=[[*f['p'],*(np.array(f['c'])*f['e']),f['r']] for f in L['fires']]
    with open(f'/tmp/b{os.getpid()}.in','wb') as f: f.write(np.array(hd,np.float32).tobytes()+np.array(env,np.float32).tobytes()+np.array(fi,np.float32).tobytes()+S.tobytes())
    if not os.path.exists('/tmp/bake') or os.path.getmtime('/tmp/bake')<os.path.getmtime(f'{H}/bake.cpp'): subprocess.check_call(['g++','-O3','-march=native','-ffast-math','-fopenmp',f'{H}/bake.cpp','-o','/tmp/bake'])
    subprocess.check_call(['/tmp/bake',f'/tmp/b{os.getpid()}.in',f'/tmp/b{os.getpid()}.out']); O=np.fromfile(f'/tmp/b{os.getpid()}.out',np.float32).reshape(n[1],n[2],n[0],7)
    G=6.; A=np.concatenate([np.sqrt(np.clip(O[...,:3],0,None)/G),O[...,3:4]],-1).astype(np.float16); D=np.clip((O[...,4:7]*.5+.5)*255,0,255).astype(np.uint8); D=np.concatenate([D,np.full(D.shape[:-1]+(1,),255,np.uint8)],-1)
    # texture axes: width x, height y, depth z
    A=A.transpose(1,0,2,3); D=D.transpose(1,0,2,3)
    if reg:
        A0=np.fromfile(f'{OUT}/gi_a.bin',np.float16).reshape(n0[2],n0[1],n0[0],4); D0=np.fromfile(f'{OUT}/gi_b.bin',np.uint8).reshape(n0[2],n0[1],n0[0],4); e=2; s_=np.s_[j0+e*(j0>0):j1-e*(j1<n0[2]),:,i0+e*(i0>0):i1-e*(i1<n0[0])]; t_=np.s_[e*(j0>0):(j1-j0)-e*(j1<n0[2]),:,e*(i0>0):(i1-i0)-e*(i1<n0[0])]; A0[s_]=A[t_]; D0[s_]=D[t_]; A,D=A0,D0; P,n=P0,n0
    A.tofile(f'{OUT}/gi_a.tmp'); os.replace(f'{OUT}/gi_a.tmp',f'{OUT}/gi_a.bin'); D.tofile(f'{OUT}/gi_b.tmp'); os.replace(f'{OUT}/gi_b.tmp',f'{OUT}/gi_b.bin')
    if reg: print('part baked'); return
    json.dump(dict(lo=[P[0]-PR/2,P[1]-PR/2,P[2]-PR/2],size=[n[0]*PR,n[1]*PR,n[2]*PR],n=n,gain=G),open(f'{OUT}/gi.json','w'))
    # ground mask: r path, g wet, b steam-wet higher up
    w,h=n[0]*4,n[2]*4; xs=(np.arange(w)+.5)/4+P[0]-PR/2; zs=(np.arange(h)+.5)/4+P[2]-PR/2; X,Z=np.meshgrid(xs,zs)
    def line(pts,wd):
        d=np.full(X.shape,1e9)
        for a,b in zip(pts[:-1],pts[1:]): v=np.subtract(b,a); u=np.clip(((X-a[0])*v[0]+(Z-a[1])*v[1])/(v@v),0,1); d=np.minimum(d,np.hypot(X-a[0]-u*v[0],Z-a[1]-u*v[1]))
        return np.clip(1-(d-wd*.4)/wd,0,1)
    main_=[(205,47),(190,45.5),(176,46.6),(152,46.5),(140,48.5),(121,46.0),(104,48),(88,45.5),(74,43.5),(60,44.5),(44,46),(31,45),(26,45)]
    p=np.maximum.reduce([line(main_,1.7),line([(153,46.5),(151.5,40),(153.6,34.4)],1.0),line([(153,46.5),(151.5,53),(153.6,58.9)],1.0),line([(134,46.5),(134.5,30),(133.5,19)],.8),line([(121,46),(108,41),(102,36.5)],.9),line([(121,46),(131,62),(136.5,76)],.8),line([(74,43.5),(69,34),(66,30.5)],.9),line([(60,44.5),(54,56),(52.4,63.5)],.9),line([(48,45.6),(43.5,34),(42.5,26.5)],.7),line([(152,46),(152.5,30),(163,18),(178,18),(190,44)],1.0),line([(152,47),(152.5,64),(163,75),(178,76),(190,46)],1.0)])
    e=np.sqrt(((X-POOL[0])/POOL[2])**2+((Z-POOL[1])/np.where(Z>POOL[1],POOL[3]*1.4,POOL[3]))**2); wet=np.clip((1.32-e)/.3,0,1); high=np.exp(-((X-67.4)/2.2)**2)*np.clip((27-Z)/4,0,1)*.8
    cv2.imwrite(f'{OUT}/ground_mask.png',(np.stack([high,wet,p],-1)*255).astype(np.uint8))
    np.save('/tmp/S.npy',S); print('gi',A.nbytes/1e6,'MB; mean',O[...,:3].mean())
if __name__=='__main__': main()
