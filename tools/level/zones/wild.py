"""Nature in the west: copse, pool, spring, caves, trail. Almost everything here grows or flows and is made by tools/props/wild_make.py.
By hand in stone and wood: the pegs and the rope of the cliff trail, the brigands' barricade."""
import os,json,numpy as np
# pegs stand on the outer edge of the trail: x, height of the ground, z, and whether the rope still runs to the next one
PEGS=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'wild_pegs.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'wild_pegs.json')) else []
def stones(H):
    T=H.T; r=np.random.default_rng(8); tops=[]
    for x,y,z,on in PEGS:
        l=r.uniform(-.07,.07,2); h=r.uniform(.78,.98); a=np.array([x,y-.35,z]); b=np.array([x+l[0],y+h,z+l[1]]); T.beam('timber',a,b,.075,.075,r=.018,n=3,rough=.008); t=b-[0,.10,0]; tops.append((t,on)); T.rope('hemp',t+[-.05,0,.05],t+[.05,.015,.05],0,.013); T.rope('hemp',t+[-.05,.03,-.05],t+[.05,.02,-.05],0,.013)
    for (a,on),(b,_) in zip(tops[:-1],tops[1:]):
        if on==1: T.rope('hemp',a,b,float(r.uniform(.10,.26)),.014,step=.16)
        elif on==2: T.rope('hemp',a,a+(b-a)*.22-[0,.86,0],.05,.014)                              # torn: hangs down
    # the stair in the bend, see trail() in wild.gd
    for k in range(5): t=(k+.5)/5; T.block('rubble',(40.93+.52*t,20.13+.93*t-.07,71.35+1.65*t),(1.25-.06*k,.34,.46),yaw=17+r.uniform(-7,7),r=.05,rough=.03,chip=2)
