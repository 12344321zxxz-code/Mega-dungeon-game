extends Zone
## Gatehouse G1-G12, roof E1, wall and breaches. Stone, wood and iron laid by hand: tools/level/zones/gate.py
const F2 := 4.2; const RF := 8.2
const EAST := Vector3(1, 0, 0); const DAY := Color(.86, .93, 1); const SUNC := Color(1, .90, .74)
const WHITE := Color(.93, .90, .82); const RED := Color(.36, .085, .045); const COAL := Color(.045, .042, .04); const BLUE := Color(.13, .23, .38); const CUT := Color(.62, .60, .54)
var floor_body: StaticBody3D; var floor_node: Node3D; var floor_t := 0.0; var floor_said := false; var floor_gone := false; var creak := 0.0
var wasps: ShaderMaterial; var angry := 0.0; var sting := 0.0; var birds: Array[Dictionary] = []; var cranks := 0

func build() -> void:
	boxes(); stone_colours(); face(); passage(); goblins(); mage(); ghosts(); empty_rooms(); common_room(); barracks(); gallery(); wasp_room(); old_camp(); roof(); breaches(); land(); dull_ferns(); quiet_rooms(self)
	for m: Mob in Mob.all: if World.indoors(m.position): for mi in m.meshes: mi.layers = 4; mi.visibility_range_end = 24.0

# ------------------------------------------------ helpers
## the gatehouse has its own stone: darker, less moss, dark water streaks. The ring of the gate stays pale
func stone_colours() -> void:
	var own := {}; var dup := func(k: String, m: String, q: Dictionary) -> void: var s: ShaderMaterial = world.mat_of(m).duplicate(); own[k] = s; for a: String in q: s.set_shader_parameter(a, q[a])
	dup.call("front", "front", {"moss": .42, "damp": .95, "damp_h": 1.5, "tone_a": Vector3(.215, .212, .20), "tone_b": Vector3(.25, .23, .195), "tone_c": Vector3(.145, .15, .15)})
	dup.call("door", "timber", {"moss": .5, "dust": .4, "damp": .7, "damp_h": .9, "tone_a": Vector3(.23, .205, .18), "tone_b": Vector3(.20, .175, .15), "tone_c": Vector3(.15, .14, .13)})
	dup.call("ring", "shrine", {"moss": .35, "tone_a": Vector3(.42, .39, .33), "tone_b": Vector3(.44, .40, .32), "tone_c": Vector3(.33, .315, .28)})
	dup.call("rope", "carvedf", {"moss": .35, "tone_a": Vector3(.36, .335, .28), "tone_b": Vector3(.36, .33, .27), "tone_c": Vector3(.30, .28, .24)})
	own.gin = keep_light_in(world.mat_of("gin")); own.floor = keep_light_in(world.mat_of("floor"))
	for n in world.get_children():
		if not str(n.name).begins_with("Stones"): continue
		for mi: MeshInstance3D in n.get_children():
			var bc := mi.mesh.get_aabb().get_center(); var x := bc.x; if x < 146: continue
			if x > 155.5 and x < 169.6 and bc.y < 8.0 and not (bc.z > 42.5 and bc.z < 50.5 and bc.y < 4.0): mi.visibility_range_end = 19.0 # rooms are not drawn from outside
			match str(mi.get_meta("mat")):
				"front": mi.material_override = own.front
				"shrine": mi.material_override = own.ring
				"carvedf": mi.material_override = own.rope
				"gin": mi.material_override = own.gin
				"floor": mi.material_override = own.floor
				"timber": if x > 171.2: mi.material_override = own.door
				"iron": if x > 155.8 and x < 169.6: mi.layers = 4
## the stored light has cells of one metre: beside the outer walls a cell reaches into the open, and floors get a bright edge. Read it a little further inside
static var inner_shader: Shader
func keep_light_in(m: ShaderMaterial) -> ShaderMaterial:
	if not inner_shader:
		var c := m.shader.code; inner_shader = Shader.new(); inner_shader.code = c.replace('"gi.gdshaderinc"', '"res://shaders/gi.gdshaderinc"').replace("EMISSION=ALBEDO*gi(wp,N,n)*ao+gi_spec(wp,", "vec3 gp=wp; if(wp.y<4.1&&wp.z>25.&&wp.z<68.){ if(wp.x>156.2&&wp.x<157.1&&abs(wp.z-34.4)>1.&&abs(wp.z-58.9)>1.&&abs(wp.z-46.5)>3.1) gp.x=157.1; if(wp.x>168.4&&wp.x<169.3) gp.x=168.4; if(wp.z<26.6) gp.z=26.6; if(wp.z>66.4) gp.z=66.4; } EMISSION=ALBEDO*gi(gp,N,n)*ao+gi_spec(gp,")
	m = m.duplicate(); m.shader = inner_shader; return m
## a flat mark on a floor: pictures as decals turn into grey squares when seen from the side
func flat(tex: String, x: float, y: float, z: float, w: float, col: Color, yaw := 0.0, glow := 0.0) -> void:
	var t: Texture2D = load("res://assets/decals/gate_%s.png" % tex); var q := PlaneMesh.new(); q.size = Vector2(w, w * t.get_height() / t.get_width()); var m := StandardMaterial3D.new(); m.albedo_texture = t; m.albedo_color = col; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR; m.alpha_scissor_threshold = .38; m.roughness = 1.0; m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if glow > 0: m.emission_enabled = true; m.emission = col * glow; m.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY; m.emission_texture = t
	q.material = m; var mi := MeshInstance3D.new(); mi.mesh = q; mi.position = Vector3(x, y, z); mi.rotation_degrees.y = yaw; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.visibility_range_end = 26; add_child(mi)
## simple boxes from gate.py: collision, and shadow where the seen stones throw none
func boxes() -> void:
	var f := World.L + "gate_col.json"; if not FileAccess.file_exists(f): return
	for q: Dictionary in World.jload(f):
		var b := StaticBody3D.new(); var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(q.s[0], q.s[1], q.s[2]); c.shape = s; b.add_child(c); b.position = Vector3(q.p[0], q.p[1], q.p[2]); b.rotation_degrees = Vector3(q.r[0], q.r[1], q.r[2]); b.set_meta("mat", "beam" if q.mat == "wood" else "stone"); add_child(b)
		if int(q.shadow) == 1: var mi := MeshInstance3D.new(); var m := BoxMesh.new(); m.size = s.size * .96; mi.mesh = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; b.add_child(mi)
## stones that can move: written by gate.py beside the big file
func pieces(file: String) -> Node3D:
	var n := Node3D.new(); add_child(n); var f := World.L + file; if not FileAccess.file_exists(f + ".json"): return n
	var raw := FileAccess.get_file_as_bytes(f + ".bin")
	for m: Dictionary in World.jload(f + ".json"):
		var o := int(m.o); var nv := int(m.nv); var a := []; a.resize(Mesh.ARRAY_MAX); a[0] = raw.slice(o, o + nv * 12).to_vector3_array(); o += nv * 12; a[1] = raw.slice(o, o + nv * 12).to_vector3_array(); o += nv * 12
		var cb := raw.slice(o, o + nv * 4); o += nv * 4; var col := PackedColorArray(); col.resize(nv)
		for i in nv: col[i] = Color8(cb[i * 4], cb[i * 4 + 1], cb[i * 4 + 2])
		a[Mesh.ARRAY_COLOR] = col; a[Mesh.ARRAY_TEX_UV] = raw.slice(o, o + nv * 8).to_vector2_array(); o += nv * 8; var ix := raw.slice(o, o + int(m.ni) * 4).to_int32_array()
		for i in range(0, ix.size(), 3): var s := ix[i + 1]; ix[i + 1] = ix[i + 2]; ix[i + 2] = s
		a[Mesh.ARRAY_INDEX] = ix; var am := ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); var mi := MeshInstance3D.new(); mi.mesh = am; mi.material_override = world.mat_of(m.mat); n.add_child(mi)
	return n
func solid_box(p: Vector3, s: Vector3, parent: Node3D = null, mat := "stone") -> StaticBody3D: var b := StaticBody3D.new(); var c := CollisionShape3D.new(); var q := BoxShape3D.new(); q.size = s; c.shape = q; b.add_child(c); b.position = p; b.set_meta("mat", mat); (parent if parent else self).add_child(b); return b
## writing: w metres wide, height from the picture. z, y = middle, on the east face unless said otherwise
func wr(tex: String, z: float, y: float, w: float, col: Color, k := .8, turn := 0.0, x := 171.06, dir := EAST) -> Decal: var t: Texture2D = load("res://assets/decals/gate_%s.png" % tex); return scrawl("gate_" + tex, x, y, z, dir, w, w * t.get_height() / t.get_width(), col, k, 0.0, turn)
func soft(x: float, y: float, z: float, e: float, reach: float, col := DAY) -> OmniLight3D: return lamp(x, y, z, col, e, reach, false, 0, 1.0, .3)
## light through a hole without the cost of a shadow
func ray(from: Vector3, to: Vector3, e: float, angle: float, reach: float, fog := 1.5, shadow := false, col := DAY) -> SpotLight3D: var s := beam(from, to, col, e, angle, reach, fog); s.shadow_enabled = shadow; return s

