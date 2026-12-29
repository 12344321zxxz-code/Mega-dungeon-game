extends Zone
## Nature of the west canyon: copse W1, pool W2, ruin W3, wolves W4, hot spring W5, caves W6-W9, cliff trail, water, small life.
## Shapes come from tools/props/wild_make.py (they follow the rock), pictures from wild_marks.py, sound loops from wild_sounds.py.
const M := "res://assets/models/"
const WATER := -.24                       # level of the pool
const SPRING := Vector3(69.5, 24.06, 4.9) # middle and water level of the hot basin
const MID := Vector3(76, 0, 60)           # middle of the copse
var lib := {}; var P: Dictionary; var A: Dictionary; var mats := {}
var birds: Array = []; var flies: Array = []; var fish: Array = []; var crows: Array = []; var tree: Array = [null, null]; var tree_now := 0; var tree_want := 0; var quiet := 0.0
var wolves: Array = []; var wolves_up := false; var watchers: Array = []; var horn: Mob; var been_below := false; var struck := false; var spider: Node3D; var spider_ap: AnimationPlayer; var spider_state := 0
var veil: ColorRect; var swim := 0.0; var wet_step := 0.0; var hot_t := 0.0; var was_in := false; var glint: MeshInstance3D; var cub_t := 4.0; var fetch: Array = []

func build() -> void:
	for f: String in ["wild_water", "wild_rock", "wild_life"]:
		var n: Node = (load(M + f + ".glb") as PackedScene).instantiate(); for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false): lib[str(mi.name)] = mi.mesh
		n.free()
	P = World.jload(M + "wild_places.json"); A = P.anchors
	for k: String in P: if k != "anchors": for q: Array in P[k]: put(q[0], q[1], q[2], q[3], q[4], q[5], q[6], q[7], q[8], q[9])
	tidy(); ground(); water(); pool_side(); spring(); copse(); ruin(); wolves_den(); spider_cave(); gypsum(); paintings(); old_lair(); trail(); life(); people()
# ---- helpers
func at(n: String, up := 0.0) -> Vector3: return Vector3(A[n][0], A[n][1] + up, A[n][2])
func mat(sh: String, par := {}, key := "") -> ShaderMaterial:
	if key != "" and mats.has(key): return mats[key]
	var s := ShaderMaterial.new(); s.shader = load("res://shaders/wild_%s.gdshader" % sh); s.set_shader_parameter("noise_t", World.make_noise()); for k: String in par: s.set_shader_parameter(k, par[k])
	if key != "": mats[key] = s
	return s
func piece(n: String, m: Material, p := Vector3.ZERO, far := 0.0, shadow := false, parent: Node = null) -> MeshInstance3D:
	var mi := MeshInstance3D.new(); mi.mesh = lib[n]; mi.material_override = m; mi.position = p; mi.visibility_range_end = far; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; (parent if parent else self).add_child(mi); return mi
func crowd(n: String, l: Array[Transform3D], m: Material, far: float, shadow := false) -> void: # many of one kind, in cells
	var cells := {}
	for t in l: var k := Vector2i(floori(t.origin.x / 12), floori(t.origin.z / 12)); if not cells.has(k): cells[k] = []; 
	for t in l: cells[Vector2i(floori(t.origin.x / 12), floori(t.origin.z / 12))].append(t)
	for k: Vector2i in cells:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = lib[n]; mm.instance_count = cells[k].size(); var c := Vector3((k.x + .5) * 12, 0, (k.y + .5) * 12)
		for i in cells[k].size(): var t: Transform3D = cells[k][i]; t.origin -= c; mm.set_instance_transform(i, t)
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = m; mi.position = c; mi.visibility_range_end = far; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi)
func drift(kind: int, n: int, p: Vector3, box: Vector3, far: float, size := 1.0) -> void: # things in the air, moved by the graphics card
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = lib["leaf"]; mm.instance_count = n; var r := RandomNumberGenerator.new(); r.seed = 9 + n
	for i in n: mm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * size), Vector3.ZERO)); mm.set_instance_custom_data(i, Color(r.randf(), r.randf(), r.randf(), r.randf()))
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = mat("drift", {"box": box, "kind": kind}); mi.position = p; mi.custom_aabb = AABB(-box * Vector3(.6, .1 if kind == 0 else .6, .6), box * 1.2); mi.visibility_range_end = far; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi)
func own_loop(file: String, p: Vector3, db: float, reach: float, unit := 4.0) -> AudioStreamPlayer3D:
	var f := "res://assets/snd/%s.ogg" % file; if not ResourceLoader.exists(f): return null
	var s: AudioStreamOggVorbis = load(f).duplicate(); s.loop = true; var a := AudioStreamPlayer3D.new(); a.stream = s; a.volume_db = db; a.max_distance = reach; a.unit_size = unit; a.bus = "World" if AudioServer.get_bus_index("World") >= 0 else "Master"; a.position = p; add_child(a); a.play(randf() * 5); return a
func own_shot(file: String, p: Vector3, db := 0.0, reach := 26.0, pitch := 1.0) -> void:
	var a := AudioStreamPlayer3D.new(); a.stream = load("res://assets/snd/%s.ogg" % file); a.volume_db = db; a.max_distance = reach; a.pitch_scale = pitch; a.position = p; add_child(a); a.finished.connect(a.queue_free); a.play()
func rusty(m: MeshInstance3D, t := Vector3(.62, .40, .27)) -> MeshInstance3D: return shade(m, t, .45, .9)

