"""Writing, tracks and pictures of the east zone. python3 tools/props/east_pics.py"""
import sys,os,math; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import graffiti as g, numpy as np
from PIL import Image,ImageDraw,ImageFilter
F={os.path.basename(f).split('-')[0].split('.')[0]:i for i,f in enumerate(g.fonts())}
S={}
def T(n,*a,**k): S[n]=g.text(n,*a,**k)
T('east_verse_flame',['R. ','What I owe you sleeps two floors down,','past the cells where the novices pray.','The wasps in there are not in the price.','          M.'],style='chalk',font=F['NothingYouCouldDo'],size=92,k=.22,lean=2)
T('east_nothing',['NOTHING HERE.','we looked twice','with two lanterns'],style='charcoal',font=F['PermanentMarker'],size=88,k=.45)
T('east_camp',['day 3. rain.','day 4. rain. T. ate the good cheese.','day 5. red light in the next room','is only a beetle. it is NOT only a beetle'],style='charcoal',font=F['ReenieBeanie'],size=104,k=.35)
T('east_hermit',['I came here for the quiet.','It is not quiet.','It hums. Under the stone it hums.'],style='scratch',font=F['OvertheRainbow'],size=84,k=.35)
T('east_guest',['came back!  - Lotte','came back - the Miller boys','came back, thank you Coal','two of us came back'],style='chalk',font=F['SwankyandMooMoo'],size=84,k=.4)
from PIL import Image as _I
for n_,k_ in(('east_verse_flame',5),('east_camp',3),('east_hermit',3),('east_guest',3)):                                # thicker strokes
    im=_I.open(f'{g.OUT}/{n_}.png'); r_,g_,b_,a_=im.split(); _I.merge('RGBA',(r_,g_,b_,a_.filter(ImageFilter.MaxFilter(k_)).filter(ImageFilter.GaussianBlur(.8)))).save(f'{g.OUT}/{n_}.png')
def paw(d,x,y,s,a,claw=1,fill=255):
    c,q=math.cos(a),math.sin(a); R=lambda u,v:(x+(u*c-v*q)*s,y+(u*q+v*c)*s)
    def el(u,v,ru,rv): d.polygon([R(u+ru*math.cos(t),v+rv*math.sin(t)) for t in np.linspace(0,6.28,22)],fill=fill)
    el(0,.22,.52,.36); el(0,.02,.34,.2)
    for i,(u,v) in enumerate(((-.52,-.28),(-.20,-.52),(.20,-.52),(.52,-.28))): el(u,v,.15,.19); claw and d.line([R(u*1.12,v-.24),R(u*1.2,v-.42)],fill=fill,width=max(2,int(s*.07)))
def paws(d,r):
    P=[]
    for _ in range(400):
        x,y,s=r.uniform(90,1450),r.uniform(90,820),r.uniform(42,74)
        if all(math.hypot(x-a,y-b)>(s+c)*1.02 for a,b,c in P): P.append((x,y,s)); paw(d,x,y,s,r.normal(0,.28),1,int(r.uniform(120,255)))
        if len(P)>22: break
g.draw('east_paws',paws,(1540,910),'paint',.75,3)
def claws(d,r):
    for i in range(4):
        x=170+i*150+r.normal(0,14); n=26; P=[(x-120*t+20*math.sin(t*3+i),60+t*(780-70*abs(i-1.4))) for t in np.linspace(0,1,n)]
        for a,b,t in zip(P,P[1:],np.linspace(0,1,n)): d.line([a,b],fill=255,width=int(6+34*math.sin(min(1,t*1.15)*math.pi)**.7))
g.draw('east_claws',claws,(760,920),'scratch',.2,4)
def cat(d,r):
    y=1500
    for i in range(9): x=150+(70 if i%2 else -45)+18*math.sin(i*.8); paw(d,x,y,30,r.normal(0,.12),0,int(r.uniform(150,255))); y-=165
g.draw('east_tracks',cat,(300,1600),'chalk',.5,5)
def rings(d,r):
    for i in range(6): x=110+i*165+r.normal(0,8); q=r.uniform(52,70); d.ellipse([x-q,130-q*.98,x+q,130+q*.98],outline=int(r.uniform(140,230)),width=9)
