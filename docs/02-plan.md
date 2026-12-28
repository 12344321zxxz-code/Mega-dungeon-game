# Plan, version 1 (rudimentary)

Status: end of step 2. Items marked **(test)** are guesses that steps 4–8 must prove or replace.

## 1. The goal

Walk into the canyon of Stonehell in first person, explore every place on the surface level, and stand at the top of the stair that goes down into the dark.

Long-term goal: the full dungeon, playable, with simple characters to talk to and Dark Messiah-style combat. Every choice now must leave that road open.

**This level is done when:** all 47 places are there, can be reached and pass the checklist in section 6; the animated creatures in section 4 are alive in it; the player can fight with sword, kick and thrown objects; it starts with a double-click on the PC and runs smoothly.

## 2. The look

**Epic exploration and dungeon-crawl horror, mixed. Neither may take over.** (His direction.)

The two feelings feed each other. The horror works because the world is worth exploring; the exploration is exciting because the dark is a real threat. The canyon leans to wonder and the interiors lean to dread, but each side always holds some of the other:
- **Dread in the open:** the far dark arch, the empty gatehouse slits, a cold patch near rooms E10–E12, the long shadow that reaches you first.
- **Wonder in the dark:** the 9 m vault above the stair, a cave wall of glittering gypsum, steam and brass at the hot spring, red beetle light, writing that glows when your lantern is off.

*Too much horror:* everything black, constant scares, the player wants to leave. *Too much epic:* a sunny postcard, the dungeon is just a place to loot. The critic checks for both. Horror comes from place, sound and expectation, not jump scares.

| | Canyon (leans Skyrim) | Interiors (lean Amnesia) |
|---|---|---|
| Light | Low sun, long shadows, cool shade, mist at the pool | Dark, but with something to go towards: a fire, a slit of daylight, a glow. Your lantern does the rest |
| Colour | Pale limestone, dry gold-green grass, dark pines | Brown-black, wet grey, one warm source |
| Feeling | Big, old, quiet, lonely | Tight, close, "something was here" |
| Sound | Wind, falling water, birds | Drips, creaks, breath, far noises |

**Real-world anchors**
- The *latomie* of Syracuse, Sicily: limestone quarries with sheer cliffs, used as a prison for captured Athenians in 413 BC, later overgrown. It is almost exactly this place.
- Late 13th-century gatehouses: long passage, murder holes, double portcullis.
- The book's own cover: a barred gate, hard sunlight through the bars, long shadows, two skulls.
- 1980s D&D ink art for creature shapes and props.

**Starting points for the look** (change them if a test shows something better)
- One hand made it all: downloaded parts get our materials, dirt and light, so no pack is recognisable.
- Each room can answer: what was it for, who used it last, what is left?
- Four layers of time (see source notes, section 1).
- Dark but readable. The lantern can be switched off.
- Leave floor space to fight and to look.

## 3. Technology (provisional)

**First choice: Godot 4.8, exported as a normal program** for Linux (your PC) and Mac. **(test)**

Reasons:
- Free and open source, and everything is stored as text files. Agents can build, change and check it without clicking in an editor.
- Real sunlight, bounce light, volumetric fog, physics, animation and navigation are built in. All are needed for the long-term goal.
- **Tried here:** the full-quality renderer runs in this workspace without a graphics card (a very simple scene, about 0.5 s per frame at 960 × 540). So agents can look at their own work, slowly.

Other options to compare in step 4: three.js in a desktop shell, and Unreal (best look, but too heavy for 8 GB of memory and cannot be built here).

**Tools reachable from the workspace:** Blender 5.3 as a Python library (models by script), ambientCG and Poly Haven (free scanned rock, stone, wood, skies), Quaternius, OpenGameArt, Freesound. Kenney is blocked. Licences must be checked per file and listed in `CREDITS.md`.

