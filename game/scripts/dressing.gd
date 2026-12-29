extends Node3D
## Plants and loose rock, in cells, so only what is near and in view is drawn.
const FAR := {"oak": 0.0, "maple": 0.0, "fir_a": 0.0, "fir_b": 0.0, "pine": 0.0, "fir_s": 90.0, "bush": 70.0, "fern": 38.0, "weed": 30.0, "nettle": 34.0, "shrub": 34.0, "stone": 48.0, "rock": 120.0, "cliff": 0.0, "branch": 30.0, "bark": 22.0, "roots": 34.0, "fl_": 34.0, "drift": 45.0, "leaves": 26.0}
const FARM := ["fir_a", "fir_b", "pine_a", "pine_b", "oak_a", "maple_a"]
const SOLID := ["rock_", "cliff_", "log_", "stump"]

func far(id: String) -> float:
	for k: String in FAR:
		if id.begins_with(k): return FAR[k]
	return 60.0

func _ready() -> void:
	var d: Dictionary = World.jload(World.L + "scatter.json"); var body := StaticBody3D.new(); add_child(body)
	for id: String in d:
		var m := Lib.mesh(id); if not m: continue
		var cells := {}; var big := far(id) == 0.0; var cs := 34.0 if big else 24.0
		for q: Array in d[id]:
			var k := Vector2i(floori(q[0] / cs), floori(q[2] / cs)); if not cells.has(k): cells[k] = []
			cells[k].append(Transform3D(Basis.from_euler(Vector3(deg_to_rad(q[4]), deg_to_rad(q[3]), deg_to_rad(q[5]))).scaled(Vector3.ONE * float(q[6])), Vector3(q[0], q[1], q[2])))
		for k: Vector2i in cells:
			var L2: Array = cells[k]; var c := Vector3((k.x + .5) * cs, 0, (k.y + .5) * cs); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = m; mm.instance_count = L2.size()
			for i in L2.size(): var t: Transform3D = L2[i]; t.origin -= c; mm.set_instance_transform(i, t)
			var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.position = c; mi.set_meta("id", id); var f := far(id)
			if f > 0: mi.visibility_range_end = f + cs * .7; mi.visibility_range_end_margin = 6; mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
			if FARM.has(id):
				mi.visibility_range_end = 46.0; mi.visibility_range_end_margin = 0; var m2 := MultiMeshInstance3D.new(); var mm2: MultiMesh = mm.duplicate(); mm2.mesh = Lib.mesh(id + "_far"); m2.multimesh = mm2; m2.set_meta("id", id + "_far"); m2.position = c; m2.visibility_range_begin = 46.0; var bb := mm.get_aabb().merge(mm2.get_aabb()); mi.custom_aabb = bb; m2.custom_aabb = bb; add_child(m2)
			if id.begins_with("stone") or id.begins_with("bush") or id.begins_with("nettle") or id.begins_with("shrub") or id.begins_with("roots") or id.begins_with("branch"): mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if id.begins_with("stone") == false or c.distance_to(Vector3(100, 0, 46)) > 60 else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			if id.begins_with("fern") or id.begins_with("weed") or id.begins_with("bark") or id.begins_with("fl_") or id.begins_with("leaves") or id.begins_with("drift"): mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(mi)
		for p: String in SOLID:
			if id.begins_with(p):
				var sh := m.create_convex_shape(true, true)
				for q: Array in d[id]:
					if q[1] > 40: continue
					var cs2 := CollisionShape3D.new(); cs2.shape = sh; cs2.transform = Transform3D(Basis.from_euler(Vector3(deg_to_rad(q[4]), deg_to_rad(q[3]), deg_to_rad(q[5]))).scaled(Vector3.ONE * float(q[6])), Vector3(q[0], q[1], q[2])); body.add_child(cs2)
		if id.substr(0, 3) in ["oak", "map", "fir", "pin"] and id != "fir_s":
			for q: Array in d[id]:
				if q[1] > 30: continue
				var cy := CylinderShape3D.new(); cy.radius = .22 * float(q[6]) + .08; cy.height = 4; var c3 := CollisionShape3D.new(); c3.shape = cy; c3.position = Vector3(q[0], q[1] + 2, q[2]); body.add_child(c3)
	grass()

