"""All writing on the gatehouse (zone gate). python3 tools/graffiti_gate.py -> game/assets/decals/gate_*.png"""
import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, graffiti as g
from PIL import Image,ImageDraw,ImageFont
_w=g.wear
def wear(a,seed,style,k=.5):
    """strokes must survive ten metres of distance: thicker first, then worn"""
    n={'chalk':9,'charcoal':11,'scratch':7,'paint':7}[style]; im=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).filter(__import__('PIL.ImageFilter',fromlist=['x']).MaxFilter(n)); return _w(np.asarray(im,np.float32)/255,seed,style,k*.62)
g.wear=wear
fs=[os.path.basename(f) for f in g.fonts()]; F=lambda k:next(i for i,f in enumerate(fs) if k.lower() in f.lower())
marker,rock,reenie,cover,rain,swanky,fraktur,uncial,meta,jim,rocker,caesar,runic=[F(k) for k in('PermanentM','RockSalt','Reenie','NothingYou','OvertheR','Swanky','Unifraktur','Uncial','Metamorph','JimNight','NewRocker','Caesar','Runic')]
t=lambda n,l,st,f,s,seed,**k:g.text('gate_'+n,l,st,f,s,seed,**k)
t('hope',['LEAVE HOPE?','NO. LEAVE A NAME.'],'paint',uncial,110,3,k=.62)
t('gold',['dig past the caves that breathe','gold there, hangs low like apples'],'chalk',rain,80,4,k=.45)
t('six',['EMPTY.','We cleaned it, all six of us.'],'paint',rocker,96,5,k=.42)
t('horse',['and who ate my horse then?'],'charcoal',reenie,96,6,k=.25)
t('small',['NEVER TRUST THE SMALL SCALY ONES','they sold us for a ham'],'charcoal',marker,72,7,k=.35)
t('wine',['green slime HATES wine','bring the cheap one'],'chalk',swanky,84,8,k=.40)
t('well',['the well in the cave gives 1 wish','throw gold.  MORE gold.'],'chalk',cover,84,9,k=.5)
t('brother',['I saw my brother walking below,','a day after we buried him.','I go down to ask.'],'scratch',jim,96,10,k=.35)
t('apes',['NO MORE APES'],'paint',marker,120,11,k=.35)
t('dice',['the dice down there are honest','the hands are not'],'chalk',reenie,100,12,k=.35)
t('ruby',['a ruby like my fist!','the snake was faster'],'chalk',rock,60,13,k=.45)
t('rooms',['far down the rooms move at night.','my map is right. the hill is wrong.'],'charcoal',cover,76,14,k=.3)
t('lamp',['north door in the cliff:','put out your lamp. THEN read.'],'chalk',meta,72,15,k=.35)
t('bear',['the BEAR is a friend','feed her, do not hug her'],'paint',caesar,84,16,k=.45)
t('dwarf',['ᛒᚨᛞ ᛗᛟᚱᛏᚨᚱ','ᛊᚺᚨᛗᛖ ᛟᚾ ᚤᛟᚢ'],'scratch',runic,120,17,k=.2,lean=1)
t('crew',['WALL IS WASHED.','PLEASE NOT WRITE.   work crew 3'],'chalk',swanky,58,18,k=.25,lean=1)
t('not',['why not'],'charcoal',marker,90,19,k=.3)
t('went',['THEY WENT DOWN'],'paint',uncial,120,20,k=.4,lean=1)
N=[['Odrun Vale','Tam the Lesser','Bexa','Korl Two-Bells','Issa and her dog','the tall one','Marrec','Wyn Ashdown','Pell','Pell the other'],['Hobb Tarrow','Senna Quill','Old Druce','Ivo Marsh','a cook, no name','Jorra','Thessaly Pike','Grum','Nan Oxley','Fenn'],['Aldo Reeve','Sister Maud','Rook','Rook\'s mother','Harl of the ferry','Ebba','Cuddy Lowe','Vash','my Lenn','ME, IF I AM LATE']]
for i,(c,f,st) in enumerate(((N[0],cover,'chalk'),(N[1],rain,'chalk'),(N[2],reenie,'chalk'))): t(f'names{i}',c,st,f,56,30+i,k=.30,lean=1)
def tally(cols,rows,last,arrow):
    def f(d,r):
        W,H=1024,1400
        for j in range(rows):
            for i in range(cols):
                if j==rows-1 and i>=last: break
                x=60+i*(W-120)/max(cols,8)+r.normal(0,2); y=250+j*(H-300)/max(rows,14)+r.normal(0,3); h=52
                for k in range(4): d.line([(x+k*13+r.normal(0,2),y+r.normal(0,4)),(x+k*13+r.normal(0,2),y+h+r.normal(0,4))],fill=int(r.uniform(170,255)),width=5)
                d.line([(x-9,y+h*.8+r.normal(0,4)),(x+50,y+h*.15+r.normal(0,4))],fill=230,width=5)
        c=W/2; s=arrow; d.line([(c-170*s,120),(c+150*s,120)],fill=255,width=16); d.line([(c+150*s,120),(c+70*s,60)],fill=255,width=16); d.line([(c+150*s,120),(c+70*s,185)],fill=255,width=16); d.arc([c+(190 if s>0 else -330),30,c+(330 if s>0 else -190),240],180,360,fill=255,width=14); 
        for q in((190,330) if s>0 else (-330,-190)): d.line([(c+q,135),(c+q,205)],fill=255,width=14)
    return f
