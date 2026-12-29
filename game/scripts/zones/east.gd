extends Zone
## East canyon, E2 to E17. Colour ideas: E5 red glow; E9 mosaic and sunlight; E10-E12 no colour at all; E13 wine red, copper and blue between dry grass.
const UP := Vector3.UP
var t := 0.0; var lk := 1.0 # what is left of the lantern (E11)
var flame_chalk: Array[Decal] = []; var chalk := 0.0; var chalk_glow: OmniLight3D; var hinted := false
var beetle: Mob; var red: OmniLight3D; var red_far: Array[Light3D] = []; var fed := 0.0
var six: Array[Mob] = []; var up := false; var left_at := -1.0; var breath_t := 0.0; var unease_t := 6.0; var cold := 0.0; var trap_t := 0.0; var signs: Array[Decal] = []; var signs_e: Array[float] = []; var ceno: OmniLight3D
var coal: Mob; var coal_spot := {}; var coal_clip := ""; var coal_until := 0.0; var coal_fed := 0.0
var lion: Mob; var rabbit: MeshInstance3D; var hop := -1.0; var hop_from := Vector3.ZERO
var does: Array[Dictionary] = []; var deer_run := false; var kneel := 0.0; var kneeling := false; var shaft: SpotLight3D; var saint: OmniLight3D
var slime: MeshInstance3D; var slime_mat: ShaderMaterial; var lid: Node3D; var slime_spot := {}; var lid_open := false

func build() -> void:
	if Mob.DATA.is_empty(): Mob.DATA = World.jload("res://data/creatures.json"); Mob.IDX = World.jload("res://assets/creatures/index.json")
	if not Mob.DATA.has("beetle_ember"): Mob.DATA["beetle_ember"] = {"hp": 24, "dmg": 12, "reach": 1.35, "walk": .7, "run": 2.5, "weight": 1.2, "block": 0.0, "morale": 0.0, "see": 8, "blood": "bone", "pause": [.8, 1.8], "foe": "beetle", "poise": 1}
	clear_way(); dark_boxes(); rooms_north(); ruins(); shrine(); cold_rooms(); den_of_coal(); lion_caves(); first_life(); spare()

func put(id: String, x: float, y: float, z: float, yaw := 0.0, pitch := 0.0, roll := 0.0, sc_ := 1.0, solid := false, far := 30.0) -> MeshInstance3D: var m := super.put(id, x, y, z, yaw, pitch, roll, sc_, solid, far); m.set_meta("id", id); return m
## small and flat things throw no shadow, and are not drawn far away
const FLAT := ["leaves", "drift", "moss", "fl_", "fern", "nettle", "grass", "east_coins", "rushes", "dry_", "bark", "bones", "bone_", "rag_", "roots", "bowl", "goblet", "east_rabbit"]
func spare() -> void:
	for m in get_children():
		if m is MeshInstance3D: for k: String in FLAT: if str(m.get_meta("id", "")).begins_with(k): m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; if m.visibility_range_end > 24 and m.visibility_range_end < 40: m.visibility_range_end = 24
## the scatter puts single rocks on two narrow ways: take them out, picture and collision
func clear_way() -> void:
	var away: Array[Vector3] = [Vector3(105.29, 5.71, 20.21), Vector3(104.29, 15.41, 14.51), Vector3(104.66, 15.49, 14.77), Vector3(126.81, .12, 74.74)]
	for n in main.get_parent().get_children() + main.get_children():
		if not n.get_script() or not str(n.get_script().resource_path).ends_with("dressing.gd"): continue
		for c in n.find_children("*", "", true, false):
			if c is MultiMeshInstance3D and (str(c.get_meta("id", "")).begins_with("rock") or str(c.get_meta("id", "")).begins_with("stone")):
				for i in c.multimesh.instance_count: var tr: Transform3D = c.multimesh.get_instance_transform(i); for v in away: if (tr.origin + c.position).distance_to(v) < .25: c.multimesh.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * .001), tr.origin - UP * 3))
			elif c is CollisionShape3D: for v in away: if c.position.distance_to(v) < .25: c.disabled = true
## daylight that comes through a door has soft edges and no bar in it
static var soft_: Texture2D
func door_light(from: Vector3, to: Vector3, col: Color, e: float, angle: float, reach: float, fog := .5) -> SpotLight3D:
	if not soft_: var g := GradientTexture2D.new(); g.width = 128; g.height = 128; g.fill = GradientTexture2D.FILL_RADIAL; g.fill_from = Vector2(.5, .5); g.fill_to = Vector2(.5, .02); g.gradient = Gradient.new(); g.gradient.offsets = [0, .55, 1]; g.gradient.colors = [Color.WHITE, Color(.72, .72, .72), Color.BLACK]; soft_ = g
	var s := beam(from, to, col, e, angle, reach, fog); s.light_projector = soft_; return s
# ---------------------------------------------------------------- helpers
## solid without a picture
func wall(x: float, y: float, z: float, sx: float, sy: float, sz: float, yaw := 0.0, pitch := 0.0) -> void: var b := StaticBody3D.new(); var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(sx, sy, sz); c.shape = s; b.add_child(c); b.position = Vector3(x, y, z); b.rotation_degrees = Vector3(pitch, yaw, 0); add_child(b)
## throws shadow, is never seen: keeps the sun out of rooms under the rock
func shade_box(x0: float, y0: float, z0: float, x1: float, y1: float, z1: float) -> void:
	var m := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = Vector3(x1 - x0, y1 - y0, z1 - z0); m.mesh = b; m.position = Vector3(x0 + x1, y0 + y1, z0 + z1) / 2; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; m.layers = 2; add_child(m)
func dark_boxes() -> void:
	for q: Array in [[118, 5.0, -2, 152, 5.4, 15.4], [151.2, -1, -2, 151.6, 5.4, 13], [118, -1, 15.3, 131.4, 5.4, 15.7], [135.6, -1, 15.3, 151, 5.4, 15.7], [131.2, -1, 15.3, 131.5, 5.0, 18.2], [135.5, -1, 15.3, 135.8, 5.0, 18.2], [131.2, 3.7, 15.0, 135.8, 4.0, 18.2], [131.2, 3.7, 15.3, 135.8, 5.4, 15.7],
		[121, 5.4, 80.7, 155, 5.8, 92], [154.2, -1, 80, 154.5, 5.8, 92], [121, -1, 91.2, 155, 5.8, 91.5], [134.2, 3.7, 78.2, 138.8, 4.0, 81], [134.2, 3.7, 80.2, 138.8, 5.6, 80.6], [121, -1, 80.2, 134.6, 5.6, 80.6], [138.4, -1, 80.2, 155, 5.6, 80.6], [138.4, -1, 77.6, 138.7, 4, 80.6]]: callv("shade_box", q)
## lantern of the player, or of the test camera
func lamp_on() -> bool:
	if player: return player.lantern_on
	var c := get_viewport().get_camera_3d(); var l := c.get_node_or_null("Lantern") if c else null; return l != null and l.visible
func eye() -> Vector3:
	if player: return player.global_position + Vector3(0, 1.6, 0)
	var c := get_viewport().get_camera_3d(); return c.global_position if c else Vector3.ZERO
func inbox(p: Vector3, x0: float, y0: float, z0: float, x1: float, y1: float, z1: float) -> bool: return p.x > x0 and p.x < x1 and p.y > y0 and p.y < y1 and p.z > z0 and p.z < z1
func grey(m: MeshInstance3D, k := .5, d := -1.0) -> MeshInstance3D: return shade(m, Vector3.ONE * .92, k, d)
func rag(id: String, x: float, y: float, z: float, yaw := 0.0, sc := .8) -> MeshInstance3D: return grey(put(id, x, y, z, yaw, 0, 0, sc), .25)
## a creature that does not move any more
func body(id: String, clip: String, k: float, p: Vector3, yaw: float) -> Node3D:
	var b := CreatureLook.load_model(id); add_child(b); b.position = p; b.rotation_degrees.y = yaw; var a: AnimationPlayer = b.find_children("*", "AnimationPlayer", true, false)[0]; a.play(clip); a.seek(a.get_animation(clip).length * k, true); a.pause()
	for m: MeshInstance3D in b.find_children("*", "MeshInstance3D", true, false): m.visibility_range_end = 26
	return b
