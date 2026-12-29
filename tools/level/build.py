"""Everything built by hands: gatehouse, wall, ruins, rooms, stairs, floors. True solids (manifold3d), so sight, light and collision agree.
Output: built.bin/json (meshes by material) and solid.npy for the light bake."""
import numpy as np,json,os,sys,math
from manifold3d import Manifold as M,CrossSection as CS,Mesh
sys.path.insert(0,os.path.dirname(__file__)); from layout import *
OUT=os.path.join(os.path.dirname(__file__),'../../game/assets/level'); rng=np.random.default_rng(11)
def box(x0,y0,z0,x1,y1,z1): return M.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def cyl(x,z,r,y0,y1,n=24): return M.cylinder(y1-y0,r,r,n).rotate([-90,0,0]).translate([x,y0,z])
def rotY(m,a,x,z): return m.translate([-x,0,-z]).rotate([0,a,0]).translate([x,0,z])
def prism(poly,axis,a,b):
    """polygon in (u,y), pushed along x or z from a to b"""
    p=np.array(poly,float); m=CS([p]).extrude(b-a)                                          # u,y,then along z
    if axis=='z': return m.translate([0,0,a])
    return m.rotate([0,90,0]).scale([1,1,-1]).translate([a,0,0])
def vault(u0,u1,y0,wall,rise,axis,a,b,n=10):
    P=[(u0,y0),(u1,y0),(u1,y0+wall)]
    if rise>.01: P+=[((u0+u1)/2+(u1-u0)/2*math.cos(t),y0+wall+rise*math.sin(t)) for t in np.linspace(0,math.pi,n)[1:-1]]
    P+=[(u0,y0+wall)]; return prism(P,axis,a,b)
def U(l): return M.batch_boolean(l,__import__('manifold3d').OpType.Add)
def rubble_cut(x,y,z,r,seed):
    """a rough lump, used to bite pieces out of walls"""
    q=np.random.default_rng(seed); pts=q.normal(size=(26,3)); pts/=np.linalg.norm(pts,axis=1,keepdims=True); pts*=r*q.uniform(.75,1.15,(26,1)); return M.hull_points(pts+[x,y,z])
PARTS=[]      # (material, manifold, cast)
def add(mat,m,**k): PARTS.append((mat,m,k))
SOL=[]        # extra solids for the light bake
# ------------------------------------------------------------------ gatehouse
g=GATE; T=1.8; x0,x1,z0,z1=g['x0'],g['x1'],g['z0'],g['z1']; ix0,ix1=x0+T,x1-T; F2=g['floor2']; RF=g['roof']
def gatehouse():
    outer=box(x0,-1.5,z0,x1,RF+1.25,z1)
    # battered foot: the base is wider, as real gatehouses are
    foot=M.hull_points([(a+dx*sx,y,b+dx*sz) for a,sx in((x0,-1),(x1,1)) for b,sz in((z0,-1),(z1,1)) for y,dx in((-1.5,.75),(1.3,0.02))])
    solid=outer+foot; cut=[]
    H1=3.75                                                                                 # ground floor height below the beams
    rooms=dict(G3=(ix0,25.8,161.6,33),Gsh=(161.9,25.8,164.1,33.3),G4=(164.4,25.8,ix1,33),Gn=(ix0,33.3,ix1,35.5),G2=(ix0,35.8,ix1,41.7),
               G5=(ix0,51.3,ix1,57.5),Gs=(ix0,57.8,ix1,60.0),G7=(ix0,60.3,159.7,62.7),Gst=(ix0,63.0,161.7,67.2),G6=(162.0,60.3,ix1,67.2),Gst2=(160.0,60.0,161.7,63.1))
    for r in rooms.values(): cut.append(box(r[0],0,r[1],r[2],F2-.32,r[3]))
    # doors, 1.3 x 2.35 m
    D=lambda x,z,ax,w=1.3,h=2.35,t=1.1: box(x-(t if ax=='x' else w/2),0,z-(w/2 if ax=='x' else t),x+(t if ax=='x' else w/2),h,z+(w/2 if ax=='x' else t))
    cut+=[D(161.75,30.6,'x',t=.3),D(166.8,33.15,'z',t=.3),D(162.8,35.65,'z',t=.3),D(162.8,57.65,'z',t=.3),D(166.0,60.15,'z',t=.3),D(159.85,61.5,'x',t=.3)]
    for z in (34.4,58.9): cut.append(vault(z-.85,z+.85,0,2.1,.6,'x',x0-1.2,ix0+.1))          # the two openings to the canyon
    cut.append(box(165.6,.0,25.0,166.9,2.0,25.9))                                             # the hidden shelf behind G4
    # the passage: 6 m wide, a pointed barrel vault, narrower arches at both ends
    cut.append(vault(43.5,49.5,0,2.5,1.25,'x',x0+1.5,x1-1.5)); cut.append(vault(44.25,48.75,0,2.7,.95,'x',x0-1.5,x1+1.5))
    for x in (158.0,162.75,167.5):                                                            # slits from the guard rooms into the passage
        for za,zb in ((41.6,43.6),(51.4,49.4)): cut.append(M.hull_points([(x+dx,y,z) for z,w in((za,.62),(zb,.07)) for dx in(-w,w) for y in(.95-(w>.1)*.25,2.05+(w>.1)*.2)]))
    # upper floor
    for r in ((ix0,25.8,ix1,34.2),(ix0,34.5,ix1,41.7),(ix0,43.5,ix1,49.5),(ix0,51.3,ix1,58.3),(ix0,58.6,ix1,67.2)): cut.append(box(r[0],F2,r[1],r[2],RF-.35,r[3]))
    cut+=[box(165.0,F2,34.1,166.3,F2+2.3,34.6),box(163.6,F2,41.5,164.9,F2+2.3,43.6),box(160.7,F2,49.4,162,F2+2.3,51.4),box(157.7,F2,58.2,159,F2+2.3,58.7)]
    for z in (27.7,32.2,36.9,40.4,52.6,56.4,60.7,65.4):                                       # loopholes, wide inside, a hand wide outside
        for a,b in ((ix0+.1,x0-.1),(ix1-.1,x1+.1)): cut.append(M.hull_points([(x,F2+y,z+dz) for x,w in((a,.62),(b,.075)) for dz in(-w,w) for y in(.9-(w>.1)*.35,2.15+(w>.1)*.25)]))
    for x in (158.2,162.75,167.3):
        for z in (45.4,47.6): cut.append(box(x-.32,F2-1.6,z-.32,x+.32,F2+.1,z+.32))           # murder holes
    cut.append(cyl(159.0,65.0,1.25,F2-1,F2+.5,20)); cut.append(box(162.3,F2-1,26.0,163.5,F2+.5,27.2))   # stair well, ladder hatch
    solid=solid-U(cut)
    # parapet: walk behind it, then crenels
    par=box(x0-.3,RF+.02,z0-.3,x1+.3,RF+2.0,z1+.3)-box(x0+.55,RF-1,z0+.55,x1-.55,RF+3,z1-.55); cr=[]
    for i,z in enumerate(np.arange(z0+1.2,z1-.5,2.35)): cr+=[box(x0-2,RF+1.05,z-.42,x1+2,RF+3,z+.42)]
    for x in np.arange(x0+1.6,x1-1,2.35): cr.append(box(x-.42,RF+1.05,z0-2,x+.42,RF+3,z1+2))
    string=box(x0-.18,RF-.5,z0-.18,x1+.18,RF-.22,z1+.18)-box(x0+.5,RF-3,z0+.5,x1-.5,RF+3,z1-.5)
    solid=solid-box(x0+.55,RF,z0+.55,x1-.55,RF+3,z1-.55)
    solid=solid+(par-U(cr))+string
    bites=[rubble_cut(x0+rng.choice([-.1,.3]),RF+1.7,z,rng.uniform(.7,1.3),i) for i,z in enumerate((27,31.5,40.2,52.3,63.5))]+[rubble_cut(x1,RF+1.6,z,rng.uniform(.7,1.7),20+i) for i,z in enumerate((25.5,37,38.2,50.8,57.6,66.4))]+[rubble_cut(164+i*2.2,RF+1.8,z1,1.0,40+i) for i in range(2)]
    for z in (34.4,58.9): bites.append(rubble_cut(x0-.1,2.6,z+.9,.55,int(z)))
    bites+=[rubble_cut(x1+.2,2.7,44.1,.8,71),rubble_cut(x1+.1,1.2,48.9,.6,72),rubble_cut(x0-.1,3.2,48.6,.7,73)]
    return solid-U(bites)
