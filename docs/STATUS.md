# Status (update this at every milestone, so a new session can go on)

## PAUSED (29 Dec 2026, 21:45): Ariel said "stop for this week. Gotta conserve some tokens"
- Do NOT go on, start builders or set timers until he says so.
- The four builders were cut in the middle of their last round by the usage limit. Their changes are committed as they were: NOT reviewed, not joined, not in the demo. First step next time: `tools/check.sh`, look at the tree, then finish the zones one after the other (cheaper than four at once).
- The demo that is out (version 2026-12-29_2038) does not have these changes.

## NOW (29 Dec 2026, 20:50): step 9, last round of the builders
- Steps 1-8 done. Ariel gave permission to go on without another stop: "Continue until finished with ground level". Only the ground level for now.
- **Public is fine** (his words, 29 Dec 19:53): pushing to branch `plan` is allowed. Never push to `main` without his word. No PDF, map pictures or copied book text in the repo.
- **A demo is out**: branches `demo-linux`, `demo-mac` (one commit each, 95 MB parts, `start.sh` joins them, `update.sh` gets small fixes). Publish: export both programs, pack `builds/Stonehell-Linux.tar.xz`, `builds/Stonehell-Mac.zip`, then `tools/publish_demo.sh`. Small fix: `tools/publish_patch.sh` (not used yet, test it the first time). Releases are not allowed for this session type.
- **Before any demo: `python3 tools/mouse_test.py out.png builds/linux/Stonehell.x86_64`.** The first demo had no camera and no sword because the dot in the middle of the screen caught the mouse. Robot tests do not see such faults.
- Four builders (agents) finish the zones gate, east, west, wild. Briefs: `docs/briefs/` (common.md, "UPDATE 20:15"). Final pictures: `/home/claude/work/final/<zone>/`.
- After them: join, terrain/mason/bake/scatter/pack if shared files changed, navbake, `walk_all`, cost per view, new judges against the step-7 pictures, sounds, mouse test, new demo, docs, pictures to Ariel.
- He should send the numbers of the speed test (F9). Real speed, feel, sound and Mac are not tested here.
- Growth plan: programs live only on the demo branches; each new dungeon level gets its own data pack so that players load only what is new.

### This machine
- No graphics card, 8 GB. The whole level needs swap: `fallocate -l 6G /home/claude/swap; chmod 600 /home/claude/swap; mkswap /home/claude/swap; swapon /home/claude/swap` (swapon again after a restart). The memory goes to about 1,200 shader programs that a real graphics card keeps for itself.
- Cliffs: `tools/level/contours.py` holds the height lines of both maps, `check_terrain.py` compares (about +1 m off in the middle).

### Rebuild everything from scratch
```
python3 tools/fetch.py; python3 tools/prep_models.py; tools/import.sh      # free assets (not in git)
cd tools/level; SAVE=1 python3 terrain.py; cp /tmp/V.npy /home/claude/work/V.npy; python3 build.py; python3 mason.py; MAPS=/home/claude/work/maps python3 bake.py; python3 scatter.py; cd ../..
for z in gate east west wild; do tools/pack.sh $z; done
python3 tools/props/wild_make.py; tools/import.sh   # water follows the rock
tools/run.sh build_steps/navbake.tscn      # walkable map
tools/tour.sh outdir                       # 20 pictures from tests/tour.json
```
Look test (approved rooms): `tools/look_all.sh outdir`.

## Older notes
- Steps 1–5 done (see 04 and 05). Now in step 6: round 2 tests A–F of `05-plan-v2.md`.
- Pipeline: `tools/fetch.py` (free scans) → `tools/level/terrain.py` (rock) → `tools/level/build.py` (buildings) → `tools/level/bake.py` (light) → Godot project in `game/`.
- Pictures: `tools/shoot.sh shots.json outdir WxH` (`FAST=1` for quick ones).
- Tools live outside the repo: Godot 4.8 in `/home/claude/tools/godot`, map images in `/home/claude/work/maps`, old repos in `/home/claude/12344321zxxz-code`.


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
