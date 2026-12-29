"""Pictures of the west canyon: goblin paintings of cave W8, tracks in the mud, the helmet cut into the bark. -> game/assets/decals/wild_*.png"""
import sys,os,math; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,f'{H}/..')
import numpy as np, graffiti as g
from PIL import Image,ImageDraw,ImageFilter
pi=math.pi
def limb(d,p,w,r):                                                   # a finger's stroke: thick, uneven
    p=[(a+r.normal(0,1.5),b+r.normal(0,1.5)) for a,b in p]
    for a,b in zip(p[:-1],p[1:]):
        n=max(2,int(math.hypot(b[0]-a[0],b[1]-a[1])/3))
        for i in range(n+1): t=i/n; q=w*r.uniform(.42,.56); x,y=a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t; d.ellipse([x-q,y-q,x+q,y+q],fill=255)
def gob(d,r,x,y,s,pose=0,tool=None,flip=1):
    """goblin: big head with two ears, thin body, bent legs. y = feet"""
    f=lambda a,b:(x+a*s*flip,y-b*s); limb(d,[f(0,.62),f(.02,.36)],.15*s,r); d.ellipse([*f(-.17,.99),*f(.17,.68)] if flip>0 else [f(.17,0)[0],f(0,.99)[1],f(-.17,0)[0],f(0,.68)[1]],fill=255)
    for q in(-1,1): d.polygon([f(.10*q,.90),f(.38*q,.98+.04*r.random()),f(.13*q,.76)],fill=255)
    legs=[[(.0,.36),(-.16,.20),(-.12,0)],[(.02,.36),(.18,.22),(.20,0)]] if pose!=1 else [[(0,.36),(-.22,.24),(-.34,.06)],[(.02,.36),(.20,.26),(.12,.02)]]
    for l in legs: limb(d,[f(*q) for q in l],.065*s,r)
    arms={0:[[(0,.60),(-.20,.46),(-.16,.30)],[(0,.60),(.22,.56),(.34,.66)]],1:[[(0,.60),(-.24,.62),(-.34,.80)],[(0,.6),(.24,.62),(.36,.80)]],2:[[(0,.60),(.18,.50),(.33,.46)],[(0,.58),(.16,.44),(.32,.42)]],3:[[(0,.6),(-.14,.42),(-.10,.24)],[(0,.6),(.14,.42),(.12,.24)]]}[pose]
    for l in arms: limb(d,[f(*q) for q in l],.055*s,r)
    if tool=='spear': limb(d,[f(.34,.05),f(.34,1.25)],.032*s,r); d.polygon([f(.27,1.22),f(.34,1.42),f(.41,1.22)],fill=255)
    if tool=='pot': d.pieslice([min(f(.30,0)[0],f(.56,0)[0]),f(0,.60)[1],max(f(.30,0)[0],f(.56,0)[0]),f(0,.36)[1]],0,180,fill=255)
def hand(d,r,x,y,s,a=0,inv=False):
    R=lambda u,v:(x+s*(u*math.cos(a)-v*math.sin(a)),y+s*(u*math.sin(a)+v*math.cos(a))); c=R(0,.1); d.ellipse([c[0]-.30*s,c[1]-.33*s,c[0]+.30*s,c[1]+.33*s],fill=255)
    for u0,u1,l in((-.20,-.30,-.78),(0,0,-.92),(.18,.27,-.80),(.24,.56,-.22)): limb(d,[R(u0,-.05),R(u1,l)],.15*s,r)
def hunt(d,r):
    for i,(x,s,p,t) in enumerate(((120,150,0,'spear'),(270,165,0,'spear'),(400,140,1,None))): gob(d,r,x,560+r.uniform(-14,14),s,p,t)
    # a deer, long lines
    x,y=760,430; limb(d,[(x-120,y),(x-40,y-14),(x+70,y+4)],62,r); limb(d,[(x+70,y-10),(x+130,y-90)],30,r); limb(d,[(x+128,y-92),(x+176,y-80)],26,r)
    for a in(-104,-78,48,72): limb(d,[(x+a,y+20),(x+a+r.uniform(-8,8),y+80),(x+a+r.uniform(-20,14),y+140)],12,r)
    for q in(0,1): limb(d,[(x+128,y-104),(x+116+q*26,y-160),(x+100+q*50,y-206)],8,r); limb(d,[(x+116+q*26,y-160),(x+92+q*68,y-176)],7,r)
    limb(d,[(x-40,y-10),(x-90,y-120)],6,r)