**Target machine:** i7-4790, GTX 1650, 8 GB memory, 1080p. Goal: **60 frames per second**, less than 3 GB of video memory.
The real speed can only be measured on that PC, so we build a one-click benchmark in round 1, ship Low/Medium/High settings, and stay under these limits for any view (first guess, corrected by the benchmark):
1.5 million triangles, 1,500 draw calls, the sun plus 4 lights with moving shadows, 2 GB of textures.

**How the level is made**
- One data file holds the **shell**: rooms, doors, heights, links. A builder script makes it. Each place then has **its own dressing file, made with care, which the builder never overwrites**. That is how every room stays personal.
- The terrain comes from the traced map contours.
- Buildings come from **kits**: small sets of parts on a 1.5 / 3 m grid. Bethesda made more than 400 dungeon cells in Skyrim from seven kits, with two kit artists. That is the only way a mega-dungeon is possible.
- Reviews also use a moving-camera sequence, because still pictures hide shimmer and blur.
- Automatic checks on every build: all places reachable, no room breaks through the cliff, no holes in walls, no floating props, budgets respected, screenshots from fixed cameras.

## 4. Combat and characters

- Core verbs: light and heavy swing, block, **kick**, pick up and throw, lean on the environment.
- The kick is the most important part. The place gives us the rest: murder holes, a spiked pit, a rotten floor, a cliff trail, a scalding pool, loose stones, campfires.
- **Arkane's lead said they finished combat too late, and their levels never fully fitted it.** So we make a grey-box combat room in the *first* test rounds, before the level is built. Its sizes decide corridor width, ledge height and room clearance.
- Their other lessons: be generous with hit detection, because players cannot judge distance in first person; exaggerate the animations; aim the kick at the centre of the view.
- Enemies have morale and can run. Goblins and Coal can react without a fight. "Talking" is short: a look, a gesture, a few lines, a trade.

**Creature scope.** Every rig costs a lot, so not everything is animated:
- **Animated (6 rigs):** goblin (also used for the kobold, with a different head and skin), Coal, skeleton, human (brigands and ghosts), four-legged hunter (wolf, lion), spider.
- **Simple motion:** stirge, bats, birds, rabbit, deer, wasps, beetle, centipede, fetch-lights, slime.
- **Only heard or found:** raccoon, cobra. The lion is home only sometimes, so its empty den with fresh signs comes first.

Order: **goblin** (person-shaped, fights, talks), **Coal** (animal, mood), skeleton, then the rest.
Free low-poly creature packs look cheap next to realistic rock. Use such packs for *movement data* and look for, or make, better bodies.

## 5. The path through the level

To be tried in grey boxes before anything is final.

1. **Outside the gate, morning.** Cliffs, a broken wall, a black passage. Graffiti of a hundred dead parties. Choose: the passage, or over the rubble at either end.
2. **The passage.** Slits and holes watch you. Something small moves above. Then the canyon opens: light, grass, falling water, and at the far end, small and black, the arch. *Awe and threat in one picture.*
3. **Freedom.** Rabbit, ruins, shrine, bear, water. Behind you, the gatehouse doors now stand open to you: ghosts below, goblins in the back room, a floor that breaks, and the roof, with the first high view of everything.
4. **The optional dark:** cold rooms, caves, the hidden base. Each holds one threat and one wonder.
5. **The arch.** The verse, the hall, the stair, black.

**Time of day.** Design for one fixed hour first. But most of what is frightening here belongs to the night (goblins, kobolds, stirges, fetch-lights), so test a dusk or night state in round 2, not at the end.

**Fear is a feature with its own work:** sound from the start (not as polish), lantern rules, one threat you hear before you see, and places where nothing happens. Round 2 must hold one *finished* frightening room.

## 6. Steps

