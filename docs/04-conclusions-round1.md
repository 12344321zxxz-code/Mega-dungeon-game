# Step 4: conclusions of test round 1

Run again with `SCENE=tests/compare.tscn tools/shoot.sh - outdir 800x450` (scene `game/tests/compare.gd`).

## Verdicts

| Test | Compared | Verdict |
|---|---|---|
| 1 Cliffs | (a) solid carved from the map, covered with scans · (b) the same with 26 scanned rock models set in | **(a) wins.** Set-in models float, clash in colour and add about 1 M triangles. Weak points of (a): soft at 2 m; the pattern repeats on the far west wall at 80 m. |
| 2 Stonework | true solid walls with world-projected scans | Good at every distance. The two doorways in "cut" stone (E2, E10) look like brown boxes: rebuild. Modelled single blocks were not compared; not needed so far. |
| 3 Sun | dawn 13°, morning 34°, noon 57° | **Morning, but lower (about 25°).** Dawn has the best mood, but floor detail drowns. Noon is flat. |
| 4 Darkness | lantern off / weak / middle / strong, in hall and guard room | Off = truly black with a hint of grey daylight: right. Middle is right for rooms of 6 m. The 9 m hall needs the strong one to show its size. **One lantern with a longer, softer fall-off** instead of two strengths. Everything is one orange: make the flame paler, keep the cold daylight. The lantern paints a bright ball into the fog: remove. |
| 5 Plants | card trees (7 M → 3 k triangles), 80,000 grass tufts | Looks good. Too heavy: see below. |
| 6 Scale | corridor widened from 1.5 to 2.2 m by thinner outer walls | Reads as a real corridor. Fight test comes in round 2. |
| 7 Creature | | Carried to round 2 (being built). |
| 8 Sword and kick | | Carried to round 2. |
| 9 Benchmark | | Carried to round 2: must be a real exported program. |

**Speed is the main problem.** 3–7 M triangles and up to 2,000 draw calls per picture, against our limit of 1.5 M and 1,500. The guard room, with four walls around it, still draws the whole canyon. Nothing hides what is behind walls, and nothing has detail levels.

## Question topics and answers

| # | Question | Answer | Basis |
|---|---|---|---|
| Q1 | How do we stop drawing what walls hide? | Godot occlusion culling: simple blocks, tested on the processor. Works best indoors with many small rooms, which is what we have. We already own perfect blockers: the wall and rock solids, at coarse size. Bake detail levels for terrain **once, offline**, not at start. | Godot docs, occlusion culling and 3D performance |
| Q2 | Shadows cost a second drawing of everything. | Fewer, larger shadow cells; grass casts none; far trees cast from a simple shape; shadow distance 170 → 90 m. | own measurement |
| Q3 | How do we remove the repeating rock pattern? | Hex tiling removes it fully but costs about a third more, and we already use 3 projections × 4 scans. Use **two scales + rotation of the second sample + large colour patches**. Hex tiling only for the "High" setting, if at all. | godotshaders.com (Mikkelsen hex tiling; stochastic triplanar reports a 30–35 % drop) |
| Q4 | Rock is soft at 2 m. | Add a fine detail layer (0.6 m tile, light and dark plus bumps) that fades out after 8 m. | common practice, to be tested |
| Q5 | What makes a sword hit feel heavy? | Several small things together: hit stop 0.04–0.08 s light and 0.10–0.18 s heavy, counted in real time; shake that grows with the square of the force; reaction in the direction of the blow; sound on the exact frame; swing trail (Trail3D is built in). Each needs a switch so it can be judged alone. | Godot forum tutorials, 2026 |
| Q6 | Kicked enemies: physics or animation? | **Not active ragdolls.** Several people report broken results in 4.4–4.7. Use: push the body as one object with real speed, play a fall animation, test walls, edges and hazards on the way; loose ragdoll only at death, as a later option. | Godot forum threads |
| Q7 | First-person arms? | Free packs are cartoonish or low quality, good ones cost money. **Make our own from the same human base as the creatures.** Same skin, same light. | OpenGameArt, itch.io, Fab, CGTrader |
| Q8 | How dark? | People's screens differ a lot, and "too dark to search" is a common complaint. Keep places dark but lead the eye: a pale rim of daylight, a glow, wet highlights. Add a brightness setting with a test picture. No automatic exposure, because it removes darkness. | Amnesia post-mortem; player reports |
| Q9 | How does he get it? | Linux: one folder, start the file. Mac: signed "ad hoc", so the first start needs one pasted command (`xattr -dr com.apple.quarantine …`). Size below 2 GB fits a GitHub release. | Godot docs, macOS |
| Q10 | Can the dungeon below load without a stop? | Later. The stair is 30 m long and curved: a natural place to load. | design |

## Tools chosen

Godot 4.8 · numpy + scikit-image (rock from a solid) · manifold3d (buildings) · own C++ light bake · Blender 5.3 library (thinning) · creature kit with MakeHuman base · Poly Haven scans.
Considered and dropped: real-time global light (too heavy, leaks into caves), scanned cliffs as set pieces, ready-made creature packs, active ragdolls.

## Kept for later
- **MapSynth** (github.com/xirtus/Mapsynth, MPL-2.0; found by Ariel): makes tileable rock, bark and ground textures from maths, at any size and seed, with Poly Haven file names. Not used now: its author says it looks artificial at arm's length, which is the distance where our rock is weak. Plan B if the cliffs still repeat: make several seeds of one rock. The licence of its output is not stated; ask or check first.