## find() with something that happens when it is taken
func find_do(x: float, y: float, z: float, what: String, n: int, text: String, node: Node3D, hint: String, more: Callable) -> void:
	var k := spots.size(); find(x, y, z, what, n, text, node, hint)
	if spots.size() > k: var c: Callable = spots[-1].call; spots[-1].call = func() -> void: c.call(); more.call()

# ------------------------------------------------ the face
func face() -> void:
	# many hands. Old under new
	wr("giant", 36.6, 4.35, 4.4, CUT, .42)
	wr("hope", 38.35, 3.20, 3.6, BLUE, 1.0); wr("six", 34.95, 3.12, 2.9, RED, .97); wr("horse", 34.75, 2.60, 2.2, COAL, 1.0, -2)
	wr("map", 39.75, 2.18, 1.35, WHITE, .95, 3); wr("small", 37.55, 2.52, 2.6, COAL, 1.0, 1); wr("wine", 37.95, 2.02, 1.7, WHITE, .95); wr("dice", 36.15, 2.10, 1.75, WHITE, .95, -3); wr("ruby", 34.2, 2.16, 1.6, WHITE, .9, 2)
	wr("elf", 36.25, 1.58, 1.5, Color(.13, .33, .36), .97); wr("crew", 38.2, 1.55, 1.9, WHITE, 1.0); wr("not", 37.35, 1.42, .95, COAL, 1.0, 5); wr("apes", 34.3, 1.62, 1.9, RED, .97, -3); wr("ape", 32.9, 2.75, 1.15, RED, .95, 4)
	wr("hands_old", 31.7, 2.45, 1.7, RED, .60); wr("hands_new", 31.7, 1.60, 1.6, RED, 1.0)
	wr("tally_in", 41.8, 2.02, 1.65, WHITE, .95, 0, 172.48); wr("tally_out", 51.2, 2.80, 1.5, WHITE, .95, 0, 172.46); wr("lamp", 51.2, 2.08, 1.95, WHITE, 1.0, 1, 172.48); wr("bear", 51.2, 1.52, 1.85, RED, 1.0, -2, 172.49)
	# those who did not come back
	wr("went", 54.5, 3.02, 2.9, BLUE, 1.0); wr("names0", 55.65, 2.02, 1.12, WHITE, .97); wr("names1", 54.45, 2.0, 1.12, WHITE, .95); wr("names2", 53.3, 2.02, 1.08, WHITE, .97)
	wr("dwarf", 60.9, 2.45, 1.5, COAL, .85); wr("gold", 61.3, 1.72, 2.3, WHITE, .9, 2); wr("rooms", 63.9, 2.55, 2.6, COAL, 1.0, -1); wr("brother", 63.7, 1.75, 1.9, WHITE, .75); wr("well", 66.3, 2.2, 2.2, WHITE, .9, 3)
	for q: Array in [[44.9, 7.0, 1.6], [48.3, 6.9, 1.7], [36.2, 7.3, 2.0], [56.2, 7.4, 2.2], [63.5, 7.2, 1.9], [30.0, 7.3, 1.8]]: wr("streak", q[0], q[1], q[2], Color(.70, .69, .63), .75, 0, 171.1 if absf(q[0] - 46.5) > 3.2 else 172.05)
	for q: Array in [[41.75, 1.6], [51.25, 1.5]]: scrawl("gate_splat", 172.2, 3.75, q[0], Vector3(.75, .66, 0).normalized(), q[1], q[1], Color(.72, .71, .65), .8)
	# strips of cloth and candle stubs at the names; one light is new
	for q: Array in [["rag_a", 171.36, 1.02, 53.02, 80], ["rag_d", 171.38, 1.0, 54.30, 95], ["rag_c", 171.37, 1.03, 55.60, 84, 0, 0, .8], ["rag_g", 171.40, 1.0, 55.63, 100, 0, 0, .8], ["rag_b", 171.40, 1.02, 54.33, 70, 0, 0, .8]]: shade(callv("put", q), Vector3(.75, .72, .70), .4)
	many([["candle_w", 171.60, .56, 53.80, 0], ["candle_w", 171.72, .56, 53.94, 60, 0, 0, .7], ["candle_a", 171.55, .56, 55.1, 0, 0, 0, .55], ["candle_w", 171.66, .56, 55.22, 0, 0, 0, .8], ["fl_yellow", 171.62, .55, 54.85, 20, 0, 0, .8], ["bowl", 171.65, .565, 54.62, 0, 0, 0, .6]])
	candle(171.62, .565, 54.25, .11, .7)
	# ribbons at the bars: tied before going in, taken off after. These were not taken off
	for q: Array in [["rag_a", 170.29, 1.72, 44.76, 78], ["rag_d", 170.30, 1.64, 45.12, 100], ["rag_h", 170.30, 1.05, 45.42, 85], ["rag_c", 170.31, 2.26, 48.25, 84], ["rag_f", 170.30, 1.03, 48.26, 100]]: shade(put(q[0], q[1], q[2], q[3], q[4], 0, 0, .9, false, 40), Vector3(.72, .70, .68), .45)
	many([["ribs", 173.35, 3.47, 51.22, 40, -62], ["skull", 173.42, 3.50, 51.08, 120, 20, 30, .95], ["bone_b", 173.3, 3.48, 51.3, 70, 0, 20, .7]])
	read(173.0, 3.4, 51.2, "A cage. What is in it has long stopped being a warning, and is only sad.", "Look: E", 3.2)
	bird(Vector3(173.55, 6.60, 51.2), Color(.022, .022, .026), 1.5, [Vector3(176, 11, 47), Vector3(172, 15, 36), Vector3(150, 26, 20)]); birds[-1].n.rotation_degrees.y = -60; near(177.0, .1, 49.0, 5.0, func() -> void: scare(0, 1))
	many([["torch_dead", 173.3, .05, 49.2, 40], ["bucket", 173.2, .02, 53.6, 20, 88], ["leaves_flat", 172.6, .05, 47.9, 30], ["leaves_flat", 173.9, .05, 44.9, 100], ["leaves_flat", 174.9, .05, 48.6, 200], ["fern_a", 172.6, .0, 40.3, 20], ["weed_1", 172.9, 0, 52.7, 0], ["fern_b", 172.4, 0, 59.4, 80], ["nettle", 172.5, 0, 36.6, 10], ["nettle", 172.4, 0, 57.4, 60]])
	for q: Array in [
		[172.55, 2.0, 41.8, "Strokes, in bundles of five, under an arrow that points into the gate. One steady hand. You stop counting at eight hundred, and there is no room left on this stone."],
		[172.55, 2.75, 51.2, "The same hand. The arrow points out. Nine strokes."],
		[172.55, 2.05, 51.2, "\"North door in the cliff: put out your lamp. THEN read.\""], [172.55, 1.5, 51.2, "\"The bear is a friend. Feed her. Do not hug her.\""],
		[171.1, 3.0, 38.6, "\"Leave hope? No. Leave a name.\" The blue paint is older than the rest."], [171.1, 2.8, 35.3, "\"Empty. We cleaned it, all six of us.\" In charcoal below: \"And who ate my horse then?\""],
		[171.1, 2.05, 39.75, "A map, drawn fast: six rooms and a cross. \"Here. No time.\" It does not say which floor."], [171.1, 2.4, 37.8, "\"Never trust the small scaly ones. They sold us for a ham.\""], [171.1, 1.98, 37.9, "\"Green slime HATES wine. Bring the cheap one.\""],
		[171.1, 2.0, 36.2, "\"The dice down there are honest. The hands are not.\""], [171.1, 2.05, 34.5, "\"A ruby like my fist! The snake was faster.\""], [171.1, 1.55, 36.35, "Elf script, all loops. Whoever wrote it had time, and good paint. You cannot read a word."],
		[171.1, 1.5, 38.1, "In small, very clean letters: \"Wall is washed. Please not write. Work crew 3.\" Somebody has answered: \"Why not.\""], [171.1, 1.7, 34.1, "\"No more apes.\" The drawing shows that the matter was personal."],
		[171.1, 1.9, 31.95, "Small hand prints in red earth. The old ones stand in rows, more than forty. The fresh ones below: five."], [171.1, 4.0, 37.0, "Letters as long as your arm, cut where only a ladder reaches. Or somebody very tall. He signed it: DAIK."],
		[171.1, 2.1, 54.5, "They went down. Thirty names here, and more under them, washed thin. The last line says: me, if I am late."], [171.1, 2.35, 60.9, "Dwarf runes, cut deep and straight beside a clumsy repair: \"Bad mortar. Shame on you.\""],
		[171.1, 1.7, 61.3, "\"Dig past the caves that breathe. Gold there, hangs low like apples.\""], [171.1, 2.45, 63.9, "\"Far down the rooms move at night. My map is right. The hill is wrong.\""], [171.1, 1.7, 63.7, "\"I saw my brother walking below, a day after we buried him. I go down to ask.\" Only scratched. No name."], [171.1, 2.2, 66.0, "\"The well in the cave gives one wish. Throw gold. MORE gold.\""],
		[171.35, 1.05, 37.45, "Iron rings at the height of a hand, one every two steps. The wall behind them is polished by backs."], [170.3, 1.6, 45.1, "Strips of cloth, knotted to the bars. You tie one before you go in. You take it off when you come out. These are old."]]: read(q[0], q[1], q[2], q[3], "Read: E", 2.6)
	sound("wind_tunnel_far", 169.0, 2.0, 46.5, -14, 16)

