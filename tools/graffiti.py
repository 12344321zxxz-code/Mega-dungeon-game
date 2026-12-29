"""Writing and drawing on stone, as see-through pictures for Zone.scrawl(). White on nothing; colour is given in the game.
from tools: import graffiti as g; g.text('name',['line one','line two'],style='chalk',font=3); g.draw('name',lambda d,rng: ...); python3 tools/graffiti.py lists the fonts."""
import os,sys,glob,urllib.request as U
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
H=os.path.dirname(os.path.abspath(__file__)); OUT=f'{H}/../game/assets/decals'; FD='/home/claude/work/fonts'
# free fonts (Open Font License) that look like many hands
F=['permanentmarker/PermanentMarker-Regular.ttf','rocksalt/RockSalt-Regular.ttf','reeniebeanie/ReenieBeanie.ttf','covere/x','nothingyoucoulddo/NothingYouCouldDo.ttf','overtherainbow/OvertheRainbow.ttf','swankyandmoomoo/SwankyandMooMoo.ttf','unifrakturcook/UnifrakturCook-Bold.ttf','uncialantiqua/UncialAntiqua-Regular.ttf','metamorphous/Metamorphous-Regular.ttf','jimnightshade/JimNightshade-Regular.ttf','newrocker/NewRocker-Regular.ttf','caesardressing/CaesarDressing-Regular.ttf','notosansrunic/NotoSansRunic-Regular.ttf']
def fonts():
    os.makedirs(FD,exist_ok=True)
    for f in F:
        n=f'{FD}/{os.path.basename(f)}'
        if os.path.exists(n) or f.endswith('/x'): continue
        for lic in('ofl','apache'):
            try: open(n,'wb').write(U.urlopen(f'https://raw.githubusercontent.com/google/fonts/main/{lic}/{f}',timeout=30).read()); break
            except Exception: os.path.exists(n) and os.remove(n)
    return sorted(glob.glob(f'{FD}/*.ttf'))
def wear(a,seed,style,k=.5):
    """broken by the grain of the stone. style: chalk (dry, dusty), paint (thick, runs), charcoal, scratch (thin, cut in)"""
    r=np.random.default_rng(seed); h,w=a.shape; n=np.zeros((h,w),np.float32)
    for c,g in((6,1.),(22,.8),(90,.9)): t=Image.fromarray((r.random((h//c+2,w//c+2))*255).astype(np.uint8)).resize((w,h),Image.BICUBIC); n+=g*(np.asarray(t,np.float32)/255-.5)
    fine=r.random((h,w)).astype(np.float32)-.5
    if style=='paint':
        a=a.copy()
        for _ in range(int(w/50)):                                                              # runs
            x=r.integers(0,w); ys=np.where(a[:,x]>.6)[0]
            if len(ys): y=ys.max(); l=int(r.uniform(.04,.18)*h); q=max(1,int(w/500)); a[y:min(h,y+l),max(0,x-q):x+q]=np.maximum(a[y:min(h,y+l),max(0,x-q):x+q],.85)
        return a*np.clip(1.25-k*1.3*np.clip(n+.25,0,1)*2,0,1)
    g={'chalk':1.6,'charcoal':1.2,'scratch':.8}[style]; return a*np.clip(1.05-k*2.0*np.clip(n+.15,0,1)-g*.35*np.clip(fine+.1,0,1),0,1)
def save(name,a): os.makedirs(OUT,exist_ok=True); h,w=a.shape; im=np.full((h,w,4),255,np.uint8); im[...,3]=(np.clip(a,0,1)*255).astype(np.uint8); Image.fromarray(im).save(f'{OUT}/{name}.png'); print(name,w,h)
def text(name,lines,style='chalk',font=0,size=90,seed=None,k=.5,lean=5,align=0,strike=False):
    """returns picture size; keep the same ratio for w and h in the game (100 px of letter height = about 12 cm)"""
    seed=seed if seed is not None else abs(hash(name))%9999; r=np.random.default_rng(seed); fs=fonts(); f=ImageFont.truetype(fs[font%len(fs)],size); rows=[]
    for l in lines:
        w=int(f.getlength(l))+size; im=Image.new('L',(w,int(size*1.9)),0); d=ImageDraw.Draw(im); x=size*.4
        for c in l: d.text((x,size*.35+r.normal(0,size*.035)),c,font=f,fill=255); x+=f.getlength(c)*r.uniform(.96,1.05)
        if strike: d.line([(size*.3,size*.95),(x,size*.8)],fill=255,width=size//12)
        rows.append(im.rotate(r.normal(0,lean*.25),resample=Image.BICUBIC,expand=False))
    W=max(i.width for i in rows)+size; Hh=int(size*1.25*len(rows)+size); im=Image.new('L',(W,Hh),0)
    for i,q in enumerate(rows): im.paste(Image.fromarray(np.maximum(np.asarray(q),np.asarray(im.crop((x0:=int(align*(W-q.width)+r.uniform(0,size*.4)),y0:=int(i*size*1.25),x0+q.width,y0+q.height))))),(x0,y0))
    a=np.asarray(im.rotate(r.normal(0,lean*.3),resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(.8)),np.float32)/255; save(name,wear(a,seed,style,k)); return W,Hh
def draw(name,fn,size=(1024,768),style='chalk',k=.5,seed=1):
    """fn(d,rng): paint with ImageDraw on black, white = colour"""
    im=Image.new('L',size,0); fn(ImageDraw.Draw(im),np.random.default_rng(seed)); save(name,wear(np.asarray(im.filter(ImageFilter.GaussianBlur(1.)),np.float32)/255,seed,style,k)); return size
if __name__=='__main__':
    for i,f in enumerate(fonts()): print(i,os.path.basename(f))