def arch_black(d,r):
    # the gate in the cliff, and under it something that fills the whole width of the rock
    cx=512; d.rectangle([cx-82,150,cx+82,330],fill=255); d.pieslice([cx-82,68,cx+82,232],180,360,fill=255); d.rectangle([cx-52,166,cx+52,334],fill=0); d.pieslice([cx-52,100,cx+52,226],180,360,fill=0)
    limb(d,[(70,338),(300,330),(430,336)],10,r); limb(d,[(594,336),(760,330),(960,340)],10,r)
    y0=590; t=np.linspace(0,2*pi,70); q=[(cx+395*math.cos(a)*(1+.05*math.sin(5*a)),y0+118*math.sin(a)*(1+.10*math.sin(7*a+1))) for a in t]; d.polygon(q,fill=255)
    for k in range(15): a=pi*(.04+.92*k/14); x,y=cx+390*math.cos(a),y0+112*math.sin(a); limb(d,[(x,y),(x+34*math.cos(a)+r.normal(0,12),y+46+r.uniform(0,20)),(x+60*math.cos(a)+r.normal(0,22),y+88)],15,r)
    for x,y,s in((cx-210,y0-22,30),(cx-96,y0+24,20),(cx+18,y0-30,40),(cx+130,y0+18,24),(cx+236,y0-14,32),(cx-290,y0+28,15),(cx+310,y0+34,14)): d.ellipse([x-s,y-s*.62,x+s,y+s*.62],fill=0); d.ellipse([x-s*.32,y-s*.32,x+s*.32,y+s*.32],fill=255)
def arch_red(d,r):
    for i,x in enumerate((150,235,318,398)): gob(d,r,x,330,112-4*i,3)
    for i,x in enumerate((640,752,870)): gob(d,r,x,330,98,3,flip=-1)
    for x in(150,235,318,398,640,752,870): p=[(x,232)]; tx=512+(x-512)*.55; [p.append((x+(tx-x)*k/5+r.normal(0,7),350+(500-350)*k/5)) for k in range(6)]; limb(d,p[1:],6,r)
    for k in range(9): limb(d,[(512+r.normal(0,16),350+k*14),(512+r.normal(0,16),362+k*14)],7,r)
def dance(d,r):
    for k in range(9): a=2*pi*k/9; x,y=512+330*math.cos(a),420+190*math.sin(a); gob(d,r,x,y+50,120,1 if k%2 else 0,flip=1 if k%2 else -1)
    for k in range(7): limb(d,[(512+r.normal(0,9),480),(512+(k-3)*22,430),(512+(k-3)*15+r.normal(0,8),360-26*(3-abs(k-3)))],12,r)