# ------------------------------------------------ G1
func passage() -> void:
	for x: float in [158.2, 162.75, 167.3]:
		for z: float in [45.4, 47.6]:
			var k := 1.0 if x > 160 and x < 164 else .55; ray(Vector3(x, F2 + .3, z), Vector3(x - .15, 0, z), 34 * k, 13, 12, 6.0 * k)
	many([["leaves_flat", 168.3, .02, 45.0, 60], ["leaves_flat", 166.0, .02, 48.4, 10], ["drift_b", 163.2, .0, 43.62, 0, 0, 0, .9], ["drift_a", 156.9, .0, 49.38, 180, 0, 0, .8], ["bones_b", 166.6, .02, 43.95, 40], ["arrows", 160.6, .02, 47.9, 60], ["net_web_a", 156.1, 3.1, 43.6, 90]])
	near(162.75, .1, 46.5, 1.5, func() -> void:
		Sfx.at(main, "scrape_stone", Vector3(162.75, 5.0, 45.6), -9, 1.25, 20); await get_tree().create_timer(.55).timeout
		var p := loose("stone_b", 162.75, 4.0, 45.45, 40, 1.2, "stone", 0, .10); p.sleeping = false; p.linear_velocity = Vector3(0, -1, .1); Fx.burst(main, Vector3(162.75, 3.4, 45.45), Vector3.DOWN, "dust")
		await get_tree().create_timer(1.5).timeout; Sfx.at(main, "step_wood", Vector3(163.8, 5.0, 44.6), -13, 1.35, 18); await get_tree().create_timer(.4).timeout; Sfx.at(main, "step_wood", Vector3(164.2, 5.0, 43.4), -16, 1.35, 18))

# ------------------------------------------------ G2, G3
func goblins() -> void:
	# G2: they watch through the slits. One light on a barrel, chalk for every party that passed
	many([["wreck_2", 167.9, .02, 39.9, 40], ["wreck_5", 167.4, .02, 40.5, 75], ["wreck_6", 168.3, .02, 40.9, 15], ["wreck_3", 157.1, .02, 40.9, 100], ["leaves_flat", 159.0, .02, 36.6, 10], ["drift_c", 156.45, .0, 41.55, 180, 0, 0, .9], ["stool", 163.75, .02, 41.0, 20], ["arrows", 161.7, .02, 41.0, 0], ["bone_a", 164.3, .02, 40.5, 60], ["net_web_a", 156.35, 3.8, 35.95, 0], ["net_web_a", 169.1, 3.8, 41.6, 180]])
	put("barrel", 161.4, .01, 41.15, 30, 0, 0, 1, true); put("lantern", 161.4, .88, 41.1, 20, 0, 0, .8); lamp(161.4, 1.22, 41.1, Color(1, .68, .36), 1.5, 5.2, true, .3); soft(162.75, 1.5, 42.2, .55, 4.5); soft(167.3, 1.5, 42.2, .35, 3.6); soft(158.2, 1.5, 42.2, .35, 3.6); soft(166.4, 2.2, 38.2, .40, 5.5); ray(Vector3(159.7, F2 - .1, 38.6), Vector3(159.5, 0, 38.6), 5, 24, 5, 1.6)
	# G3: five beds at the walls, one of them for the watch. Food, and the bowls of the others
	many([["bed_a", 157.1, .02, 26.9, 8], ["bed_b", 158.75, .02, 26.45, 95], ["bed_c", 156.98, .02, 30.75, -4], ["bed_a", 157.0, .02, 28.85, -6, 0, 0, .95], ["bed_c", 160.75, .02, 32.3, 86, 0, 0, .95]])
	for i in range(get_child_count() - 5, get_child_count()): shade(get_child(i), Vector3(2.3, 2.1, 1.9))
	var h := put("haunch", 156.95, 2.63, 31.95, 30); shade(h, Vector3(.62, .55, .52), .25); var c := put("carcass", 157.25, .02, 32.55, 12, 0, 0, .9); shade(c, Vector3(.7, .62, .58), .2)
	many([["brass_b", 159.32, .02, 28.45, 50], ["stew", 159.32, .10, 28.45, 0], ["bowl", 158.2, .02, 29.75, 0], ["bowl", 158.0, .02, 28.1, 70], ["bowl", 159.45, .02, 29.65, 20], ["bowl", 157.55, .02, 31.45, 50], ["bowl", 160.15, .02, 31.75, 10], ["bones_b", 158.3, .02, 30.45, 20], ["furniture_stack", 158.6, .02, 32.5, 5, 0, 0, .95], ["axe_b", 159.3, .06, 31.95, 30, 90], ["dagger", 160.15, .03, 32.05, 40, 90], ["sack_b", 159.75, .02, 32.65, 5], ["basket", 157.75, .02, 31.95, 30], ["bone_a", 157.6, .03, 32.2, 80], ["rushes", 158.9, .012, 31.2, 20], ["deer_skull", 156.6, 1.42, 29.3, 90, -8]])
	for i in 7: put("bowl", 159.72 + .005 * sin(i * 3.0), .02 + .036 * i, 28.02 + .006 * cos(i * 5.0), i * 50)
	for i in 6: put("bowl", 160.02 + .006 * cos(i * 3.0), .02 + .036 * i, 28.2 + .005 * sin(i * 4.0), 20 + i * 70)
	for i in 5: put("bowl", 159.86 + .005 * sin(i * 2.0), .02 + .036 * i, 27.74 + .005 * cos(i * 3.0), 40 + i * 33)
	flames(158.8, .10, 28.9, .24, .30, 4); lamp(158.8, .62, 28.9, Color(1, .75, .50), .95, 5.6, false, .5, 1.2)
	ray(Vector3(160.2, F2 - .15, 27.35), Vector3(156.35, 1.80, 29.7), 12, 18, 11, 2.2, true); ray(Vector3(160.25, F2 - .1, 27.3), Vector3(160.5, 0, 26.9), 7, 34, 6, 1.0); soft(160.0, 3.0, 27.6, .55, 6.0); soft(157.2, 1.9, 30.2, .40, 4.0); many([["leaves_flat", 160.2, .03, 28.2, 40], ["moss_a", 160.7, .03, 27.9, 0, 0, 0, 1.4], ["fern_a", 161.2, .02, 26.2, 20]])
	read(159.86, .22, 28.0, "Eighteen wooden bowls, stacked, washed. Five more are in use. Nobody eats from the clean ones.", "Look: E"); read(156.95, 1.6, 31.95, "Venison. It has hung here for a while, and it was not fresh when it came.", "Look: E")
	sound("fire_crackle", 158.8, .4, 28.9, -8, 11)
	mob("goblin_b", 158.0, .05, 31.35, 165, true, "gate_cook"); mob("goblin", 160.7, .05, 31.55, 160, true, "gate_young"); mob("goblin_b", 157.95, .05, 27.45, 40, true, "gate_old")
	# corridor to the canyon
	many([["drift_a", 158.8, .0, 33.38, 0], ["leaves_flat", 157.2, .02, 34.6, 0], ["leaves_flat", 160.4, .02, 34.2, 70], ["torch_dead", 164.9, .03, 35.2, 160], ["wreck_4", 168.4, .02, 34.4, 20], ["net_web_a", 169.1, 3.78, 33.35, 270]]); soft(156.6, 1.5, 34.4, .7, 5.5)
	# ladder
	soft(162.9, 3.2, 27.6, .5, 4.2); climb(Vector3(162.9, .06, 26.62), Vector3(162.9, F2 + .06, 27.85)); many([["leaves_flat", 162.9, .02, 27.6, 40], ["bones_b", 163.4, .02, 29.4, 60]])