## like scrawl, but only the strokes shine: the light picture <name>_e is black where nothing is written. Without glow nothing shines
func sc(tex: String, x: float, y: float, z: float, dir: Vector3, w: float, h: float, col := Color(.8, .78, .72), strength := .8, glow := 0.0, turn := 0.0) -> Decal:
	var d := scrawl(tex, x, y, z, dir, w, h, col, strength, maxf(glow, .001), turn); d.texture_emission = load("res://assets/decals/%s_e.png" % tex) if glow > 0 else null; d.emission_energy = glow; return d
func leaf_on_wall(d: Decal, depth: float) -> Decal: d.size.y = depth; return d
func puff(p: Vector3, dir: Vector3, n := 7, life := 1.7, size := .16, a := .10) -> void:
	var c := CPUParticles3D.new(); var m := StandardMaterial3D.new(); var q := QuadMesh.new(); c.one_shot = true; c.explosiveness = .5; c.amount = n; c.lifetime = life; c.direction = dir; c.spread = 14; c.initial_velocity_min = .25; c.initial_velocity_max = .5; c.damping_min = .3; c.damping_max = .4; c.gravity = Vector3(0, .05, 0); c.scale_amount_min = .6; c.scale_amount_max = 1.5
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.vertex_color_use_as_albedo = true; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_texture = Fx.dot(); m.proximity_fade_enabled = true; m.proximity_fade_distance = .3; q.size = Vector2(size, size); q.material = m; c.mesh = q; c.color = Color(.62, .70, .80, a)
	var g := Gradient.new(); g.colors = [Color(1, 1, 1, 0), Color(1, 1, 1, 1), Color(1, 1, 1, 0)]; g.offsets = [0, .25, 1]; c.color_ramp = g; add_child(c); c.global_position = p; c.emitting = true; c.finished.connect(c.queue_free)

# ---------------------------------------------------------------- E2 - E5: rooms in the rock, north
func rooms_north() -> void:
	for q: Array in [[118, 0, 151, 18.4], [122, 79, 154, 91]]: wall((q[0] + q[2]) / 2.0, -.06, (q[1] + q[3]) / 2.0, q[2] - q[0], .12, q[3] - q[1]) # the floor you stand on is the top of the flags, not the bed under them
	# E2: earth and leaves that the wind brings in, and two notes on the same wall. One needs the dark
	many([["drift_b", 137.6, .0, 14.5, -120], ["drift_a", 131.2, .0, 9.35, 0], ["drift_c", 129.4, .0, 14.6, 90], ["leaves_flat", 133.5, .015, 16.8, 20], ["leaves_flat", 134.7, .015, 13.9, 130], ["leaves_flat", 131.0, .015, 12.6, 240], ["branch_b", 137.1, .01, 12.9, 30], ["bark_a", 130.2, .02, 13.8, 70], ["torch_dead", 129.6, .03, 11.9, 80], ["dry_1", 137.5, 0, 9.6], ["dry_0", 137.2, 0, 9.9, 90]])
	sc("east_nothing", 129.05, 1.62, 13.2, Vector3.RIGHT, 1.30, .56, Color(.05, .047, .042), .9)
	door_light(Vector3(133.7, 2.3, 18.3), Vector3(133.6, .6, 10.2), Color(.78, .87, 1), 5.5, 30, 13, .7); lamp(135.2, 2.3, 11.6, Color(.70, .80, 1), .55, 7.0)
	flame_chalk.append(leaf_on_wall(sc("east_verse_flame", 129.05, 1.58, 10.95, Vector3.RIGHT, 3.1, 1.07, Color(1, .42, .14), .0, .001), .7))
	chalk_glow = lamp(129.75, 1.6, 10.95, Color(1, .36, .10), 0.0, 3.2)
	read(129.2, 1.6, 13.2, "Charcoal, block letters: \"Nothing here. We looked twice, with two lanterns.\"")
	var fc := read(129.2, 1.6, 10.9, "", "Read: E", 3.2); fc.erase("text"); fc.hint = ""; fc.call = read_flame.bind(fc); set_meta("fc", fc)
	sound("wind_tunnel_far", 133.5, 1.5, 17.0, -14, 12)
	# the door that never dried
	shade(put("door_r", 134.02, .02, 8.62, 68, 0, 0, .80, false, 24), Vector3(.62, .74, .52), .45, .1); wall(134.22, 1.1, 8.26, .06, 2.2, .72, 25)
	# E3: a store that spoiled. two groups: what stood on the rack, what stood by the wall
	var damp := func(m: MeshInstance3D) -> void: shade(m, Vector3(.60, .66, .48), .35, .0)
	for q: Array in [["wreck_0", 137.0, .02, 4.6, 30], ["wreck_1", 134.9, .0, 4.35, 200, 78], ["barrel", 137.35, .0, 8.45, 40], ["barrel", 136.55, .0, 8.55, 150], ["wreck_3", 136.0, .02, 4.7, 60], ["wreck_5", 135.2, .03, 5.2, 80], ["wreck_6", 136.7, .03, 5.4, 20], ["sack_b", 134.6, .0, 3.95, 160], ["sack_a", 137.35, .0, 7.55, 80, 0, 0, .9], ["sack_b", 135.4, .66, 3.42, 8, 0, 0, .75], ["crate", 136.95, .64, 3.42, 4, 0, 0, .8], ["bucket", 132.45, .0, 3.6, 0, 0, 82], ["pot_a", 134.6, 1.25, 3.42, 30]]: damp.call(callv("put", q))
	# the crate with the lid you should not touch
	damp.call(put("crate_b", 134.35, .0, 6.0, 78, 0, 0, 1.0, true)); lid = Node3D.new(); lid.position = Vector3(134.29, .47, 6.26); lid.rotation_degrees = Vector3(0, 78, 0); add_child(lid); slime_mat = ShaderMaterial.new(); slime_mat.shader = load("res://shaders/east_slime.gdshader"); slime_mat.set_shader_parameter("noise_t", World.make_noise())
	for i in 3: var bd := Lib.inst("wreck_4", Vector3(-.0, .01, 0), 0, .01); bd.free()
	var b2 := Lib.inst("board_a", Vector3(.27, .02, 0), 0, 1.0, -90, 0); b2.scale = Vector3(.62, 2.3, 1.0); b2.rotation_degrees = Vector3(-90, 0, 0); lid.add_child(b2); damp.call(b2)
	slime = Lib.inst("east_slime", Vector3(.30, -.005, .0), 90, .92); lid.add_child(slime); ooze(slime)
	for q: Array in [[134.7, .012, 6.75, .75, 20], [135.35, .012, 5.55, .5, 80], [132.6, .012, 4.4, .62, 130]]: var s := put("east_slime", q[0], q[1], q[2], q[4]); s.scale = Vector3(q[3], .10, q[3] * 1.2); ooze(s) # floor
	slime_spot = use(134.4, .6, 6.0, "Lift the lid: E", lift_lid); sound("drip_cave", 135, 1.6, 5, -12, 11)
	read(136.0, .8, 3.8, "Flour, once. Rope, once. Leather that comes off in the hand. Nobody has missed any of it for a long time.", "Look: E")
	# E4: the last people who camped here had time, and rain
	many([["bedroll_b", 142.6, .0, 1.5, 84], ["torch_dead", 145.6, .03, 3.3, 30], ["torch_dead", 145.75, .03, 3.5, 75], ["spikes", 149.2, .01, 5.3, 40], ["bowl", 146.1, .02, 1.75], ["bowl", 145.95, .02, 1.95, 60], ["jug_a", 148.0, .06, 1.6, 40, 88], ["sack_b", 142.0, .0, .65, 20], ["bone_b", 146.3, .02, 1.45, 200, 0, 0, .5], ["stool", 147.7, .0, 3.55, 40], ["branch_a", 148.4, .02, .8, 70], ["branch_b", 148.6, .06, .9, 85], ["branch_a", 148.5, .10, .75, 100, 0, 0, .8]])
	rag("rag_d", 141.14, 2.02, 1.9, 90); rag("rag_g", 141.14, 1.90, 2.9, 90)
	sc("east_camp", 144.4, 1.62, .06, Vector3.BACK, 2.0, .77, Color(.035, .033, .03), .95); read(144.4, 1.5, .3, "Somebody counted the days here. On the fifth he heard something eating next door.")
	var ch := MeshInstance3D.new(); var cm := CapsuleMesh.new(); cm.radius = .009; cm.height = .075; ch.mesh = cm; ch.position = Vector3(143.55, .028, 1.05); ch.rotation_degrees = Vector3(90, 40, 0); var cs := ShaderMaterial.new(); cs.shader = load("res://shaders/prop.gdshader"); cs.set_shader_parameter("tint", Vector3(.72, .40, .28)); cs.set_shader_parameter("noise_t", World.make_noise()); ch.material_override = cs; add_child(ch)
	find(143.55, .1, 1.05, "flame_chalk", 1, "A stub of chalk. It leaves no mark that you can see, but it is warm, as if someone had just put it down.", ch)
	find(142.0, .3, .7, "food", 1, "Hard bread in waxed cloth. The mice gave up on it.")
	door_light(Vector3(147.55, 5.0, 1.9), Vector3(145.6, .7, .35), Color(.80, .89, 1), 8.0, 17, 8.5, 3.0); lamp(145.6, 1.7, 1.5, Color(.72, .82, 1), 1.1, 6.5)
	var sky := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(1.2, 2.4); pm.flip_faces = true; sky.mesh = pm; sky.position = Vector3(147.5, 5.45, 1.8); var sm := StandardMaterial3D.new(); sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; sm.albedo_color = Color(.55, .68, .85); sm.cull_mode = BaseMaterial3D.CULL_DISABLED; sky.material_override = sm; sky.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(sky)
	# E5: it eats
	var old := world.get_node_or_null("fire_beetle"); if old: old.visible = false
	put("east_kid", 122.35, .02, 5.35, 200); beetle = mob("beetle_ember", 122.45, .06, 5.95, 180, true); beetle.model.scale = Vector3.ONE * 1.75
	for mi: MeshInstance3D in beetle.model.find_children("*", "MeshInstance3D", true, false): for i in mi.mesh.get_surface_count(): var s: ShaderMaterial = mi.get_surface_override_material(i); if s and float(s.get_shader_parameter("emi_k") if s.get_shader_parameter("emi_k") != null else 0.0) > 0: s.set_shader_parameter("emi", ember_tex()); s.set_shader_parameter("emi_k", 2.2) # the glands have no picture of their own and would shine white
	red = OmniLight3D.new(); red.light_color = Color(1, .12, .045); red.light_energy = 2.3; red.omni_range = 9.5; red.omni_attenuation = 1.55; red.shadow_enabled = true; red.shadow_caster_mask = 1 | 4; red.light_size = .12; red.position = Vector3(0, .62, 0); red.light_volumetric_fog_energy = .8; red.distance_fade_enabled = true; red.distance_fade_begin = 26; red.distance_fade_length = 8; beetle.add_child(red)
	red_far = [lamp(130.35, .95, 7.9, Color(1, .10, .04), 1.8, 5.0, true, .1), door_light(Vector3(128.2, 1.0, 7.45), Vector3(138, .8, 7.3), Color(1, .10, .04), 4.0, 15, 11, .8)]
	many([["bones_b", 121.0, .02, 9.8, 60, 0, 0, .7], ["bone_b", 124.6, .02, 4.0, 20, 0, 0, .7], ["haunch", 121.6, .10, 6.5, 40, 86, 0, .55]]); sound("beetle_ember_idle", 122.5, .4, 5.8, -16, 13)