def hands(d,r):
    for k in range(9): hand(d,r,110+k%5*190+r.normal(0,26),190+k//5*260+r.normal(0,36),r.uniform(74,98),r.normal(0,.28))
def hoof(d,r):                                                       # a deer walks from below to above; 100 px = 10 cm
    for k in range(8):
        y=950-k*120+r.normal(0,8); x=256+(46 if k%2 else -46)+r.normal(0,8); s=24
        for q in(-1,1): d.polygon([(x+q*3,y-s*1.25),(x+q*s*.62,y-s*.3),(x+q*s*.66,y+s*.62),(x+q*s*.36,y+s*.95),(x+q*4,y+s*.7)],fill=255)
def paw(d,r):
    for k in range(7):
        y=930-k*140+r.normal(0,8); x=256+(40 if k%2 else -40)+r.normal(0,8); s=36; d.ellipse([x-s*.62,y-s*.35,x+s*.62,y+s*.62],fill=255)
        for a in(-1.05,-.38,.38,1.05): u,v=x+s*.98*math.sin(a),y-s*.98*math.cos(a)+4; d.ellipse([u-s*.24,v-s*.33,u+s*.24,v+s*.33],fill=255)
def helm():
    """the bark was cut away in an oval; the wood under it has gone grey, and the tree has grown a lip around it"""
    W,Hh=640,900; r=np.random.default_rng(3); Y,X=np.mgrid[0:Hh,0:W].astype(float); u,v=(X-W/2)/(W/2),(Y-Hh/2)/(Hh/2); n=lambda f,s:g_noise(W,Hh,f,s); e=np.hypot(u*1.12,v*1.04)+.07*(n(5,1)-.5)+.04*(n(17,2)-.5); body=np.clip((.93-e)/.03,0,1); lip=np.exp(-((e-.86)/.055)**2)
    im=Image.new('L',(W,Hh),0); d=ImageDraw.Draw(im); q=lambda *p:[(a*W,b*Hh) for a,b in p]; L=lambda *p,w=11:limb(d,q(*p),w,r)
    L((.30,.47),(.30,.33),(.36,.23),(.50,.17),(.64,.23),(.70,.33),(.70,.47),w=17); L((.27,.40),(.50,.375),(.73,.40),w=13); L((.27,.435),(.50,.41),(.73,.435),w=9); L((.50,.17),(.50,.40),w=8); L((.47,.41),(.475,.53),(.525,.53),(.53,.41),w=10)
    for x in(.40,.60): d.ellipse([x*W-20,.455*Hh-11,x*W+20,.455*Hh+11],fill=255)
    L((.31,.47),(.36,.58),(.50,.63),(.64,.58),(.69,.47),w=9); L((.42,.575),(.50,.565),(.58,.575),w=9); L((.36,.60),(.24,.67),(.17,.80),w=15); L((.64,.60),(.76,.67),(.83,.80),w=15); L((.38,.66),(.50,.72),(.62,.66),w=8); L((.86,.18),(.85,.80),w=10); L((.83,.20),(.86,.10),(.89,.20),w=9)
    for k in range(5): L((.36+k*.06,.78),(.355+k*.06,.85),w=6)
    c=np.asarray(im.filter(ImageFilter.GaussianBlur(2.2)),float)/255; grain=n(3,5)*.4+g_grain(W,Hh,r)*.6; wood=np.stack([.47+.12*grain,.41+.11*grain,.33+.10*grain],-1)*(1-.35*np.clip((e-.55)/.35,0,1))[...,None]; col=wood*(1-.80*c)[...,None]; col=col*(1-lip)[...,None]+np.array([.17,.14,.105])*(.7+.5*n(23,7))[...,None]*lip[...,None]
    h=ndb(-c*1.0+lip*1.3+.10*grain,1.6); gy,gx=np.gradient(h); N=np.stack([-gx*3.2,-gy*3.2,np.ones_like(gx)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); 
    Image.fromarray((np.dstack([np.clip(col,0,1),body])*255).astype(np.uint8)).save(f'{g.OUT}/wild_helm.png'); Image.fromarray(np.dstack([((N*[1,-1,1])*.5+.5)*255,body*255]).astype(np.uint8)).save(f'{g.OUT}/wild_helm_nor.png'); print('helm')
def g_noise(w,h,f,s): r=np.random.default_rng(s); return np.asarray(Image.fromarray((r.random((f+2,f+2))*255).astype(np.uint8)).resize((w,h),Image.BICUBIC),float)/255
def g_grain(w,h,r): return np.asarray(Image.fromarray((r.random((9,w//5))*255).astype(np.uint8)).resize((w,h),Image.BICUBIC),float)/255
def ndb(a,s): from scipy.ndimage import gaussian_filter; return gaussian_filter(a,s)
g.draw('wild_hunt',hunt,(1024,680),'charcoal',.52,5); g.draw('wild_arch_k',arch_black,(1024,820),'paint',.50,8); g.draw('wild_arch_r',arch_red,(1024,820),'charcoal',.52,9); g.draw('wild_dance',dance,(1024,768),'charcoal',.52,11); g.draw('wild_hands',hands,(1024,600),'charcoal',.52,12); g.draw('wild_hoof',hoof,(512,1024),'charcoal',.35,3); g.draw('wild_paw',paw,(512,1024),'charcoal',.35,4); helm()