# ------------------------------------------------ G4: the sun points at the shelf
func mage() -> void:
	many([["vase_a", 168.75, .02, 31.6, 0, 0, 0, .8], ["jug_a", 168.3, .02, 31.1, 70, 88], ["skull", 168.75, .75, 32.5, 220], ["candle_b", 167.15, .74, 32.6, 20, 0, 0, .8], ["wreck_6", 166.9, .02, 31.6, 30], ["leaves_flat", 165.4, .02, 30.8, 0], ["drift_c", 169.0, .0, 26.0, 180, 0, 0, .9], ["sack_b", 165.6, .10, 27.3, 40, 0, 0, .8], ["net_web_a", 164.5, 3.8, 25.95, 0], ["net_web_b", 169.1, 3.8, 32.9, 180], ["stool", 167.8, .2, 31.55, 40, 80]])
	soft(167.9, 2.2, 27.4, .55, 5.0, SUNC); ray(Vector3(169.35, 2.66, 27.62), Vector3(166.35, 1.0, 25.8), 30, 6.5, 8, 5.0, false, SUNC); soft(166.0, 2.0, 30.4, .35, 4.5); lamp(166.4, 1.1, 26.5, SUNC, .45, 3.4, false, 0, 1.2, .5); read(167.9, .8, 32.5, "A desk with a broken back. Every drawer has been pulled, long ago. In the wood, under the ink stains, one word again and again: cold. Cold. Cold.", "Look: E")
	near(165.6, .1, 27.4, 1.3, func() -> void: Sfx.at(main, "crab_spider_sig_skitter", Vector3(165.5, .3, 27.2), -12, 1.6, 9))
	door = pieces("gate_door"); door.position = Vector3(166.25, 0, 25.79); solid_box(Vector3(0, 1.0, -.10), Vector3(1.30, 2.0, .16), door); door_spot = use(166.45, 1.1, 25.8, "One stone is worn smooth: E", open_shelf, 1.9)
	if main.flags.has("gate_shelf"): spots.erase(door_spot); door.position = Vector3(164.98, 0, 25.70); shelf.call_deferred()
	if OS.has_environment("OPEN"): door.position = Vector3(164.98, 0, 25.70)
	lamp(166.25, 1.75, 25.3, Color(1, .86, .66), .22, 1.5, false, 0, 1.0, 0.0); jug = put("jug_b", 166.6, .76, 25.24, 30, 0, 0, .55); shade(jug, Vector3(.9, .35, .3), .1); many([["vase_a", 165.85, .76, 25.2, 0, 0, 0, .5], ["trinkets", 166.75, 1.28, 25.12, 0], ["pot_a", 165.9, 1.36, 25.22, 40, 0, 0, .7]])
	cloak = put("robe", 165.98, 1.85, 25.06, 0, 0, 0, .78); parasol = make_parasol(); parasol.position = Vector3(166.52, .06, 25.42); parasol.rotation_degrees = Vector3(-14, 20, 4); add_child(parasol)
var door: Node3D; var door_spot := {}
func open_shelf() -> void:
	main.flags["gate_shelf"] = true; spots.erase(door_spot); Sfx.at(main, "scrape_stone", Vector3(166.2, 1, 25.8), 0, .7); Fx.burst(main, Vector3(166.2, 1.9, 25.9), Vector3(0, 0, 1), "dust"); say("The wall moves aside. Behind it: shelves, and dry air.")
	var tw := create_tween(); tw.tween_property(door, "position:z", 25.70, .5); tw.tween_property(door, "position:x", 166.25 - 1.27, 2.4).set_trans(Tween.TRANS_SINE); tw.tween_callback(shelf)
var jug: MeshInstance3D; var cloak: MeshInstance3D; var parasol: Node3D
func shelf() -> void:
	find(166.6, .9, 25.35, "potion", 1, "A healing potion. It is warm, like something that sleeps. (Drink: R)", jug, "Take the flask: E")
	find(165.98, 1.3, 25.3, "journey_cloak", 1, "A travelling cloak, stained by many roads. It is dry. You have the feeling that it always was.", cloak, "Take the cloak: E"); find(166.45, .45, 25.55, "parasol", 1, "A small parasol of pale scales. Open it, and the air around you forgets to be cold.", parasol, "Take the parasol: E")
## half open parasol of small white scales on ten ribs
func make_parasol() -> Node3D:
	var n := Node3D.new(); var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var R := 26; var J := 11
	for j in J:
		for i in R:
			var t0 := float(j) / J; var a := (i + .5 * (j % 2)) * TAU / R; var prof := func(t: float) -> Vector2: return Vector2(.012 + .20 * pow(t, .85), .86 - .50 * t)
			var p0: Vector2 = prof.call(t0); var p1: Vector2 = prof.call(minf(t0 + 1.55 / J, 1.06)); var da := TAU / R * .62; var lift := .004 + .006 * t0
			var A := Vector3(cos(a) * p0.x, p0.y, sin(a) * p0.x); var nrm := Vector3(cos(a), .42, sin(a)).normalized(); var mid := p0.lerp(p1, .55); var B := Vector3(cos(a - da) * mid.x, mid.y, sin(a - da) * mid.x) + nrm * lift * .3; var C := Vector3(cos(a + da) * mid.x, mid.y, sin(a + da) * mid.x) + nrm * lift * .3; var D := Vector3(cos(a) * p1.x, p1.y, sin(a) * p1.x) + nrm * lift
			for q: Array in [[A, .1], [B, .5], [D, .95], [A, .1], [D, .95], [C, .5]]: st.set_normal((nrm + (q[0] - A).normalized() * .2).normalized()); st.set_uv(Vector2(float(i % 5) / 5 + .1, q[1])); st.add_vertex(q[0])
	var im := Image.create_empty(5, 16, false, Image.FORMAT_RGB8)
	for i in 80: var v := float(i / 5) / 15; im.set_pixel(i % 5, i / 5, Color(.62, .66, .70).lerp([Color(.86, .90, .92), Color(.82, .88, .95), Color(.90, .88, .93), Color(.84, .93, .92), Color(.92, .92, .88)][i % 5], v))
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/prop.gdshader"); m.set_shader_parameter("tex", ImageTexture.create_from_image(im)); m.set_shader_parameter("noise_t", World.make_noise()); m.set_shader_parameter("dust", .1); m.set_shader_parameter("rough_", .32); var me := st.commit(); me.surface_set_material(0, m); var mi := MeshInstance3D.new(); mi.mesh = me; n.add_child(mi); m.set_shader_parameter("tint", Vector3(.9, .92, .95))
	var c := CylinderMesh.new(); c.top_radius = .008; c.bottom_radius = .010; c.height = .98; var s := MeshInstance3D.new(); s.mesh = c; s.position.y = .47; s.material_override = world.mat_of("timber"); n.add_child(s); return n