## the common plants and stones were strewn by chance: take away what hangs in the fall or lies in the spring; the oaks stand a little deeper
func tidy() -> void:
	var gone := [Vector4(68.7, 1.5, 20.3, 1.2), Vector4(69.4, 23.2, 13.0, .7), Vector4(67.2, 23.4, 12.6, 1.6), Vector4(66.5, 28.0, 9.3, .9), Vector4(32.9, 9.2, 62.2, 1.6)]; var d: Node
	for n in world.get_parent().get_children(): if n.get_script() and str((n.get_script() as Script).resource_path).ends_with("dressing.gd"): d = n
	if not d: return
	for mi in d.get_children():
		if mi is MultiMeshInstance3D and mi.position.x > 20 and mi.position.x < 100:
			var id := str(mi.get_meta("id", "")); if mi.position.z > 47 and id.substr(0, 3) in ["oak", "map", "fir", "pin"]: mi.layers = 4 # the south wall keeps the sun away here: no sun shadows, lantern shadows stay
			var oak: bool = id.begins_with("oak") and mi.position.z > 30; if id == "grass" or (mi.position.z > 45 and not oak): continue
			var mm: MultiMesh = mi.multimesh; var hard := id.substr(0, 3) in ["roc", "sto", "fir", "pin", "cli", "bou"]
			for i in mm.instance_count:
				var t := mm.get_instance_transform(i); var p: Vector3 = t.origin + mi.position
				if oak and Vector2(p.x - 77.88, p.z - 51.79).length() < .2: t.origin += Vector3(-1.15, 0, -.25)
				if oak and p.x > 60 and p.x < 90 and p.z > 45: t.origin.y -= .17; mm.set_instance_transform(i, t); continue
				if hard and on_way(p): t.basis = Basis().scaled(Vector3.ONE * .001); mm.set_instance_transform(i, t); continue
				for g: Vector4 in gone: if p.distance_to(Vector3(g.x, g.y, g.z)) < g.w: t.basis = Basis().scaled(Vector3.ONE * .001); mm.set_instance_transform(i, t)
		elif mi is StaticBody3D:
			for c in mi.get_children():
				if not c is CollisionShape3D: continue
				if c.shape is CylinderShape3D and Vector2(c.position.x - 77.88, c.position.z - 51.79).length() < .2: c.position += Vector3(-1.15, 0, -.25); continue
				var foot: Vector3 = c.position - (Vector3(0, 2, 0) if c.shape is CylinderShape3D else Vector3.ZERO); if foot.x < 100 and on_way(foot): c.disabled = true; continue
				for g: Vector4 in gone: if c.position.distance_to(Vector3(g.x, g.y, g.z)) < g.w: c.disabled = true
## does it stand in the middle of the trail or of the ledge to the spring?
func on_way(p: Vector3) -> bool:
	for w: Array in A.ways: for i in w.size() - 1:
		var a := Vector3(w[i][0], w[i][1], w[i][2]); var b := Vector3(w[i + 1][0], w[i + 1][1], w[i + 1][2]); if p.distance_to(Geometry3D.get_closest_point_to_segment(p, a, b)) < .95: return true
	return false
# ---- W2: water of the pool, the fall, wet rock
func water() -> void:
	piece("pool", mat("water", {"dome": at("dome"), "fall": Vector3(67.2, 0, A.fall_z)}, "pool")); piece("fall", mat("fall")); var w := mat("wet"); piece("wet", w, Vector3.ZERO, 44.0); var wf := piece("wet_far", w); wf.visibility_range_begin = 44.0
	own_loop("wild_fall", Vector3(67.3, 2.5, A.fall_z), 3.0, 85.0, 7.0); own_loop("wild_fall", Vector3(67.2, 22.0, 14.5), -10.0, 24.0, 3.0)
	mist(67.3, .6, A.fall_z + .4, 7.0, 3.6, 5.5, .16, Color(.84, .91, .93)); mist(67.3, 6.0, 21.0, 4.5, 11.0, 3.6, .045, Color(.86, .92, .94)); mist(67.0, .15, 25.5, 24, 1.5, 11, .028, Color(.80, .88, .86))
	var h := SphereMesh.new(); h.is_hemisphere = true; h.radius = .31; h.height = .31; h.radial_segments = 24; h.rings = 8; lib["dome"] = h; piece("dome", mat("dome", {"brass": 0.0}), at("dome", -.02), 24.0); lamp(A.dome[0], A.dome[1] + .7, A.dome[2], Color(.55, .85, .9), .5, 3.0)
	var foot := Vector3(67.2, -.1, A.fall_z); spray(foot, 60, 3.0); puffs(foot + Vector3(0, .1, 0), 22, 1.5, 1.0); var k := 0
	for q: Array in A.hits: # where it beats on a ledge: drops and a little white smoke
		if q[3] < .5 or q[1] > 22 or k > 3 or (k > 0 and q[1] > lib["last_hit"] - 2.2): continue
		k += 1; lib["last_hit"] = q[1]; spray(Vector3(q[0], q[1] + .05, q[2] + .15), 16, 1.8); puffs(Vector3(q[0], q[1] + .1, q[2] + .2), 6, .7, .55)
## drops that jump where the fall hits
func spray(p: Vector3, n: int, v: float) -> void:
	var c := CPUParticles3D.new(); c.amount = n; c.lifetime = .9; c.preprocess = 1.0; c.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX; c.emission_box_extents = Vector3(1.5, .05, .5); c.direction = Vector3(0, 1, .35); c.spread = 42; c.initial_velocity_min = v * .4; c.initial_velocity_max = v; c.gravity = Vector3(0, -6.5, 0); c.scale_amount_min = .5; c.scale_amount_max = 1.6
	var q := QuadMesh.new(); q.size = Vector2(.05, .05); var m := StandardMaterial3D.new(); m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_color = Color(.62, .70, .72, .5); m.albedo_texture = Fx.dot(); q.material = m; c.mesh = q; c.position = p; c.visibility_range_end = 40; c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(c)
func puffs(p: Vector3, n: int, size: float, up: float) -> void:
	var c := CPUParticles3D.new(); c.amount = n; c.lifetime = 2.2; c.preprocess = 2.2; c.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX; c.emission_box_extents = Vector3(size, .05, .35 * size); c.direction = Vector3(0, 1, .5); c.spread = 40; c.initial_velocity_min = .25 * up; c.initial_velocity_max = .9 * up; c.gravity = Vector3(-.12, .05, .1); c.scale_amount_min = .6; c.scale_amount_max = 1.5
	var g := Gradient.new(); g.offsets = [0.0, .25, 1.0]; g.colors = [Color(1, 1, 1, 0), Color(1, 1, 1, 1), Color(1, 1, 1, 0)]; c.color_ramp = g
	var q := QuadMesh.new(); q.size = Vector2.ONE * size * .95; var m := StandardMaterial3D.new(); m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.vertex_color_use_as_albedo = true; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_color = Color(.74, .80, .82, .20); m.albedo_texture = Fx.dot(); q.material = m; c.mesh = q; c.position = p; c.visibility_range_end = 60; c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(c)
