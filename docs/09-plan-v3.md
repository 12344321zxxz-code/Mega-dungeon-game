# Plan, version 3 (step 8, 29 Dec 2026): how the level gets built

Decided and not open any more: engine (Godot 4.8), look (docs 06–08), baked light, creatures, combat base, map and heights (`tools/level/layout.py`).
Open until he plays it on his PC: real speed, feel of combat, sound balance.

## 1. The idea in one line
The generators make the **building**; a hand-written file per zone makes the **place**. No place is finished by a generator alone.

## 2. How the pieces fit
| Step | File | Makes |
|---|---|---|
| 1 | `tools/level/layout.py` | all rooms, doors, heights, paths (only place for positions) |
| 2 | `terrain.py` | rock and ground, now with large broken planes and ledges |
| 3 | `build.py` | true solids of all buildings: shadows, collision, stored light, blockers. Seen from the front they are only the mortar |
| 4 | **`mason.py`** (new) | finds every flat piece of masonry in those solids and lays single stones on it; vault facets become courses; style per building |
| 5 | **`zones/*.py`** (new) | what people added by hand: frames, plaster, carved rope, beams, rubble, fires, chains |
| 6 | `bake.py` | stored light (sun, sky, bounce, fires) |
| 7 | `scatter.py` | trees, grass, stones, leaves |
| 8 | `game/look/pack.tscn` | detail levels, once |
| 9 | **`game/data/places/*.json`** (new) | props, lights, sounds, creatures, texts and small events of every place |
| 10 | `navbake`, `tools/check_all.sh` | walkable map + automatic checks |

## 3. Zones and order
Playable after every milestone. Colour script: see doc 08.
| Milestone | Places | Must have |
|---|---|---|
| **a** Gatehouse | G1–G12, E1, wall | graffiti wall, goblins that can talk, ghost post, breaking floor, first high view |
| **b** Arch | W18, stair | rope from the arch to the shaft, ribbons, verse, black hole |
| **c** East canyon | E2–E17 | chalk writing in the dark, beetle light, shrine, cold rooms, Coal |
| **d** West canyon | W1–W17 | copse, pool and spring, caves, hidden base with throne |
| **e** Whole | – | day/dusk choice, sounds, speed, checks, program for Linux and Mac |

## 4. When is a place finished?
1. You can walk in and out (checked by the walkable map and a robot walk).
2. One main light, one colour idea (doc 08), black somewhere.
3. The three questions are answered: what for, who last, what is left.
4. One detail found nowhere else.
5. Own sound.
6. Nothing floats, cuts through or flickers (looked at in pictures from eye height).
7. Under 2.6 M triangles and 1,500 draw calls in any view.
8. A judge who has not seen it being made cannot name a fault that is worth a rebuild.

## 5. Small systems that the module needs
| System | Where used |
|---|---|
| Light off = something appears | chalk writing E2 (glows only in the dark), glow from E5 |
| Room that stays dim | E11: lantern is weak there |
| Rotten floor breaks | G9 → G5 |
| Loose stones / open pit | E15 rubble, W16 pit, murder holes |
| Peaceful until provoked | Coal, kobolds, goblins; gift of food |
| Drop from the ceiling | crab spider W6 |
| Re-forming skeletons | E11 when you come back |
| Reading | graffiti, verse, notes: own words, shown as text when you look close |
| Finds | few, small, real: coins, potion, tools; a simple bag |
| Traps with humour | sandbag door W14 |

## 6. Work split
Lead: pipeline, light, joining, checks. Builders (agents): one zone each, only in their own files (`zones/<zone>.py`, `places/<zone>.json`). Judges: new agents, pictures only. One render at a time (`flock /tmp/godot.lock`).

## 7. Risks
| Risk | Answer |
|---|---|
| 70,000 stones are too heavy for the GTX 1650 | detail levels; fewer points on far outside walls; view limits in every room; quality setting "Low" draws the plain solids beyond 25 m |
| Memory 8 GB | packed meshes, textures compressed; measure at start |
| Everything looks the same | colour script, one own detail per place, bare rooms stay bare |
| Session ends | commit after every step, STATUS.md first |