# ------------------------------------------------ G5
func ghosts() -> void:
	var h := Haunt.new(); if player: h.hud = main.hud
	add_child(h)
	for c in h.get_children(): if c is MeshInstance3D and c.material_override is ShaderMaterial and c.material_override.get_shader_parameter("col") != null: var k: Color = c.material_override.get_shader_parameter("col"); c.material_override.set_shader_parameter("col", Color(.34, .29, .23).lerp(Color(k.r * 2, k.g * 2, k.b * 2), .35))
	ray(Vector3(158.9, RF - .4, 55.9), Vector3(160.4, 0, 54.2), 15, 13, 9.5, 2.2, true); ray(Vector3(159.35, F2 - .2, 54.5), Vector3(160.75, 1.75, 51.35), 10, 21, 9, 2.0, true, Color(.82, .93, 1)); soft(159.6, 2.6, 54.8, .8, 6.0); soft(162.9, 1.8, 57.0, .55, 5.0); soft(166.8, 2.4, 54.0, .65, 6.0)
	many([["fern_b", 159.3, .02, 55.4, 0, 0, 0, .9], ["fern_a", 160.0, .02, 53.9, 90], ["moss_a", 159.7, .02, 54.6, 0, 0, 0, 1.6], ["moss_a", 160.2, .02, 55.2, 70, 0, 0, 1.3], ["leaves_flat", 159.4, .02, 54.6, 40], ["wreck_5", 158.8, .02, 54.2, 50], ["wreck_7", 159.7, .02, 55.9, 110], ["bones_a", 168.2, .02, 57.0, 200], ["bones_b", 164.9, .02, 52.0, 70], ["skull", 166.6, .02, 53.2, 130], ["bone_b", 161.5, .02, 52.7, 20], ["ribs", 166.9, .02, 56.2, 60], ["spikes", 168.4, .02, 52.4, 30], ["pick", 168.9, .36, 53.6, 90, 0, 18], ["sack_b", 168.6, .02, 55.0, 160], ["net_web_a", 169.1, 3.8, 57.4, 180], ["net_web_a", 156.4, 3.8, 51.4, 0], ["drift_c", 156.5, .0, 57.4, 180]])
	find(168.4, .1, 52.4, "spikes", 3, "Three iron spikes and a coil of rope. The rope breaks in your hands. The iron is good.", null); sound("drip_cave", 159.8, .3, 54.9, -10, 12)
	read(166.6, .3, 53.2, "A human skull. The bite marks are not from an animal that hunts.", "Look: E")
	many([["drift_a", 158.6, .0, 57.88, 0], ["leaves_flat", 157.4, .02, 59.0, 0], ["wreck_3", 168.3, .02, 59.2, 70], ["net_web_b", 156.4, 3.7, 57.9, 0]]); soft(156.6, 1.5, 58.9, .7, 5.5)

# ------------------------------------------------ G6, G7
func empty_rooms() -> void:
	many([["stool", 166.4, .20, 63.5, 210, 0, 92], ["wreck_7", 166.0, .02, 63.0, 40], ["wreck_7", 167.0, .02, 63.9, 110], ["wreck_6", 166.9, .02, 62.9, 160, 0, 0, .7]]); ray(Vector3(166.2, F2 - .08, 63.52), Vector3(166.4, 0, 63.5), 20, 24, 7, 3.0); soft(166.0, 2.4, 63.5, .55, 6.0); many([["leaves_flat", 162.9, .02, 66.6, 0], ["net_web_a", 162.1, 3.8, 60.45, 0], ["net_web_b", 169.1, 3.8, 67.1, 180]])
	read(165.0, 1.5, 67.1, "Three rows of hooks for keys, a number under each. One to thirty-nine. All the keys are gone. Whoever came first knew what he wanted.", "Look: E")
	var k := put("trinkets", 166.75, .035, 63.30, 0, 88, 0, .30); find(166.75, .1, 63.3, "key_17", 1, "Beside the broken stool: a key with the number 17. It fits nothing up here.", k)
	many([["pot_a", 156.6, 1.03, 61.0, 40, 0, 0, .8], ["sack_b", 157.7, .02, 60.9, 200, 0, 0, .8], ["jug_a", 157.2, .02, 62.1, 20, 85], ["moss_a", 156.55, 1.58, 61.9, 0], ["moss_a", 156.6, .48, 60.8, 50], ["wreck_4", 158.9, .02, 60.75, 80], ["net_web_a", 156.4, 3.8, 60.4, 0]]); scrawl("gate_stock", 158.0, 1.75, 62.66, Vector3(0, 0, -1), .62, .62, WHITE, .8, .06); soft(159.4, 1.9, 61.5, .35, 3.6); read(158.0, 1.7, 62.6, "A stock list in chalk. Somebody ended every line with a careful zero.", "Read: E")
	soft(159.0, 3.6, 65.0, .7, 5.0); many([["leaves_flat", 157.6, .02, 66.6, 30], ["rat", 160.9, .02, 66.7, 40]])

# ------------------------------------------------ G8
func common_room() -> void:
	var t := put("table", 163.4, F2 + .34, 62.6, 24, 0, 90, 1.0, true); shade(t, Vector3(.8, .78, .75), .2)
	many([["bench", 161.9, F2 + .02, 61.9, 70], ["stool", 164.6, F2 + .2, 61.4, 0, 0, 90], ["bowl", 164.9, F2 + .02, 62.6, 0], ["goblet", 164.3, F2 + .05, 63.6, 0, 90], ["wreck_7", 165.2, F2 + .02, 63.2, 40], ["drift_a", 160.6, F2, 58.68, 0], ["drift_c", 156.5, F2, 58.8, 0], ["leaves_flat", 166.4, F2 + .01, 60.0, 0], ["leaves_flat", 161.6, F2 + .01, 66.0, 80], ["net_web_a", 156.4, RF - .4, 58.7, 0], ["net_web_a", 169.1, RF - .4, 67.1, 180], ["net_web_b", 167.6, F2 + 1.75, 67.1, 180]])
	# what hangs there was left when nobody came to fetch it
	for q: Array in [["robe", 162.68, 0.0, .95, Vector3(1.7, 1.55, 1.4)], ["robe", 164.12, 0.0, .82, Vector3(1.3, 1.5, 1.4)], ["rag_g", 165.56, 0.0, 1.2, Vector3(.7, .66, .58)], ["robe", 166.04, 0.0, .9, Vector3(1.8, 1.25, 1.1)]]: shade(put(q[0], q[1], F2 + 1.80, 67.06, 180, 0, 0, q[3]), q[4], .35)
	var body := put("clothes_a", 168.25, F2 + .015, 66.35, 200); body.name = "dead_woman"; shade(body, Vector3(1.5, 1.4, 1.5)); many([["rag_f", 167.2, F2 + .04, 65.6, 40, 88]]); lamp(168.3, F2 + 1.7, 65.3, Color(1, .95, .86), 1.5, 4.2, false, 0, 1.0, .3)
	use(168.2, F2 + .2, 66.3, "Look closer: E", woman, 1.9)
	if main.flags.has("gate_body"): pouch()
	for q: Array in [[161.9, 63.1], [163.2, 63.4]]: flat("splat", q[0], F2 + .025, q[1], 1.2, Color(.5, .49, .44), q[0] * 70, .02)
	lamp(161.2, F2 + 2.6, 61.6, DAY, 1.0, 7.0, false, 0, .9, .3); soft(167.4, F2 + 1.9, 62.0, .45, 5.0, SUNC)
	for i in 3: bird(Vector3(161.6 + i * .8, RF - .66, 63.14 + .02 * i), Color(.030, .024, .022), 1.25, [Vector3(159.5, 7.0, 61.6), Vector3(156.6, 5.8, 60.7), Vector3(153.2, 5.9, 60.7), Vector3(146, 10, 58)], true)
	near(162.0, F2 + .1, 62.6, 3.2, func() -> void: scare(1, 3)); sound("bats_rustle_far", 162.4, RF - .6, 63.1, -16, 9)

func woman() -> void:
	if main.flags.has("gate_body"): say("She is very light under the cloth. She has been here a long time."); return
	main.flags["gate_body"] = true; Sfx.at(main, "cloth_flap", Vector3(168.2, F2, 66.3), -12, .7); say("Not a heap of clothes. A woman, on her side, her face to the wall. She folded her cloak under her head first.", 7)
	pouch()
func pouch() -> void: find_do(167.75, F2 + .15, 66.1, "coins", 10, "A pouch at her belt: ten coins, and a stone that is very blue. A list is sewn into the lining. Bread, thread, Lenn.", null, "Take the pouch: E", func() -> void: give("blue_gem"))