# ---- floor of the canyon: darker earth, more grass, litter, bushes in groups, puddles in the hollows of the path
func ground() -> void:
	var s := world.slate() as ShaderMaterial; s.set_shader_parameter("g_d", world.tex("forest_ground_04", "diff")); s.set_shader_parameter("g_n", world.tex("forest_ground_04", "nor"))
	var im := Image.new(); if im.load_png_from_buffer(FileAccess.get_file_as_bytes(M + "wild_leaf.bin")) == OK: s.set_shader_parameter("leaf_mask", ImageTexture.create_from_image(im))
	piece("puddles", mat("water", {"fall": Vector3(0, 0, -99), "thin": Color(.20, .16, .11), "deep": Color(.07, .06, .045), "murk": 2.0, "calm": 1.0}), Vector3.ZERO, 55.0); var b: Dictionary = World.jload(M + "wild_bushes.json")
	for id: String in b:
		var cells := {}
		for q: Array in b[id]: var k := Vector2i(floori(q[0] / 24), floori(q[2] / 24)); if not cells.has(k): cells[k] = []
		for q: Array in b[id]: cells[Vector2i(floori(q[0] / 24), floori(q[2] / 24))].append(q)
		for k: Vector2i in cells:
			var c := Vector3((k.x + .5) * 24, 0, (k.y + .5) * 24); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = Lib.mesh(id); mm.instance_count = cells[k].size()
			for i in cells[k].size(): var q: Array = cells[k][i]; mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, deg_to_rad(q[3])).scaled(Vector3.ONE * float(q[4])), Vector3(q[0], q[1], q[2]) - c))
			var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.position = c; mi.visibility_range_end = 75.0 if id.begins_with("bush") else 46.0; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if id.begins_with("bush") else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi)
	var dr: Node = load("res://scripts/dressing.gd").new(); var near_: Mesh = dr.tuft(18, 5, .0100); var far_: Mesh = dr.tuft(6, 6, .027); dr.free(); var gm := ShaderMaterial.new(); gm.shader = load("res://shaders/grass.gdshader"); near_.surface_set_material(0, gm); far_.surface_set_material(0, gm)
	var g := FileAccess.get_file_as_bytes(M + "wild_grass.bin").to_float32_array(); var cs := 13.0; var ce := {}
	for i in range(0, g.size(), 6): var k := Vector2i(floori(g[i] / cs), floori(g[i + 2] / cs)); if not ce.has(k): ce[k] = PackedInt32Array(); 
	for i in range(0, g.size(), 6): ce[Vector2i(floori(g[i] / cs), floori(g[i + 2] / cs))].append(i)
	for k: Vector2i in ce:
		var ids: PackedInt32Array = ce[k]; var c := Vector3((k.x + .5) * cs, g[ids[0] + 1], (k.y + .5) * cs); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = near_; mm.instance_count = ids.size()
		for j in ids.size(): var i := ids[j]; mm.set_instance_transform(j, Transform3D(Basis(Vector3.UP, g[i + 5]).scaled(Vector3.ONE * (g[i + 3] * 1.15 + .15)), Vector3(g[i], g[i + 1], g[i + 2]) - c)); mm.set_instance_custom_data(j, Color(g[i + 4], 0, 0))
		for lod in 2: var mi := MultiMeshInstance3D.new(); var m2: MultiMesh = mm if lod == 0 else mm.duplicate(); m2.mesh = near_ if lod == 0 else far_; mi.multimesh = m2; mi.position = c; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.visibility_range_begin = 0.0 if lod == 0 else 13.0; mi.visibility_range_end = 13.0 if lod == 0 else 40.0; add_child(mi)
func pool_side() -> void:
	var pl: Dictionary = World.jload(M + "wild_plants.json"); var g := mat("plant", {"sway": .20, "thin": .7, "gloss": .1}, "reed"); var l := {}
	for q: Array in pl.reed: var k := "reed_" + "ab"[int(q[5])]; if not l.has(k): l[k] = [] as Array[Transform3D]; l[k].append(Transform3D(Basis(Vector3.UP, deg_to_rad(q[3])).scaled(Vector3.ONE * float(q[4])), Vector3(q[0], q[1], q[2])))
	for q: Array in pl.lily: var k := "lily_" + "abc"[int(q[5])]; if not l.has(k): l[k] = [] as Array[Transform3D]; l[k].append(Transform3D(Basis(Vector3.UP, deg_to_rad(q[3])).scaled(Vector3.ONE * float(q[4])), Vector3(q[0], q[1], q[2])))
	for k: String in l: var tl: Array[Transform3D] = []; tl.assign(l[k]); crowd(k, tl, g if k.begins_with("reed") else mat("plant", {"thin": .3, "gloss": .30}, "lily"), 45.0, false)
	own_loop("wild_frogs", Vector3(60, .2, 28.5), -7.0, 26.0); own_loop("wild_frogs", Vector3(75, .2, 27.5), -11.0, 20.0)
	for q: Array in [["wild_hoof", "tr1", 12.0], ["wild_hoof", "tr3", -28.0], ["wild_paw", "tr2", -14.0], ["wild_paw", "tr5", 4.0]]: var p := at(q[1]); scrawl(q[0], p.x, p.y + .1, p.z, Vector3.UP, 1.1, 2.2, Color(.055, .043, .032), .85, 0.0, q[2])
	read(66.2, -.1, 31.6, "Deer, goat, wolf, and one bear as wide as a door. Their tracks lie side by side: at the water nobody fights.", "Look: E", 2.2)
	drift(1, 46, Vector3(61.5, .75, 27.5), Vector3(3.4, 1.0, 2.6), 26.0, .16); drift(1, 40, Vector3(71.6, .7, 28.3), Vector3(2.6, .9, 2.2), 26.0, .16)
