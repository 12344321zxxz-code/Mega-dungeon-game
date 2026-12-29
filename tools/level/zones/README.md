# How a zone is dressed by hand

A zone has two files. The builder of a zone changes **only these two** (plus own pictures in `game/assets/decals`, own lines in `game/data/talk.json` under own keys).

| File | What | Rebuild with |
|---|---|---|
| `tools/level/zones/<zone>.py` | stone, wood, iron as real geometry; solids; fires for the stored light | see below |
| `game/scripts/zones/<zone>.gd` | props, lights, creatures, sounds, writing, things to read and take, small events | nothing, just take pictures |

## Python side
```python
SKIP=[]      # places where the automatic mason leaves room. Use H.skip(...)
BANDS=[]     # the binding rope: (test(point,normal)->bool, y0, y1, offset, crack 0..1)
STYLE={}     # change a masonry style for this zone, e.g. {'base':{'mix':.4}}. Names: gate gin prison cut base ruin dress shrine
FIRES=[]     # stored light: dict(id='x',p=[x,y,z],c=[r,g,b],e=1.5,r=6.,flicker=.4)   -> also becomes a real light "fire_x"
def solids(K): K.add('gate',K.box(x0,y0,z0,x1,y1,z1))       # new true solids: shadow, collision, stored light, and the mason covers them with stones
def cut(mat,m): return m                                     # take pieces out of existing solids (called for every solid)
def stones(H): ...                                           # single stones, beams, chains … laid by hand (seen only, no collision)
```
`H.T` is the mason (`tools/look/stones.py`): `stone(mat,polygon,fmap)`, `wall`, `slabs`, `arch`, `block(mat,centre,size,yaw=)`, `beam(mat,p0,p1,w,h)`, `rope`, `chain`, `lathe`, `band` (carved rope), `plaster`, `Pile(x0,z0,x1,z1).drop(...)` (rubble that rests on something). See `tools/look/rooms.py` for how the test rooms use all of it.
Helpers: `H.face('x' or 'z',where,side)` wall coordinates -> world; `H.floor(y)`; `H.frame('front','z',18.6,1,133.5,1.5,2.1,.6)` lays a dressed door frame (material, axis, wall position, side, centre, width, height of the straight part, rise of the arch); leave room for it: `from frames import skip; SKIP=[skip('z',18.6,133.5,1.5,2.1,.6)]`, or free form `('wall','z',18.6,.3,shapely polygon in (x,y))`, `('box',x0,y0,z0,x1,y1,z1)`.
Materials (kits in `game/scripts/world.gd`): `front gin stone carved carvedf floor hewn hewnf rubble shrine black mortar lime plaster earth wood timber iron hemp char charstone ember stone_v (star ceiling) stone_n (red paint)`.

Rebuild (from the repo root, only what changed):
```
cd tools/level && python3 build.py            # 3 s, only if solids or cut changed
python3 mason.py <zone>                       # 20-60 s
cd ../.. && tools/pack.sh <zone>              # 10 s
cd tools/level && REGION=x0,z0,x1,z1 RAYS=64 python3 bake.py    # only if fires or solids changed; about 1-2 min
```
## Game side (`extends Zone`)
`put(id,x,y,z,yaw,pitch,roll,scale,solid,far)` · `many([[...],...])` · `shade(model,tint,grey,dust)` · `loose(id,x,y,z,yaw,kg,mat,breaks)` · `lamp(x,y,z,colour,energy,reach,shadow,flicker)` · `beam(from,to,colour,energy,angle,reach,fog)` · `candle(x,y,z,height,light)` · `flames(x,y,z,w,h,n)` · `mist(...)` · `scrawl(picture,x,y,z,direction,w,h,colour,strength,glow,turn)` · `sound(id,x,y,z,db,reach)` · `mob(id,x,y,z,yaw,peaceful,talk)` · `read(x,y,z,text)` · `use(x,y,z,hint,callable)` · `find(x,y,z,what,n,text,node)` · `near(x,y,z,radius,callable,once)` · `climb(a,b)` · `say(text)`; `tick(dt)` runs every frame. `player` can be null (test pictures): always check.
Model names and sizes: `game/assets/models/props.json`; sheets in `/home/claude/work/props/`. Sounds: keys of `game/data/sounds.json`. Creatures: `game/data/creatures.json`.
Writing on walls: `tools/graffiti.py`.

## Pictures
`ZONE=<zone> tools/tour.sh outdir name…` with your own list: `LIST=tests/<zone>.json` (name,x,y,z,yaw,pitch,fov,lantern 0/1; yaw 0 looks to -z, 90 to -x). Eye height is 1.65 above the floor. One engine at a time: the script waits for the others.