func ember_tex() -> Texture2D: var im := Image.create_empty(4, 4, false, Image.FORMAT_RGB8); im.fill(Color(1, .30, .10)); return ImageTexture.create_from_image(im)
func ooze(m: MeshInstance3D) -> void: for i in m.mesh.get_surface_count(): m.set_surface_override_material(i, slime_mat)
func read_flame(d: Dictionary) -> void:
	if chalk > .5: say("Letters of dull fire: \"R. What I owe you sleeps two floors down, past the cells where the novices pray. The wasps in there are not in the price. M.\"", 9); d.hint = "Read: E"; main.flags["flame_message"] = true
func lift_lid() -> void:
	if lid_open:
		if int(bag.get("wine", 0)) > 0 and slime_mat.get_shader_parameter("life") != 0.0:
			bag["wine"] = int(bag.wine) - 1; Sfx.at(self, "splash_small", lid.global_position, -4); say("It shrinks from the wine, turns grey and lets go of the wood."); slime_mat.set_shader_parameter("life", 0.0); spots.erase(slime_spot)
		else: player.hurt(6, (player.global_position - lid.global_position).normalized(), "slime", null); say("It is faster than it looks. Strong drink might stop it; your hand does not.")
		return
	lid_open = true; Sfx.at(self, "scrape_wood", lid.global_position, -2); var tw := create_tween(); tw.tween_property(lid, "rotation_degrees:z", 74.0, .7).set_trans(Tween.TRANS_QUAD); tw.parallel().tween_method(func(k: float) -> void: slime_mat.set_shader_parameter("lift", k), 0.0, 1.0, .8)
	tw.tween_callback(func() -> void: Sfx.at(self, "splash_small", lid.global_position, 0, .6); if player.global_position.distance_to(lid.global_position) < 2.2: player.hurt(14, (player.global_position - lid.global_position).normalized(), "slime", null); say("The underside of the lid is alive. It burns."))
	slime_spot.hint = "Touch it: E" if int(bag.get("wine", 0)) == 0 else "Pour wine: E"

