"""Textures: smaller versions for distance (mipmaps) and graphics-card compression. Run after new images were imported once, then import again."""
import glob,re,os
n=0
for f in glob.glob('game/assets/**/*.import',recursive=True):
    s=open(f).read()
    if 'importer="texture"' not in s or '/look/' in f or 'ground_mask' in f: continue
    t=re.sub(r'compress/mode=\d',"compress/mode=2",s); t=t.replace('mipmaps/generate=false','mipmaps/generate=true')
    if re.search(r'_nor\.|_nor_gl|normal',f): t=re.sub(r'compress/normal_map=\d','compress/normal_map=1',t)
    if '/sky/' in f: t=t.replace('mipmaps/generate=true','mipmaps/generate=false')
    if t!=s: open(f,'w').write(t); n+=1
print('changed',n)
