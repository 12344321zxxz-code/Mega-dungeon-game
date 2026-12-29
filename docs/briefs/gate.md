# Zone "gate": gatehouse G1-G12, roof E1, curtain wall with both breaches, the ground in front (x 150-215)
Files: tools/level/zones/gate.py, game/scripts/zones/gate.gd. REGION for bake: 148,12,180,82
First sight of the game: the player starts at (181,0.2,46.5) looking west (-x) at the gate. It must say "Gates of Hell" without a word: give the face weight (dressed arch ring and jambs at the passage, two great rotten doors on the ground, rusted bent portcullis bars with gaps to walk through at both ends, a few buttresses or corbels, broken battlements, brigher worn stones around the arch, bird droppings), NOT a flat even wall.
Must have: 
- G1 passage: slits, 6 murder holes with light falling through, both portcullises. Something small moves above when you walk below (a pebble falls, a scrape).
- Graffiti wall on the EAST face around the passage: 14-20 writings by many hands, languages (runes, invented signs), colours (red ochre, white chalk, charcoal, faded blue), old under new; hints true and false; a memorial list of names with an own small space, candle stubs and a few old cloth strips. All newly worded. Readable when close (read()).
- G2/G3/G12 goblins (5): home = G3 (coals, five beds against the walls, one watch bed by the door, haunch away from the door, stack of clean extra bowls beside the fire that nobody uses, furniture chopped for firewood from G12). Goblins are peaceful until attacked; talk exists (main.gd people() puts two at G2 — leave them, add the others peaceful). 
- G4 magic-user's room: ruined desk, rotten bed, secret shelf in the north wall (solid door that opens on use): potion, cloak, pale scaly parasol.
- G5 ghost post: Haunt scene (scripts/haunt.gd, class Haunt: `var h := Haunt.new(); h.hud = main.hud; add_child(h)`; it was removed from main.gd and must be added by your zone; it is centred at (163.4,0,54.4)). Dress around it: rusted gear, long-cold fire; rain light through the hole of G9 above.
- G9 rotten floor: a marked weak area that creaks, then breaks when you step on it, player falls to G5 (small damage), and stays open. Solid piece must vanish: make it an own StaticBody + mesh in gate.gd (do not leave the solids of build.py there: use cut() if needed).
- G8: overturned table, garments on pegs, and in the southeast corner the "heap of clothes" (clothes_a) which is a dead woman; pouch with coins and gem.
- G10 gallery with cranks, pile of stones to throw, murder holes (loose stones can be dropped through). G11: wasp nest and wine cask with tool satchel; wasps = small particles/multimesh cloud that hurts a little near the nest when you take the cask.
- Vertical ways: ladder north (climb), spiral south, roof stairs/trapdoors, all usable and checked with coordinates from build.py.
- E1 roof: droppings, broken battlements, pigeons optional; the first high view over the whole canyon to the arch: make sure it is glorious (camera (157,10.6,40) yaw 100).
- G6, G7 almost empty.