# ---------------------------------------------------------------- E6 - E8: ruins in the meadow
func ruins() -> void:
	many([["drift_a", 121.4, -.02, 28.35, 0, 0, 0, 1.2], ["drift_c", 121.2, -.02, 40.3, 90], ["drift_b", 133.4, -.02, 39.6, 200], ["leaves_flat", 125.2, .03, 31.6, 0], ["leaves_flat", 129.8, .03, 36.0, 60], ["brass_b", 127.55, .25, 28.45, 20, 14], ["branch_a", 127.0, .27, 28.45, 80], ["nettle", 130.6, 0, 29.0, 0, 0, 0, 1.6], ["nettle", 130.9, 0, 29.2, 60, 0, 0, 1.4], ["fern_a", 124.9, 0, 28.9, 30], ["fl_yellow", 129.2, 0, 29.3, 0, 0, 0, 1.2], ["fl_yellow", 129.6, 0, 29.1, 80, 0, 0, 1.1]])
	read(127.4, 1.1, 28.6, "A hearth without a house. In the soot somebody has drawn a table, four chairs, and a pot with steam coming out of it.", "Look: E"); shade(put("brass_b", 127.55, .25, 28.45, 20, 14), Vector3(.35, .33, .3), .7)
	# E7: a tree has moved in
	var tr := put("maple_a", 127.0, -.05, 65.6, 130, 0, 0, .78, false, 46.0); var tf := put("maple_a_far", 127.0, -.05, 65.6, 130, 0, 0, .78, false, 0.0); tf.visibility_range_begin = 46.0; tr.visibility_range_end_margin = 0; wall(127.0, 2, 65.6, .45, 4, .45)
	many([["roots_a", 126.6, -.02, 66.3, 20], ["roots_a", 127.7, -.02, 65.0, 130, 0, 0, .8], ["drift_a", 122.0, -.02, 71.0, 180, 0, 0, 1.2], ["drift_c", 121.2, -.02, 58.4, 0, 0, 0, 1.2], ["leaves_flat", 126.0, .03, 64.4, 0, 0, 0, 1.3], ["leaves_flat", 128.4, .03, 66.8, 90, 0, 0, 1.3], ["leaves_flat", 125.4, .03, 67.4, 200, 0, 0, 1.2], ["leaves_flat", 129.0, .03, 64.0, 300, 0, 0, 1.2], ["leaves_flat", 127.4, .03, 62.6, 40, 0, 0, 1.1], ["fern_b", 131.4, 0, 69.8, 0], ["fern_a", 130.8, 0, 70.2, 90], ["door_l", 132.0, .10, 61.0, 30, 84, 0, .74]])
	rag("rag_b", 127.24, 1.75, 65.75, 60); read(127.0, 1.5, 65.6, "A maple, forty years old or so. The floor it broke was already nobody's.", "Look: E", 2.6)
	# E8: somebody still sets the table
	many([["bowl", 110.38, .14, 63.1, 0], ["bowl", 110.44, .14, 62.65, 50, 0, 0, .8], ["fl_blue", 109.7, 0, 64.3, 0, 0, 0, 1.2], ["fl_blue2", 110.1, 0, 64.5, 40], ["drift_c", 100.3, -.02, 58.7, 0], ["drift_a", 104.0, -.02, 66.5, 180], ["leaves_flat", 107.6, .03, 63.4, 0], ["leaves_flat", 103.6, .03, 61.8, 100], ["nettle", 101.0, 0, 65.4, 0, 0, 0, 1.6], ["nettle", 101.4, 0, 65.7, 90, 0, 0, 1.4], ["basket", 110.4, .13, 63.6, 80, 0, 0, .8]])
	for i in 3: var ap := put("apple", 110.34 + .07 * sin(i * 2.1), .17 + .05 * int(i == 2), 63.1 + .06 * cos(i * 2.1), i * 80); find(110.38, .3, 63.1, "food", 1, "An apple, set out in a clean bowl on the doorstep of a house without walls. It is fresh.", ap)
	read(110.4, .5, 62.7, "The second bowl has milk in it. Small footprints, three toes and a heel, go off to the west.", "Look: E", 1.8)

# ---------------------------------------------------------------- E9: the shrine of St. Ras
func shrine() -> void:
	var k := put("east_knight", 102.0, .43, 25.92, 0, 0, 0, 1.35, true, 0.0)
	for i in k.mesh.get_surface_count(): var s: ShaderMaterial = k.mesh.surface_get_material(i); s.set_shader_parameter("tint", Vector3(.98, .97, .95)); s.set_shader_parameter("dust", .12); s.set_shader_parameter("moss", .0)
	var mo := leaf_on_wall(sc("east_mosaic_tally", 101.2, .06, 30.2, UP, 4.6, 4.6, Color(1.0, .98, .94), .96), .35); mo.normal_fade = .7
	mo.sorting_offset = 1
	for i in 6: var fd := leaf_on_wall(sc("east_field_tally", 96.75 + 5.5 * (i % 3), .06, 27.65 + 5.5 * (i / 3), UP, 5.5, 5.5, Color(.97, .96, .92), .92, 0.0, [0, 90, 180, 270, 180, 0][i]), .35); fd.normal_fade = .7
	# leaves and moss lie on it, in the corners and where the roof is open
	many([["drift_a", 95.2, .04, 24.95, 10, 0, 0, 1.2], ["drift_c", 94.3, .04, 34.6, 90, 0, 0, 1.2], ["drift_b", 98.2, .04, 24.98, 0, 0, 0, 1.1], ["drift_b", 106.4, .04, 25.0, 0, 0, 0, 1.2], ["drift_c", 109.6, .04, 25.1, -90], ["leaves_flat", 104.6, .05, 28.4, 0], ["leaves_flat", 99.0, .05, 32.6, 70], ["leaves_flat", 96.6, .05, 29.0, 200], ["leaves_flat", 103.6, .05, 33.6, 130], ["leaves_flat", 100.4, .05, 36.6, 30], ["moss_a", 99.6, .05, 28.9, 0, 0, 0, 1.6], ["moss_a", 99.9, .05, 29.15, 70, 0, 0, 1.1], ["moss_a", 103.1, .05, 31.4, 20, 0, 0, 1.4], ["fern_a", 109.5, .04, 28.2, 0, 0, 0, 1.2], ["fern_b", 109.2, .04, 27.6, 80], ["fern_a", 105.7, .04, 34.6, 120], ["fl_blue", 104.6, .03, 27.1, 0, 0, 0, 1.15], ["fl_blue", 104.95, .03, 27.4, 100], ["fl_dande", 98.4, .04, 27.4, 40, 0, 0, 1.1], ["fl_yellow", 106.9, .03, 30.6, 0, 0, 0, 1.2], ["roots_a", 94.6, .03, 31.6, 80]])
	for q: Array in [[97.4, 30.6], [98.6, 29.7], [103.9, 29.6], [101.6, 33.4], [96.0, 33.0], [105.4, 31.6]]: put("grass_%d" % (int(q[0] * 10) % 4), q[0], .04, q[1], q[0] * 77, 0, 0, 1.5)
	# offerings, old. the wax is older than most who read this
	many([["vase_a", 100.42, .20, 27.18, 40, 0, 0, .8], ["pot_a", 103.62, .20, 27.05, 200], ["bowl", 102.9, .43, 26.78, 0, 0, 0, .8], ["jug_a", 100.0, .05, 27.25, 70, 86], ["goblet", 101.35, .43, 26.86, 20, 0, 0, .8], ["dagger", 102.35, .445, 26.86, 60, 90], ["east_coins", 102.9, .47, 26.78, 0, 0, 0, .55]])
	for q: Array in [[100.86, .43, 26.86, .12], [101.02, .43, 26.72, .06]]: candle(q[0], q[1], q[2], q[3])
	stub(100.72, .43, 26.70, .05); stub(103.08, .43, 26.64, .035); stub(103.2, .43, 26.8, .07); stub(101.6, .20, 27.2, .03)
	rag("rag_c", 101.80, 1.33, 26.60, 10, .62) # one blue strip on the cross-guard
	shaft = beam(Vector3(109.6, 6.0, 29.9), Vector3(102.0, 1.5, 25.9), Color(1, .86, .62), .9, 13, 13, 1.8); saint = lamp(102.0, 1.9, 28.0, Color(1, .84, .62), .0, 5.0)
	sound("forest_night_birds", 104, 4, 30, -24, 12)
	use(102, 1.35, 27.0, "Kneel: E", kneel_down, 2.6); near(102, .2, 30.5, 5.0, func() -> void: if not main.flags.has("ras_seen"): main.flags["ras_seen"] = true; say("It is quiet in here. Not empty: quiet.", 4))
