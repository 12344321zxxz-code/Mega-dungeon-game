"""Textures: smaller versions for distance (mipmaps) and graphics-card compression. Run after new images were imported once, then import again."""
import glob,re,os; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
n=0
for f in glob.glob('game/assets/**/*.import',recursive=True):
    s=open(f).read()
    if 'importer="texture"' not in s or '/look/' in f or 'ground_mask' in f: continue
    t=re.sub(r'compress/mode=\d',"compress/mode=2",s); t=t.replace('mipmaps/generate=false','mipmaps/generate=true')
    if re.search(r'_nor\.|_nor_gl|normal',f): t=re.sub(r'compress/normal_map=\d','compress/normal_map=1',t)
    if '/sky/' in f: t=t.replace('mipmaps/generate=true','mipmaps/generate=false')
    if '/decals/' in f:      # Godot keeps all decals in one big uncompressed picture: small ones save memory and loading time
        big=re.search(r'names|verse|tally|poem',f); t=re.sub(r'process/size_limit=\d+',f'process/size_limit={1024 if big else 512}',t); t=re.sub(r'compress/mode=\d','compress/mode=0',t)
    if '/models/' in f or '/creatures/' in f: t=re.sub(r'process/size_limit=\d+','process/size_limit=2048',t)
    if t!=s: open(f,'w').write(t); n+=1
print('changed',n)
