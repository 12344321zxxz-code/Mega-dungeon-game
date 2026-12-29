# Status (update this at every milestone, so a new session can go on)

## NOW (29 Dec 2026, 09:00): step 9, building the level
- Steps 1–8 done. Ariel liked 7.g ("much much much better"), asked for more colour and a little more scatter (7.h–7.k), and said: "After that move on to stage 8 and then 9" = **permission to build the level without another stop**.
- 7.h–7.k done (doc 08), pictures sent (`/home/claude/work/look_final2/`). Step 8 = `docs/09-plan-v3.md`.
- The real level has the new look: automatic mason, limestone planes, autumn, new sky, picture curve.
- **Four builders (agents) are dressing the zones** gate, east, west, wild. Their briefs: `/home/claude/work/brief/*.md` (copy in `docs/briefs/`). If a session was cut: look at `git log` and `game/scripts/zones/*.gd`, start a new builder for every zone that is not finished with the same brief + "go on from what is there".
- After the builders: join, full bake, nav check, robot walk, speed per view, new judges on the real level, fixes, sounds, program for Linux and Mac, CREDITS.md, final docs, pictures to Ariel.
- NOT pushed: the GitHub repo is public and he has not answered yet.

### Rebuild everything from scratch
```
python3 tools/fetch.py; python3 tools/prep_models.py; tools/import.sh      # free assets (not in git)
cd tools/level; SAVE=1 python3 terrain.py; cp /tmp/V.npy /home/claude/work/V.npy; python3 build.py; python3 mason.py; MAPS=/home/claude/work/maps python3 bake.py; python3 scatter.py; cd ../..
for z in gate east west; do tools/pack.sh $z; done
tools/run.sh build_steps/navbake.tscn      # walkable map
tools/tour.sh outdir                       # 20 pictures from tests/tour.json
```
Look test (approved rooms): `tools/look_all.sh outdir`.

## Older notes
- Steps 1–5 done (see 04 and 05). Now in step 6: round 2 tests A–F of `05-plan-v2.md`.
- Pipeline: `tools/fetch.py` (free scans) → `tools/level/terrain.py` (rock) → `tools/level/build.py` (buildings) → `tools/level/bake.py` (light) → Godot project in `game/`.
- Pictures: `tools/shoot.sh shots.json outdir WxH` (`FAST=1` for quick ones).
- Tools live outside the repo: Godot 4.8 in `/home/claude/tools/godot`, map images in `/home/claude/work/maps`, old repos in `/home/claude/12344321zxxz-code`.
- Not pushed: the GitHub repo is public. Wait for Ariel's word.


## 28 Dec 2026, 23:50: order given by Ariel for the look
7.a test place (done) · 7.b plan (done, 06) · 7.c research (done, 06) · **7.d** new version, shown side by side to three agents with different views, their thoughts on improvement · **7.e** new plan from that · **7.f** research · **7.g** new rooms, before and after, sent to him. Then wait for his verdict. No level building before that. He asked to work through the night; timers are set (03:26 and 08:32 local).

**29 Dec 2026, 01:00: 7.a to 7.g are done.** Pairs sent to Ariel. NEXT: wait for his verdict on the look. If yes: step 8 (plan v3 = carry the new look over to the real level, see below, plus full handover docs), then step 9. If no: another look round.

### How the new look works (all of it generated, nothing drawn by hand)
| What | Where |
|---|---|
| Lays every stone: walls in zones, slabs, arches, ring-chain band, chains, beams, piles that rest on something | `tools/look/stones.py` |
| The test rooms | `tools/look/rooms.py` (7.g), `tools/look/scene.py` ("before" and shared parts), `after.py` = older 7.d version |
| Build + pictures | `tools/look_all.sh outdir [camera numbers]`; "before": `tools/look.sh before outdir` |
| Detail levels, saved once | `game/look/pack.gd` -> `assets/look/after/stones.scn` |
| Light, air, objects | `game/look/after.gd` |
| Surfaces | `game/shaders/stone.gdshader`, `slate`, `flame`, `picture`; stored light with soft mirror in `gi.gdshaderinc` |
| Textures need mipmaps and compression | run `tools/import_fix.py` after new images were imported once, then import again |

### Known open points of the look
- Outside is the weakest part: pale lichen still noisy at mid distance, one boulder on the path looks set down, grass plain.
- Shadow edge of the leaning beam is stepped. Goblin feet and floor contact not checked close up.
- Cost now 0.7-2.6 M triangles and 165-816 draw calls per picture (7.d: 6-17 M). Real speed on the GTX 1650 is still NOT measured.
- The idea "a cloud crosses the sun" is planned, not built. The rest of the level still has the old look.
- Exported Linux program starts without errors in the sandbox (old look, before the texture change). Mac export not tried.
- `*.import` files are not in git, so a fresh clone must import, run import_fix.py, import again.