# ---- W5: the spring
func spring() -> void:
	piece("basin", mat("traver", {"rock_n": world.tex("rock_boulder_dry", "nor"), "rock_d": world.tex("rock_boulder_dry", "diff")}), Vector3.ZERO, 0.0, true); var b := StaticBody3D.new(); var c := CollisionShape3D.new(); c.shape = (lib["basin_hit"] as Mesh).create_trimesh_shape(); (c.shape as ConcavePolygonShape3D).backface_collision = true; b.add_child(c); b.set_meta("mat", "rock"); add_child(b)
	piece("hot", mat("water", {"hot": 1.0, "mirror": .55, "own": .34, "thin": Color(.55, .74, .52), "deep": Color(.10, .42, .38)}), Vector3.ZERO, 60.0); piece("stream", mat("fall", {"clear_": 1.0, "speed": 1.3, "stretch": 5.0}), Vector3.ZERO, 40.0); piece("dome", mat("dome"), at("brass", .03), 40.0)
	# the light comes through the mouth, falls on the water and goes up to the roof in gold
	lamp(69.4, 24.6, 5.2, Color(.66, .90, .62), .9, 6.0, false, .12, 1.0, .7); lamp(67.6, 25.6, 9.6, Color(.86, .93, .92), 1.9, 8.0, false, 0.0, 1.0, .12)
	mist(69.4, 25.2, 5.0, 7.6, 3.6, 7.0, .10, Color(.88, .93, .84)); mist(67.4, 26.2, 10.6, 5.5, 3.6, 5.5, .07, Color(.90, .93, .90))
	own_loop("wild_spring", SPRING, 0.0, 22.0); sound("drip_cave", 71.5, 27, 3, -12, 14)
	read(69.5, 24.2, 4.9, "A half ball of brass in the floor of the basin. No seam, no pipe, no hole, and hot water comes out of it all the same. Lines run over it like the lines in a hand.", "Look: E", 4.2)
	read(72.9, 23.7, 6.5, "A cup and a bucket. Somebody carried bath water up here, or down. The bucket is burst.", "Look: E", 1.7)
	near(67.3, 23.5, 12.2, 1.6, func() -> void: say("The whole canyon lies below. The gate is small enough to cover with a thumb."))
# ---- W1: the copse
func copse() -> void:
	mist(76, 1.6, 60, 22, 4.4, 24, .040, Color(.92, .84, .66)); drift(0, 210, Vector3(76, 0, 60), Vector3(22, 8.5, 24), 44.0); drift(0, 40, Vector3(74, 0, 51), Vector3(8, 6, 6), 44.0)
	# the sun finds two gaps in the leaves
	var d := Vector3(.8, .52, -.18).normalized(); beam(Vector3(76.6, .2, 56.4) + d * 13, Vector3(76.6, .2, 56.4), Color(1, .88, .68), 13.0, 9.5, 19.0, 4.0); beam(Vector3(75.4, .4, 64.6) + d * 13, Vector3(75.4, .4, 64.6), Color(1, .87, .66), 10.0, 7.5, 19.0, 4.0); lamp(76, 3.2, 59, Color(1, .80, .52), 1.1, 11.0, false, 0.0, .9, .3); lamp(74.5, 2.8, 65.5, Color(1, .82, .56), .8, 9.0, false, 0.0, .9, .3); lamp(72.5, 3, 54, Color(.92, .88, .72), .7, 9.0, false, 0.0, .9, .2)
	for i in 2:
		var p := at(["carveA", "carveB"][i], -.25); var n := Node3D.new(); n.position = p; n.rotation_degrees.y = [6.0, 24.0][i]; add_child(n); tree[i] = n
		var t := Lib.inst("log_b", Vector3(.80, 2.02, .12), 0, 1.25, 0, 90); var src := t.mesh.surface_get_material(0) as ShaderMaterial; t.material_override = mat("trunk", {"tex": src.get_shader_parameter("tex"), "nrm": src.get_shader_parameter("nrm"), "helm": load("res://assets/decals/wild_helm.png"), "helm_n": load("res://assets/decals/wild_helm_nor.png")}, "trunk"); n.add_child(t)
		var b := StaticBody3D.new(); var c := CollisionShape3D.new(); var cy := CylinderShape3D.new(); cy.radius = .40; cy.height = 3.2; c.shape = cy; c.position.y = 1.6; b.add_child(c); n.add_child(b)
		read(p.x, p.y + 1.7, p.z, ["A face in a helmet, cut into the wood. The cut is old: the bark has grown a lip around it. Below it five strokes, as if somebody had counted men.", "The same face. The same helmet, the same five strokes. You did not turn around."][i], "Look: E", 2.4)
	show_tree(0)
	near(76, 0, 60, 4.0, func() -> void: tree_want = 1 if tree_now == 0 else 0, false)
	near(76, 0, 60, 2.4, func() -> void: say("The trees stand in rows. Nobody plants a wood in rows."))
func show_tree(i: int) -> void: tree_now = i; tree_want = i; for k in 2: tree[k].visible = k == i; tree[k].find_children("*", "StaticBody3D", true, false)[0].collision_layer = 1 if k == i else 0
func seen(p: Vector3) -> bool:
	var v := p - player.cam.global_position; if v.length() > 40 or v.normalized().dot(-player.cam.global_basis.z) < .45: return false
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(player.cam.global_position, p, 1)).is_empty()
# ---- W3: the ruin with the buried coins
func ruin() -> void:
	var p := at("ruin"); var q := QuadMesh.new(); q.size = Vector2(.10, .10); var m := StandardMaterial3D.new(); m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_color = Color(1.0, .82, .45, .8); m.albedo_texture = Fx.dot(); q.material = m; lib["glint"] = q; glint = piece("glint", m, p + Vector3(0, .05, 0), 24.0)
	find(p.x, p.y + .05, p.z, "gold", 60, "Under two hands of earth: a pot, broken by a root, and coins from three different kings. Whoever dug here before was one step too far to the left.", glint, "Dig: E")
	read(49.95, .3, 52.8, "Three holes, each a little deeper than the last. In the third one the spade is still standing.", "Look: E", 2.0)
