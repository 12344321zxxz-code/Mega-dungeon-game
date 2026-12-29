"""Writing on the walls of the west zone (arch, hall, hidden base). python3 tools/level/zones/west_marks.py -> game/assets/decals/west_*.png"""
import os,sys,math
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..')); import graffiti as g
from PIL import ImageFont,ImageDraw
SZ={}
def t(n,l,**k): SZ[n]=g.text('west_'+n,l,**dict(dict(seed=len(SZ)*7+3),**k))
def d(n,f,**k): SZ[n]=g.draw('west_'+n,f,**dict(dict(seed=len(SZ)*7+3),**k))
F=lambda i,s:ImageFont.truetype(g.fonts()[i],s)
# the verse over the arch, four lines
t('verse',['LAY DOWN YOUR NAME AND COME BELOW','THE ROPE IS TURNED TO FACE WITHIN','NO LOCK IS HERE FOR THOSE WHO GO','THE KNOT IS TIED WHERE YOU BEGIN'],style='scratch',font=11,size=72,k=.32,lean=.4,align=.5)
from PIL import Image,ImageFilter; _f=f'{g.OUT}/west_verse.png'; _i=Image.open(_f); _i.putalpha(_i.split()[3].filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(.7))); _i.save(_f)   # broad chisel
# a hundred years ago: the ones who broke the prison open
t('free',['YOU ARE FREE','COME UP'],style='paint',font=2,size=190,k=.62,lean=1,align=.5)
t('didnt',['they did not'],style='charcoal',font=4,size=70)
# adventurers
t('three',['HEDDA   WREN   OLD TOB','three down'],style='chalk',font=7,size=70); t('two',['two up'],style='charcoal',font=8,size=110)
t('torches',['count your torches','then halve it'],style='charcoal',font=9,size=60); t('sleep',['DO NOT','SLEEP','DOWN THERE'],style='paint',font=7,size=100,k=.6)
t('corvin',['Corvin of Ashmere','was here and was afraid'],style='scratch',font=2,size=64,k=.4); t('left',['left is wet','right is worse'],style='chalk',font=8,size=110)
t('hat',['if you meet my brother','he has a green hat','tell him I waited'],style='charcoal',font=4,size=66); t('warm',['why is it warm'],style='chalk',font=6,size=80)
t('rune',['\u16A0\u16B1\u16DF \u16BE\u16A2\u16DE','\u16C1\u16B2\u16BA \u16A8\u16B1\u16D7'],style='scratch',font=5,size=110,k=.4); t('luck',['Third time lucky','Fourth time lucky','Fifth'],style='chalk',font=1,size=90)
t('gold',['no gold on the first floor','I looked'],style='chalk',font=10,size=66)
def names(d_,r):
    L=['Aldous Finch','Mirrin','Mirrin\'s dog','Joss Hallow','the Tall One','Bettany Rook','Ferrin & Ferrin','Ysolde','nobody important','Kett']
    for i,n in enumerate(L):
        f=F([4,9,8,1,10,6,7,4,8,9][i],[46,34,54,56,40,40,34,46,54,38][i]); x,y=60+r.integers(0,60),30+i*88; d_.text((x,y),n,font=f,fill=255); w=f.getlength(n)
        if i in(0,1,2,4,5,7): d_.line([(x-15,y+34+r.integers(-4,4)),(x+w+20,y+28+r.integers(-6,6))],fill=255,width=5)
d('names',names,size=(620,940),style='chalk',k=.45)
def tally(d_,r):
    x=40
    for k in range(9):
        for i in range(4): a=x+i*22+r.normal(0,3); d_.line([(a,40+r.normal(0,8)),(a+r.normal(0,6),190+r.normal(0,10))],fill=255,width=7)
        if k<8: d_.line([(x-14,165),(x+86,60)],fill=255,width=7)
        x+=118
d('tally',tally,size=(1120,240),style='scratch',k=.4)
def down(d_,r):
    d_.line([(150,40),(156,330)],fill=255,width=26); d_.line([(60,230),(156,345),(250,225)],fill=255,width=26,joint='curve')
d('down',down,size=(320,400),style='paint',k=.55)
def spiral(d_,r):
    P=[(300+a*16*math.cos(a),300+a*15*math.sin(a)) for a in [i*.12 for i in range(145)]]; d_.line(P,fill=255,width=8); d_.text((470,60),'100 steps',font=F(8,70),fill=255); d_.text((470,130),'or 101',font=F(8,70),fill=255); d_.ellipse((288,288,312,312),fill=255)
