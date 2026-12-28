# 7.b: plan for the look

Asked by Ariel, 28 Dec 2026: "a fine first draft but don't look good enough yet, a bit too much like a generic unity game". Steps: 7.a test place (`tools/look/scene.py`, `game/look/`) · 7.b this plan · 7.c research · 7.d improved version side by side with "before". **No level building before he has judged 7.d.**

## What makes "before" generic
1. **No light idea.** Shadows are pure black, lit parts are pure orange, nothing in between. The eye gets no order: what is first, second, third?
2. **One colour.** Stone, ground, wood and fire are all the same yellow-brown.
3. **Flat walls with photos on them.** Joints have no depth, edges are knife-sharp, nothing breaks the outline.
4. **One surface.** Everything is equally dry, equally clean and equally sharp. Nothing shows use, water, soot or age.
5. **Empty air.** No dust, no mist, no visible beam.
6. **No architecture of its own.** Boxes with an arch. Nobody designed this prison.
7. **Outside:** the rock is a printed cloth over a soft shape; grass is toy green; the sky is a flat backdrop.

## Direction in one sentence
**Cold, heavy, wet stone made by people who feared what they locked in; small warm lights that somebody has to keep alive.**
From Skyrim: big simple shapes, cold grey stone against amber, carved bands, mist on the floor, beams of light, weather. From Amnesia: darkness you can almost see into, blue-green shadows, light as safety, wet highlights, clutter that tells who was here.

## Rules
| | Rule |
|---|---|
| Light | Each place has one key light, one weak opposite-coloured fill, one accent at the place to go. Shadows are dark blue-green, never pure black (floor of about 2–3 % grey) |
| Colour | Stone: cold grey, low saturation. Warm colour only from flame, rust, leather, blood, moss-gold. Outside: grey-green, straw, slate; one clear accent |
| Shape | Every wall has depth at three sizes: ribs and pillars (1 m), stones that stand out or are missing (10 cm), chips and joints (1 cm). No straight knife edge |
| Surface | In this order: base scan → joints and height → damp from below → dust on top faces → soot above flames → wear on edges and where feet go |
| Air | Mist low, dust in beams, slightly thicker air far away |
| Things | Three sizes in groups, never evenly spread. Each group answers: who was here, what happened? |
| Picture | Own colour curve: soft highlights, coloured shadows, a little grain and darkening at the edges. Quiet, never a filter |

## What will be tried in 7.d
1. Walls built stone by stone as real geometry, with real depth from the scans.
2. New light: warmer-paler fire, cold fill, light from the stored grid also as *reflection*, so wet stone shines.
3. Surface layers (damp, dust, soot, wear) from position and shape, not painted by hand.
4. Architecture: ribs, carved band, niches, iron, candles, chains, roots.
5. Rock with broken planes instead of soft folds; darker, colder; scree at the foot.
6. Real photographed sky, calmer grass, ground mist.
7. Final picture curve, contact shadows, smoother edges.

# 7.c: research, and what it changes

| Question | Finding | What we do |
|---|---|---|
| Why do some games look like "engine defaults"? | Discussions among developers agree: not the engine, but default light, default materials and well-known assets used unchanged. | Own light, own picture curve, own stone shader, own ornament. No scan is used raw. |
| Skyrim | Critics and its own artists name muted grey-cold colours, weathered wood and stone, Nordic carving, and air you can feel. Its dungeons keep warm lights for doors and the way ahead. | Cold stone; warm = the way or a person. A carved band as our own mark. |
| Amnesia | Light means safety, darkness is active. The Bunker's surfaces live from roughness and dirt masks. | Damp, dust and soot layers; roughness differs inside one stone. |
| Walls | Environment artists (80.lv) shape a handful of stones and assemble walls from them; few bake flat textures for hero walls. | A generator lays every stone as geometry: rounded edges, chips, own tilt, joint 3–6 cm deep, own piece of the scan. |
| Cliffs | Common recipe: Worley "F2–F1" noise stretched upwards for blocks, then cut in strata of different depth. | New rock shape with exactly that; dark slate and lichen scans. |
| Indirect light on wet stone | Baked grids with a main direction can also give a soft highlight. | Second lookup in the mirrored direction. |
| Godot | Panorama sky with a real HDR photo; volumetric fog; colour curve by lookup texture; TAA against shimmer. | All four. SSR left out: rough stone does not need it. |
| Free library | 336 models, 353 stone surfaces and 575 skies fit; I had used about 40. | Chosen by eye from previews: rock_boulder_dry, rock_08, dark_rock_02, lichen_rock, worn_mossy_plasterwall, grey_stone_path; overcast_soil sky; gothic_statue, large_castle_door, treasure_chest, wooden_crate_01, candle holders. |
