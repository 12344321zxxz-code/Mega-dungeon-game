# 7.d result, three critics, and 7.e: look plan 2 (night of 28/29 Dec 2026)

Pictures: same eight cameras, `tools/look.sh before|after outdir`. Three agents judged the same before/after pairs, each with another view and without knowing the others' words.

## What they said
| | Art director (Skyrim school) | Light and horror director (Amnesia school) | Picky player + technical artist |
|---|---|---|---|
| Verdict | "Much less generic, but yes in places" | "Far better, but the light still shows walls more than it leads the eye" | Long list of small fakes; cost 5–8× too high |
| Worst | Room: four walls of equal small stones, all blue | Room has no key light; outside the cliff is brighter than the sky, door comes last | Pale rim on every stone, floating rocks, bare tunnel walls, needle flames |
| Agree on | crypt went from all-orange to **all-sepia**: shadows must turn blue-green · room **too blue**, needs one beam · statue melts into the wall · outside haze hides the entrance · white slivers in the corridor · stones too equal | same | same |
| Keep | corridor (cold/warm, wet floor, figure at the end) · warm arch seen from the cold room · real stone depth, ribs, tomb · readable darkness · moss at the entrance | same + dark right side of the crypt, grain | same + broken cliff outline |
| Bold idea | **The prison faces inward.** The carved braid is a binding rope: it runs from the portal through the corridor and is tied around the tomb. Near the tomb it is cracked, in one place cut through. | **A cloud crosses the sun**: the beam dies, the goblin vanishes, only the corridor candle glows; when light returns, he has moved. | – |

## Decision
Both bold ideas are taken. The rope becomes the mark of the whole dungeon ("follow the rope inward, see it fail"); it also guides the player without a map marker. The cloud is a cheap event and works anywhere with a daylight hole.
Not taken as told: a portal of 9–10 m. The test door leads into a room 4.6 m high; the great portal belongs to the main arch (W18). Here: two leaning monoliths of about 6 m and a broken lintel.

## 7.e: what changes in 7.g, in this order
1. **Colour of darkness.** Shadows blue-green (curve from critic 2, tested by him on stills), base light about 2×, crypt stone neutral, amber only near flames, room much less blue.
2. **One key light per place.** Crypt: fire on the king, niche dark with soot. Corridor: candle at the crypt end, middle dark, figure clear against the light. Room: one beam from the roof to the wall behind the goblin. Outside: door dark, sky brightest, cliff calmer.
3. **Stones in three sizes.** Huge base course (0.8–1.2 m), middle 0.35–0.5 m, small filler only where somebody repaired. About 60 % of the joints filled with mortar. One quiet area per wall (huge slab, plaster, or bare rock).
4. **No pale rim.** Wear only in places; every stone its own edge radius (6–30 mm).
5. **Floor:** slabs of 0.35–2 m, some cracked or sunk, earth between them, worn way from door to door, puddle under the hole.
6. **The rope:** deep (5 cm), unbroken around the crypt, into the corridor, over the door; variants; cracked near the tomb, once cut through; iron chains to the four pillars.
7. **King:** 2.7 m on a plinth, dull weathered stone, soot behind him.
8. **Things that touch the ground:** rocks, grass and rubble sit on the real surface; beam rests on wall and rubble; mace and sword lie; fire has logs, embers, ash; flames are drops, not needles; candelabra burns.
9. **Entrance:** tunnels lined with stone, monoliths, one side collapsed, two braziers; no gables.
10. **Cliff:** larger planes and ledges, lichen −70 %, dark water streaks.
11. **Cost:** rock in 8 m cells; stones with detail levels; stones do not cast shadows, simple hidden shells do; shadows only from sun, fire and lantern. Goal: 2 M triangles per picture.

# 7.f: research for plan 2
| Question | Finding | Used as |
|---|---|---|
| How were such walls really built? | Large, roughly squared stones as the first course; dressed ashlar only at doors, windows and corners; the rest rubble in much lime mortar, often squeezed out and smeared over the face or limewashed (Herefordshire castles site, Historic England, building history pages) | base course 0.8–1.0 m, dressed frames, rubble between, patches of old lime plaster, mortar nearly flush in places |
| Ornament | Borre style (c. 850–950): the **ring-chain**, ribbons that run through rings; found on stone in northern England and the Isle of Man (World History Encyclopedia) | the binding rope: two ribbons held by rings; our own drawing, no copy of a real stone |
| Contrast | Drama is lit about 4:1 key to fill (gamedeveloper.com) | one key per place, fill about a quarter |
| Figures | Foreground read as dark shape against a lit middle ground; light around the corner shows the way (Radiator blog, after Jenssen's "Functional Lighting") | goblin stands before the lit wall; candle marks the corridor |
| Candle flame | The lower part is nearly transparent, not strongly blue; drop shape (artists comparing with a real candle) | new flame shape |
| Detail levels | `ImporterMesh.generate_lods` works from script; threshold can be set per viewport (Godot docs) | stones packed in 3.5 m cells with levels, saved once |
