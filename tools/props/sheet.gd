extends SceneTree
## Contact sheets of props in the game's own materials. godot --path game -s tools/props/sheet.gd -- shots.json out.jpg columns
## shots = [{"items":[[id,x,y,z,yaw],...],"cam":[yaw,pitch,dist],"at":[x,y,z],"fov":40,"light":"day|cave","man":x or null,"wall":z or null}]
func _initialize() -> void: go()
func glb(id: String) -> Mesh:
	if Lib.cache.has(id): return Lib.cache[id]
	var d := GLTFDocument.new(); var s := GLTFState.new(); var f := ProjectSettings.globalize_path("res://assets/models/%s.glb" % id); if d.append_from_file(f, s) != OK: printerr("cannot load ", id); return null
	var n := d.generate_scene(s); var mi: MeshInstance3D = n.find_children("*", "MeshInstance3D", true, false)[0]; var m: Mesh = mi.mesh.duplicate()
	for i in m.get_surface_count():
		var src := m.surface_get_material(i) as StandardMaterial3D
		m.surface_set_material(i, Lib.cloth_mat(src) if src.resource_name.begins_with("cloth") else Lib.leaf_mat(src, id) if src.transparency != 0 else Lib.prop_mat(src, id))
	Lib.cache[id] = m; n.queue_free(); return m
func go() -> void:
	await process_frame
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	var a := OS.get_cmdline_user_args(); var L: Array = JSON.parse_string(FileAccess.get_file_as_string(a[0])); var cols := int(a[2]); var ims: Array[Image] = []
	var im: Array[Image] = [Image.create(1, 1, false, Image.FORMAT_RGBAH)]; im[0].fill(Color(1, 1, 1, 1)); var t3 := ImageTexture3D.new(); t3.create(Image.FORMAT_RGBAH, 1, 1, 1, false, im); RenderingServer.global_shader_parameter_set("gi_col", t3)
	var im2: Array[Image] = [Image.create(1, 1, false, Image.FORMAT_RGBA8)]; im2[0].fill(Color(.5, .62, .5)); var t4 := ImageTexture3D.new(); t4.create(Image.FORMAT_RGBA8, 1, 1, 1, false, im2); RenderingServer.global_shader_parameter_set("gi_dir", t4)
	RenderingServer.global_shader_parameter_set("gi_floor", Vector3.ZERO); RenderingServer.global_shader_parameter_set("gi_lo", Vector3(-50, -50, -50)); RenderingServer.global_shader_parameter_set("gi_size", Vector3(100, 100, 100))
	var w := WorldEnvironment.new(); var E := Environment.new(); E.background_mode = Environment.BG_COLOR; E.background_color = Color(.20, .20, .20); E.tonemap_mode = Environment.TONE_MAPPER_AGX; E.ssao_enabled = true; w.environment = E; root.add_child(w)
	var k := DirectionalLight3D.new(); k.shadow_enabled = true; k.directional_shadow_max_distance = 14; k.shadow_bias = .02; root.add_child(k); var k2 := OmniLight3D.new(); k2.light_color = Color(1, .80, .57); k2.omni_range = 19; k2.omni_attenuation = 1.15; k2.light_energy = 2.3; k2.shadow_enabled = true; k2.light_size = .04; root.add_child(k2)
	var g := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(14, 14); g.mesh = pm; var m := StandardMaterial3D.new(); m.albedo_color = Color(.23, .22, .205); m.roughness = 1; g.material_override = m; root.add_child(g)
	var wall := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(14, 6, .1); wall.mesh = bm; wall.material_override = m; root.add_child(wall)
	var c := Camera3D.new(); root.add_child(c); c.near = .03
	for q: Dictionary in L:
		var grp := Node3D.new(); root.add_child(grp)
		for it: Array in q.items:
			var mi := MeshInstance3D.new(); mi.mesh = glb(it[0]); mi.position = Vector3(it[1], it[2], it[3]); mi.rotation_degrees.y = it[4] if it.size() > 4 else 0.0; if it.size() > 5: mi.scale = Vector3.ONE * float(it[5])
			grp.add_child(mi)
		for b: Array in q.get("boxes", []): var bi := MeshInstance3D.new(); var bx := BoxMesh.new(); bx.size = Vector3(b[3], b[4], b[5]); bi.mesh = bx; bi.position = Vector3(b[0], b[1], b[2]); var bmm := StandardMaterial3D.new(); bmm.albedo_color = Color(.42, .41, .38); bi.material_override = bmm; grp.add_child(bi)
		if q.get("man") != null: # 1.70 m tall figure and a stick with 10 cm marks
			var cm := CapsuleMesh.new(); cm.height = 1.70; cm.radius = .17; var ci := MeshInstance3D.new(); ci.mesh = cm; ci.position = Vector3(q.man[0], .85, q.man[1]); var mm := StandardMaterial3D.new(); mm.albedo_color = Color(.35, .37, .42); ci.material_override = mm; grp.add_child(ci)
			for z in 17: var s := MeshInstance3D.new(); var sb := BoxMesh.new(); sb.size = Vector3(.02, .1, .02); s.mesh = sb; s.position = Vector3(q.man[0] + .24, .05 + z * .1, q.man[1]); var sm := StandardMaterial3D.new(); sm.albedo_color = Color.WHITE if z % 2 else Color(.6, .1, .05); s.material_override = sm; grp.add_child(s)
		wall.visible = q.get("wall") != null; if wall.visible: wall.position = Vector3(0, 3, float(q.wall) - .05)
		var cave: bool = q.get("light", "day") == "cave"; RenderingServer.global_shader_parameter_set("gi_gain", .03 if cave else .14); E.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; E.ambient_light_color = Color(.8, .85, 1); E.ambient_light_energy = .05 if cave else .30; E.background_color = Color(.02, .02, .02) if cave else Color(.20, .20, .20)
		k.visible = not cave; k.light_energy = 1.5; k.light_color = Color(1, .95, .88); k.rotation_degrees = Vector3(q.get("sun", [-48, -35])[0], q.get("sun", [-48, -35])[1], 0); k2.visible = cave
		var y := deg_to_rad(q.cam[0]); var p := deg_to_rad(q.cam[1]); var t := Vector3(q.at[0], q.at[1], q.at[2]); c.fov = q.get("fov", 40); c.position = t + Vector3(sin(y) * cos(p), sin(p), cos(y) * cos(p)) * float(q.cam[2]); c.look_at(t); k2.position = c.position + c.basis * Vector3(-.35, -.05, -.3)
		for i in 4: await RenderingServer.frame_post_draw
		ims.append(root.get_texture().get_image()); grp.queue_free(); await process_frame
	var W: int = ims[0].get_width(); var H: int = ims[0].get_height(); var R := ceili(ims.size() / float(cols)); var o := Image.create(W * cols, H * R, false, ims[0].get_format())
	for i in ims.size(): o.blit_rect(ims[i], Rect2i(0, 0, W, H), Vector2i((i % cols) * W, (i / cols) * H))
	if W * cols > 2200: o.resize(2200, H * R * 2200 / (W * cols), Image.INTERPOLATE_LANCZOS)
	o.save_jpg(a[1], .92); quit()