# ------------------------------------------------ small dark birds: roost, and leave
func bird(p: Vector3, col: Color, sc: float, way: Array, hang := false) -> void:
	var n := Node3D.new(); n.position = p; n.scale = Vector3.ONE * sc; add_child(n); var m := ShaderMaterial.new(); m.shader = load("res://shaders/prop.gdshader"); m.set_shader_parameter("noise_t", World.make_noise()); m.set_shader_parameter("tint", Vector3(col.r, col.g, col.b)); m.set_shader_parameter("dust", 0.0)
	var b := SphereMesh.new(); b.radius = .055; b.height = .20; b.radial_segments = 10; b.rings = 6; b.material = m; var bi := MeshInstance3D.new(); bi.mesh = b; bi.rotation_degrees.x = 62 if not hang else 170; n.add_child(bi); var hd := SphereMesh.new(); hd.radius = .034; hd.height = .066; hd.radial_segments = 8; hd.rings = 5; hd.material = m; var hi := MeshInstance3D.new(); hi.mesh = hd; hi.position = Vector3(0, .075, -.075) if not hang else Vector3(0, -.12, -.01); n.add_child(hi)
	var bk := CylinderMesh.new(); bk.top_radius = .001; bk.bottom_radius = .007; bk.height = .10 if hang else .03; bk.radial_segments = 5; bk.material = m; var ki := MeshInstance3D.new(); ki.mesh = bk; ki.position = hi.position + (Vector3(0, -.065, -.03) if hang else Vector3(0, -.006, -.045)); ki.rotation_degrees.x = 200 if hang else -95; n.add_child(ki)
	var w: Array[Node3D] = []
	for s: int in [-1, 1]:
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var P := [Vector3(0, 0, -.05), Vector3(s * .16, .01, -.07), Vector3(s * .30, 0, .0), Vector3(s * .17, 0, .05), Vector3(0, 0, .07)]
		for i in 3:
			for f in 2: for k: int in ([0, i + 1, i + 2] if f == 0 else [0, i + 2, i + 1]): st.set_normal(Vector3.UP if f == 0 else Vector3.DOWN); st.set_uv(Vector2.ZERO); st.add_vertex(P[k])
		var me := st.commit(); me.surface_set_material(0, m); var mi := MeshInstance3D.new(); mi.mesh = me; mi.position = Vector3(s * .03, .02 if not hang else -.03, 0); mi.scale = Vector3(.42, 1, 1); mi.rotation_degrees = Vector3(20 if not hang else 85, 0, s * (-68 if not hang else -80)); n.add_child(mi); w.append(mi)
	for g: GeometryInstance3D in n.get_children(): g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; g.visibility_range_end = 40.0
	birds.append({"n": n, "w": w, "way": way, "fly": false, "t": randf() * 5, "i": 0})
func scare(a: int, n: int) -> void:
	for i in range(a, mini(a + n, birds.size())):
		var q := birds[i]; if q.fly: continue
		get_tree().create_timer((i - a) * randf_range(.12, .3)).timeout.connect(take_off.bind(q))
func take_off(q: Dictionary) -> void:
	if not is_instance_valid(q.n): return
	q.fly = true; for w: Node3D in q.w: w.scale = Vector3.ONE
	Sfx.at(main, "cloth_flap", q.n.global_position, -8, 1.7, 22)

# ------------------------------------------------ G9
func barracks() -> void:
	if main.flags.has("gate_floor"): floor_gone = true
	else: floor_node = pieces("gate_floor"); floor_node.position = Vector3(161.05, F2, 54.65); floor_body = solid_box(Vector3(161.05, F2 - .06, 54.65), Vector3(1.5, .10, 1.7), null, "boards")
	soft(159.0, F2 + 2.6, 55.8, 1.1, 6.0, Color(.86, .97, .90)); ray(Vector3(159.3, RF + 1.6, 55.8), Vector3(158.8, F2, 55.6), 12, 30, 7.5, 1.4, false, Color(.90, .98, .94))
	many([["fern_b", 157.4, F2 + .06, 56.0, 0], ["fern_a", 158.2, F2 + .02, 56.9, 80], ["fern_b", 157.0, F2 + .02, 54.6, 140, 0, 0, .8], ["fern_a", 160.3, F2 + .0, 56.1, 30, 0, 0, .9], ["moss_a", 158.0, F2 + .01, 54.1, 0, 0, 0, 2.0], ["moss_a", 160.6, F2 + .0, 53.4, 50, 0, 0, 1.6], ["moss_a", 157.5, F2 + .01, 53.9, 20, 0, 0, 1.8], ["moss_a", 161.95, F2 + .0, 55.7, 20, 0, 0, 1.4], ["weed_1", 158.6, F2 + .0, 57.2, 0, 0, 0, .8]])
	many([["bedroll_b", 156.85, F2 + .45, 52.75, 180, 0, 0, .9], ["sack_b", 168.4, F2 + .12, 53.6, 120, 0, 0, .8], ["wreck_2", 167.2, F2 + .02, 56.2, 30], ["wreck_6", 166.6, F2 + .02, 55.7, 80], ["wreck_5", 167.6, F2 + .02, 55.6, 10], ["leaves_flat", 163.6, F2 + .01, 54.6, 0], ["drift_c", 169.0, F2, 51.5, 180], ["net_web_a", 169.1, RF - .4, 58.2, 180], ["mallet", 165.8, F2 + .02, 52.0, 50]])
	soft(168.6, F2 + 1.5, 54.0, .45, 4.0); sound("drip_cave", 158.9, F2 + .3, 55.4, -12, 10)
func floor_tick(dt: float) -> void:
	if floor_gone or not player: return
	var p := player.global_position; creak -= dt
	if absf(p.y - F2) > .5 or p.z < 51.3 or p.z > 58.3: return
	var on := absf(p.x - 161.05) < .82 and absf(p.z - 54.65) < .92 and player.is_on_floor()
	if on:
		floor_t += dt; if creak < 0: creak = .5; Sfx.at(main, "root_creak", floor_node.global_position, 2, 1.5); player.shake += .12
		floor_node.position.y = F2 - .05 * clampf(floor_t * 2.2, 0, 1); floor_node.rotation.x = randf_range(-.01, .01)
		if floor_t > .20: floor_break()
	else:
		if creak < 0 and Vector2(player.velocity.x, player.velocity.z).length() > .5: creak = randf_range(1.2, 2.6); Sfx.at(main, "root_creak", p, -9, randf_range(.9, 1.3), 14)
		if not floor_said and Vector2(p.x - 161.05, p.z - 54.65).length() < 2.6: floor_said = true; say("The boards are black and soft here. They give a little before you step on them.")
func floor_break() -> void:
	main.flags["gate_floor"] = true; floor_gone = true; floor_body.queue_free(); floor_node.queue_free(); Sfx.at(main, "break_wood", floor_node.global_position, 5, .8); player.shake += .6; Fx.burst(main, floor_node.global_position, Vector3.UP, "dust"); Fx.burst(main, floor_node.global_position + Vector3(0, -1, 0), Vector3.DOWN, "dust")
	get_tree().create_timer(1.15).timeout.connect(func() -> void: if player and player.global_position.y < 2.0 and player.hp > 0: player.hurt(9, Vector3.UP, "fall", null))
	for i in 5: var b := loose(["wreck_5", "wreck_6", "wreck_7", "wreck_5", "wreck_7"][i], 160.6 + i * .22, F2 - .1, 54.1 + .25 * i, 80 + i * 20, 3, "wood", 9); b.sleeping = false; b.angular_velocity = Vector3(randf_range(-3, 3), 0, randf_range(-3, 3)); b.linear_velocity = Vector3(0, -1.5, 0)

# ------------------------------------------------ G10
func gallery() -> void:
	ray(Vector3(164.2, RF + 1.8, 46.7), Vector3(164.25, F2, 46.6), 16, 24, 7.5, 1.5, true); soft(164.1, F2 + 2.4, 46.6, .9, 7.0); soft(158.3, F2 + .4, 46.5, .35, 4.5)
	many([["leaves_flat", 164.3, F2 + .02, 45.6, 0], ["leaves_flat", 162.9, F2 + .02, 47.0, 90, 0, 0, .8], ["wreck_5", 165.2, F2 + .1, 46.9, 40], ["wreck_6", 163.3, F2 + .03, 45.5, 130], ["stool", 160.4, F2 + .02, 44.3, 0], ["bone_a", 160.7, F2 + .02, 45.0, 40], ["bowl", 160.0, F2 + .02, 44.8, 0], ["net_web_a", 169.1, RF - .4, 49.4, 180], ["net_web_a", 156.4, RF - .4, 43.6, 0], ["fern_a", 164.7, F2 + .12, 46.2, 0, 0, 0, .7], ["moss_a", 163.7, F2 + .02, 46.9, 0, 0, 0, 1.6]])
	for q: Array in [[166.2, 48.3], [166.05, 48.9], [164.3, 48.3]]: loose("stone_b", q[0], F2 + .06, q[1], q[0] * 90, 9, "stone", 0, .24)
	for x: float in [158.2, 162.75, 167.3]:
		for z: float in [45.4, 47.6]:
			use(x, F2 + .1, z, "Drop a stone: E", func() -> void:
				if cranks >= 24: say("No stones left within reach."); return
				cranks += 1; var s := loose("stone_b", x, F2 - .1, z, randf() * 360, 9, "stone", 0, .24); s.sleeping = false; s.set_meta("thrown", Time.get_ticks_msec()); s.linear_velocity = Vector3(0, -3, 0); Sfx.at(main, "scrape_stone", Vector3(x, F2, z), -8, 1.3), 1.7)
	for q: Array in [[168.72, "E"], [156.78, "W"]]: use(q[0], F2 + 1.0, 47.6, "Turn the crank: E", func() -> void: Sfx.at(main, "chain_rattle", Vector3(q[0], F2 + 1, 46.5), 0, .8); Sfx.at(main, "door_open_creak", Vector3(q[0], F2, 46.5), -2, .6); player.shake += .2; say("The drum gives a finger's width, screams, and stops. Rust has closed this gate for ever, half open."), 1.8)
	read(165.3, F2 + .5, 48.8, "Stones the size of a head, in a neat heap beside the holes. New ones lie on top. Somebody still keeps the count.", "Look: E", 2.0)