| Step | Work | Result |
|---|---|---|
| **1–2** ✔ | Read; first plan | These two files |
| **3** | Look through the first two 3D repos for anything useful | A short list of parts or tricks worth taking. **Their rules and habits do not carry over.** If something does not fit this game, it stays there |
| **4a** | Test box in Godot: fixed cameras, compare screenshots, budget meter | One command makes comparison sheets |
| **5a** | Tests, round 1 (below) | Numbered pictures with a verdict |
| **4b–6a** | Conclusions, open questions, tool research, plan v2 | Engine and look decided |
| **5b** | Round 2: 40 m of canyon, one finished room with sound and fear, demo goblin, grey-box combat, grey-box of the whole path | First thing that feels like the game |
| **4c–6b** | Second round of conclusions, plan v3 | Kits, budgets and data format frozen |
| **7** | Build in playable milestones: **(a)** gatehouse and wall → **(b)** arch and stair hall → **(c)** east canyon → **(d)** west canyon → **(e)** full pass and speed | A build he can start after every milestone |

**A place is finished when:** you can walk in and out; its light has one clear idea; it answers the three questions in section 2; it has its own sound; it has one detail found nowhere else; nothing floats, clips or shimmers; it is inside the budget; the critic cannot name a weakness worth a rebuild.

**Round 1 tests**

| # | Question | Compared |
|---|---|---|
| 1 | Cliffs that look good at 2 m, 15 m and 80 m | Shaped terrain with scanned materials / placed scanned rocks / Blender-made rock pieces |
| 2 | Prison stonework | Flat with detail texture / real modelled blocks / mix |
| 3 | Light outside | Sun hours; real-time or pre-computed bounce light |
| 4 | Light inside | Lantern only / fire / daylight through slits; how dark is too dark |
| 5 | Grass, pines, water | Density against speed |
| 6 | Scale | Corridors at 1.0× and 1.2× |
| 7 | A person-shaped creature | Free rigged models with our materials / made in Blender |
| 8 | Sword and kick on a dummy | Reach, timing, room needed. *Agents cannot judge feel; he can.* |
| 9 | One-click benchmark for his PC, exported as a real program | Bounce light real-time / pre-computed, grass, fog |

## 7. How agents work

- **Lead** (keeps the plan, the look and the data format). **Builders** (one area each, separate files, so no conflicts). **Critic** (new each time, has not seen the work being made, judges only screenshots and a walk-through against section 2 and against reference photos).
- Nothing is accepted without a screenshot from a fixed camera. The critic must name the three weakest things in every round.
- At most 3 builders at once, with **one shared render queue**. The workspace has 2 processor cores and rendering is slow.

## 8. Risks

| Risk | Answer |
|---|---|
| Rock and cliffs look fake. This is the biggest visual risk, because the canyon is mostly rock. | Test 1 comes first. No level build until it passes. |
| Animated people look cheap | Few creature types, good light, dark places. Goblin tested in round 2. |
| Runs badly on the real PC | Budgets, quality settings, benchmark. He may run the benchmark once (about 2 minutes). Work does not stop to wait for it; without it we build for the Low setting first. |
| Too big: 47 places | Hero / main / minor grades. The level is complete at every stage and only gets richer. |
| Work is lost when a session ends | Everything is committed often. These files are enough for a new session to continue. |

## 9. Rights

This is a personal project based on books he owns. The module and rulebooks are copyrighted.
- No PDFs, map images or copied text in the repo. `.gitignore` blocks them.
- In-game text (graffiti, verse, notes) is written new, in the same spirit.
- The game is not to be published or sold under the Stonehell name.
- The repo is **public** at the moment. Nothing is pushed until he makes it private or says public is fine.

## 10. Open questions for the next steps

1. Is Godot the right engine? Decide on what this game needs, not on what the old projects used.
2. Bounce light in real time or pre-computed, on a GTX 1650?
3. Which free animation sets are good enough for sword, kick, goblin and bear?
4. How do we get large builds to him: GitHub Releases?
5. Can we load the dungeon below without a loading screen later?