# ---- W4: the wolves defend their den
func wolves_den() -> void:
	for q: Array in [["w4a", 170.0, "idle"], ["w4b", 120.0, "eat"], ["w4c", -150.0, "sleep"], ["w4d", 60.0, "sleep"]]: var p := at(q[0], .05); var m := mob("wolf", p.x, p.y, p.z, q[1], true); m.idle_clip = q[2]; wolves.append(m); seen_to(m, 24.0)
	lamp(61.6, 19.6, 79.6, Color(.72, .84, .95), 1.1, 6.5, false, 0.0, 1.0, .6); mist(60.5, 18.3, 83.0, 8, 1.6, 8, .03); sound("wolf_idle", 59, 18.4, 85, -14, 12)
	var c := at("w4cub", .5); read(c.x, c.y, c.z - .5, "Behind the stones, where no wolf fits and no arm either, something small breathes very fast. Two of them. Perhaps three.", "Listen: E", 2.4)
	var b := at("bell", .06); var g := put("trinkets", b.x, b.y, b.z, 30, 0, 0, .5); find(b.x, b.y, b.z, "dog bell", 1, "A brass bell on a chewed strap. It once hung on a hunting dog, and the pups have played with it since.", g)
	near(61.6, 17.6, 77.6, 2.6, func() -> void: Sfx.at(self, "wolf_alert", at("w4a", .6), 2, .8))
func seen_to(n: Node, far: float) -> void: for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false): mi.visibility_range_end = far
func wake_wolves() -> void:
	if wolves_up: return
	wolves_up = true; for m: Mob in wolves: if is_instance_valid(m) and m.state != "dead": m.idle_clip = "idle"; m.peaceful = false; m.hostile = true; m.target = player; m.last_seen = player.global_position; m.go("chase")
# ---- W6: it hangs under the roof. Fair warning: in the middle of the cave there is no leaf on the floor, and the bones lie in a ring
func spider_cave() -> void:
	data(); var p := at("spider_top"); spider = CreatureLook.load_model("crab_spider"); spider.position = p + Vector3(0, -.02, 0); add_child(spider); spider_ap = spider.find_children("*", "AnimationPlayer", true, false)[0]; spider_ap.play("cling"); seen_to(spider, 24.0)
	var s := CreatureLook.load_model("crab_spider"); s.position = Vector3(33.0, 9.02, 62.0); s.rotation_degrees = Vector3(0, 200, 0); s.scale = Vector3.ONE * .82; add_child(s); var ap: AnimationPlayer = s.find_children("*", "AnimationPlayer", true, false)[0]; ap.play("die"); ap.seek(9.0, true); ap.pause() # the skin it has left
	for mi: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false): mi.visibility_range_end = 26; mi.material_override = mat("plant", {"thin": .8, "gloss": .15}, "skin"); mi.set_instance_shader_parameter("shade_", .33)
	read(33.0, 9.3, 62.0, "A skin with eight legs, light as paper, split open along the back. What was inside has grown.", "Look: E", 2.2); read(34.0, 9.4, 66.6, "The lock still holds. The lid was opened from behind, with something like a crowbar. Empty.", "Look: E", 2.0)
	var c := at("w6coins", .08); find(c.x, c.y, c.z, "copper", 94, "Copper, in the dead leaves. Whoever emptied the chest was in a hurry, or looked up.", null, "Search the leaves: E"); near(30.3, 9.0, 64.1, 2.3, drop_spider); near(33.6, 9.0, 61.6, 2.2, func() -> void: Sfx.at(self, "crab_spider_sig_click", at("spider_top"), -9, .8))
	lamp(34.4, 10.6, 61.4, Color(.76, .86, .95), .9, 6.0, false, 0.0, 1.0, .6); sound("drip_cave", 30, 12, 66, -13, 12)
func data() -> void: # creatures that the common list does not have
	if Mob.DATA.is_empty(): Mob.DATA = World.jload("res://data/creatures.json"); Mob.IDX = World.jload("res://assets/creatures/index.json")
	if not Mob.DATA.has("crab_spider"): Mob.DATA["crab_spider"] = {"hp": 34, "dmg": 12, "reach": 1.7, "walk": 1.0, "run": 3.6, "weight": 1.1, "block": 0.0, "morale": 0.0, "see": 12, "blood": "blood", "pause": [.8, 1.7], "foe": "spider", "poise": 1}
	Mob.DATA["wild_centipede"] = {"hp": 9, "dmg": 6, "reach": 1.0, "walk": .7, "run": 2.1, "weight": .5, "block": 0.0, "morale": .3, "see": 7, "blood": "blood", "pause": [.7, 1.8], "foe": "centipedes", "poise": 1}; Mob.IDX["wild_centipede"] = World.jload("res://assets/creatures/wild_centipede.json")
func drop_spider() -> void:
	if spider_state > 0: return
	spider_state = 1; Sfx.at(self, "crab_spider_sig_drop", spider.global_position, 3); spider_ap.play("drop", .05); var p := at("spider", .04); var v := player.global_position - p; v.y = 0; p += v.limit_length(1.1); spider.rotation.y = atan2(v.x, v.z)
	var tw := create_tween(); tw.tween_property(spider, "position", p, .42).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD); tw.tween_callback(func() -> void:
		if Vector2(player.global_position.x - p.x, player.global_position.z - p.z).length() < .9 and player.global_position.y < p.y + 2: player.hurt(8, (player.global_position - p + Vector3(.01, 0, 0)).normalized(), "hit", null)
		Sfx.at(self, "land_hard", p, 0); Fx.burst(main, p + Vector3(0, .2, 0), Vector3.UP, "dust"); var y := spider.rotation_degrees.y; spider.queue_free(); var m := mob("crab_spider", p.x, p.y + .05, p.z, y); m.hostile = true; m.target = player; m.last_seen = player.global_position; m.go("circle"); m.pause_ = .8)