GH=gatehouse()
roofhole=[rubble_cut(158.6,RF-.1,56.2,1.5,5),rubble_cut(159.6,RF-.1,55.0,1.1,6)]; floorhole=[rubble_cut(159.6,F2-.1,54.6,.85,8)]
ROOF_OPEN=[box(160.0,RF-2,34.7,161.6,RF+2,36.2),box(163.6,RF-2,56.6,165.2,RF+2,58.1)]
slab_r=box(ix0-.2,RF-.38,z0+.6,ix1+.2,RF+.01,z1-.6)-U(roofhole+ROOF_OPEN)
GH=GH-U(roofhole+ROOF_OPEN); add('gate',GH)
# timber floor of the upper level as boards, except over the stone passage
boards=[]
for za,zb in ((25.8,41.7),(51.3,67.2)):
    z=za
    while z<zb-.05:
        w=min(rng.uniform(.2,.3),zb-z); a=ix0-.05+rng.uniform(0,.1); boards.append(box(a,F2-.05+rng.uniform(-.008,.008),z,ix1+.05,F2+rng.uniform(-.006,.012),z+w-.012)); z+=w
beams=[box(ix0-.1,F2-.32,z-.13,ix1+.1,F2-.05,z+.13) for z in list(np.arange(26.4,41.6,1.25))+list(np.arange(51.9,67,1.25))]
wells=U([cyl(159.0,65.0,1.22,F2-1,F2+.5,20),box(162.32,F2-1,26.02,163.48,F2+.5,27.18)])
GH_low=box(ix0,F2-.33,25.8,ix1,F2-.001,41.7)+box(ix0,F2-.33,51.3,ix1,F2-.001,67.2)
PARTS[-1]=('gate',GH-(GH_low-U([box(161.6,0,25.8,161.9,9,33.3),box(164.1,0,25.8,164.4,9,33.3)])),{})
rotten=floorhole+[rubble_cut(158.3,F2-.1,55.8,.45,9),rubble_cut(161.0,F2,53.4,.35,10)]
add('boards',U(boards)-U(rotten)-wells); add('beam',U(beams)-U([floorhole[0]])-wells)
rb=[box(ix0-.1,RF-.62,z-.14,ix1+.1,RF-.36,z+.14) for z in list(np.arange(26.4,41.6,1.25))+list(np.arange(43.9,49.4,1.25))+list(np.arange(51.9,67,1.25))]; add('beam',U(rb)-U(roofhole+ROOF_OPEN))
def roof_stair(xa,xb,z,mat='boards'):
    """steep wooden stair from the upper floor to a roof hatch"""
    n=13; S_=[]; h=RF-F2
    for i in range(n): x=xa+(xb-xa)*(i+.5)/n; y=F2+h*(i+1)/n; S_.append(box(x-.17,y-.06,z-.6,x+.17,y,z+.6))
    d=.10; 
    for zz in (z-.66,z+.6): S_.append(M.hull_points([(x,y+dy,zz+dz) for x,y in((xa,F2),(xb,RF)) for dy in(-.22,.06) for dz in(0,.06)]))
    return U(S_)