g.draw('gate_tally_in',tally(12,14,7,1),(1024,1400),'scratch',.25,3); 
def out(d,r):
    tally(1,1,1,-1)(d,r); 
    for k in range(4): d.line([(220+k*13,250+r.normal(0,4)),(220+k*13,302+r.normal(0,4))],fill=230,width=5)
g.draw('gate_tally_out',out,(1024,560),'scratch',.2,4)
def ape(d,r):
    d.ellipse([400,120,620,330],outline=255,width=22); d.ellipse([350,190,410,260],outline=255,width=16); d.ellipse([610,190,670,260],outline=255,width=16); d.line([(460,215),(480,225)],fill=255,width=24); d.line([(540,225),(560,215)],fill=255,width=24); d.arc([450,240,570,310],200,340,fill=255,width=12)
    d.line([(430,330),(380,620)],fill=255,width=24); d.line([(590,330),(640,620)],fill=255,width=24); d.line([(420,360),(250,640)],fill=255,width=24); d.line([(600,360),(790,600)],fill=255,width=24); d.line([(380,620),(640,620)],fill=255,width=20); d.line([(150,80),(870,700)],fill=255,width=34)
g.draw('gate_ape',ape,(1024,768),'paint',.4,5)
def plan(d,r):
    R=lambda x,y,w,h:[d.line([(a+r.normal(0,4),b+r.normal(0,4)),(c+r.normal(0,4),e+r.normal(0,4))],fill=255,width=9) for a,b,c,e in((x,y,x+w,y),(x+w,y,x+w,y+h),(x+w,y+h,x,y+h),(x,y+h,x,y))]
    R(80,90,220,180); R(420,60,170,130); R(700,120,240,240); R(380,380,260,200); R(90,470,150,180); R(760,520,150,130)
    for p in([(300,170),(420,140)],[(590,130),(700,200)],[(505,190),(505,380)],[(380,500),(240,540)],[(640,470),(760,560)],[(830,360),(830,520)]): d.line(p,fill=255,width=8); d.line([(a+14,b+16) for a,b in p],fill=255,width=8)
    for a in(-1,1): d.line([(835-42*a,585-42),(835+42*a,585+42)],fill=255,width=18)
    for i in range(6): d.arc([120+i*9,130+i*9,260-i*9,250-i*9],r.uniform(0,90),r.uniform(200,330),fill=200,width=5)
    f=ImageFont.truetype(g.fonts()[reenie],96); d.text((560,650),'here. no time.',font=f,fill=255)
g.draw('gate_map',plan,(1024,768),'chalk',.35,6)
def elf(d,r):
    for row in range(2):
        x=60; y=150+row*190
        while x<940:
            k=r.integers(5); w=r.uniform(40,80)
            if k==0: d.arc([x,y-60,x+w,y+50],10,290,fill=255,width=9); d.line([(x+w*.9,y-10),(x+w*1.2,y+90)],fill=255,width=8)
            elif k==1: d.arc([x,y-20,x+w,y+60],180,360,fill=255,width=9); d.line([(x+w,y+20),(x+w,y-90)],fill=255,width=8); d.ellipse([x+w*.3,y-60,x+w*.3+12,y-48],fill=255)
            elif k==2: d.arc([x,y-50,x+w,y+30],200,520,fill=255,width=9); d.arc([x+w*.4,y-10,x+w*1.4,y+70],20,180,fill=255,width=8)
            elif k==3: d.line([(x+w*.4,y-80),(x+w*.2,y+50)],fill=255,width=9); d.arc([x,y,x+w,y+60],0,200,fill=255,width=8)
            else: d.ellipse([x+4,y-14,x+w*.7,y+40],outline=255,width=9); d.arc([x-10,y-90,x+w,y-20],200,340,fill=255,width=7)
            x+=w*1.25
        d.line([(50,y+66),(960,y+56)],fill=170,width=4)
