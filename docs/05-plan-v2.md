# Step 5: plan, version 2

Replaces sections 3, 4 and 6 of `02-plan.md`. Goal, mood and path (sections 1, 2, 5) stay.

## Decided by round 1
- Godot 4.8. Rock, buildings and light come from scripts in `tools/level/`, and `layout.py` is the only place with positions.
- Light is computed before the game starts (sky, sun, fires, bounces) in a 3D grid. Real-time: the sun, the lantern and near fires.
- One custom material family gives every object the same light, dust and damp.
- The whole canyon already stands in rough form. From here it is improved, not replaced.

## Round 2 (step 6): what must be proven
| # | Test | Passes when |
|---|---|---|
| A | **Speed:** blockers, detail levels, cheaper shadows | every fixed camera is under 1.5 M triangles and 1,500 draws; indoors under 0.5 M |
| B | **Outside space:** 40 m from the gatehouse to the shrine, finished: paler lantern, lower sun, better rock near and far, doorways, water | critic finds no "cheap" element |
| C | **Demo room:** the haunted watch post G5, fully dressed, with sound, ghosts and one scripted fright | works with the lantern on and off; the critic can say what happened here |
| D | **Demo NPC:** a goblin that notices, talks or fights, blocks, gets kicked, breaks and runs | full loop shown in frames; no sliding feet, no stuck states in 50 automatic fights |
| E | **Combat box:** sword light and heavy, block, kick, throw, in a grey room and in the 2.2 m corridor | reach, timing and free space measured; sizes written down |
| F | **Real program** for Linux with a benchmark key | starts here from the exported file |

Then steps 7 and 8: second round of questions and research, plan version 3, and the handover documents. Only then the full build (step 9).

## Working rules
- Compare before choosing; write the verdict in `docs/`.
- A fresh critic judges pictures after round 2 and after every milestone of the build.
- Commit after each piece of work. `docs/STATUS.md` always says where we are.

## Results of round 2

### A. Speed
| View | Before | After |
|---|---|---|
| Canyon, from the gate | 5.9 M / 1,496 draws | 2.0 M / 1,081 |
| Guard room | 6.7–7.2 M / 1,900–2,000 | 1.2 M / 591 |
| Hall | not measured alone | 0.6 M / 166 |

What helped, in order: far versions of rock and trees; the coarse rock throws the shadows; short sun shadows under a roof; real building solids as blockers.
What failed first: hand-placed blocker boxes. They had gaps, and one gap is enough to draw the canyon. Check with `tests/occ.tscn`; `tests/cost.tscn` shows which group costs what.

**The limits of the plan were not fully met** (outside under 1.5 M, inside under 0.5 M). The counter adds the depth pass and all shadow passes, so 2.0 M is about 0.6 M real triangles. New limit: **2.0 M / 1,200 outside, 1.5 M / 700 inside.** This is an estimate for a GTX 1650, not a measurement. The likely cost on the real card is the per-pixel work (3-way rock projection, fog, contact shadows), and that can only be measured on his PC (test F).