d('spiral',spiral,size=(760,600),style='charcoal',k=.45)
# kobold crew notes: neat, square, offended
t('kob1',['NO TRASH ON STAIR','WE SWEEP. YOU NOT SWEEP.','WHY.'],style='paint',font=0,size=62,k=.4,lean=2); t('kob2',['TALL ONES!','BLOOD IS HARD TO GET OUT.','USE BUCKET.'],style='paint',font=0,size=62,k=.4,lean=2)
t('kob3',['THIS IS NEW WALL','DO NOT WRITE ON NEW WALL'],style='paint',font=0,size=60,k=.35,lean=2); t('sorry',['sorry'],style='chalk',font=8,size=110)
t('shut',['STAIR SHUT','FOR MENDING','COME BACK OTHER YEAR'],style='paint',font=0,size=70,k=.3,lean=2,align=.5)
# the company that owned the hidden base for one winter
t('rules',['THE THIRD SHARE','1.  What comes up is split.','2.  What stays down is not talked about.','3.  No knives at table.','4.  Ask Pell before you open it.'],style='paint',font=2,size=60,k=.5,lean=.6)
for n,s in(('Marla',0),('Oswin',1),('Big Pell',1),('Little Pell',1),('Quill',0),('Dunmore',1)): t('n_'+n.lower().replace(' ',''),[n],style='paint',font=10,size=60,k=.4,strike=bool(s))
t('wait',['WAIT HERE','UNTIL CALLED'],style='paint',font=2,size=90,k=.5,align=.5); t('roof',['walk soft','the roof is listening'],style='paint',font=9,size=60,k=.45)
t('judge',['JUDGE OF NOTHING'],style='chalk',font=7,size=74); t('turn',['my turn'],style='chalk',font=8,size=110); t('bored',['Marla sat here','and was bored'],style='scratch',font=4,size=66,k=.3); t('button',['there was a button'],style='charcoal',font=6,size=60); t('king',['king for a day','(Tuesday)'],style='chalk',font=10,size=64); t('who',['who did you ask for'],style='scratch',font=9,size=50,k=.35)
def score(d_,r):
    d_.text((40,20),'TAKEN ON',font=F(2,56),fill=255); d_.text((560,20),'TURNED AWAY',font=F(2,56),fill=255); d_.line([(520,20),(514,560)],fill=255,width=6); d_.line([(30,100),(1040,94)],fill=255,width=6)
    def st(x,y,n):
        for i in range(n): a=x+(i%5)*24+(i//5%3)*150; b=y+(i//15)*130; d_.line([(a,b),(a+r.normal(0,4),b+95)] if i%5<4 else [(a-106,b+80),(a-14,b+14)],fill=255,width=8)
    st(60,130,6); st(580,130,38)
d('score',score,size=(1080,580),style='paint',k=.5)
def face(d_,r):
    d_.ellipse((60,50,560,560),outline=255,width=14); d_.arc((130,200,250,330),190,350,fill=255,width=14); d_.arc((350,190,470,320),190,350,fill=255,width=14); d_.chord((150,300,480,500),0,180,fill=0,outline=255,width=14)
    for x in(215,270,325,380): d_.line([(x,402),(x+6,470)],fill=255,width=8)
    d_.polygon([(70,150),(20,10),(150,75)],outline=255,width=12); d_.polygon([(470,75),(610,10),(545,160)],outline=255,width=12); d_.text((610,180),'HA',font=F(0,150),fill=255); d_.text((700,330),'HA',font=F(0,150),fill=255); d_.text((80,590),'ONLY SAND. BIG BABY.',font=F(0,74),fill=255)
d('face',face,size=(960,720),style='chalk',k=.4)
def plan(d_,r):
    f=F(4,44); y=40
    for i,(w,s) in enumerate([(620,'OURS'),(760,'OURS'),(880,'half ours'),(960,'?'),(700,'')]):
        x=(1100-w)//2; Q=[(x+w*u+r.normal(0,5),y+r.normal(0,5)+v*92) for u,v in((0,0),(.3,0),(.62,0),(1,0),(1,1),(.66,1),(.3,1),(0,1),(0,0))]; d_.line(Q,fill=255,width=6)
        for u in sorted(r.uniform(.12,.88,4)): d_.line([(x+w*u,y),(x+w*u+r.normal(0,8),y+92)],fill=255,width=4)
        d_.text((x+w+16 if w<900 else x+w*.42,y+20),s,font=f,fill=255); d_.line([(550+r.normal(0,60),y+92),(550+r.normal(0,60),y+130)],fill=255,width=5); y+=130
    d_.line([(300,570),(860,640)],fill=255,width=11); d_.line([(860,566),(300,648)],fill=255,width=11)
d('plan',plan,size=(1160,740),style='charcoal',k=.4)
t('home',['nobody goes home before the fifth floor'],style='charcoal',font=9,size=52); t('arrow',['store  <--'],style='chalk',font=10,size=80)
def fox(d_,r):
    for _ in range(420): a=r.uniform(0,6.28); q=abs(r.normal(0,1)); x,y=300+q*150*math.cos(a),150+q*52*math.sin(a); s=r.uniform(1,9)/(1+q*.6); d_.ellipse((x-s,y-s*.7,x+s,y+s*.7),fill=int(r.uniform(60,255)))
d('fox',fox,size=(600,300),style='chalk',k=.5)
from PIL import Image; _f=f'{g.OUT}/west_fox.png'; _a=Image.open(_f).split()[3]; Image.merge('RGBA',[Image.new('L',_a.size,c) for c in(60,235,185)]+[_a]).save(_f)   # foxfire keeps its own colour
if __name__=='__main__': import json; json.dump(SZ,open('/home/claude/work/west/sizes.json','w')); print({k:round(v[0]/v[1],2) for k,v in SZ.items()})