add('boards',roof_stair(164.6,161.5,35.45)); add('boards',roof_stair(160.6,163.7,57.35))
def spiral(x,z,r,y0,y1,step=.19,per=.42,a0=0,core=.17,mat='prison',landing=False):
    n=int(round((y1-y0)/step)); s=(y1-y0)/n; S_=[cyl(x,z,core,y0-.2,y1,14)]
    for i in range(n):
        a=a0+i*per; P=[(0,0)]+[(r*math.cos(t),r*math.sin(t)) for t in np.linspace(a,a+per*1.18,5)]
        S_.append(CS([np.array(P)]).extrude(s*2.0).rotate([-90,0,0]).scale([1,1,-1]).translate([x,y0+(i+1)*s-2.0*s,z]))
    return U(S_)
add('prison',spiral(159.0,65.0,1.2,0,F2,a0=2.6))
# ------------------------------------------------------------------ curtain wall and breaches
c_=CURTAIN
for a,b,br in ((*c_['n'],c_['breach_n']),(*c_['s'],c_['breach_s'])):
    aa,bb=a-(8 if a<20 else 0),b+(8 if b>75 else 0); w=box(c_['x0'],-1.5,aa,c_['x1'],c_['h'],bb)-box(c_['x0']+1.0,c_['h']-1.3,aa-1,c_['x1']-1.0,c_['h']+3,bb+1)
    w=w-U([box(c_['x0']-1,c_['h']-.75,z-.42,c_['x1']+1,c_['h']+2,z+.42) for z in np.arange(aa+1,bb,2.3)]); m=(br[0]+br[1])/2; h=(br[1]-br[0])/2
    bites=[]
    for i in range(64):                                                                       # a ragged V, steps of broken courses
        y=rng.uniform(-.2,8.2); s=rng.choice([-1,1]); half=h*(.62+.075*y); bites.append(rubble_cut(rng.uniform(c_['x0']-.3,c_['x1']+.3),y,m+s*half+rng.uniform(-.35,.35),rng.uniform(.6,1.15),100+i+int(a*7)))
    core=M.hull_points([(x,y,m+s*h*k) for x in(c_['x0']-1,c_['x1']+1) for y,k in((-.25,.62),(9.5,1.25)) for s in(-1,1)]); add('gate',w-core-U(bites))
# ------------------------------------------------------------------ rooms in the rock: the inside surface of the hollow
def hollow(names,extra=(),parts=()):
    v=[]
    for n in names:
        (a,b,c,d),kind,h,r,y=ROOMS[n]; lx,lz=c-a,d-b; e=.004
        v.append(vault(b-e,d+e,y,h,r,'x',a-e,c+e) if lx>=lz else vault(a-e,c+e,y,h,r,'z',b-e,d+e))
    m=U(v+list(extra)); 
    if parts: m=m-U(list(parts))
    return m
def partition(x,z,ax,w=1.25,h=2.3,half=3.2,t=.24,H=9,shape='flat'):
    """a wall across an opening, with a doorway in it"""
    p=box(x-t,-1,z-half,x+t,H,z+half) if ax=='x' else box(x-half,-1,z-t,x+half,H,z+t); d=vault(-w/2,w/2,-.01,h-(.45 if shape=='arch' else 0),.45 if shape=='arch' else 0,'x' if ax=='x' else 'z',-1,1)
    return p-(d.translate([x,0,z]))
def shell(mat,inner,caps=()):
    b=inner.bounding_box(); o=box(b[0]-1,b[1]-1,b[2]-1,b[3]+1,b[4]+1,b[5]+1)-inner; PARTS.append((mat,o,dict(inside=(b[0]-.5,b[1]-.5,b[2]-.5,b[3]+.5,b[4]+.5,b[5]+.5),caps=caps)))
    return inner
HOL=[]
# hall of the dungeon: ribs, a shaft in the floor
ribs=[]
for z in (39.0,42.9,47.1,51.0): pass
hall=hollow(['W18','W18c'],[cyl(12,45,1.62,-7.5,.1,36),vault(43.5,46.5,0,3.2,1.3,'x',26.5,27.6)],[box(17.7,-1,39,18.3,12,43.1),box(17.7,-1,46.9,18.3,12,51),box(17.7,3.7,38,18.3,12,52)])
pil=[]
for x in (7.6,16.4):
    for z in (40.6,49.4): pil.append(M.hull_points([(x+a*w,y,z+b*w) for a in(-1,1) for b in(-1,1) for y,w in((-.2,.62),(.5,.62),(.62,.48),(4.2,.48))])+M.hull_points([(x+a*w,y,z+b*w) for a in(-1,1) for b in(-1,1) for y,w in((4.19,.48),(4.6,.7),(4.9,.7))])+box(x-.45,4.8,z-.45,x+.45,9.5,z+.45))