# ---- W7: gypsum
func gypsum() -> void:
	piece("gypsum", mat("gypsum", {}, "gyp")); var m := mat("gypsum", {"skin": 0.0, "size": 90.0}, "gypc"); var r := RandomNumberGenerator.new(); r.seed = 4; var l: Array[Transform3D] = []
	for q: Array in A.crystal:
		var n := Vector3(q[3], q[4], q[5])
		for k in 2: var b := Basis(Quaternion(Vector3.UP, (n * .45 + Vector3.UP).normalized())) * Basis(Vector3.UP, r.randf() * TAU); l.append(Transform3D(b.scaled(Vector3.ONE * r.randf_range(.5, 1.25)), Vector3(q[0], q[1] - .02, q[2]) + Vector3(-n.z, 0, n.x) * r.randf_range(-.28, .28)))
	for k in ["gyp1", "gyp2", "gyp3"]:
		var p := at(k); var mi := piece("crystal", m, p + Vector3(0, -.02, 0), 30.0, true); mi.scale = Vector3.ONE * 1.5; find(p.x, p.y + .15, p.z, "gypsum", 10, "Ten pounds of clear gypsum. An alchemist pays a silver piece a pound, and laughs behind your back.", mi, "Break off: E")
	crowd("crystal", l, m, 30.0, true); read(19.1, 9.6, 62.5, "A basket and a pick, both good. The candle beside them has burnt down to the floor. Nobody came back for the tools.", "Look: E", 1.8)
# ---- W8: the paintings. Goblins were here long before the gate had a name
func paintings() -> void:
	var red := Color(.56, .20, .10); var black := Color(.10, .09, .085)
	for q: Array in [["arch", "wild_arch_k", black, "wild_arch_r", red], ["hunt", "wild_hunt", red, "", red], ["dance", "wild_dance", red, "", red], ["hands", "wild_hands", black, "", red]]:
		var w: Array = A.panel[q[0]]; var m := mat("paint", {"mid": Vector3(w[0], w[1], w[2]), "side": Vector3(w[3], w[4], w[5]), "size": Vector2(w[6], w[7]), "ta": load("res://assets/decals/%s.png" % q[1]), "ca": q[2], "cb": q[4], "rock_d": world.tex("rock_boulder_dry", "diff")}); m.set_shader_parameter("tb", load("res://assets/decals/%s.png" % q[3]) if q[3] != "" else clear_tex()); piece("paint_" + str(q[0]), m, Vector3.ZERO, 30.0)
	read(16.8, 11.1, 77.6, "The arch, painted long before anybody built it. Seven goblins stand on the ground with their arms down, and a line runs from each of them into the thing below. It has more eyes than there are goblins.", "Look: E", 3.4)
	read(12.6, 11.0, 73.0, "They dance around a fire. One of them is only half there, as if the painter had stopped.", "Look: E", 2.6); read(16.6, 9.5, 75.9, "Four stones and a bowl. There is red earth in it, still soft.", "Look: E", 1.8); lamp(16.6, 11.2, 75.2, Color(1, .74, .46), .10, 5.0)
func clear_tex() -> Texture2D: var im := Image.create_empty(4, 4, false, Image.FORMAT_RGBA8); im.fill(Color(0, 0, 0, 0)); return ImageTexture.create_from_image(im)
# ---- W9: the old lair
func old_lair() -> void:
	for n in get_children(): if n is MeshInstance3D and n.position.y > 9 and n.position.y < 11 and n.position.x > 28 and n.position.z > 71:
		var id := str(n.name); if id.begins_with("sword") or id.begins_with("mace") or id.begins_with("axe") or id.begins_with("shield"): rusty(n)
		elif id.begins_with("bed"): shade(n, Vector3(.60, .62, .50), .45, .8)
	for q: Array in [["cent1", 30.0], ["cent2", 200.0]]: centipede(at(q[0], .05), q[1])
	read(35.5, 9.8, 75.2, "Shields, swords, axes, set in a row along the wall, the way soldiers do it. Rust has eaten the edges. One place in the row is empty.", "Look: E", 2.2); sound("drip_cave", 32, 12, 77, -7, 15); mist(31.6, 9.6, 76.8, 8, 1.2, 8, .03)
func centipede(p: Vector3, yaw: float) -> Mob:
	var m := mob("wild_centipede", p.x, p.y, p.z, yaw); var s := mat("plant", {"thin": 0.0, "gloss": .34}, "cent"); for mi in m.meshes: mi.material_override = s; mi.visibility_range_end = 26
	for c: String in ["idle", "walk", "run"]: if m.ap.has_animation(c): m.ap.get_animation(c).loop_mode = Animation.LOOP_LINEAR
	m.model.scale = Vector3.ONE * 1.05; return m
# ---- the cliff trail and the brigands who use it
func trail() -> void:
	# in the first bend of the upper leg the ground is too steep: four stones make a stair, under them a plain ramp
	var ra := StaticBody3D.new(); var rc := CollisionShape3D.new(); var rb := BoxShape3D.new(); rb.size = Vector3(1.5, .2, 2.3); rc.shape = rb; ra.add_child(rc); var a0 := Vector3(40.9, 20.10, 71.2); var b0 := Vector3(41.5, 21.15, 73.2); ra.set_meta("mat", "stone"); add_child(ra); ra.look_at_from_position((a0 + b0) / 2 - Vector3(0, .1, 0), b0 - Vector3(0, .1, 0))
	var p := at("peb", .015); var r := RandomNumberGenerator.new(); r.seed = 6
	for i in 26: # two rows of pebbles: who went in, who came out
		var a := i < 21; var k := i if a else i - 21; put(["stone_a", "stone_c", "stone_d"][i % 3], p.x - 1.1 + k * .105, p.y + .01, p.z + (0.0 if a else .22) + r.randf_range(-.015, .015), r.randf() * 360, 0, 0, .055 if a else .06, false, 16)
	read(p.x, p.y, p.z, "Two rows of pebbles on a flat stone. The long row has twenty-one, the short one five. From here you see the arch, and everybody who goes in, and everybody who comes out.", "Look: E", 2.2)
	read(39.6, 36.0, 78.0, "The cliff has come down over the path. Behind the stones the trail goes on, and somebody goes on it: there is fresh mud on the top one.", "Look: E", 2.6); near(43.5, 34.5, 78.0, 2.4, func() -> void: say("A bedroll, still warm."))
	for q: Array in [["wild_paw", 60.2, 16.6, 74.2, 60.0], ["wild_paw", 57.4, 15.1, 72.4, 58.0]]: scrawl(q[0], q[1], q[2], q[3], Vector3.UP, .9, 1.8, Color(.06, .048, .036), .8, 0.0, q[4])
