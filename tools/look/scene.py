"""7.a: the look test. Dark crypt (A) - short corridor - daylight room (B) - a piece of outside.  python3 tools/look/scene.py before
Same rock method, same wall method, same light bake as the real level at that time. x east, z south, y up, metres."""
import sys,os,json,math,subprocess,numpy as np,cv2,scipy.ndimage as ND
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../level'); os.environ.setdefault('MAPS','/home/claude/work/maps')
import build as B
from build import box,cyl,vault,U,M,rubble_cut,blocky,broken_wall,doorway,partition,refine,out,noise3,WOB
from skimage import measure
MODE=sys.argv[1] if len(sys.argv)>1 else 'before'; OUT=f'{H}/../../game/assets/look/{MODE}'; os.makedirs(OUT,exist_ok=True)
X0,X1,Y0,Y1,Z0,Z1=-6.,38.,-2.,22.,-6.,36.; R=.25
SUN=np.array([.50,.52,.69]); SUN/=np.linalg.norm(SUN)
# ---- rooms
A=vault(2,9,0,2.7,1.7,'z',2,9)+box(2.0,0,2.0,9,2.7,9); COR=vault(4.75,6.65,0,1.9,.75,'x',8.8,14.2); RB=box(14,0,1.5,22,4.6,9.5); DOOR=vault(17.2,18.8,0,2.0,.7,'z',9.3,11.9)
HOLE=[rubble_cut(15.6,4.9,3.1,1.25,5),rubble_cut(16.7,4.8,2.6,.9,6)]; SLIT=[M.hull_points([(x+dx,y,z) for z,w in((9.3,.50),(11.6,.17)) for dx in(-w,w) for y in(1.7-(w>.3)*.25,3.3+(w>.3)*.25)]) for x in (15.4,20.6)]
CHIM=[M.hull_points([(15.6+a,y,3.0+b) for a in(-1.0,1.3) for b in(-1.0,.9) for y in(4.4,14)])]
P=[]                                                                                          # (material, solid)
def shell(mat,inner,caps=()): b=inner.bounding_box(); P.append((mat,box(b[0]-1,b[1]-1,b[2]-1,b[3]+1,b[4]+1,b[5]+1)-inner,dict(inside=(b[0]-.5,b[1]-.5,b[2]-.5,b[3]+.5,b[4]+.5,b[5]+.5),caps=caps)))
pil=U([box(x-.32,-.1,z-.32,x+.32,3.0,z+.32)+box(x-.42,-.1,z-.42,x+.42,.35,z+.42)+box(x-.42,2.55,z-.42,x+.42,2.85,z+.42) for x in(3.6,7.4) for z in(3.6,7.4)])
shell('prison',(A+COR-pil),[((14.2,5.7),(1,0))]); shell('gate',(RB+box(13.9,0,4.75,14.3,2.6,6.65)+box(17.2,0,9.4,18.8,2.6,10.3)+U(HOLE)+U(SLIT)),[((13.9,5.7),(1,0)),((18,10.3),(0,1))])
P.append(('dress',doorway(18,11.0,1.6,2.0,.7,1,900),{}))
P.append(('beam',U([box(x-.13,4.18,1.4,x+.13,4.6,9.6) for x in (17.9,19.6,21.2)]+[box(16.1,4.2,4.4,16.36,4.6,9.6)]),{}))
tomb=box(4.4,0,4.6,6.6,.72,6.4)+box(4.2,0,4.4,6.8,.18,6.6)+M.hull_points([(5.5+a*1.28,y,5.5+b*w) for a in(-1,1) for b in(-1,1) for y,w in((.74,1.05),(.94,.95))]).rotate([0,0,0]); P.append(('prison',tomb,{}))
P.append(('ruin',U([broken_wall((24,17),(31,15.5),.7,lambda u:1.9-.22*u+.4*math.sin(u*2.1),51),broken_wall((31,15.5),(32.2,21),.7,lambda u:.7+.35*math.sin(u*1.7),52)]),{}))
FIRES=[dict(id='crypt',p=[5.5,.6,3.1],c=[1.0,.42,.14],e=5.0,r=8.0,flicker=.5)]
CAM=[["1_crypt",5.3,1.65,8.7,-12,-4,74],["2_crypt_door",2.5,1.65,5.6,-90,-4,72],["3_corridor",9.6,1.6,5.7,-90,0,70],["4_room",14.7,1.65,8.0,-62,1,74],["5_room_door",20.6,1.65,2.4,148,0,74],["6_outside",25.0,1.65,27.0,24,7,68],["7_door_out",18.3,1.6,16.6,4,4,66],["9_rope",4.35,1.5,5.0,90,-6,58],["8_close",5.2,1.45,7.7,-8,-20,56]]
def terrain():
    xs,ys,zs=np.arange(X0,X1,R),np.arange(Y0,Y1,R),np.arange(Z0,Z1,R); Y,Z,X=np.meshgrid(ys,zs,xs,indexing='ij')
    def vn(cell,seed,o=3):
        r=np.random.default_rng(seed); v=np.zeros(Y.shape,np.float32); a=1.; s=0
        for k in range(o):
            n=[max(2,int(np.ceil(d*R/cell*2**k))+3) for d in Y.shape]; g=r.uniform(-1,1,n).astype(np.float32); c=np.meshgrid(*[np.arange(d)*R/cell*2**k for d in Y.shape],indexing='ij'); v+=a*ND.map_coordinates(g,c,order=1); s+=a; a*=.5
        return v/s*1.6
    n1,n2,n3=vn(5,1),vn(1.7,2,2),vn(9,3,2); per=5.2; q=Y+1.6*n3; ph=(q/per)%1; band=np.where(ph<.7,ph/.7*.35,.35+(ph-.7)/.3*.65); back=np.maximum((np.floor(q/per)+band)*per/2.4-3.0,0)*np.clip((Y-5.5)/3,0,1)       # beds step back with height
    d=np.maximum.reduce([10.9-Z,X-33.5,Z-33.0]); rock=d-np.maximum(back,0)+n1*1.3*np.clip((Y-3.5)/3,.08,1)+n2*.35; ground=Y-(.10*n3[0:1]+.04*n1[0:1])
    s=np.maximum(rock,-ground); s=np.maximum(s,-(Y-0)) if False else s                         # positive = solid
    m=.5; car=lambda a,b,c,x,y,z:np.maximum.reduce([a-X,X-x,b-Y,Y-y,c-Z,Z-z])
    for bx in [(2-m,-m,2-m,9+m,4.4+m,9+m),(9,-m,4.75-m,14,2.7+m,6.65+m),(14-m,-m,1.5-m,22+m,4.6+m,9.5+m),(17.2-m,-m,9,18.8+m,2.7+m,10.9)]: s=np.minimum(s,car(*bx))
    s=np.minimum(s,car(14.6,4,1.9,16.9,16,3.9)); s=np.minimum(s,car(15.15,1.55,9.4,15.65,3.45,12)); s=np.minimum(s,car(20.35,1.55,9.4,20.85,3.45,12)); s=np.where((Z<11.4)&(Z>-9)&(Y<.0)&(d>-.4)&(s>-.5)&(Y>-.3)&(X>16)&(X<20)&(Z>10.4),np.maximum(s,.05),s)
    s[-2:]=-1; s[:,:2]=-1; s[:,:,:2]=-1; s[:,:,-2:]=-1; s[:,-2:]=-1                          # closed on all sides, so no light gets in
    return -s,xs,ys,zs
