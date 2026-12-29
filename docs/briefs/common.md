# Brief for all zone builders

You dress ONE zone of the surface level of a first-person 3D dungeon game (Godot 4.8). Repo /home/claude/mega-dungeon-game, branch plan. The shell (terrain, buildings, automatic masonry, stored light, creatures, combat, player) exists. You turn your zone into places people remember.

READ FIRST, in this order: docs/01-source-notes.md (places, scale, coordinates), docs/08-look-plan-3.md (colour rules, story, what judges said), docs/09-plan-v3.md (when is a place finished), tools/level/zones/README.md (how to build), tools/level/layout.py (positions), the part of tools/level/build.py about your buildings, tools/look/rooms.py + game/look/after.gd (how the approved test rooms were made). The module's own text: /home/claude/work/sh.txt, pages split by \f (page index = printed list below). Look at the approved target quality: /home/claude/work/look_final2/*.jpg (lower half) and prop sheets /home/claude/work/props/*.jpg.

TASTE (the owner's words: "a mix of epic exploration and the horror of dungeon crawling, not to overdo it in either side"; "tasteful"; "don't overdo it and don't force it"; "more colour, not too much grey and grim"): Skyrim x Amnesia. One main light and one colour idea per place, black somewhere, scatter in 2-3 groups with a reason, empty floor for fighting. Rooms the module calls bare stay bare, but the light and one detail make them worth the walk. No coloured light without a source. No party decoration. Old, worn, never new.

HARD RULES
- Work only in your two zone files, plus: new pictures game/assets/decals/<zone>_*.png, new lines in game/data/talk.json under your own keys, tests/<zone>.json (camera list), new shaders/scripts with your zone name in the file name. If something shared is broken or missing, do not change it: write it into your final report (or work around it in your files).
- No text copied from the module: all in-game writing newly worded, same spirit. No names of real persons.
- Machine: 2 cores, 8 GB, no GPU, other builders work at the same time. Every Godot start through the given scripts (they queue with flock) or `flock /tmp/godot.lock timeout N …`. Never start background engines. Use ZONE=<zone> for your pictures; 960x540, small lists (2-5 views) per run. Python builds: run one at a time.
- build.py writes files that all share: run it only when your solids changed, never leave it broken (test `python3 build.py` runs; a zone file with an error breaks everybody).
- Door openings, corridors and stairs must stay walkable: 0.9 m wide free path at least, no solid props in doorways. Nothing solid in the middle of rooms where fights happen, except what the module puts there.
- Budget per view: < 2.6 M triangles, < 1,500 draws (printed by the picture script). At most 3-4 lights with shadow in one view.
- Check your work with your own eyes: take pictures from eye height (1.65 m above the floor) at the entrance of each place, looking in, and one looking out; Read them; name the three weakest things; fix; repeat. Work until you would show it next to a Skyrim screenshot. Look for: floating or sunk things, black holes, z-fighting, stones sticking into doorways, too dark (nothing readable) or flat light, repeated props.
- Commit your files often: `git add <your files>; git -c user.name=Claude -c user.email=noreply@anthropic.com commit -m "..." -- <your files>`. Never push, never rebase, never `git add -A`.
- Limit: about 25 picture rounds. Finish everything roughly first (every place has light, dressing, one own detail), then polish the hero places.
- You cannot ask the owner. Decide and note it.

FINAL REPORT (short): per place one line (idea, own detail, finished or weak), events/finds list with coordinates, what is missing in shared code, picture paths of your 6-10 best final views (save them to /home/claude/work/final/<zone>/).

Pages in sh.txt (index after split by \f): 15 = 0A overview, shrine, 16 = 0A Coal, 18 = 0A ROOM KEY, 19 = 0B overview, hot spring, 20 = 0B pool, fetch-lights, 22 = 0B ROOM KEY, 23 = 0C overview, graffiti, 24 = 0C graffiti, phantasm, items, 26 = 0C ROOM KEY, 5 = history, 6 = history, 9 = factions

# UPDATE 14:30 — go on from what is there
- The token limit stopped everybody. Your files are committed. Go on from their state; do not start again.
- MEMORY: the machine killed renders of the whole level (8 GB). Always use ZONE=<zone>; only your zone's stones are then loaded (ALLSTONES=1 loads all; avoid). Never more than 5 views per run. A view with more than 3.5 M triangles can kill the engine.
- Zone.put(): small things now vanish earlier (9 m + 22 x size) and things under 0.42 m throw no shadow; lamps draw shadows only within 13 m. Use `far` bigger only for landmarks. No shadow lamp without need: max 3 per view.
- tools/import.sh now really applies compression; wall pictures are cut to 512 px on the long side (names/verse/tally in the file name: 1024). Draw decals no larger than needed.
- Owner's taste, again: cliffs cool grey; NO big coloured cloths, curtains, banners; "tasteful, don't force it".
- Be economical: at most 10 more picture rounds, read each picture once, no long code dumps in your output. Order: (1) everything loads without script errors, (2) every place on your list exists and is walkable, (3) fix the three worst visible faults of each hero place, (4) final views + report. Finish within about 75 minutes.

## UPDATE 20:15 (29 Dec): the last round. Read this first
- The cliffs were rebuilt from the height lines of the printed maps (`tools/level/contours.py`). Walls stand elsewhere than before. Light, plants, stones, paths and your packs were made again and committed. Check everything of yours that touches rock (dens, ledges, cave mouths, waterfall, trail, wall writing, things that lean or hang).
- The machine has 6 GB of swap now. The whole level can be shown (`tools/tour.sh outdir names`), about 3.5 minutes to load. With `ZONE=yours` it is faster. Still ONE Godot at a time (flock is in the scripts).
- Ariel's words that count: "Make sure to stick to the visual level you showed me at the end of step 7" (pictures: /home/claude/work/look_final2/*.jpg, lower halves), "be tasteful about it", "don't overdo it and don't force it", "The cliffs looked better b4" (cool grey slate, pale lichen), "remove the curtain and red thing" = no big coloured cloths or banners anywhere, and "a mix of epic exploration and the horror of dungeon crawling".
- Finish, do not start new big things. Order: 1 faults a player meets (floating, sunk, blocked way, wrong text, missing stones), 2 the weakest of your rooms brought to the level of the best, 3 cost (< 2.6 M triangles and < 1,500 draws per view as the tour prints them, inside < 1.7 M).
- Be sparing: at most 6 picture runs, small sheets (tools/sheet.sh), no long outputs in your context.
- You may change ONLY your zone files, props, tests and lists. Shared files: tell me what to change. No pushing to GitHub, no network, no commits (I commit).
- End: 6 to 10 final pictures in /home/claude/work/final/<zone>/ (960x540), a check that your walk test passes, and a report of at most 15 lines: what is done, what is still weak, what I must do in shared files.
- **Your rooms are darker and emptier than the approved ones.** Mean brightness (0 to 1) of the approved pictures: crypt .18, corridor .09, goblin room .15 and .19. Of the level today: goblins .10, ghosts .08, upper floor .06, hall .04. I raised the eye inside from 1.45 to 2.1 (world.gd). The rest is yours: every main room needs what the approved rooms have: ONE clear light with a source (a sun shaft through a hole or window that falls on a wall, a fire, candles), a cool side against the warm side, plaster remains or a painted band, one big shape (beam, arch, tomb), a tidy group of things at its foot. Aim for .10 to .19, with real dark corners left. Firelight: soft amber as in the approved goblin room, not deep orange red over the whole room.