func people() -> void:
	for q: Array in [["brigN", 200.0], ["brigT", 20.0]]: var p := at(q[0], .1); watchers.append(mob("brigand", p.x, p.y, p.z, q[1], true)); seen_to(watchers[-1], 48.0)
	var v := at("brigV", .1); horn = mob("brigand", v.x, v.y, v.z, 170.0, true); horn.idle_clip = "idle2"; seen_to(horn, 60.0)
func ambush() -> void:
	struck = true; main.flags["wild_ambush"] = true; if is_instance_valid(horn) and horn.state != "dead": Sfx.at(self, "brigand_sig_horn", at("horn", 1.5), 6, 1.0, 140)
	get_tree().create_timer(2.6).timeout.connect(func() -> void: for m: Mob in watchers: if is_instance_valid(m) and m.state != "dead": m.peaceful = false; m.hostile = true; m.target = player; m.last_seen = player.global_position; m.go("chase"); m.voice("alert"))
# ---- small life
func life() -> void:
	var b := mat("plant", {"flap": .17, "beat": 8.0, "thin": 0.0, "gloss": .1}, "bird"); var r := RandomNumberGenerator.new(); r.seed = 2
	for i in 6: var n := piece("bird", b, Vector3(60, 48, 40), 0.0); n.set_instance_shader_parameter("phase", r.randf() * 9); n.scale = Vector3.ONE * 1.5; birds.append([n, r.randf_range(13, 26), r.randf_range(.10, .16) * (1 if i % 3 else -1), r.randf() * TAU, r.randf_range(44, 58), Vector2(60 + r.randf_range(-8, 14), 42 + r.randf_range(-4, 4))])
	for i in 5: var p := Vector3(60.5 + r.randf_range(-1.6, 1.6), .06, 39.5 + r.randf_range(-1.5, 1.5)); var n := piece("bird", b, p, 90.0, true); n.scale = Vector3(.30, 1, 1); n.rotation.y = r.randf() * TAU; n.set_instance_shader_parameter("glide", 1.0); crows.append([n, false, 0.0, Vector3(r.randf_range(-1, .4), r.randf_range(.75, 1.1), r.randf_range(-.8, .5)), p])
	near(60.5, 0, 39.5, 9.0, crows_up); var f := mat("plant", {"flap": .030, "beat": 21.0, "thin": .8, "gloss": 0.0}, "fly")
	for i in 5: var n := piece("fly", f, Vector3.ZERO, 26.0); n.scale = Vector3.ONE * 1.35; n.set_instance_shader_parameter("phase", r.randf() * 9); flies.append([n, Vector3([58, 59.2, 63.5, 74.4, 80][i], .55, [38, 37.2, 32, 31.4, 38][i]), r.randf() * 9])
	var fm := mat("plant", {"swim": .10, "thin": 0.0, "gloss": 0.0}, "fish"); for i in 4: var n := piece("fish", fm, Vector3.ZERO, 34.0); n.scale = Vector3.ONE * r.randf_range(1.1, 1.9); n.set_instance_shader_parameter("phase", r.randf() * 9); fish.append([n, r.randf() * TAU, r.randf_range(.10, .2) * (1 if i % 2 else -1), r.randf_range(1.4, 2.6)])
func crows_up() -> void: for i in crows.size(): get_tree().create_timer(.05 + i * .11).timeout.connect(func() -> void: crows[i][1] = true; crows[i][0].scale = Vector3.ONE; crows[i][0].set_instance_shader_parameter("glide", 0.0); Sfx.at(self, "cloth_flap", crows[i][0].global_position, -10, 1.7, 24))
## a bad omen for the night. Not used by day: call it from outside, it goes out by itself
func fetch_light(p: Vector3, secs := 14.0) -> void:
	var o := lamp(p.x, p.y, p.z, Color(.78, .88, .62), .9, 6.0, false, .5, 1.0, 2.5); var s := piece("glint", (lib["glint"] as QuadMesh).material, Vector3.ZERO, 0.0, false, o); s.scale = Vector3.ONE * 1.6; fetch.append([o, p, 0.0, secs])