func stub(x: float, y: float, z: float, h: float) -> void: var c := CylinderMesh.new(); c.top_radius = .022; c.bottom_radius = .034; c.height = h; c.radial_segments = 10; var m := MeshInstance3D.new(); m.mesh = c; m.position = Vector3(x, y + h / 2, z); var s := ShaderMaterial.new(); s.shader = load("res://shaders/prop.gdshader"); s.set_shader_parameter("tint", Vector3(.62, .54, .40)); s.set_shader_parameter("noise_t", World.make_noise()); m.material_override = s; add_child(m)
const OATHS := [["To go down, and to come back up.", "return"], ["To bring home the ones who stayed below.", "bring"], ["To find what hums under the stone, and end it.", "end"], ["Not today.", ""]]
func kneel_down() -> void:
	if kneeling or player.frozen: return
	kneeling = true; player.frozen = true; player.velocity = Vector3.ZERO; if player.lantern_on: player.lantern(false)
	Sfx.ui(player, "crouch_rustle", -12); var d: Vector3 = Vector3(102, 0, 26.2) - player.global_position; var tw := create_tween(); tw.tween_property(player, "rotation:y", player.rotation.y + wrapf(atan2(-d.x, -d.z) - player.rotation.y, -PI, PI), 1.4).set_trans(Tween.TRANS_SINE); tw.parallel().tween_property(player.cam, "rotation:x", .10, 1.4)
	if main.flags.has("st_ras"): tw.tween_interval(1.2); tw.tween_callback(func() -> void: say("\"%s\" You said it here. The stone has not forgotten; neither have you." % oath_text(main.flags["st_ras"]), 6)); tw.tween_interval(4.0); tw.tween_callback(stand_up); return
	tw.tween_interval(1.6); tw.tween_callback(func() -> void: say("He has knelt here longer than the prison has stood. Nobody is waiting for you to speak.", 5)); tw.tween_interval(4.6)
	tw.tween_callback(func() -> void: main.hud.talk("St. Ras, who kept his word", "If you mean to promise something, this is the place. Say only what you will do.", OATHS, sworn))
func oath_text(k: String) -> String:
	for o: Array in OATHS: if o[1] == k: return o[0]
	return ""
func sworn(i: int) -> void:
	main.hud.close()
	if OATHS[i][1] == "": say("You get up again. That is allowed.", 3); stand_up(); return
	main.flags["st_ras"] = OATHS[i][1]; main.flags["blessed"] = true; player.hp = 100; player.stamina = 100; Sfx.ui(player, "parry_ring", -18, .5); var tw := create_tween(); tw.tween_interval(1.0); tw.tween_callback(func() -> void: say("The sun moves a hand's width. It is warm on your neck.\nWhile you keep to your word, you will not bleed out alone.", 7)); tw.tween_interval(4.5); tw.tween_callback(stand_up)
func stand_up() -> void: kneeling = false; player.frozen = false

# ---------------------------------------------------------------- E10 - E12: the cold rooms
func cold_rooms() -> void:
	# E10: bare. The wind carries leaves in as far as one line, and no leaf lies behind it
	many([["leaves_flat", 136.6, .015, 81.6, 10], ["leaves_flat", 135.4, .015, 83.0, 100], ["leaves_flat", 137.9, .015, 82.9, 220], ["drift_c", 140.7, .0, 81.3, -90, 0, 0, .9], ["leaves_flat", 136.4, .015, 79.4, 60], ["branch_b", 138.9, .01, 82.6, 15]])
	read(136.5, .2, 85.0, "The dead leaves end here in a line, as if swept. There is no wind, and nobody sweeps.", "Look: E", 2.4)
	mist(136.5, .35, 86.5, 9, .9, 7, .030, Color(.62, .70, .80)); mist(126, .4, 85.5, 6, 1.2, 9, .045, Color(.52, .58, .72)); mist(148.6, .3, 87, 9, .8, 6, .028, Color(.60, .68, .82)); sound("wind_tunnel_far", 128, 1.5, 85.5, -9, 16); door_light(Vector3(136.5, 2.5, 78.0), Vector3(136.2, .4, 88.0), Color(.70, .80, 1), 7.0, 27, 14, 1.6); lamp(136.5, 2.2, 86.0, Color(.62, .72, .95), .50, 7.5); lamp(127.6, 2.4, 85.4, Color(.50, .60, .95), .55, 6.5)
	# E11: six shadows on the wall that nobody throws, and six who lie under them
	leaf_on_wall(sc("east_shadows", 123.05, 1.02, 85.5, Vector3.RIGHT, 5.6, 2.3, Color(.012, .012, .016), .93), .6); many([["shield_b", 123.35, .05, 82.0, 80, -78], ["mace", 125.2, .04, 88.9, 70, 90]]); lay_six()
	read(123.3, 1.4, 85.5, "Six people stood here once, close to the wall, when something very bright and very cold happened behind you.", "Look: E", 2.4)
	# E12: the stone
	var y := 1.0
	for i in 6: # writing on the dome, all the way round
		var a := i * TAU / 6 + .2; var d := Vector3(cos(a), .55, sin(a)).normalized(); var s := sc("east_verse_signs", 148.6 + cos(a) * 1.0, 1.05, 87.0 + sin(a) * 1.0, d, 1.30, .56, Color(.42, .60, 1), .35, .34); s.size.y = .9; s.normal_fade = .15; signs.append(s); signs_e.append(.34)
	for i in 2: var s := sc("east_verse_signs", 148.6, 1.5, 87.0, UP, 1.5, .52, Color(.42, .60, 1), .35, .3, i * 90.0 + 20); s.size.y = .5; signs.append(s); signs_e.append(.3)
	for i in 8: var a := deg_to_rad(22.5 + 45 * i); if absf(angle_difference(a, deg_to_rad(67.5))) > .3: var s := sc("east_verse_signs", 148.6 + cos(a) * 1.21, .38, 87.0 + sin(a) * 1.21, Vector3(cos(a), 0, sin(a)), .92, .30, Color(.42, .60, 1), .30, .35); signs.append(s); signs_e.append(.35)
	ceno = lamp(146.7, 1.25, 86.3, Color(.36, .50, 1), .9, 6.0, false, .06); lamp(150.6, 1.25, 87.8, Color(.36, .50, 1), .8, 5.0, false, .06); sound("heartbeat_loop", 148.6, 1.0, 87.0, -20, 9)
	read(148.6 - 1.0, 1.25, 86.4, "The stone is colder than the room. The signs are not cut; the stone has grown around them. You cannot read them, but you keep starting to dream of a far coast, and of something on it that is asleep.", "Touch: E", 2.3)
	use(148.6 + .383 * 1.5, .5, 87.0 + .924 * 1.5, "Reach inside: E", reach_in, 2.2); read(147.6, 1.5, 84.2, "People in hoods, all walking the same way. Someone has taken a hammer to every face.", "Look: E", 2.0); read(152.8, 1.5, 87.0, "Under the hills an eye, closed. The hammer has not touched this one.", "Look: E", 2.2)
func lay_six() -> void:
	for m in six: if is_instance_valid(m): m.queue_free()
	six.clear(); up = false; left_at = -1
	for q: Array in [[124.2, 82.4, 60], [125.6, 83.9, 200], [124.0, 85.1, 100], [126.7, 86.6, 20], [124.4, 87.6, 130], [127.3, 88.7, 250]]:
		var m := mob("skeleton", q[0], .03, q[1], q[2]); m.set_physics_process(false); m.ap.play("die_back"); m.ap.seek(m.ap.get_animation("die_back").length - .02, true); m.ap.pause(); m.clip_now = "die_back"; m.collision_layer = 0; m.state = "bones"; six.append(m)
func rise() -> void:
	if up: return
	up = true; Sfx.at(self, "bone_rattle", Vector3(125, .5, 85.5), 2, .7); Sfx.ui(player, "adrenaline", -10)
	for i in six.size(): get_tree().create_timer(.5 + i * .55).timeout.connect(func() -> void: var m := six[i]; if is_instance_valid(m) and m.state == "bones": m.set_physics_process(true); m.collision_layer = 2; m.hostile = true; m.target = player; m.last_seen = player.global_position; m.go("getup"); m.play("getup", .1); Sfx.at(m, "bone_rattle", m.global_position, -4))
func reach_in() -> void:
	if trap_t > 0: say("The hole is empty. It has been empty for years."); return
	trap_t = 25; Sfx.at(self, "latch", Vector3(149.2, .4, 88.3), 2); var f := lamp(149.25, .5, 88.6, Color(.22, .26, 1), 0, 9, true); var tw := create_tween(); tw.tween_property(f, "light_energy", 26.0, .05); tw.tween_property(f, "light_energy", 0.0, .9).set_ease(Tween.EASE_OUT); tw.tween_callback(func() -> void: flicker = flicker.filter(func(q: Array) -> bool: return q[0] != f); f.queue_free())
	Sfx.ui(player, "ghoul_bride_sig_sob", -8, .5); player.hurt(10, Vector3(.38, 0, .92), "cold", null); player.stamina = 0; say("Blue-black light, and all strength goes out of your arm. The hole behind it is empty. Someone was here before you, and paid too.", 6)