rib=[vault(42.0,48.0,-.5,3.9,1.1,'x',x-.28,x+.28)-vault(42.42,47.58,-.6,3.5,.95,'x',x-.5,x+.5) for x in (20.5,24.0)]
shell('prison',hall-U(pil)-U(rib),[((27.6,45),(1,0))]); HOL.append(hall)
kerb=cyl(12,45,1.95,-.3,.42,36)-cyl(12,45,1.62,-1,1,36)-box(12.9,-1,44.0,15,1,46.0); add('prison',kerb); add('prison',spiral(12,45,1.6,-7.4,-.02,step=.21,per=-.36,a0=.35,core=.22))
E23=hollow(['E2','E2e','E3','E5l','E2b','E4c','E4','E5c','E5'],[vault(132.75,134.25,0,2.1,.6,'z',17.5,18.7)],[partition(133.4,9,'z',half=6),partition(133.5,15,'z',w=1.9,h=2.6,half=1.6),partition(138,10.5,'x',w=1.7,h=2.3,half=1.7),partition(145.5,6,'z',w=1.7,h=2.3,half=1.7),partition(126,7.5,'x',w=1.7,h=2.3,half=1.7),partition(129,7.5,'x',w=1.8,h=2.4,half=1.7)]); shell('cut',E23,[((133.5,18.7),(0,1))]); HOL.append(E23)
E1012=hollow(['E10','E10e','E11c','E11','E12c','E12'],[vault(135.75,137.25,0,2.0,.55,'z',77.1,79)],[partition(136.5,81,'z',w=1.8,h=2.5,half=1.7),partition(132,85.5,'x',w=1.6,h=2.3,half=1.7),partition(129,85.5,'x',w=1.6,h=2.3,half=1.7),partition(141,85.5,'x',w=1.6,h=2.3,half=1.7),partition(144,85.5,'x',w=1.6,h=2.3,half=1.7)]); shell('cut',E1012,[((136.5,77.1),(0,1))]); HOL.append(E1012)
cx,cz=W10['c']; _p,_q=W10_IN; _l=math.hypot(_p[0]-_q[0],_p[1]-_q[1]); W10_INX=((_p[0]+(_p[0]-_q[0])/_l*2.2,_p[1]+(_p[1]-_q[1])/_l*2.2),_q)   # reaches well into the room
_p,_q=W10_OUT; _l=math.hypot(_p[0]-_q[0],_p[1]-_q[1]); W10_OUTX=((_p[0]+(_p[0]-_q[0])/_l*1.6,_p[1]+(_p[1]-_q[1])/_l*1.6),_q)
def along(p,q,w,h,over=1.6):
    L=math.hypot(q[0]-p[0],q[1]-p[1])/2+over; mx,mz=(p[0]+q[0])/2,(p[1]+q[1])/2; return rotY(box(mx-L,0,mz-w/2,mx+L,h,mz+w/2),-math.degrees(math.atan2(q[1]-p[1],q[0]-p[0])),mx,mz)
w10=rotY(box(cx-W10['hw'],0,cz-W10['hl'],cx+W10['hw'],W10['h'],cz+W10['hl']),-45,cx,cz)+along(*W10_INX,2.6,2.7,1.9)+along(*W10_OUTX,2.6,2.7,2.2)
names=[n for n in ROOMS if n[0]=='W' and n not in('W18','W18c')]
base=hollow(names,[w10],[partition(45,7.5,'x',half=1.6,H=4),partition(54,7.5,'x',half=1.6,H=4),partition(54,13.5,'x',half=1.6,H=4),partition(51,16.5,'x',half=1.6,H=4),partition(30,4.5,'x',half=1.6,H=4),partition(22.5,12,'z',half=1.6,H=4),partition(15,22.5,'x',half=1.6,H=4),partition(7.5,18,'z',half=1.6,H=4,w=1.1,h=2.1),box(51.0-.2,-1,15,51.2,4,15.0)])
wd=lambda p,q,o:((q[0]+(q[0]-p[0])/math.hypot(q[0]-p[0],q[1]-p[1])*o,q[1]+(q[1]-p[1])/math.hypot(q[0]-p[0],q[1]-p[1])*o),((q[0]-p[0])/math.hypot(q[0]-p[0],q[1]-p[1]),(q[1]-p[1])/math.hypot(q[0]-p[0],q[1]-p[1])))
shell('base',base,[wd(*W10_IN,1.9),wd(*W10_OUT,2.2)]); HOL.append(base)
pitb=box(6.0,-6,20.5,9.0,.2,23.5); PIT=box(5.2,-6.8,19.7,9.8,-.01,24.3)-pitb
for i,(m,o,k) in enumerate(PARTS):
    if m=='base': PARTS[i]=(m,o-pitb,k)
add('base',PIT)
# timber supports of the young base: posts and lintels, bark on
sup=[]
for (a,b,c,d) in [ROOMS[n][0] for n in ('W11','W12','W13','W14','W15','W16','W17')]:
    h=ROOMS['W11'][2]
    for z in np.arange(b+1.5,d,3.0):
        if any(math.hypot(px-q[0],z-q[1])<1.7 for q in DOORS for px in(a,c)): continue
        sup+=[cyl(a+.22,z,.13,0,h,9),cyl(c-.22,z,.13,0,h,9),box(a,h-.24,z-.13,c,h-.0,z+.13)]