# ------------------------------------------------ G11
func wasp_room() -> void:
	put("barrel", 156.8, F2 + .01, 40.42, 20, 0, 0, 1, true); var bag_ := put("sack_b", 156.82, F2 + .88, 40.42, 80, 0, 0, .52); shade(bag_, Vector3(.55, .36, .24), .1); put("saw", 156.98, F2 + .92, 40.2, 70, 0, 80, .6); soft(156.9, F2 + 1.5, 40.0, .7, 3.6, Color(1, .93, .78))
	# the room where the watch ate and drank: table, casks on their rack, light through a slit that fell out of the wall
	ray(Vector3(170.7, 6.30, 37.05), Vector3(159.6, 5.75, 34.55), 34, 8.5, 24, 2.4, true, SUNC); soft(168.4, F2 + 1.7, 37.0, .8, 5.5, SUNC); soft(161.5, F2 + 2.4, 38.4, .6, 7.0); lamp(160.6, F2 + 1.5, 35.4, SUNC, .5, 4.5, false, 0, 1.0, .2)
	put("table", 166.65, F2 + .01, 38.75, 12, 0, 0, 1.0, true, 24); many([["bench", 166.50, F2 + .01, 39.55, 9], ["stool", 165.50, F2 + .01, 38.35, 0], ["stool", 167.65, F2 + .22, 37.75, 60, 0, 90], ["goblet", 166.30, F2 + .77, 38.65, 0], ["goblet", 166.90, F2 + .83, 38.6, 40, 90], ["bowl", 166.55, F2 + .77, 38.95, 0], ["jug_a", 167.05, F2 + .77, 38.85, 30], ["candle_b", 166.70, F2 + .77, 38.55, 70, 0, 0, .7], ["bone_a", 166.15, F2 + .77, 38.9, 20, 0, 0, .5]])
	many([["barrel", 168.95, F2 + .55, 38.9, 0, 0, 90], ["barrel", 168.95, F2 + .55, 40.2, 0, 0, 90], ["wreck_0", 167.4, F2 + .01, 41.1, 100], ["crate", 168.6, F2 + .02, 41.2, 95], ["bucket", 167.7, F2 + .02, 40.5, 30], ["wreck_4", 166.9, F2 + .02, 40.6, 50], ["wreck_5", 168.0, F2 + .02, 36.6, 10], ["stone_c", 168.4, F2 + .0, 36.9, 30, 0, 0, .3], ["stone_a", 167.8, F2 + .0, 37.3, 80, 0, 0, .2], ["drift_a", 163.0, F2, 41.62, 180], ["leaves_flat", 167.4, F2 + .01, 37.4, 0], ["leaves_flat", 158.6, F2 + .01, 37.0, 0], ["net_web_a", 169.1, RF - .4, 41.6, 180]])
	read(166.65, F2 + .85, 38.75, "Four cups, and a fifth turned over. The jug is dry. On the wood somebody has cut a line for every quiet night.", "Look: E")
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; var q := QuadMesh.new(); q.size = Vector2(1, 1); mm.mesh = q; mm.instance_count = 46; var r := RandomNumberGenerator.new(); r.seed = 4
	for i in 46: mm.set_instance_transform(i, Transform3D()); mm.set_instance_custom_data(i, Color(r.randf(), r.randf(), r.randf(), r.randf()))
	wasps = ShaderMaterial.new(); wasps.shader = load("res://shaders/gate_wasps.gdshader"); wasps.set_shader_parameter("nest", Vector3(156.35, F2 + 1.95, 40.45)); wasps.set_shader_parameter("prey", Vector3(156.35, F2 + 1.95, 40.45)); q.material = wasps
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.custom_aabb = AABB(Vector3(150, 0, 30), Vector3(22, 12, 34)); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.visibility_range_end = 0; add_child(mi)
	var hum := sound("wind_tunnel_far", 156.4, F2 + 1.9, 40.4, -14, 9); if hum: hum.pitch_scale = 3.2
	near(158.6, F2 + .1, 40.2, 2.2, func() -> void: say("A nest in the window, grey like old paper. Under it a cask that nobody has opened. You see why."))
	find_do(156.85, F2 + .95, 40.42, "tools", 1, "A cracked satchel: saw, tongs, files, a mallet, nails. Rusty, and good enough. The humming changes its note.", bag_, "Take the satchel: E", func() -> void: angry = 9.0)
	find_do(156.95, F2 + .45, 40.42, "wine_cask", 1, "A small cask of wine, sealed. Somebody will pay for this. The humming changes its note.", null, "Take the cask: E", func() -> void: angry = 9.0)

# ------------------------------------------------ G12
func old_camp() -> void:
	many([["furniture_stack", 157.3, F2 + .02, 33.2, 20], ["furniture_stack", 157.9, F2 + .02, 32.3, 100, 0, 0, .9], ["furniture_stack", 167.9, F2 + .02, 33.3, 200], ["axe_a", 160.9, F2 + .40, 32.6, 10, 145], ["stump", 160.95, F2 + .0, 32.7, 0, 0, 0, .55], ["wreck_7", 161.6, F2 + .02, 32.3, 60], ["wreck_5", 160.3, F2 + .02, 33.1, 130], ["bones_b", 160.9, F2 + .02, 29.6, 40], ["leaves_flat", 166.6, F2 + .01, 28.4, 0], ["drift_c", 169.0, F2, 26.0, 180], ["drift_a", 158.6, F2, 25.88, 0], ["net_web_a", 156.4, RF - .4, 25.9, 0], ["net_web_a", 169.1, RF - .4, 34.1, 180]])
	for q: Array in [[161.4, 31.4, 20], [163.6, 32.4, -30], [162.6, 28.9, 80], [165.2, 33.3, -20]]: flat("feet", q[0], F2 + .025, q[1], 1.5, Color(.42, .40, .36, .8), q[2], .03)
	ray(Vector3(160.9, RF - .5, 27.9), Vector3(156.4, F2 + 1.75, 30.1), 16, 19, 11, 1.8, true); ray(Vector3(160.9, RF - .4, 27.9), Vector3(160.4, F2, 27.6), 8, 30, 7, 1.0); soft(168.2, F2 + 1.6, 30.0, .75, 5.5, SUNC); soft(157.4, F2 + 1.6, 30.0, .6, 5.5); soft(161.2, F2 + 2.5, 30.4, .5, 6.0); read(159.9, F2 + .1, 30.4, "Their first fire. Too near the roof, too easy to see from the road. They learned, and moved down.", "Look: E"); read(160.9, F2 + .4, 32.6, "Tables, chairs, a cradle. All cut to the same length.", "Look: E")

# ------------------------------------------------ E1
func roof() -> void:
	for q: Array in [[157.6, 40.6, 2.0], [168.9, 45.0, 1.8], [160.4, 63.5, 2.2], [167.0, 55.3, 1.6], [165.6, 28.4, 2.0], [156.5, 31.6, 1.6], [161.8, 49.6, 1.7], [168.6, 61.6, 1.9]]: flat("splat", q[0], RF + .035, q[1], q[2], Color(.62, .61, .56), q[1] * 40)
	flat("game", 169.7, RF + .432, 33.1, .44, Color(.05, .045, .04), 12); read(169.7, RF + .5, 33.1, "A mill board, scratched into the slab by some guard on a long watch. The pebbles are still on it. White was losing.", "Look: E")
	for q: Array in [[.18, .18, 0], [-.18, 0, 0], [0, -.12, 1], [.06, .18, 1], [-.12, .12, 0]]: put("stone_e", 169.7 + q[0], RF + .42, 33.1 + q[1], q[0] * 900, 0, 0, .035 if q[2] == 0 else .04)
	many([["drift_a", 155.35, RF, 44.0, 90], ["drift_b", 155.35, RF, 52.4, 90], ["leaves_flat", 158.0, RF + .02, 47.0, 0], ["leaves_flat", 164.0, RF + .02, 40.0, 40], ["leaves_flat", 167.0, RF + .02, 58.0, 90], ["weed_0", 155.6, RF, 48.2, 0, 0, 0, .8], ["fern_a", 170.0, RF, 39.9, 0, 0, 0, .9], ["moss_a", 162.8, RF + .01, 47.4, 0, 0, 0, 2.0], ["rag_c", 170.24, RF + 2.35, 46.62, 60, 0, 0, 1.4], ["arrows", 168.8, RF + .02, 42.2, 80], ["bones_b", 166.0, RF + .02, 66.6, 0]])
	for q: Array in [[154.75, 10.24, 45.9, 80], [154.8, 10.24, 46.25, 100], [154.75, 10.24, 45.0, 60], [170.75, 10.22, 53.0, -70], [154.8, 9.28, 49.0, 90], [170.7, 9.28, 60.4, -100]]:
		bird(Vector3(q[0], q[1], q[2]), Color(.050, .056, .070), 1.0, [Vector3(q[0] - 6, 13.5, q[2] + 3), Vector3(140, 20, q[2] - 6), Vector3(118, 34, 20)]); birds[-1].n.rotation_degrees.y = q[3]
	near(159.5, RF + .1, 44.0, 6.5, func() -> void: scare(4, 5)); near(168, RF + .1, 57.0, 5.0, func() -> void: scare(4, 6)); sound("wind_forest", 163, RF + 3, 46, -12, 26)

