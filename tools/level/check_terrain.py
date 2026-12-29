"""Does the rock follow the height lines of the maps, and is there rock above every room?"""
import numpy as np,json,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import contours; from layout import *
L=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../game/assets/level'); j=json.load(open(f'{L}/height.json')); H=np.fromfile(f'{L}/height.bin',np.float32).reshape(j['nz'],j['nx']); V=np.load('/home/claude/work/V.npy',mmap_mode='r')
P=contours.points(2.); P=P[(P[:,0]<168)&(P[:,2]<=160*contours.FT)]; i=((P[:,0]-j['x0'])/j['r']).astype(int); k=((P[:,1]-j['z0'])/j['r']).astype(int)
for h in(20,40,60,80,100,120,140,160): m=np.abs(P[:,2]-h*contours.FT)<.01; d=H[k[m],i[m]]-P[m,2]; print(f'line {h:3d} ft = {h*contours.FT:4.1f} m: rock is {np.median(d):+.1f} m off in the middle, 80 % within {np.percentile(np.abs(d),80):.1f} m')
for n,(q,kind,h,v,y) in ROOMS.items():
    top=y+h+v; a=((np.array([q[0]-.5,q[2]+.5])-j['x0'])/.4).astype(int); b=((np.array([q[1]-.5,q[3]+.5])-j['z0'])/.4).astype(int); lay=np.array(V[int((top+1.3+8)/.4),b[0]:b[1],a[0]:a[1]]); op=(lay>0).mean()
    if op>.0: print('OPEN above',n,f'{op:.0%} of the roof')