g.draw('east_rings',rings,(1080,260),'chalk',.7,6)
# ---- the signs of the cenotaph: hooks, eyes and strokes that hang from one long line
def signs(d,r,W=2048,H=700,rows=5):
    for j in range(rows):
        y=60+j*(H-80)/rows; d.line([(20,y+r.normal(0,3)),(W-20,y+r.normal(0,3))],fill=210,width=6); x=40
        while x<W-90:
            k=r.integers(0,7); h=(H-80)/rows*.74; w=r.uniform(34,72)
            if k==0: d.line([(x,y),(x,y+h)],fill=255,width=9); d.arc([x-8,y+h*.4,x+w,y+h],-90,150,fill=255,width=8)
            elif k==1: d.ellipse([x,y+h*.25,x+w,y+h*.75],outline=255,width=8); d.ellipse([x+w*.38,y+h*.42,x+w*.62,y+h*.6],fill=255)
            elif k==2: d.line([(x,y),(x+w*.5,y+h),(x+w,y)],fill=255,width=8)
            elif k==3: d.arc([x,y-h*.3,x+w,y+h*.9],10,170,fill=255,width=9); d.line([(x+w/2,y+h*.5),(x+w/2,y+h*1.05)],fill=255,width=7)
            elif k==4: [d.line([(x+i*w*.36,y+h*.15*i),(x+i*w*.36,y+h*(.5+.2*i))],fill=255,width=9) for i in range(3)]
            elif k==5: d.arc([x,y+h*.1,x+w,y+h*.9],40,330,fill=255,width=8)
            else: d.line([(x+w*.5,y),(x+w*.5,y+h*.9)],fill=255,width=8); d.line([(x,y+h*.35),(x+w,y+h*.65)],fill=255,width=8); d.line([(x,y+h*.65),(x+w,y+h*.35)],fill=255,width=8)
            x+=w+r.uniform(14,30)
g.draw('east_verse_signs',signs,(2048,700),'scratch',.25,7)
# ---- shadows of six people that nobody throws
def shades(d,r):
    for i in range(6):
        x=170+i*300+r.normal(0,24); h=r.uniform(610,760); b=880; s=h/760; w=74*s
        d.ellipse([x-46*s,b-h,x+46*s,b-h+112*s],fill=235); d.polygon([(x-30*s,b-h+95*s),(x+30*s,b-h+95*s),(x+w*1.25,b-h+175*s),(x+w*1.05,b-h+430*s),(x+w*.85,b),(x+12,b),(x,b-h+520*s),(x-12,b),(x-w*.85,b),(x-w*1.05,b-h+430*s),(x-w*1.25,b-h+175*s)],fill=235)
        q=r.choice([-1,1]); d.line([(x+q*w*1.1,b-h+190*s),(x+q*w*1.5,b-h+330*s),(x+q*w*(.6 if i%3 else 1.9),b-h+(60 if i%3==0 else 420)*s)],fill=235,width=int(38*s),joint='curve')