func tick(dt: float) -> void:
	var tm := Time.get_ticks_msec() * .001
	for q: Array in birds: var a: float = q[3] + tm * q[2]; var n: Node3D = q[0]; var p := Vector3(q[5].x + cos(a) * q[1], q[4] + sin(a * 1.7) * 2.5, q[5].y + sin(a) * q[1] * .6); n.position = p; n.rotation = Vector3(0, atan2(-sin(a) * q[2], cos(a) * .6 * q[2]), -.35 * signf(q[2])); n.set_instance_shader_parameter("glide", smoothstep(-.2, .4, sin(tm * .7 + q[3] * 3)))
	for q: Array in flies: var t: float = tm * .55 + q[2]; var o: Vector3 = q[0].position; q[0].position = q[1] + Vector3(sin(t * 1.3) * 1.3 + sin(t * 3.1) * .3, sin(t * 2.3) * .28 + sin(t * 6.0) * .07, cos(t * .9) * 1.1 + sin(t * 2.7) * .35); var v: Vector3 = q[0].position - o; if v.length() > .0005: q[0].rotation.y = atan2(v.x, v.z)
	for q: Array in fish: q[1] += q[2] * dt; var a: float = q[1]; q[0].position = Vector3(66.5 + cos(a) * q[3] * 2.4, WATER - .32, 27.0 + sin(a) * q[3] * .75); q[0].rotation.y = atan2(-sin(a) * 2.4 * q[2], cos(a) * .75 * q[2]) + PI
	for q: Array in crows: if q[1] and q[0].visible: q[2] += dt; q[0].position += (q[3] as Vector3) * dt * minf(2.0 + q[2] * 3.0, 9.0); q[0].rotation.y = atan2(q[3].x, q[3].z); if q[2] > 9: q[0].visible = false
	for q: Array in fetch.duplicate():
		q[2] += dt; (q[0] as Node3D).position = q[1] + Vector3(sin(tm * .5) * 1.4, sin(tm * .9) * .3, cos(tm * .37) * 1.4); if q[2] > q[3]: q[0].queue_free(); fetch.erase(q)
	if is_instance_valid(glint): glint.scale = Vector3.ONE * maxf(.001, pow(maxf(0, sin(tm * 1.3)), 24) * 1.6)
	if not player: return
	var me := player.global_position
	# the copse swallows sound
	quiet = move_toward(quiet, 1.0 - smoothstep(6.0, 10.5, Vector2(me.x - MID.x, me.z - MID.z).length()), dt * .5); var bus := AudioServer.get_bus_index("World"); if bus >= 0 and (quiet > 0 or AudioServer.get_bus_volume_db(bus) < -.05): AudioServer.set_bus_volume_db(bus, -16.0 * quiet)
	if quiet > 0 and main.get("amb") is Dictionary: for k: String in ["out", "wind"]: if main.amb.get(k): main.amb[k].volume_db -= 26.0 * quiet
	if tree_want != tree_now and not seen(tree[0].global_position + Vector3(0, 1.8, 0)) and not seen(tree[1].global_position + Vector3(0, 1.8, 0)): show_tree(tree_want)
	# wolves: first they growl, then they come
	if not wolves_up:
		for m: Mob in wolves: if is_instance_valid(m) and (m.hostile or m.state == "dead"): wake_wolves(); break
		if absf(me.y - 17.6) < 2.5 and Vector2(me.x - 60.2, me.z - 83.6).length() < 5.2: wake_wolves()
	if absf(me.y - 17.6) < 3 and Vector2(me.x - 60, me.z - 83).length() < 9: cub_t -= dt; if cub_t < 0: cub_t = randf_range(3.5, 9.0); own_shot("wild_cub%d" % randi_range(1, 3), at("w4cub", .3), -12, 14, randf_range(.95, 1.15))
	# brigands wait for those who come out
	if me.x < 21 and me.z > 38 and me.z < 52: been_below = true
	if been_below and not struck and not main.flags.get("wild_ambush", false) and me.x > 31.5 and me.y < 3: ambush()
	if not struck: for m: Mob in watchers: if is_instance_valid(m) and m.hostile: ambush(); break
	if absf(me.y - WATER) < 12 and me.z < 36: pool_veil()

# ---- water you can swim in
func in_pool(p: Vector3) -> bool: return p.z > 17 and p.z < 32.4 and p.x > 55 and p.x < 80 and pow((p.x - 67.45) / 11.6, 2) + pow((p.z - 22.2) / (9.8 if p.z > 22.2 else 6.0), 2) < 1.0
func pool_veil() -> void:
	if not veil: var cl := CanvasLayer.new(); cl.layer = 1; veil = ColorRect.new(); veil.set_anchors_preset(Control.PRESET_FULL_RECT); veil.mouse_filter = Control.MOUSE_FILTER_IGNORE; cl.add_child(veil); add_child(cl)
	var c := player.cam.global_position; var d := WATER - c.y; veil.visible = d > 0 and in_pool(c); if veil.visible: veil.color = Color(.05, .20, .19).lerp(Color(.01, .06, .07), clampf(d / 4.5, 0, 1)); veil.color.a = clampf(.55 + d * .07, 0, .88)
func _physics_process(dt: float) -> void:
	if not player or not player.is_physics_processing(): return
	var p := player.global_position; var d := WATER - p.y; var wet := d > .05 and in_pool(p); var hot := p.y < SPRING.y - .03 and p.y > 23.2 and Vector2(p.x - SPRING.x, p.z - SPRING.z).length() < 2.85
	if (wet or hot) and not was_in: Sfx.ui(main, "splash_big" if player.velocity.y < -4 else "splash_small", -4 if player.velocity.y < -4 else -12)
	was_in = wet or hot; var hs := Vector2(player.velocity.x, player.velocity.z)
	if wet:
		player.fall_v = 0; var slow := lerpf(2.6, 1.75, clampf(d / 1.2, 0, 1)); hs = hs.limit_length(slow)
		if d > 1.15: # swimming: the body wants up, C dives
			var up := player.down("jump") or not player.down("crouch"); var want := clampf((d - 1.42) * 2.6, -1.2, 2.2) if up else -1.7; player.velocity.y = lerpf(player.velocity.y, want, 1 - exp(-5.5 * dt)) + (13.5 * dt if not player.is_on_floor() else 0.0)
			if not player.frozen: var iv := Input.get_vector("left", "right", "fwd", "back") if player.bot.is_empty() else player.bot.get("move", Vector2.ZERO) as Vector2; var w := player.global_basis * Vector3(iv.x, 0, iv.y); hs = hs.move_toward(Vector2(w.x, w.z) * 1.75, dt * 7)
			swim += dt * hs.length(); if swim > 1.7: swim = 0; Sfx.ui(main, "swim_stroke", -12)
		else: wet_step += hs.length() * dt; if wet_step > 1.1: wet_step = 0; Sfx.ui(main, "step_wet", -10)
		if d > 4.0 and p.distance_to(at("dome")) < 1.6: player.velocity += (at("dome", .2) - p).normalized() * dt * 2.0; if not main.flags.get("wild_dome", false): main.flags["wild_dome"] = true; say("Cold. Down here the water is cold, and it pulls. A half ball of mirror glass drinks it and is never full.", 6)
		player.velocity.x = hs.x; player.velocity.z = hs.y
	elif hot:
		hot_t -= dt; player.velocity.x = hs.limit_length(2.2).x; player.velocity.z = hs.limit_length(2.2).y
		if hot_t < 0: hot_t = 1.3; player.hp = maxf(1.0, player.hp - 3); player.since_hurt = 0; player.shake += .22; Sfx.ui(main, "step_wet", -6); if not main.flags.get("wild_hot", false): main.flags["wild_hot"] = true; say("Hot! Not enough to cook you, but it tries.")
func _exit_tree() -> void: var b := AudioServer.get_bus_index("World"); if b >= 0: AudioServer.set_bus_volume_db(b, 0)