add('beam',U(sup))
# ------------------------------------------------------------------ broken masonry: whole stones are missing, course by course
def broken_wall(a,b,t,height,seed,y0=-.6,course=.34):
    """wall from a to b; height(u) in metres says how much still stands. Returns stones joined to one solid, lying along +x from a"""
    q=np.random.default_rng(seed); L=math.hypot(b[0]-a[0],b[1]-a[1]); st=[]; y=y0; k=0
    while y<8:
        u=-.0 if k%2 else -.33; any_=False; run=None
        while u<L-.02:
            w=q.uniform(.5,.85); e=min(u+w,L); s=max(u,0); top=height((s+e)/2)+q.uniform(-.22,.22); on=y+course*.6<top and e-s>.06
            if on:
                any_=True; edge=height((s+e)/2)-y<.7
                if edge: st.append(box(s+.012,y,-t/2+q.uniform(-.05,.05),e-.012,y+course-(.0 if y+course*1.6<top else q.uniform(0,.06)),t/2+q.uniform(-.05,.05)))
                elif run and abs(run[1]-s)<.03: run[1]=e
                else:
                    if run: st.append(box(run[0],y,-t/2,run[1],y+course,t/2))
                    run=[s,e]
            u+=w
        if run: st.append(box(run[0],y,-t/2,run[1],y+course,t/2))
        if not any_ and y>0: break
        y+=course; k+=1
    m=U(st); return m.rotate([0,-math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])),0]).translate([a[0],0,a[1]])
def ruin2(x,z,w,d,seed,hmax,ang=0,t=.75):
    q=np.random.default_rng(seed); C=[(x-w/2,z-d/2),(x+w/2,z-d/2),(x+w/2,z+d/2),(x-w/2,z+d/2)]; P=2*(w+d); ph=q.uniform(0,6.28,4); W=[]; run=0
    def H(p):   # height along the whole outline, so corners agree
        v=.50+.34*math.sin(p/P*2*math.pi*2+ph[0])+.22*math.sin(p/P*2*math.pi*5+ph[1])+.13*math.sin(p/P*2*math.pi*11+ph[2]); return max(.0,min(1.,v))*hmax-.12
    for i in range(4):
        a,b=C[i],C[(i+1)%4]; l=math.hypot(b[0]-a[0],b[1]-a[1]); W.append(broken_wall(a,b,t,lambda u,r=run:H(r+u),seed*10+i)); run+=l
    m=U(W); return rotY(m,ang,x,z) if ang else m
def blocky(cuts,b0,b1,size=(.74,.40,.74)):
    """turn smooth bites into missing whole stones: every stone whose middle lies in a bite is taken out"""
    from scipy.spatial import ConvexHull
    eq=[ConvexHull(np.array(m.to_mesh().vert_properties[:,:3])).equations for m in cuts]; o=[]; q=np.random.default_rng(9)
    for k,y in enumerate(np.arange(b0[1],b1[1],size[1])):
        off=(k%2)*size[0]/2; X=np.arange(b0[0]-off,b1[0],size[0]); Z=np.arange(b0[2]-off,b1[2],size[2]); gx,gz=np.meshgrid(X,Z,indexing='ij'); C=np.stack([gx.ravel()+size[0]/2,np.full(gx.size,y+size[1]/2),gz.ravel()+size[2]/2],1)+q.uniform(-.08,.08,(gx.size,3)); hit=np.zeros(len(C),bool)
        for e in eq: hit|=(C@e[:,:3].T+e[:,3]<0).all(1)
        H=hit.reshape(gx.shape)
        for j in range(len(Z)):                                                               # join neighbours to long boxes
            i=0
            while i<len(X):
                if not H[i,j]: i+=1; continue
                i0=i
                while i<len(X) and H[i,j]: i+=1
                o.append(box(X[i0]-.004,y-.004,Z[j]-.004,X[i-1]+size[0]+.004,y+size[1]+.004,Z[j]+size[2]+.004))
    return U(o)
# ------------------------------------------------------------------ ruins in the meadow
def ruin(x,z,w,d,seed,hmax,ang=0,mat='gate',floor=False,t=.75):
    q=np.random.default_rng(seed); b=box(x-w/2,-.8,z-d/2,x+w/2,hmax,z+d/2)-box(x-w/2+t,-2,z-d/2+t,x+w/2-t,hmax+1,z+d/2-t); cu=[]
    for s in range(30):
        u=q.uniform(0,2*(w+d)); 
        if u<w: p=(x-w/2+u,z-d/2)
        elif u<w+d: p=(x+w/2,z-d/2+u-w)
        elif u<2*w+d: p=(x+w/2-(u-w-d),z+d/2)
        else: p=(x-w/2,z+d/2-(u-2*w-d))
        lo=q.uniform(-.1,hmax*.95); r=q.uniform(.9,2.0); cu.append(M.hull_points([(p[0]+a*r*k,y,p[1]+b*r*k) for a in(-1,1) for b in(-1,1) for y,k in((lo,q.uniform(.5,.8)),(hmax+2,q.uniform(1.1,1.7)))])); cu.append(rubble_cut(p[0],lo,p[1],r*.7,seed*50+s))
    m=b-U(cu); return rotY(m,ang,x,z) if ang else m