# ------------------------------------------------ the land in front: low rises, trees, the road that goes home
func road_z(x: float) -> float: return 47.0 + 11.0 * sin((x - 205.0) / 42.0) * clampf((x - 205.0) / 40.0, 0, 1)
func rise(x: float, z: float) -> float:
	var out := smoothstep(208.0, 300.0, x); var d := absf(z - road_z(x)); var side := smoothstep(5.0, 48.0, d); var r := 2.2 * sin(x * .045 + z * .021) + 1.6 * sin(z * .062 - x * .018)
	return -.14 + .17 * smoothstep(226.0, 236.0, x) + out * side * (9.0 + r) + smoothstep(300.0, 350.0, x) * 9.0
func land() -> void:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var nx := 44; var nz := 64
	var X := func(i: int) -> float: return 206.0 + 200.0 * pow(float(i) / nx, 1.35)
	var Z := func(j: int) -> float: return 47.0 + 210.0 * signf(j - nz / 2.0) * pow(absf(j - nz / 2.0) / (nz / 2.0), 1.6)
	for i in nx + 1:
		for j in nz + 1: var x: float = X.call(i); var z: float = Z.call(j); st.set_color(Color(1.0 - smoothstep(1.3, 3.4, absf(z - road_z(x))), 0, 0)); st.add_vertex(Vector3(x, rise(x, z), z))
	for i in nx: for j in nz: var a := i * (nz + 1) + j; for k: int in [a, a + nz + 1, a + 1, a + 1, a + nz + 1, a + nz + 2]: st.add_index(k)
	st.generate_normals(); var me := st.commit(); var m := ShaderMaterial.new(); m.shader = load("res://shaders/gate_land.gdshader"); m.set_shader_parameter("noise_t", World.make_noise()); m.set_shader_parameter("m_d", world.tex("forrest_ground_01", "diff")); m.set_shader_parameter("g_d", world.tex("rocky_trail", "diff")); me.surface_set_material(0, m)
	var mi := MeshInstance3D.new(); mi.mesh = me; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi); var b := StaticBody3D.new(); var c := CollisionShape3D.new(); c.shape = me.create_trimesh_shape(); b.add_child(c); b.set_meta("mat", "rock"); mi.add_child(b)
	var r := RandomNumberGenerator.new(); r.seed = 12
	for q: Array in [["fir_a_far", 26, 9.0], ["pine_a_far", 18, 10.0], ["oak_a_far", 22, 8.0], ["maple_a_far", 18, 7.0], ["bush_a", 34, 5.0], ["bush_b", 26, 5.0]]:
		if not has(q[0]): continue
		var l: Array[Transform3D] = []; var small := str(q[0]).begins_with("bush")
		for t in 900:
			if l.size() >= int(q[1]): break
			var x := r.randf_range(214, 262) if small else r.randf_range(232, 345); var z := 47.0 + r.randf_range(-95, 100); var d := absf(z - road_z(x)); if d < float(q[2]) or (not small and sin(x * .07) + sin(z * .09 + 1.3) < .15): continue
			l.append(Transform3D(Basis(Vector3.UP, r.randf() * TAU).scaled(Vector3.ONE * (r.randf_range(.8, 1.25) if not small else r.randf_range(.9, 1.7))), Vector3(x, rise(x, z) - .15, z)))
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = Lib.mesh(q[0]); mm.instance_count = l.size()
		for i in l.size(): mm.set_instance_transform(i, l[i])
		var mn := MultiMeshInstance3D.new(); mn.multimesh = mm; mn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mn)
	# an end
	for q: Array in [[Vector3(258, 10, 47), Vector3(1, 40, 260)], [Vector3(222, 10, -34), Vector3(74, 40, 1)], [Vector3(222, 10, 128), Vector3(74, 40, 1)]]: var w := solid_box(q[0], q[1]); w.collision_layer = 1

# ------------------------------------------------ the two breaches
func breaches() -> void:
	many([["fern_b", 172.6, 0, 16.8, 0], ["moss_a", 171.0, .72, 17.75, 0, 0, 0, 1.6], ["fern_a", 169.8, .0, 19.2, 30], ["weed_1", 171.6, 0, 79.6, 0], ["fern_a", 169.3, 0, 79.3, 0]])
	read(170.0, .8, 18.1, "A tree trunk with an iron cap, and grips cut into its sides for twenty hands. The people who opened the prison came through here. They came from outside.", "Look: E", 2.8); read(170.3, .3, 78.9, "Leg irons, struck off with a chisel. Nobody carried them further than this. You count eleven pairs.", "Look: E", 2.6)

## ferns in the dark are not bright green
func dull_ferns() -> void:
	for c in get_children():
		if not c is MeshInstance3D or not World.indoors(c.position): continue
		for id: String in ["fern_a", "fern_b", "weed_1", "moss_a"]: if c.mesh == Lib.mesh(id): shade(c, Vector3(.42, .47, .30) if id != "moss_a" else Vector3(.7, .75, .6))
## things inside the rooms throw shadows for lamps (layer 4), not for the sun (layers 1, 2): it cannot reach them, but it was drawing them four times
func quiet_rooms(n: Node) -> void:
	for c in n.get_children():
		if c is GeometryInstance3D and c.layers == 1:
			var p: Vector3 = c.global_position if c.is_inside_tree() else c.position
			if World.indoors(p) or (p.x > 155.5 and p.x < 169.6 and p.z > 43 and p.z < 50 and p.y < 8): c.layers = 4; if c.visibility_range_end == 0 or c.visibility_range_end > 26: c.visibility_range_end = 26.0
		if c.get_child_count() > 0: quiet_rooms(c)

# ------------------------------------------------ every frame
var home_t := 0.0
func tick(dt: float) -> void:
	home_t -= dt; if player and home_t < 0 and player.global_position.x > 254: home_t = 12; say("The road goes home. You came too far for that.")
	floor_tick(dt)
	for q in birds:
		if not is_instance_valid(q.n): continue
		q.t += dt; if not q.fly: q.n.rotation.y += .25 * dt * sin(q.t * .7) * float(sin(q.t * 3.1) > .8); continue
		for k in 2: q.w[k].rotation = Vector3(0, 0, (1 if k == 0 else -1) * sin(q.t * 26) * .9)
		if int(q.i) >= q.way.size(): q.n.queue_free(); continue
		var to: Vector3 = q.way[q.i] - q.n.position; if to.length() < .5: q.i += 1; continue
		q.n.position += to.normalized() * dt * (4.5 if to.length() < 4 else 7.0); q.n.rotation.y = lerp_angle(q.n.rotation.y, atan2(-to.x, -to.z), 1 - exp(-8 * dt))
	if player and angry > 0:
		angry -= dt; sting -= dt; var eye := player.global_position + Vector3(0, 1.5, 0); var nest := Vector3(156.35, F2 + 1.95, 40.45); var reach := eye.distance_to(nest); var k := clampf(angry, 0, 1) if reach < 8.5 else 0.0
		wasps.set_shader_parameter("prey", eye - player.cam.global_basis.z * .25); wasps.set_shader_parameter("angry", move_toward(float(wasps.get_shader_parameter("angry")) if wasps.get_shader_parameter("angry") != null else 0.0, k, dt * 1.6))
		if sting < 0 and reach < 5.0 and angry < 8.2 and angry > .5: sting = randf_range(.9, 1.5); player.hurt(3, (eye - nest).normalized(), "sting", null)
		if angry <= 0: wasps.set_shader_parameter("angry", 0.0)