func tuft(blades: int, seed_: int, w: float) -> ArrayMesh:
	var r := RandomNumberGenerator.new(); r.seed = seed_; var v := PackedVector3Array(); var n := PackedVector3Array(); var u := PackedVector2Array(); var ix := PackedInt32Array()
	for b in blades:
		var a := r.randf() * TAU; var d := sqrt(r.randf()) * .30; var base := Vector3(cos(a) * d, 0, sin(a) * d); var h := r.randf_range(.16, .42); var lean := Vector3(cos(a), 0, sin(a)) * r.randf_range(.02, .20) + Vector3(r.randf_range(-.06, .06), 0, r.randf_range(-.06, .06)); var yaw := r.randf() * TAU; var side := Vector3(cos(yaw), 0, sin(yaw)) * w * r.randf_range(.7, 1.3); var o := r.randf(); var i0 := v.size()
		for k in 3:
			var t := k / 2.0; var c := base + Vector3(0, h * (t - .18 * t * t), 0) + lean * t * t * 1.6
			if k < 2: v.append(c - side * (1 - t * .45)); v.append(c + side * (1 - t * .45)); u.append(Vector2(o, t)); u.append(Vector2(o, t)); n.append(Vector3.UP); n.append(Vector3.UP)
			else: v.append(c); u.append(Vector2(o, 1)); n.append(Vector3.UP)
		ix.append_array([i0, i0 + 1, i0 + 2, i0 + 1, i0 + 3, i0 + 2, i0 + 2, i0 + 3, i0 + 4])
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[0] = v; arr[1] = n; arr[Mesh.ARRAY_TEX_UV] = u; arr[Mesh.ARRAY_INDEX] = ix; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr); return m

func grass() -> void:
	var g := FileAccess.get_file_as_bytes(World.L + "grass.bin").to_float32_array(); var cells := {}; var cs := 13.0; var mat := ShaderMaterial.new(); mat.shader = load("res://shaders/grass.gdshader")
	for i in range(0, g.size(), 6):
		var k := Vector2i(floori(g[i] / cs), floori(g[i + 2] / cs)); if not cells.has(k): cells[k] = PackedInt32Array()
		cells[k].append(i)
	var near: Array[Mesh] = [tuft(22, 1, .0095), tuft(22, 2, .0095)]; var farm: Array[Mesh] = [tuft(6, 3, .026), tuft(6, 4, .026)]
	for q in 2: near[q].surface_set_material(0, mat); farm[q].surface_set_material(0, mat)
	for k: Vector2i in cells:
		var ids: PackedInt32Array = cells[k]; var c := Vector3((k.x + .5) * cs, g[ids[0] + 1], (k.y + .5) * cs); var v := absi(k.x + k.y) % 2; var base := MultiMesh.new(); base.transform_format = MultiMesh.TRANSFORM_3D; base.use_custom_data = true; base.mesh = near[v]; base.instance_count = ids.size()
		for j in ids.size():
			var i := ids[j]; base.set_instance_transform(j, Transform3D(Basis(Vector3.UP, g[i + 5]).scaled(Vector3(1, 1, 1) * (g[i + 3] * 1.15 + .15)), Vector3(g[i], g[i + 1], g[i + 2]) - c)); base.set_instance_custom_data(j, Color(g[i + 4], 0, 0))
		for lod in 2:
			var mi := MultiMeshInstance3D.new(); var mm: MultiMesh = base if lod == 0 else base.duplicate(); if lod == 1: mm.mesh = farm[v]
			mi.multimesh = mm; mi.set_meta("id", "grass"); mi.position = c; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if lod == 0: mi.visibility_range_end = 17.0
			else: mi.visibility_range_begin = 17.0; mi.visibility_range_end = 44.0
			add_child(mi)