add('ruin',ruin2(127.4,34.3,14.4,14.0,3,2.6)); add('ruin',ruin2(127.5,64.6,14.4,14.0,4,3.4)); add('ruin',ruin2(105.0,62.6,11.4,9.2,5,2.2)); add('ruin',ruin2(52.1,51.5,7.2,7.2,6,1.9,45))
# shrine of St. Ras: north wall and corners stand, broken arches carry a last piece of roof
sx,sz,sw,sd=102.0,29.9,17.6,11.6; H=5.2; t=.8
wall=box(sx-sw/2,-.8,sz-sd/2,sx+sw/2,H,sz+sd/2)-box(sx-sw/2+t,-2,sz-sd/2+t,sx+sw/2-t,H+1,sz+sd/2-t)
for i in range(4): xx=sx-sw/2+2.6+i*4.15; wall=wall-vault(xx-1.15,xx+1.15,.0 if i in(1,2) else 1.0,2.6,1.15,'z',sz+sd/2-2,sz+sd/2+1)
for i in range(3): zz=sz-sd/2+2.2+i*3.6; wall=wall-vault(zz-1,zz+1,1.1,1.7,1.0,'x',sx-sw/2-1,sx-sw/2+2)-vault(zz-1,zz+1,1.1,1.7,1.0,'x',sx+sw/2-2,sx+sw/2+1)
for xx in (sx-6,sx+6): wall=wall-vault(xx-.55,xx+.55,1.8,1.2,.55,'z',sz-sd/2-1,sz-sd/2+2)
niche=vault(sx-1.5,sx+1.5,0,3.1,1.5,'z',sz-sd/2+.35,sz-sd/2+2); wall=wall-niche
fall=[M.hull_points([(sx+a,y,sz+b) for y in(.9,8) for a in(3.2+(5-y)*.45,sw) for b in(-1.5+(5-y)*.35,sd)]),M.hull_points([(sx-a,y,sz+b) for a in(5.4,sw) for b in(1.0,sd) for y in(1.4,8)])]+[rubble_cut(sx+3+i*1.0,1.2+i%3*1.3,sz+sd/2-.3,1.0,300+i) for i in range(6)]+[rubble_cut(sx+sw/2-.3,1.6+i%2,sz-2+i*1.2,1.0,320+i) for i in range(5)]+[rubble_cut(sx-sw/2+i*1.7,H+.1,sz-sd/2+.4,.7,340+i) for i in range(10)]
BB=((sx-sw/2-.4,-.8,sz-sd/2-.4),(sx+sw/2+.4,H+2.8,sz+sd/2+.4)); wall=wall-blocky(fall,*BB)
arch=[]
for xx in (sx-3.0,sx+1.9):
    a=vault(sz-sd/2+.4,sz+sd/2-.4,0,2.7,2.35,'x',xx-.34,xx+.34)-vault(sz-sd/2+1.15,sz+sd/2-1.15,-1,3.4,2.0,'x',xx-1,xx+1); arch.append(a)
arch[1]=arch[1]-box(sx,-2,sz+.8,sx+4,9,sz+9)-blocky([rubble_cut(sx+1.9,4.7,sz+1,1.1,360)],*BB)
roof=(vault(sz-sd/2+.2,sz+sd/2-.2,0,3.2,2.6,'x',sx-5.6,sx+.4)-vault(sz-sd/2+.5,sz+sd/2-.5,-1,4.0,2.25,'x',sx-6,sx+1)-box(sx-9,-2,sz-sd/2,sx+9,3.3,sz+sd/2))-blocky([rubble_cut(sx-4.6+i*1.1,5.3-(i%2)*.8,sz+.6+(i%3)*1.2,1.0,380+i) for i in range(5)]+[rubble_cut(sx+.4,5,sz-1+i*1.2,.9,400+i) for i in range(4)]+[box(sx-9,2,sz+2.2,sx+9,9,sz+9)],*BB)
add('shrine',wall+U(arch)+roof); add('mosaic',box(sx-sw/2+.4,-.5,sz-sd/2+.4,sx+sw/2-.4,.05,sz+sd/2-.4)); add('shrine',box(sx-1.35,-.2,sz-sd/2+.6,sx+1.35,.42,sz-sd/2+2.9)+box(sx-1.7,-.2,sz-sd/2+.5,sx+1.7,.2,sz-sd/2+3.3))
# ------------------------------------------------------------------ portals in the cliff
def portal(x,z,ax,w,h,r,depth,out,mat,big=1.0):
    """dressed stone front around an opening. out = +1/-1 direction towards the canyon"""
    if ax=='x': f=box(min(x-depth*out,x+.5*out),-1,z-w/2-big,max(x-depth*out,x+.5*out),h+r+big*1.05,z+w/2+big)-vault(z-w/2,z+w/2,0,h,r,'x',x-9,x+9)
    else: f=box(x-w/2-big,-1,min(z-depth*out,z+.5*out),x+w/2+big,h+r+big*1.05,max(z-depth*out,z+.5*out))-vault(x-w/2,x+w/2,0,h,r,'z',z-9,z+9)
    return f
