extends Node3D
## first-person check: godot fp.tscn -- arms.glb out.jpg [[clip,time],...] cols [enemy.glb]
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var L: Array = JSON.parse_string(a[2]); var cols := int(a[3])
	var ld := func(f: String) -> Node3D: var d := GLTFDocument.new(); var s := GLTFState.new(); d.append_from_file(f, s); return d.generate_scene(s)
	var n: Node3D = ld.call(a[0]); add_child(n); var ap: AnimationPlayer = n.find_child("AnimationPlayer", true, false); var sk: Skeleton3D = n.find_child("Skeleton3D", true, false)
	for m in n.find_children("*", "MeshInstance3D", true, false): m.extra_cull_margin = 5; printerr(m.name)
	if a.size() > 4: var g: Node3D = ld.call(a[4]); add_child(g); g.position = Vector3(0, -1.68, -1.75); var gp: AnimationPlayer = g.find_child("AnimationPlayer", true, false); gp.play(gp.get_animation_list()[0]); gp.play("idle" if gp.has_animation("idle") else "idle-loop"); gp.seek(.1, true); gp.pause()
	var w := WorldEnvironment.new(); var E := Environment.new(); var sky := Sky.new(); var sm := ProceduralSkyMaterial.new(); sm.sky_top_color = Color(.25, .3, .4); sm.sky_horizon_color = Color(.5, .45, .38); sm.ground_bottom_color = Color(.05, .045, .04); sm.ground_horizon_color = Color(.3, .26, .2); sky.sky_material = sm; E.sky = sky; E.background_mode = Environment.BG_COLOR; E.background_color = Color(.02, .022, .028); E.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; E.ambient_light_energy = .35; E.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; E.tonemap_mode = Environment.TONE_MAPPER_ACES; E.tonemap_white = 6; E.glow_enabled = true; w.environment = E; add_child(w)
	for q in [[Vector3(0, -1.68, 0), Vector3(0, 0, 0)], [Vector3(0, 0, -4), Vector3(90, 0, 0)]]: var mi := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(14, 14); mi.mesh = pm; var mt := StandardMaterial3D.new(); mt.albedo_color = Color(.22, .2, .18); mt.roughness = 1; mi.material_override = mt; mi.position = q[0]; mi.rotation_degrees = q[1]; add_child(mi)
	var k := DirectionalLight3D.new(); k.light_color = Color(.75, .82, 1); k.light_energy = .55; k.rotation_degrees = Vector3(-50, 35, 0); add_child(k)
	var f := OmniLight3D.new(); f.light_color = Color(1, .66, .34); f.light_energy = 1.3; f.omni_range = 9; f.omni_attenuation = 1.2; add_child(f)
	var c := Camera3D.new(); c.fov = 66; c.near = .03; add_child(c); var ims: Array = []
	for q: Array in L:
		var cl: String = q[0]; for nm in ap.get_animation_list(): if nm == cl or nm == cl + "-loop": cl = nm
		ap.play(cl); ap.seek(q[1], true); ap.pause()
		if q.size() > 2: c.fov = q[2]; c.rotation_degrees = Vector3(q[3], q[4], 0)
		else: c.fov = 66; c.rotation = Vector3.ZERO
		await get_tree().process_frame; f.global_position = (sk.global_transform * sk.get_bone_global_pose(sk.find_bone("flame"))).origin + Vector3(0, .02, 0)
		for i in 3: await RenderingServer.frame_post_draw
		ims.append(get_viewport().get_texture().get_image())
	var W: int = ims[0].get_width(); var H: int = ims[0].get_height(); var o := Image.create(W * cols, H * ceili(ims.size() / float(cols)), false, ims[0].get_format())
	for i in ims.size(): o.blit_rect(ims[i], Rect2i(0, 0, W, H), Vector2i((i % cols) * W, (i / cols) * H))
	o.save_jpg(a[1], .92); get_tree().quit()
