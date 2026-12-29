"""The sleeves of the player's arms: even, worn leather in place of the orange blotches. python3 tools/creatures/arms_calm.py  (once, after player.py)"""
import json,struct,io,os,numpy as np; from PIL import Image; from scipy import ndimage as ND
p=os.path.dirname(os.path.abspath(__file__))+'/../../game/assets/creatures/player_arms.glb'; b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[20+n+8:]
v=j['bufferViews']; k=j['images'][0]['bufferView']; a=np.asarray(Image.open(io.BytesIO(B[v[k].get('byteOffset',0):v[k].get('byteOffset',0)+v[k]['byteLength']])).convert('RGB')).astype(np.float32)/255
L=a@[.3,.59,.11]; sat=(a.max(2)-a.min(2))/(a.max(2)+1e-4); warm=a[...,0]>a[...,2]+.03
m=(warm&(sat>.30)&(L<.36)).astype(np.float32); m=ND.gaussian_filter(ND.median_filter(m,5),1.5)[...,None]; big=ND.gaussian_filter(L,40); d=L-ND.gaussian_filter(L,9)
rng=np.random.default_rng(3); w=ND.zoom(rng.normal(0,1,(65,65)),2048/65,order=3)[:2048,:2048]; g=rng.normal(0,1,L.shape); g=ND.gaussian_filter(g,1.1); g/=g.std()
q=(.225+.35*(big-big.mean())+.016*w+.012*g+.38*d)[...,None]*np.array([1.20,.97,.76])
o=a*(1-m)+q*m; lo=np.stack([ND.gaussian_filter(o[...,c],14) for c in range(3)],-1); sd=np.sqrt(ND.gaussian_filter((o@[.3,.59,.11]-lo@[.3,.59,.11])**2,10)); r=np.clip(.022/(sd+1e-4),.3,1); r[:260]=1; o=lo+(o-lo)*r[...,None];   # no leopard cuffs
f=io.BytesIO(); Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).save(f,'JPEG',quality=93); new=f.getvalue()
out=bytearray(); 
for i,x in enumerate(v):
    s=new if i==k else B[x.get('byteOffset',0):x.get('byteOffset',0)+x['byteLength']]
    while len(out)%4: out.append(0)
    x['byteOffset']=len(out); x['byteLength']=len(s); out+=s
while len(out)%4: out.append(0)
j['buffers'][0]['byteLength']=len(out); js=json.dumps(j).encode(); js+=b' '*(-len(js)%4)
open(p,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(out))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(out),0x004E4942)+out); print('leather',float(m.mean()))