P=portal(27,45,'x',3.0,3.2,1.3,1.6,1,'prison',2.5)
P=P+box(26.6,4.9,43.2,27.75,6.35,46.8)+box(26.4,6.35,42.7,27.95,6.7,47.3)-box(27.62,5.08,43.4,27.8,6.17,46.6)  # the plaque
for s in (-1,1): P=P+M.hull_points([(27+a,y,45+s*b) for a in(-1,.95) for b in(1.75,2.75) for y in(-1,3.9)])+box(26,3.9,45+min(s*1.65,s*2.85),28.1,4.25,45+max(s*1.65,s*2.85))
P=P-U([rubble_cut(28.0,3.2,42.4,.5,500),rubble_cut(27.9,6.6,47.2,.5,501),rubble_cut(28.1,.6,47.7,.42,502)]); add('prison',P)
def doorway(x,z,w,h,r,out,seed):
    """a door of dressed stones let into the cliff: long and short jamb stones, a ring of wedge stones, a worn drip course"""
    q=np.random.default_rng(seed); S_=[]; back=1.6; j=lambda k=.035:q.uniform(-k,k); y=-.6; i=0
    def stone(u0,u1,y0,y1,f): a,b=sorted((z-back*out,z+(f+j())*out)); S_.append(box(x+u0,y0,a,x+u1,y1,b))
    while y<h-.02:
        c=min(q.uniform(.34,.46),h-y) if y>=0 else .6
        for s in(-1,1):
            l=(.92 if (i+(s>0))%2 else .52)+j(.05); u=sorted((s*(w/2),s*(w/2+l))); stone(u[0],u[1],y+.006,y+c-.006,.22)
        y+=c; i+=1
    n=9; R0=w/2; 
    for k in range(n):                                                                      # wedges
        t0,t1=math.pi*k/n,math.pi*(k+1)/n; key=k==n//2; R1=.62+(.16 if key else j(.03)); f=.30 if key else .24
        P_=[(x+R*math.cos(t)*(1 if R<=0 else 1),h+(r/R0 if R else 1)*0+Rr*math.sin(t)) for t in(t0+.008,t1-.008) for R,Rr in((R0,r),(R0+R1,r+R1))]
        a,b=sorted((z-back*out,z+(f+j(.02))*out)); S_.append(M.hull_points([(u,v,zz) for u,v in P_ for zz in(a,b)]))
    for s in(-1,1):                                                                         # stones that fill the shoulders
        for y0,y1,l in((h,h+.40,1.45),(h+.40,h+.80,1.30),(h+.80,h+1.18,1.12)):
            u=sorted((s*(w/2+.30),s*(w/2+l+j(.06)))); stone(u[0],u[1],y0+.006,y1-.006,.16)
    yy=h+r+.80; stone(-w/2-1.05,w/2+.95,yy,yy+.24,.36); stone(-w/2-.75,w/2+.35,yy+.24,yy+.62,.14)
    a,b=sorted((z-back*out,z+.10*out)); S_.append(box(x-w/2-1.0,-.6,a,x+w/2+1.0,h+r+.7,b))   # rubble core behind the stones, so no gap shows air
    a,b=sorted((z-1.5*out,z+1.35*out)); m=U(S_)-vault(x-w/2,x+w/2,0,h,r,'z',z-9,z+9)+box(x-w/2-.5,-.6,a,x+w/2+.5,-.005,b)+box(x-w/2-.35,-.6,z+.2*out if out>0 else z-1.0,x+w/2+.35,.03,z+1.0 if out>0 else z-.2); return m-U([rubble_cut(x+w/2+.9,yy+.3,z+.4*out,.42,seed+1),rubble_cut(x-w/2-.95,h+.55,z+.4*out,.30,seed+2),rubble_cut(x+w/2+.75,.25,z+.42*out,.26,seed+3)])
add('dress',doorway(133.5,18.4,1.5,2.1,.6,1,700)); add('dress',doorway(136.5,77.4,1.5,2.0,.55,-1,710))
for n,s in ((0,1),):                                                                          # steps down from the arch into the hall
    pass
for x in (28.6,): add('prison',box(27.4,-.5,43.0,30.6,.03,47.0))
# throne, cenotaph, table: simple masonry pieces belong to the shell
th=box(3.5,-.1,21.6,5.1,.35,23.4)+box(3.7,.3,21.85,4.9,.95,23.15)+box(3.55,.3,21.8,3.95,2.6,23.2)+box(3.7,.9,21.8,4.9,1.3,22.1)+box(3.7,.9,22.9,4.9,1.3,23.2)+M.hull_points([(3.55,2.6,21.8),(3.95,2.6,21.8),(3.55,2.6,23.2),(3.95,2.6,23.2),(3.6,3.05,22.5),(3.9,3.05,22.5)]); add('base',th-rubble_cut(4.0,2.7,23.1,.35,600))
ex,ez=148.6,87.0; octa=lambda r,y0,y1:cyl(ex,ez,r,y0,y1,8); add('black',octa(1.55,-.1,.16)+octa(1.3,.1,.62)+octa(1.4,.6,.72)+(M.sphere(1.08,40).scale([1,.8,1]).translate([ex,.7,ez])-box(ex-3,-3,ez-3,ex+3,.5,ez+3)))
tb=box(5.0,.72,7.6,9.6,1.0,10.6)+U([box(5.2+a*3.6,0,7.9+b*1.8,5.8+a*3.6,.75,8.5+b*1.8) for a in(0,1) for b in(0,1)]); add('base',tb)
# ------------------------------------------------------------------ what the zone files add by hand
def zone(z):
    import importlib.util; f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'zones',z+'.py')
    if not os.path.exists(f): return type('none',(),{})
    q=importlib.util.spec_from_file_location('zone_'+z,f); m=importlib.util.module_from_spec(q); q.loader.exec_module(m); return m
class Kit: box=staticmethod(box); cyl=staticmethod(cyl); vault=staticmethod(vault); U=staticmethod(U); M=M; rotY=staticmethod(rotY); prism=staticmethod(prism); rubble_cut=staticmethod(rubble_cut); portal=staticmethod(portal); add=staticmethod(add)
for _z in ('gate','east','west','wild'):
    _m=zone(_z)
    if hasattr(_m,'solids'): _m.solids(Kit)
    if hasattr(_m,'cut'):                                                                      # cut(mat, manifold) -> manifold: bite pieces out of what stands there
        for _i,(_a,_b,_k) in enumerate(PARTS): PARTS[_i]=(_a,_m.cut(_a,_b,_k),_k)
# ------------------------------------------------------------------ export
def noise3(p,s): 
    q=p*s; return np.sin(q[:,0]*1.7+np.sin(q[:,2]*1.3)*1.1)*np.cos(q[:,1]*1.9+q[:,2]*.7)+.5*np.sin(q[:,2]*3.1+q[:,0]*2.3+q[:,1]*2.9)