# ---------------------------------------------------------------- E13 - E15: Coal
func den_of_coal() -> void:
	wall(107.2, 5.42, 79.7, 2.2, .5, 3.2, 0, -6.4) # earth and flat stones over the gap in the threshold (zones/east.py)
	many([["rushes", 105.3, 5.74, 84.3, 0, 0, 0, 1.25], ["rushes", 104.0, 5.80, 83.3, 70, 0, 0, 1.15], ["rushes", 106.4, 5.70, 85.3, 140, 0, 0, 1.2], ["rushes", 106.4, 5.78, 83.0, 210, 0, 0, 1.0], ["rushes", 103.6, 5.86, 85.0, 300], ["leaves_flat", 103.2, 5.86, 82.3, 40], ["leaves_flat", 107.0, 5.72, 80.6, 0], ["leaves_flat", 106.8, 5.62, 78.6, 80], ["branch_a", 103.0, 5.84, 84.1, 50], ["branch_b", 107.6, 5.76, 85.6, 120], ["branch_a", 105.8, 5.74, 86.1, 100, 0, 0, .8], ["bark_a", 104.6, 5.80, 82.0, 30], ["deer_skull", 102.6, 5.84, 85.4, 60, -12, 20], ["bone_a", 103.1, 5.85, 85.9, 30], ["bone_b", 104.5, 5.80, 86.3, 200], ["carcass", 102.3, 5.86, 84.4, 100, 0, 0, .8], ["bone_a", 107.0, 5.74, 84.4, 80, 0, 0, .8]])
	# the gifts, beside the way in, where he will see them first
	many([["east_wineskin", 108.35, 5.90, 82.1, 30], ["east_wineskin", 108.05, 5.86, 82.45, 150], ["east_wineskin", 108.55, 5.92, 82.55, -60, 0, 0, .9], ["brass_a", 108.5, 5.90, 81.45, 40], ["brass_b", 108.0, 5.86, 81.75, 10, -30], ["goblet", 107.85, 5.92, 82.9, 0, 80, 40], ["east_cloak", 108.42, 5.92, 83.15, 105], ["east_helmet", 108.0, 5.85, 83.6, 40, 10], ["shield_b", 108.95, 5.98, 83.9, -100, -12], ["east_coins", 107.7, 5.86, 82.2, 0], ["basket", 107.65, 5.84, 83.35, 60], ["mace", 108.55, 5.92, 84.2, 30, 88], ["trinkets", 108.93, 6.75, 81.3, 0], ["sack_b", 107.9, 5.82, 84.6, 200, 0, 0, .7]])
	sc("east_paws", 105.45, 6.95, 79.4, Vector3.RIGHT, 1.7, 1.0, Color(.34, .13, .065), .88).size.y = 1.4; sc("east_guest", 108.35, 7.15, 79.3, Vector3.LEFT, 1.3, .59, Color(.75, .73, .68), .8).size.y = 1.4
	read(108.2, 6.1, 82.4, "Wine, a pot, a helmet, a cloak folded small. Nobody lost these. They were brought.", "Look: E", 2.2); read(105.7, 7.0, 79.2, "Paw prints in red earth, each by another hand. Beside them, in chalk, the names of those who came out again.", "Look: E", 2.0)
	coal = mob("bear", 105.2, 5.85, 84.5, 35, true); coal.model.scale = Vector3.ONE * 1.18; coal.idle_clip = "sleep"; coal.set_physics_process(false); coal.position.y = 5.78; coal_play("sleep"); coal.model.position.y = -.02; sound("bear_sig_sleep", 105.2, 6.2, 84.5, -9, 14)
	if main.flags.has("coal_friend"): coal_fed = 1
	coal_spot = use(105.2, 6.5, 84.5, "", give_food, 3.4)
	near(106.8, 6, 79.5, 2.6, func() -> void: if coal.state != "dead" and not coal.hostile: say("The smell of an old wet dog, and something very large breathing in its sleep." if not main.flags.has("coal_friend") else "One eye opens, sees that it is you, and shuts again.", 5))
	door_light(Vector3(106.9, 8.1, 77.2), Vector3(105.6, 5.9, 84.4), Color(.88, .92, 1), 7.0, 29, 12, .25); lamp(105.6, 7.9, 82.6, Color(.86, .88, .90), 1.9, 6.5)
	# E14: what he did not like
	put("skull", 96.0, 6.42, 82.55, 25).scale = Vector3(1.28, 1.02, 1.12); put("stone_e", 95.95, 6.1, 82.4, 30, 0, 0, .42)
	many([["bone_a", 96.6, 6.06, 84.3, 50], ["spikes", 95.6, 6.09, 84.0, 0], ["wreck_4", 96.9, 6.05, 83.3, 30, 0, 0, .8], ["wreck_5", 97.3, 6.06, 84.5, 100], ["clothes_a", 95.4, 6.08, 83.1, 80, 0, 0, .55], ["bone_b", 97.6, 6.08, 84.6, 200], ["sack_b", 96.2, 6.05, 85.1, 200, 0, 0, .7], ["drift_c", 95.3, 6.06, 84.8, 100, 0, 0, .8]])
	for q: Array in [[96.3, 6.05, 83.1, 34], [97.2, 6.06, 84.0, 18], [95.9, 6.08, 84.6, 12]]: var c := put("east_coins", q[0], q[1], q[2], q[3] * 7, 0, 0, .6 + q[3] * .014); find(q[0], q[1] + .1, q[2], "copper", q[3], "%d copper coins, a little chewed." % q[3], c)
	lamp(97.0, 7.9, 83.8, Color(.78, .82, .90), .55, 4.5)
	read(96.0, 6.5, 82.6, "A dwarf, by the width of the brow. The lower jaw is gone. The coins he can still keep an eye on.", "Look: E")
	lamp(98.9, 7.9, 88.2, Color(.74, .80, .92), .45, 4.0)
	# E15: bare. Four strokes in the rock, higher than Coal could ever reach
	many([["leaves_flat", 98.8, 6.21, 88.3, 40, 0, 0, .8], ["branch_b", 97.6, 6.22, 88.9, 70]]); sc("east_claws", 99.6, 7.65, 89.7, Vector3.FORWARD, .95, 1.15, Color(.30, .28, .24), .85).size.y = 1.6; read(99.6, 7.5, 89.4, "Claw marks. You hold up your hand, then your sword, and still do not reach the top of them. They are old. Coal does not sleep in this one.", "Look: E", 2.6)
func coal_play(c: String) -> void: if coal_clip != c: coal_clip = c; coal.play(c, .6)
func give_food() -> void:
	if coal.hostile or coal.state == "dead": return
	if int(bag.get("food", 0)) < 1: say("He smells your hands. There is nothing in them, and he forgives you." if coal_fed > 0 else "He smells your hands. There is nothing in them.", 4); coal_play("sniff"); coal_until = t + 4.5; return
	bag["food"] = int(bag.food) - 1; Sfx.ui(player, "crouch_rustle", -10); coal_play("sniff"); coal_until = t + 14; get_tree().create_timer(3.4).timeout.connect(func() -> void: if not coal.hostile: coal_play("eat"); Sfx.at(self, "bear_idle", coal.global_position + UP, -6))
	get_tree().create_timer(9.5).timeout.connect(func() -> void: if not coal.hostile: main.flags["coal_friend"] = true; coal_fed = 1; Sfx.at(self, "bear_sig_breath", coal.global_position + UP, -2); say("He eats it politely, puts his chin on the straw and looks at you until his eyes close.\nThey say it means luck.", 7))