def write(groups,name):
    bl=bytearray(); meta=[]
    for mat,(p,n) in groups:
        r=np.hstack([np.round(p,4),np.round(n,2)]); _,i,inv=np.unique(r,axis=0,return_index=True,return_inverse=True); p,n,f=p[i].astype(np.float32),n[i].astype(np.float32),inv.reshape(-1,3).astype(np.uint32)
        meta.append(dict(mat=mat,nv=len(p),ni=int(f.size),o=len(bl),lo=p.min(0).tolist(),hi=p.max(0).tolist(),cx=0,cz=0,lv=0)); bl+=p.tobytes()+n.tobytes()+f.tobytes()
    open(f'{OUT}/{name}.bin','wb').write(bl); json.dump(meta,open(f'{OUT}/{name}.json','w')); print(name,sum(m['ni'] for m in meta)//3,'tris')
def built():
    g={}
    for mat,m,k in P:
        w=WOB.get(mat,0); mm=refine(m,mat) if w>.01 else m
        if w>.01:
            def f(v,w=w): p=np.array([v]); r=np.array([noise3(p,.9)[0],noise3(p+7.7,.9)[0]*.4,noise3(p+3.1,.9)[0]]); return tuple(np.array(v)+r*w*(0 if abs(v[1])<.02 else 1))
            mm=mm.warp(f)
        g.setdefault(mat,[]).append(out(mat,mm,k))
    write([(m,(np.vstack([a for a,_ in l]),np.vstack([b for _,b in l]))) for m,l in g.items()],'built')
def rock(V,xs,ys,zs):
    p,f,n,_=measure.marching_cubes(V,0,gradient_direction='ascent'); gr=np.stack(np.gradient(ND.gaussian_filter(V,.7)),-1); N=np.stack([ND.map_coordinates(gr[...,k],p.T,order=1) for k in range(3)],-1); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    p=(p*R+[Y0,Z0,X0])[:,[2,0,1]]; N=N[:,[2,0,1]]; f=f[:,::-1]; write([('',(p[f].reshape(-1,3),N[f].reshape(-1,3)))],'terrain')
def bake(V,xs,ys,zs,PR=1.0,rays=128,fires=FIRES):
    S=np.where(V<=0,1,0).astype(np.uint8); g=ys<.7; S[g]=np.where((S[g]>0)&(np.meshgrid(zs,xs,indexing='ij')[0][None]>11.3),2,S[g]); K=dict(prison=3,gate=3,ruin=3,dress=3,beam=4,boards=4)
    def ras(m,val):
        r=m.rotate([90,0,0]); b=m.bounding_box()
        for i,y in enumerate(ys):
            if y<b[1]-R*.5 or y>b[4]+R*.5: continue
            q=r.slice(float(y)).to_polygons()
            if q: t=np.zeros(S.shape[1:],np.uint8); cv2.fillPoly(t,[np.round(np.stack([(p[:,0]-X0)/R*16,(-p[:,1]-Z0)/R*16],1)).astype(np.int32) for p in q],1,shift=4); S[i][t>0]=val
    inner=[A+COR-pil,RB+U(HOLE)+U(SLIT),DOOR]; lo=(1.2,-.6,.8); hi=(22.9,5.4,10.9)
    sl=tuple(slice(int((a-o)/R),int((b-o)/R)) for a,b,o in((lo[1],hi[1],Y0),(lo[2],hi[2],Z0),(lo[0],hi[0],X0))); S[sl]=3
    for m in inner+CHIM: ras(m,0)
    for mat,m,k in P:
        if 'inside' not in k: ras(m,K.get(mat,3))
    ras(DOOR,0); L=json.load(open(f'{H}/../../game/data/lights.json')); o=(X0+.5,Y0+.5,Z0+.5); n=[int((X1-X0)/PR),int((Y1-Y0)/PR),int((Z1-Z0)/PR)]
    hd=[S.shape[2],S.shape[0],S.shape[1],X0,Y0,Z0,R,*o,PR,*n,len(fires),rays]; env=[*SUN,*(np.array(L['sun_color'])*L['sun_energy']),*(np.array(L['sky_zenith'])*L['sky_energy']),*(np.array(L['sky_horizon'])*L['sky_energy'])]; fi=[[*f['p'],*(np.array(f['c'])*f['e']),f['r']] for f in fires]
    open('/tmp/lb.in','wb').write(np.array(hd,np.float32).tobytes()+np.array(env,np.float32).tobytes()+np.array(fi,np.float32).tobytes()+S.tobytes()); subprocess.check_call(['g++','-O3','-march=native','-ffast-math','-fopenmp',f'{H}/../level/bake.cpp','-o','/tmp/bake_l']); subprocess.check_call(['/tmp/bake_l','/tmp/lb.in','/tmp/lb.out'])
    O=np.fromfile('/tmp/lb.out',np.float32).reshape(n[1],n[2],n[0],7); G=6.; a=np.concatenate([np.sqrt(np.clip(O[...,:3],0,None)/G),O[...,3:4]],-1).astype(np.float16); D=np.clip((O[...,4:7]*.5+.5)*255,0,255).astype(np.uint8); D=np.concatenate([D,np.full(D.shape[:-1]+(1,),255,np.uint8)],-1); a.transpose(1,0,2,3).tofile(f'{OUT}/gi_a.bin'); D.transpose(1,0,2,3).tofile(f'{OUT}/gi_b.bin')
    json.dump(dict(lo=[o[i]-PR/2 for i in range(3)],size=[n[i]*PR for i in range(3)],n=n,gain=G),open(f'{OUT}/gi.json','w'))
    w,h=n[0]*8,n[2]*8; xx,zz=np.meshgrid((np.arange(w)+.5)/w*n[0]*PR+o[0]-PR/2,(np.arange(h)+.5)/h*n[2]*PR+o[2]-PR/2); pa=np.clip(1.3-np.abs(xx-18-.35*(zz-11)-1.2*np.sin(zz*.35))/1.0,0,1)*(zz>10); cv2.imwrite(f'{OUT}/ground_mask.png',(np.stack([pa*0,pa*0,pa],-1)*255).astype(np.uint8))
    L['sun']=SUN.tolist(); L['fires']=fires; json.dump(L,open(f'{OUT}/lights.json','w')); return S
def scatter():
    q=np.random.default_rng(4); s={}; add=lambda i,x,z,y=0,sc=1,yaw=None,p=0,r=0:s.setdefault(i,[]).append([x,y,z,q.uniform(0,360) if yaw is None else yaw,p,r,sc])
    for i,x,z,sc in [('pine_a',29.5,24.5,.95),('fir_a',30.5,28,1.0),('pine_b',12,26,.9),('fir_b',9.5,18.5,.9),('fir_s',29,19,1.2),('fir_s',11.5,21,1),('fir_a',5,24,1),('pine_a',2,17,.9)]: add(i,x,z,-.05,sc)
    path=lambda x,z:abs(x-18-.35*(z-11)-1.2*math.sin(z*.35))
    for i,n,a,b in [('rock_a',3,.4,.8),('rock_c',3,.4,.8),('rock_e',2,.4,.7),('stone_a',16,.6,1.4),('stone_c',16,.6,1.4),('stone_e',14,.6,1.3),('fern_a',26,.6,1.2),('fern_b',24,.6,1.2),('weed_0',14,.7,1.2),('nettle',12,.8,1.2),('shrub_a',8,.7,1.1),('bush_a',5,.6,1),('branch_a',5,.8,1.2)]:
        for _ in range(n):
            for _ in range(30):
                x,z=q.uniform(3,32),q.uniform(12.2,32)
                if path(x,z)>(2.4 if i[:3]=='roc' else 1.6 if i[:3]!='sto' else .9) and not(i[:3] in('fer','net','roc') and q.random()<.6 and 15<z<30): break
            add(i,x,z,-.04,q.uniform(a,b))
    json.dump(s,open(f'{OUT}/scatter.json','w')); g=[]
    for _ in range(9500):
        x,z=q.uniform(1,33),q.uniform(11.8,32.5); d=path(x,z)
        if q.random()<np.clip((d-1.0)/1.4,0,1): g.append([x,0,z,q.uniform(.6,1.25),np.clip(.5+.35*math.sin(x*.5)+.35*math.cos(z*.43+x*.2)+q.uniform(-.15,.15),0,1),q.uniform(0,6.28)])
    np.array(g,np.float32).tofile(f'{OUT}/grass.bin')
if __name__=='__main__': V,xs,ys,zs=terrain(); rock(V,xs,ys,zs); built(); bake(V,xs,ys,zs); scatter(); json.dump(CAM,open(f'{H}/cams.json','w'))