WOB=dict()   # solids stay true: the mason lays stones on them
SINK=dict(gate=.030,ruin=.030,prison=.030,cut=.028,dress=.025,base=.030,shrine=.020,beam=.010,boards=.010,black=.012)   # seen surface sits behind the stones
def out(mat,m,k):
    me=m.to_mesh(); V=np.array(me.vert_properties[:,:3],np.float64); F=np.array(me.tri_verts)
    e=V[F]; n=np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]); a=np.linalg.norm(n,axis=1); ok=a>1e-9; F=F[ok]; n=n[ok]/a[ok][:,None]; c=e[ok].mean(1)
    if 'inside' in k: b=k['inside']; s=((c>np.array(b[:3]))&(c<np.array(b[3:]))).all(1); F=F[s]; n=n[s]; c=c[s]
    for (px,pz),(dx,dz) in k.get('caps',()):
        hit=(abs((c[:,0]-px)*dx+(c[:,2]-pz)*dz)<.12)&(abs(n[:,0]*dx+n[:,2]*dz)>.9)&(np.hypot(c[:,0]-px,c[:,2]-pz)<2.4); print('cap',mat,round(px,1),round(pz,1),int(hit.sum())); F=F[~hit]; n=n[~hit]; c=c[~hit]
    P=V[F].reshape(-1,3); N=np.repeat(n,3,0)
    # soft normals where faces meet at a small angle (vaults, rubble), hard edges elsewhere
    key=np.round(P,4); u,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); order=np.argsort(inv); 
    A=np.repeat(np.linalg.norm(np.cross(P[1::3]-P[0::3],P[2::3]-P[0::3]),axis=1),3); S=N.copy(); st=np.searchsorted(inv[order],np.arange(len(u)+1))
    for i in range(len(u)):
        g_=order[st[i]:st[i+1]]
        if len(g_)<2: continue
        d=N[g_]@N[g_].T>.80; S[g_]=(d*A[g_][None])@N[g_]
    S/=np.linalg.norm(S,axis=1,keepdims=True)+1e-12
    return P,S
def sink(P,d):
    """push the seen surface back by d; corners stay closed"""
    if d<=0: return P
    t=P.reshape(-1,3,3); n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; n=np.repeat(n,3,0); _,inv=np.unique(np.round(P,4),axis=0,return_inverse=True); inv=inv.ravel(); o=np.argsort(inv,kind='stable'); st=np.searchsorted(inv[o],np.arange(inv.max()+2)); Q=P.copy()
    for i in range(inv.max()+1):
        g=o[st[i]:st[i+1]]; u=np.unique(np.round(n[g],2),axis=0); A=u@u.T+1e-3*np.eye(len(u)); s=u.T@np.linalg.solve(A,np.full(len(u),-d)); l=np.linalg.norm(s); Q[g]+=s*min(1,2.2*d/max(l,1e-9))
    return Q
def blockers():
    """the plain gatehouse and curtain walls: the engine uses them to skip what they hide. Only closed shapes, no rubble."""
    bl=bytearray(); V=[]; F=[]; n=0
    for m in [GH,box(ix0,F2-.04,25.8,ix1,F2-.01,41.7)-wells-U(rotten),box(ix0,F2-.04,51.3,ix1,F2-.01,67.2)-wells-U(rotten)]+[m for mat,m,k in PARTS[1:] if mat=='gate' and 'inside' not in k]:
        me=m.to_mesh(); v=np.array(me.vert_properties[:,:3],np.float32); V.append(v); F.append(np.array(me.tri_verts)+n); n+=len(v)
    V=np.vstack(V); F=np.vstack(F).astype(np.uint32); open(f'{OUT}/blocker_built.bin','wb').write(np.array([len(V),F.size],np.uint32).tobytes()+V.astype(np.float32).tobytes()+F.tobytes()); print('blocker_built tris',len(F))
def refine(m,mat): return m.refine_to_length(.9 if mat in('gate','prison','cut','base','ruin','shrine','dress') else 3) 
def main():
    blockers()
    bl=bytearray(); meta=[]; tot=0
    groups={}
    for mat,m,k in PARTS:
        if m.is_empty(): print('EMPTY',mat); continue
        w=WOB.get(mat,0); mm=refine(m,mat) if w>.01 else m
        if w>.01:
            def f(v,w=w):
                p=np.array([v]); r=np.array([noise3(p,.9)[0],noise3(p+7.7,.9)[0]*.4,noise3(p+3.1,.9)[0]]); return tuple(np.array(v)+r*w*(0 if abs(v[1])<.02 and mat!='ruin' else 1))
            mm=mm.warp(f)
        P,N=out(mat,mm,k); P=sink(P,SINK.get(mat,0)); groups.setdefault(mat,[]).append((P,N))
    for mat,l in groups.items():
        P=np.vstack([a for a,_ in l]); N=np.vstack([b for _,b in l]); c=P.reshape(-1,3,3).mean(1); cell=(np.floor(c[:,0]/24)*1000+np.floor(c[:,2]/24)).astype(int)
        for q in np.unique(cell):
            s=np.repeat(cell==q,3); p=P[s].astype(np.float32); n=N[s].astype(np.float32); r=np.hstack([np.round(p,4),np.round(n,2)]); _,i,inv=np.unique(r,axis=0,return_index=True,return_inverse=True); p,n=p[i],n[i]; f=inv.reshape(-1,3).astype(np.uint32)
            meta.append(dict(mat=mat,nv=len(p),ni=int(f.size),o=len(bl),lo=p.min(0).tolist(),hi=p.max(0).tolist())); bl+=p.tobytes()+n.tobytes()+f.tobytes(); tot+=len(f)
    open(f'{OUT}/built.tmp','wb').write(bl); os.replace(f'{OUT}/built.tmp',f'{OUT}/built.bin'); json.dump(meta,open(f'{OUT}/built.json','w')); print('built pieces',len(meta),'tris',tot,{m:sum(len(a)//3 for a,_ in l) for m,l in groups.items()})
if __name__=='__main__': main()