# ---------------------------------------------------------------- E16, E17: the lion and the hermit
func lion_caves() -> void:
	many([["carcass", 108.8, 17.62, 6.2, 30, 0, 0, 1.35], ["deer_skull", 109.7, 17.62, 6.0, 20, 0, 24], ["haunch", 108.2, 17.70, 6.9, 70, 86, 0, .85], ["bone_a", 108.6, 17.62, 3.4, 30], ["bone_b", 107.2, 17.70, 2.6, 100], ["bones_b", 106.0, 17.84, 2.2, 40, 0, 0, .8], ["leaves_flat", 109.4, 17.62, 8.2, 0], ["leaves_flat", 108.9, 17.62, 6.4, 90], ["branch_a", 111.8, 17.56, 6.2, 40], ["dry_1", 112.4, 17.56, 5.4], ["drift_b", 108.0, 17.62, 1.8, 20], ["leaves_flat", 102.6, 17.90, 7.2, 40]])
	var bl := sc("east_shadows", 108.8, 17.62, 6.4, UP, 2.4, 1.3, Color(.10, .018, .012), .55, 0.0, 70); bl.size.y = .5
	for q: Array in [[108.9, 17.62, 7.6, 20.0], [105.4, 17.85, 6.8, 82.0]]: sc("east_tracks", q[0], q[1], q[2], UP, .52, 2.8, Color(.045, .035, .028), .75, 0.0, q[3]).size.y = .7
	read(108.9, 17.7, 7.4, "Tracks as wide as your hand, without claws. The dust in them is still soft.", "Look: E", 2.4); sound("wind_forest", 109, 19, 9.5, -20, 10); beam(Vector3(110.6, 20.9, 12.6), Vector3(107.8, 17.6, 5.6), Color(1, .90, .74), 9.0, 22, 12, 1.4); lamp(109.0, 19.4, 6.4, Color(.86, .88, .92), 1.0, 6.5)
	if randi() % 4 == 0 and player: lion = mob("lion", 107.4, 17.80, 3.0, 60); near(109.2, 17.5, 10.6, 3.0, func() -> void: if lion.state != "dead": Sfx.at(self, "lion_idle", lion.global_position + UP, 0))
	# the hermit went away, or did not
	many([["rushes", 101.2, 17.93, 6.7, 0, 0, 0, 1.2], ["rushes", 100.0, 17.95, 7.2, 100], ["rushes", 102.4, 17.95, 5.8, 220, 0, 0, .9], ["robe", 99.05, 19.55, 5.2, 72], ["candle_w", 101.55, 18.72, 4.62, 0], ["bowl", 99.3, 17.98, 7.75, 0], ["bedroll_a", 100.75, 18.22, 8.7, 6, 0, -9], ["jug_b", 98.9, 18.0, 6.0, 0, 86, 30]]); wall(101.15, 18.3, 4.75, 1.5, .85, .74, 4)
	sc("east_hermit", 101.4, 19.75, 4.0, Vector3.BACK, 1.75, .48, Color(.55, .52, .46), .85).size.y = 1.6; read(101.3, 19.6, 4.3, "Scratched with a nail, very evenly: \"I came here for the quiet. It is not quiet. It hums. Under the stone it hums.\"", "Read: E", 2.6)
	read(99.1, 18.9, 5.3, "A brown robe on its peg. He did not take it with him, and it is cold up here.", "Look: E", 1.9)
	body("brigand", "die_fwd", .98, Vector3(103.0, 17.90, 6.9), 250); many([["shield_a", 103.9, 17.96, 6.2, 30, -84], ["sword", 102.2, 17.95, 8.0, 118, 88], ["sack_a", 103.55, 17.93, 7.25, 20, 80, 0, .32]])
	put("lantern", 102.25, 17.94, 6.05, 40, 0, 0, .55); lamp(102.25, 18.32, 6.05, Color(1, .76, .46), 1.7, 6.5, true, .3); flames(102.25, 18.03, 6.05, .05, .09, 1)
	read(102.3, 18.1, 6.0, "His lantern is still burning, low. He has not been here long.", "Look: E", 1.7)
	find(103.5, 18.0, 7.2, "wine", 1, "From the dead man's belt: a full flask of wine, a soiled scarf, a worn deck of cards. The queen of cups is missing."); find(102.75, 18.0, 6.7, "gold", 3, "Three gold coins in his glove. He had a sword, mail and a shield. The lion had patience.")
	# two stores: empty shelves. Rings where jars stood
	for q: Array in [[94.72, 19.11, 4.5, 90.0], [97.7, 19.11, 10.9, 0.0]]: sc("east_rings", q[0], q[1], q[2], UP, 1.45, .35, Color(.10, .09, .075), .7, 0.0, q[3]).size.y = .16
	many([["vase_a", 94.62, 19.67, 5.1, 0, 0, 0, .7], ["leaves_flat", 96.6, 18.2, 4.4, 0, 0, 0, .8], ["net_web_a", 95.0, 20.2, 3.0, 40]]); sound("amb_cavern", 101, 18, 6, -16, 10)

# ---------------------------------------------------------------- the first living thing
func first_life() -> void:
	deer_make()
	put("stump", 142.5, .10, 58.5, 200, 0, 0, 1.12, true, 60)
	if main.flags.has("rabbit"): return
	rabbit = put("east_rabbit", 142.5, .50, 58.48, 50, 0, 0, 1.15, false, 60); many([["fl_dande", 143.4, 0, 59.3, 0], ["fl_dande", 143.7, 0, 58.9, 80], ["fern_a", 141.6, 0, 59.2, 0]])
## three does in the meadow. They graze, look up, and are gone before you are near
func deer_make() -> void:
	if not has("east_deer"): return
	for q: Array in [[114.5, 51.6, 200.0, 1.0], [116.8, 53.0, 250.0, .94], [112.6, 53.4, 120.0, .86]]:
		var g := Lib.inst("east_deer", Vector3(q[0], -.03, q[1]), q[2], q[3]); var src := g.mesh.surface_get_material(0) as ShaderMaterial; var s := ShaderMaterial.new(); s.shader = load("res://shaders/east_deer.gdshader"); s.set_shader_parameter("tex", src.get_shader_parameter("tex")); s.set_shader_parameter("nrm", src.get_shader_parameter("nrm")); g.material_override = s; g.visibility_range_end = 95; g.extra_cull_margin = .6; add_child(g); does.append({"n": g, "graze": 1.0, "want": 1.0, "next": randf_range(1, 6), "sp": 0.0, "ph": randf() * 6})
func deer_tick(dt: float) -> void:
	does = does.filter(func(q: Dictionary) -> bool: return is_instance_valid(q.n) and not (q.n as Node).is_queued_for_deletion())
	for d: Dictionary in does:
		var n: MeshInstance3D = d.n
		d.next -= dt; var far := 99.0; if player: far = player.global_position.distance_to(n.global_position)
		if not deer_run and far < 34 and d.want > 0 and randf() < dt * .5: d.want = 0.0; d.next = randf_range(3, 6)
		elif d.next < 0: d.want = 0.0 if d.want > .5 else 1.0; d.next = randf_range(4, 9) if d.want > .5 else randf_range(1.5, 3)
		if far < 19 or (far < 30 and player.noise > 8): if not deer_run: deer_run = true; Sfx.at(self, "step_foliage", n.global_position, -4, 1.2, 40)
		if deer_run: d.want = 0.0; d.sp = move_toward(d.sp, 8.5, dt * 9); d.ph += dt * d.sp * 1.75; var to := Vector3(88, 0, 47.0 + n.scale.x * 3) - n.global_position; to.y = 0; n.rotation.y = lerp_angle(n.rotation.y, atan2(to.x, to.z), dt * 3.5); n.global_position += n.global_basis.z.normalized() * d.sp * dt; n.global_position.y = -.03 + maxf(0, sin(d.ph * .5)) * .22; if to.length() < 6 or n.global_position.x < 92: n.queue_free()
		d.graze = move_toward(d.graze, d.want, dt * 1.3); n.set_instance_shader_parameter("graze", smoothstep(0, 1, d.graze)); n.set_instance_shader_parameter("gait", clampf(d.sp / 8.5, 0, 1) * .75); n.set_instance_shader_parameter("phase", d.ph)