def soft(name,fn,size,blur,seed):
    im=Image.new('L',size,0); fn(ImageDraw.Draw(im),np.random.default_rng(seed)); a=np.asarray(im.filter(ImageFilter.GaussianBlur(blur)),np.float32)/255; r=np.random.default_rng(seed); n=sum(np.asarray(Image.fromarray((r.random((size[1]//c+2,size[0]//c+2))*255).astype(np.uint8)).resize(size,Image.BICUBIC),np.float32)/255*k for c,k in((70,.5),(18,.3),(5,.2))); y=np.linspace(0,1,size[1])[:,None]; g.save(name,a*np.clip(.35+1.0*n,0,1)*(1-.45*y**3))
soft('east_shadows',shades,(1850,900),9,9)
# ---- mosaic: laid in rings, half of it gone. sword of the saint inside the binding rope
def mosaic(N=2048,R=2.1):
    r=np.random.default_rng(2); v,u=np.meshgrid(np.linspace(-R,R,N),np.linspace(-R,R,N),indexing='ij'); rad=np.hypot(u,v); an=np.arctan2(v,u); t=.030                       # tesserae of 3 cm
    k=np.floor(rad/t).astype(int); n=np.maximum(6,np.round(2*np.pi*(k+.5)).astype(int)); a=(an+np.pi)/(2*np.pi)*n+(k%2)*.5; j=np.floor(a).astype(int)%n; fr=np.abs((rad/t)%1-.5); fa=np.abs(a%1-.5)
    h=lambda i,s:np.modf(np.sin(i*127.1+s*311.7)*43758.5453)[0]%1; id_=k*1000.+j; rn,rm=h(id_,1.),h(id_,2.); rc=(k+.5)*t; ac=(j+.5-(k%2)*.5)/n*2*np.pi-np.pi; x,y=rc*np.cos(ac),rc*np.sin(ac)
    cr,te,bl,dk,oc=[np.array(c,float)/255 for c in((196,182,150),(146,72,46),(66,104,104),(48,44,42),(176,130,62))]
    c=np.broadcast_to(cr,(N,N,3)).copy()
    def put(m,q): c[m]=q
    w=.105; s1=.095*np.sin(ac*12); L=np.abs(rc-1.62-s1)<.048; M=np.abs(rc-1.62+s1)<.048; band=np.abs(rc-1.62)<.20; put(band,dk); put(L&band,te); put(M&band&~(L&(np.sin(ac*12+1.57)>0)),bl); put(np.abs(np.abs(rc-1.62)-.215)<.018,oc); put(rc>1.90,bl*.9+.05); put(np.abs(rc-1.98)<.02,cr)
    st=np.abs(((ac*8/np.pi)%2)-1); put((rc<1.36)&(rc>1.02)&(st>.5),te*.9+.04); put((rc<1.02)&(rc>.95),bl); put(rc<.95,cr*.98)
    X,Y=x,y; bl_=(np.abs(X)<.085*(1-np.clip((Y-.45)/.40,0,1)*.8))&(Y>-.38)&(Y<.86); put(bl_,bl*.75); put((np.abs(X)<.016)&(Y>-.30)&(Y<.62),cr); put((np.abs(Y+.40)<.055)&(np.abs(X)<.40),oc); put((np.abs(X)<.045)&(Y<-.42)&(Y>-.70),te); put(np.hypot(X,Y+.74)<.075,oc)
    c=c*(.72+.50*rn)[...,None]*(1+.06*(rm-.5))[...,None]; g_=np.clip((np.maximum(fr,fa)-.40)/.05,0,1); c=c*(1-g_[...,None])+np.array([.13,.12,.10])*g_[...,None]
    q=np.random.default_rng(6); nz=sum(np.asarray(Image.fromarray((q.random((N//d+2,N//d+2))*255).astype(np.uint8)).resize((N,N),Image.BICUBIC),float)/255*f for d,f in((420,.55),(150,.30),(50,.15))); lost=nz+.10*(rn-.5)>.545+.16*np.exp(-(rad/1.0)**2); al=np.where(lost,0,1.)*np.clip((R-.03-rad)/.02,0,1)*np.where(rm>.965,0,1)
    from scipy.ndimage import gaussian_filter; al=gaussian_filter(al,1.0); c=c*(.86+.3*(nz-.5))[...,None]; im=np.dstack([np.clip(c,0,1)**1.05,al]); Image.fromarray((im*255).astype(np.uint8)).resize((1536,1536),Image.LANCZOS).save(f'{g.OUT}/east_mosaic_tally.png'); print('east_mosaic_tally')
def field(N=1536,R=2.75):
    """plain floor of the shrine: cream with a net of terracotta, small blue flowers where the lines cross; much is lost"""
    r=np.random.default_rng(4); t=.032; v,u=np.meshgrid(np.linspace(0,2*R,N,endpoint=False),np.linspace(0,2*R,N,endpoint=False),indexing='ij'); j,i=np.floor(v/t).astype(int),np.floor(u/t+(np.floor(v/t).astype(int)%2)*.5).astype(int); m=int(2*R/t)+3; rn,rm=r.random((m,m)),r.random((m,m)); rn,rm=rn[j,i],rm[j,i]; x,y=(i+.5-(j%2)*.5)*t,(j+.5)*t; fr=np.abs((v/t)%1-.5); fa=np.abs((u/t+(j%2)*.5)%1-.5); L=1.375/2
    cr,te,bl,oc=[np.array(c,float)/255 for c in((190,176,144),(140,70,46),(66,100,100),(170,126,62))]; c=np.broadcast_to(cr,(N,N,3)).copy(); a=np.abs(((x+y)/L)%1-.5)*L; b=np.abs(((x-y)/L)%1-.5)*L; e=np.minimum(a,b); c[e<.034]=te; q=np.hypot(((x)/L+.5)%1-.5,((y)/L+.5)%1-.5)*L; c[(q<.075)]=bl; c[q<.03]=oc
    c=c*(.70+.5*rn)[...,None]; g_=np.clip((np.maximum(fr,fa)-.38)/.06,0,1); c=c*(1-g_[...,None])+np.array([.13,.12,.10])*g_[...,None]; q=np.random.default_rng(16); nz=sum(np.asarray(Image.fromarray((q.random((N//d+2,N//d+2))*255).astype(np.uint8)).resize((N,N),Image.BICUBIC),float)/255*f for d,f in((520,.62),(170,.26),(50,.12))); ed=np.minimum(np.minimum(u,2*R-u),np.minimum(v,2*R-v)); lost=nz+.10*(rn-.5)>.50-.12*np.clip(1-ed/.35,0,1)
    from scipy.ndimage import gaussian_filter; al=gaussian_filter(np.where(lost|(rm>.955),0,1.),1.); im=np.dstack([np.clip(c*(.85+.4*(nz-.4))[...,None],0,1),al]); Image.fromarray((im*255).astype(np.uint8)).save(f'{g.OUT}/east_field_tally.png'); print('east_field_tally')
field()
def glow(n,out,col,col2):
    a=np.asarray(Image.open(f'{g.OUT}/{n}.png').split()[3],np.float32)/255; h=np.asarray(Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)),np.float32)/255; im=a[...,None]*np.array(col)+h[...,None]*np.array(col2); Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).save(f'{g.OUT}/{out}.png')
glow('east_verse_flame','east_verse_flame_e',(1,.40,.10),(.30,.05,.0)); glow('east_verse_signs','east_verse_signs_e',(.34,.50,1.),(.03,.05,.20))
mosaic(); print({k:v for k,v in S.items()})
