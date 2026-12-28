"""Convert a creature .json from the creature kit to a .glb that Godot can load.
python3 tools/creature2glb.py in.json out.glb"""
import sys,json,base64,zlib,struct,io
import numpy as np
from PIL import Image
def main(src,dst):
    d=json.load(open(src)); raw=zlib.decompress(base64.b64decode(d['data'])); lo=np.array(d['lo']); hi=np.array(d['hi'])
    def get(o,ty,n,c): return np.frombuffer(raw,ty,n*c,o).reshape(n,c)
    def geo(b):
        n=b['nv']; P=get(b['pos'],np.uint16,n,4)[:,:3]/65535*(hi-lo)+lo; N=get(b['nrm'],np.int8,n,4)[:,:3]/127.
        N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-6); U=get(b['uv'],np.uint16,n,2)/65535.
        F=np.frombuffer(raw,np.uint16 if n<65536 else np.uint32,b['ni'],b['idx'])
        if 'w' in b: J=get(b['ix'],np.uint8,n,4); W=get(b['w'],np.uint8,n,4)/255.
        else: J=np.zeros((n,4),np.uint8); J[:,0]=np.frombuffer(raw,np.uint8,n,b['ix']); W=np.zeros((n,4)); W[:,0]=1
        return P,N,U,F,J,W/np.maximum(W.sum(1,keepdims=True),1e-6)
    buf=bytearray(); views=[]; acc=[]
    def add(a,ty,ct,t,target=None,mm=False):
        a=np.ascontiguousarray(a,ty)
        while len(buf)%4: buf.append(0)
        v=dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes)
        if target: v['target']=target
        buf.extend(a.tobytes()); views.append(v); A=dict(bufferView=len(views)-1,componentType=ct,count=len(a),type=t)
        if mm: A['min']=np.atleast_1d(a.min(0)).tolist(); A['max']=np.atleast_1d(a.max(0)).tolist()
        acc.append(A); return len(acc)-1
    def img(b64,q=None):
        im=Image.open(io.BytesIO(base64.b64decode(b64))).convert('RGB'); o=io.BytesIO(); im.save(o,'PNG'); by=o.getvalue()
        while len(buf)%4: buf.append(0)
        views.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(by))); buf.extend(by); return dict(bufferView=len(views)-1,mimeType='image/png')
    images=[img(d['tex']['c'])]; mat=dict(name='skin',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.85))
    if 'e' in d['tex']: images.append(img(d['tex']['e'])); mat['emissiveTexture']=dict(index=1); mat['emissiveFactor']=[1,1,1]
    P,N,U,F,J,W=geo(d['body'])
    # only the whole body: the cut "stump" triangles are listed separately in segs/cuts and stay hidden
    prim=dict(attributes=dict(POSITION=add(P,np.float32,5126,'VEC3',34962,True),NORMAL=add(N,np.float32,5126,'VEC3',34962),TEXCOORD_0=add(U,np.float32,5126,'VEC2',34962),
        JOINTS_0=add(J,np.uint8,5121,'VEC4',34962),WEIGHTS_0=add(W,np.float32,5126,'VEC4',34962)),indices=add(F.astype(np.uint32),np.uint32,5125,'SCALAR',34963),material=0)
    B=d['bones']; nodes=[]; H=[np.array(b['h']) for b in B]
    for i,b in enumerate(B):
        t=H[i]-(H[b['p']] if b['p']>=0 else 0); nodes.append(dict(name=b['n'],translation=t.tolist()))
    for i,b in enumerate(B):
        if b['p']>=0: nodes[b['p']].setdefault('children',[]).append(i)
    ib=np.tile(np.eye(4,dtype=np.float32),(len(B),1,1)); 
    for i in range(len(B)): ib[i,3,:3]=-H[i]     # column-major
    skin=dict(joints=list(range(len(B))),inverseBindMatrices=add(ib.reshape(-1,16),np.float32,5126,'MAT4'),skeleton=0)
    nodes.append(dict(name=d['id'],mesh=0,skin=0)); roots=[i for i,b in enumerate(B) if b['p']<0]+[len(nodes)-1]
    anims=[]
    for c in d['clips']:
        ch=[]; sm=[]; tc={}
        for bi,k,o,n in c['tr']:
            if n not in tc: tc[n]=add(np.linspace(0,c['dur'],n) if n>1 else np.zeros(1),np.float32,5126,'SCALAR',None,True)
            if k=='q': v=np.frombuffer(raw,np.int16,n*4,o).reshape(n,4)/32767.; v=v/np.linalg.norm(v,axis=1,keepdims=True); out=add(v,np.float32,5126,'VEC4'); path='rotation'
            else: v=np.frombuffer(raw,np.float32,n*3,o).reshape(n,3)+np.array(nodes[bi]['translation']); out=add(v,np.float32,5126,'VEC3'); path='translation'
            sm.append(dict(input=tc[n],output=out,interpolation='LINEAR')); ch.append(dict(sampler=len(sm)-1,target=dict(node=bi,path=path)))
        if ch: anims.append(dict(name=c['name']+('-loop' if c['loop'] else ''),channels=ch,samplers=sm))
    g=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=roots)],nodes=nodes,meshes=[dict(name=d['id'],primitives=[prim])],skins=[skin],materials=[mat],
        textures=[dict(source=i) for i in range(len(images))],images=images,animations=anims,accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(buf))])
    while len(buf)%4: buf.append(0)
    js=json.dumps(g,separators=(',',':')).encode(); js+=b' '*(-len(js)%4)
    open(dst,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(buf))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(buf),0x004E4942)+bytes(buf))
    print(dst,len(F)//3,'tris',len(B),'bones',[(c['name'],c['dur'],c['speed'],c['ev']) for c in d['clips']])
if __name__=='__main__': main(*sys.argv[1:3])
