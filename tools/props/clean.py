"""Deletes pictures that Godot once took out of a prop .glb and that the present .glb does not hold any more. python3 tools/props/clean.py"""
import json,struct,os,re
M=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','game','assets','models'); ids=json.load(open(M+'/props.json')); n=0; al=sorted(ids,key=len,reverse=True)
for i in ids:
    b=open(f'{M}/{i}.glb','rb').read(); j=json.loads(b[20:20+struct.unpack('<I',b[12:16])[0]]); ok={f"{i}_{q['name']}" for q in j.get('images',[])}
    for f in os.listdir(M):
        if f.endswith('.glb') or f.endswith('.glb.import') or not f.startswith(i+'_') or next(k for k in al if f.startswith(k+'_') or k==i)!=i: continue
        if re.sub(r'\.(jpg|png)(\.import)?$','',f) not in ok: os.remove(M+'/'+f); n+=1; print('removed',f)
print(n)