g.draw('gate_elf',elf,(1024,460),'paint',.35,8)
def hand(d,x,y,s,a,v):
    c,q=math.cos(a),math.sin(a); P=lambda u,w:(x+(u*c-w*q)*s,y+(u*q+w*c)*s)
    d.polygon([P(-.5,-.4),P(.5,-.45),P(.45,.5),P(-.35,.55)],fill=v)
    for i,(u,l) in enumerate(((-.42,.75),(-.12,1.),(.18,.95),(.44,.7))): d.line([P(u,-.4),P(u*1.35,-.4-l)],fill=v,width=int(s*.24))
    d.line([P(-.4,.2),P(-1.0,-.25)],fill=v,width=int(s*.26))
def hands_old(d,r):
    for j in range(4):
        for i in range(11): hand(d,70+i*88+r.normal(0,9),100+j*165+r.normal(0,9),34,r.normal(0,.18),int(r.uniform(90,220)))
def hands_new(d,r):
    for i in range(5): hand(d,110+i*200+r.normal(0,10),160+r.normal(0,14),60,r.normal(0,.15),255)
g.draw('gate_hands_old',hands_old,(1024,720),'paint',.62,9); g.draw('gate_hands_new',hands_new,(1024,280),'paint',.22,10)
def giant(d,r):
    for x,k in((60,0),(290,1),(520,2),(760,3)):
        for p in([[(0,0),(0,360)],[(0,30),(160,190)],[(160,190),(0,330)]],[[(0,360),(90,0)],[(90,0),(170,360)],[(30,200),(150,190)]],[[(0,0),(170,0)],[(90,0),(80,360)],[(0,360),(180,350)]],[[(0,0),(0,360)],[(0,180),(150,10)],[(0,180),(170,360)]])[k]: d.line([(x+a+r.normal(0,6),50+b+r.normal(0,6)) for a,b in p],fill=255,width=30)
g.draw('gate_giant',giant,(1024,470),'scratch',.2,11)
def drops(d,r):
    for _ in range(26):
        x=r.uniform(80,944); y=r.uniform(40,360); w=r.uniform(8,34); d.ellipse([x-w,y-w*.6,x+w,y+w*.7],fill=int(r.uniform(150,255)))
        if r.random()<.75: l=r.uniform(60,620); d.line([(x,y),(x+r.normal(0,6),y+l)],fill=int(r.uniform(110,230)),width=int(r.uniform(6,18)))
g.draw('gate_streak',drops,(1024,1024),'paint',.45,12)
def splat(d,r):
    for _ in range(46):
        a=r.uniform(0,6.28); q=abs(r.normal(0,230)); x,y=512+q*math.cos(a),512+q*math.sin(a); w=r.uniform(6,38); d.ellipse([x-w,y-w*r.uniform(.6,1),x+w,y+w*r.uniform(.6,1)],fill=int(r.uniform(120,255)))
g.draw('gate_splat',splat,(1024,1024),'chalk',.35,13)
def game(d,r):
    for s in(440,300,160): d.rectangle([512-s,512-s,512+s,512+s],outline=255,width=12)
    for a,b in((0,-1),(0,1),(1,0),(-1,0)): d.line([(512+a*160,512+b*160),(512+a*440,512+b*440)],fill=255,width=12)
g.draw('gate_game',game,(1024,1024),'scratch',.25,14)
def feet(d,r):
    for i in range(9):
        x=80+i*105; y=130+(60 if i%2 else -20)+r.normal(0,8); d.ellipse([x-26,y-14,x+24,y+15],fill=220)
        for k in(-14,0,14): d.line([(x+20,y+k*.7),(x+46,y+k)],fill=220,width=9)
g.draw('gate_feet',feet,(1024,280),'chalk',.35,15)
t('stock',['flour    4','lamp oil  1','salt     -','rope     -','candles  0'],'chalk',cover,72,41,k=.45,lean=1)