func rabbit_tick(dt: float) -> void:
	if not is_instance_valid(rabbit): return
	if hop < 0:
		rabbit.scale.y = 1.15 * (1 + .012 * sin(t * 7)) # it breathes fast
		if player:
			var d := player.global_position.distance_to(rabbit.global_position); if d < 14: var v := player.global_position - rabbit.global_position; rabbit.rotation.y = lerp_angle(rabbit.rotation.y, atan2(v.x, v.z) + .9, dt * 1.2)
			if d < 4.8 or (d < 9 and player.noise > 8): hop = 0; hop_from = rabbit.global_position; Sfx.at(self, "step_foliage", hop_from, -10, 1.7); main.flags["rabbit"] = true
		return
	hop += dt; var way: Array[Vector3] = [hop_from, Vector3(140.3, 0, 60.6), Vector3(138.4, 0, 60.4), Vector3(136.4, 0, 62.3), Vector3(134.9, 0, 64.6), Vector3(133.2, 0, 66.0)]; var k := hop / .30; var i := int(k); if i >= way.size() - 1: rabbit.queue_free(); rabbit = null; return
	var f := k - i; var a := way[i]; var b := way[i + 1]; rabbit.global_position = a.lerp(b, f) + UP * (sin(f * PI) * .42); rabbit.rotation = Vector3(-cos(f * PI) * .55, atan2(b.x - a.x, b.z - a.z), 0); if fmod(k, 1.0) < dt / .30: Sfx.at(self, "step_dirt", rabbit.global_position, -18, 1.8)

# ---------------------------------------------------------------- every frame
func tick(dt: float) -> void:
	t += dt; var p := eye(); if p == Vector3.ZERO: return
	dt = minf(dt, .1); trap_t -= dt
	# E2: what was written in fire needs darkness
	if inbox(p, 128, -1, 5, 139, 5, 19):
		var dark := not lamp_on(); chalk = move_toward(chalk, 1.0 if dark else 0.0, dt * (.5 if dark else 1.6) if player else 1.0)
		var fc: Dictionary = get_meta("fc"); fc.hint = "Read: E" if chalk > .5 else ""
		if player and not hinted and not dark and inbox(p, 129, 0, 9, 134, 4, 15): hinted = true; say("Along the edge of your lantern's light the wall seems warm. The lantern is too bright to be sure.", 6)
	for d in flame_chalk: var fl := .85 + .15 * sin(t * 1.7) * sin(t * 2.9); d.emission_energy = chalk * chalk * 2.6 * fl; d.visible = chalk > .01; chalk_glow.light_energy = chalk * chalk * .30 * fl
	# E5
	if is_instance_valid(beetle):
		var alive := beetle.state != "dead"; red.light_energy = move_toward(red.light_energy, 2.3 * (.86 + .14 * sin(t * 2.1) * sin(t * 1.3)) if alive else .5, dt * 2)
		for i in red_far.size(): var q := red_far[i]; var e: float = [1.8, 4.0][i] * (1.0 if alive else .15) * (1.0 if beetle.global_position.x < 126.5 else .5); q.light_energy = e * (.86 + .14 * sin(t * 2.1) * sin(t * 1.3))
		if alive and beetle.peaceful:
			beetle.model.position.z = .05 * sin(t * 5.0) * float(fmod(t, 5) < 3.4); beetle.model.rotation.x = .10 * absf(sin(t * 5.0)) * float(fmod(t, 5) < 3.4)
			if player: var d := p.distance_to(beetle.global_position); if d < 3.1 or (d < 7 and player.noise > 8 and p.x < 127): beetle.peaceful = false; beetle.hostile = true; beetle.last_seen = player.global_position; beetle.voice("alert", 2); beetle.go("chase"); beetle.model.rotation.x = 0
	cold_tick(p, dt)
	# shrine: while you kneel the light finds him
	kneel = move_toward(kneel, 1.0 if kneeling else 0.0, dt * .35); shaft.light_energy = 0.9 + 4.5 * kneel; saint.light_energy = .9 * kneel
	if player:
		if kneeling: player.crouch = 1.0; AudioServer.set_bus_volume_db(AudioServer.get_bus_index("World"), -9 * kneel)
		elif kneel > 0: AudioServer.set_bus_volume_db(AudioServer.get_bus_index("World"), -9 * kneel)
		if main.flags.has("blessed") and player.hp > 0 and player.hp < 50 and player.since_hurt > 5: player.hp += dt * 1.2
	if is_instance_valid(coal): coal_tick(p)
	rabbit_tick(dt); deer_tick(dt)
func coal_tick(p: Vector3) -> void:
	if coal.state == "dead": coal_spot.hint = ""; return
	if coal.hostile:
		if not coal.is_physics_processing(): coal.set_physics_process(true); coal.idle_clip = "idle"; coal.go("chase"); coal_spot.hint = ""; coal_clip = ""
		if player and player.hp <= 0: coal.hostile = false; coal.peaceful = true
		return
	var d := p.distance_to(coal.global_position + UP); var food := int(bag.get("food", 0)) > 0; coal_spot.hint = "" if d > 3.4 else "Give him food: E" if food else "Hold out your hand: E"
	if t < coal_until: return
	coal_play("sleep" if d > 6.5 or p.y < 5 or (coal_fed > 0 and d > 3.6) else "idle" if d > 3.4 else "sniff")
func cold_tick(p: Vector3, dt: float) -> void:
	var inside := inbox(p, 122.5, -1, 79.4, 153.5, 5, 90.5); var in11 := inbox(p, 122.5, -1, 80.8, 129.3, 5, 90.5); lk = move_toward(lk, .33 if in11 else 1.0, dt * .9)
	if player: player.lan.light_energy *= lk; player.glow.light_energy *= lk
	else:
		var c := get_viewport().get_camera_3d(); var l := c.get_node_or_null("Lantern") as OmniLight3D if c else null; if l: l.light_energy = 2.3 * (.33 if in11 else 1.0)
	cold = move_toward(cold, 1.0 if inside else 0.0, dt * .5)
	for i in signs.size(): signs[i].emission_energy = signs_e[i] * (.55 + .45 * sin(t * .9 + i * .8)) * (1.5 if trap_t > 24 else 1.0)
	if not player: return
	if inside:
		breath_t -= dt; if breath_t < 0: breath_t = 3.4 if player.noise < 6 else 1.6; var f := -player.cam.global_basis.z; puff(player.cam.global_position + f * .38 - UP * .16, f, 7, 1.8, .15, .12)
		unease_t -= dt; if unease_t < 0: unease_t = randf_range(9, 20); var o := player.global_position - player.global_basis.z * -randf_range(3, 6) + UP; Sfx.at(self, ["battle_far", "ghoul_monk_sig_pray", "bone_rattle", "scrape_stone"][randi() % 4], o, -17, randf_range(.5, .7), 16)
		if in11 and p.x < 128.6: rise()
	# they keep to their rooms
	var gone := 0
	for m in six:
		if not is_instance_valid(m) or m.state == "dead": gone += 1; continue
		if m.state == "bones": continue
		var q := m.global_position; if q.z < 79.5 or q.x > 153.2: m.global_position = Vector3(clampf(q.x, 123, 153), q.y, maxf(q.z, 79.5)); m.velocity = Vector3.ZERO
		if not inside and m.state in ["chase", "circle", "notice"]: m.hostile = false; m.go("home")
	# and when you come back they lie there again
	if up:
		if inside: left_at = -1.0
		elif left_at < 0: left_at = t
		elif t - left_at > (300.0 if p.distance_to(Vector3(136, 1, 80)) < 45 else 4.0): lay_six()
