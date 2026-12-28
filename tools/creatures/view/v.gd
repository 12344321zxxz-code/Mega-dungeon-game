extends Node3D
## godot -- file.glb out.jpg shots.json : shots = [[clip,time,yaw,pitch,dist,target_y,fov,target_z?],...] put together in one picture
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var L: Array = JSON.parse_string(a[2]); var cols: int = int(a[3]) if a.size() > 3 else 4; var dark: bool = a.size() > 4 and a[4] == "dark"
	var d := GLTFDocument.new(); var s := GLTFState.new(); var e := d.append_from_file(a[0], s); if e: printerr("load error ", e)
	var n: Node3D = d.generate_scene(s); add_child(n); var ap: AnimationPlayer = n.find_child("AnimationPlayer", true, false)
	var w := WorldEnvironment.new(); var E := Environment.new(); E.background_mode = Environment.BG_COLOR; E.background_color = Color(.035, .04, .05) if not dark else Color(.006, .007, .01); E.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; E.ambient_light_color = Color(.55, .65, .85); E.ambient_light_energy = .22 if not dark else .03; E.tonemap_mode = Environment.TONE_MAPPER_ACES; E.tonemap_white = 6; E.glow_enabled = true; E.ssao_enabled = true; w.environment = E; add_child(w)
	var rig := Node3D.new(); add_child(rig)
	var k := SpotLight3D.new(); k.light_color = Color(1, .74, .46); k.light_energy = 4.2 if not dark else 3; k.spot_range = 14; k.spot_angle = 40; k.spot_attenuation = .8; k.shadow_enabled = true; k.position = Vector3(-2.2, 2.9, 3.0); rig.add_child(k); k.look_at(Vector3(0, .6, 0))
	var f := OmniLight3D.new(); f.light_color = Color(.45, .6, 1); f.light_energy = 1.1 if not dark else .15; f.omni_range = 12; f.position = Vector3(3, 1.5, 1.2); rig.add_child(f)
	var r := SpotLight3D.new(); r.light_color = Color(.6, .72, 1); r.light_energy = 5 if not dark else .5; r.spot_range = 12; r.spot_angle = 35; r.position = Vector3(1.6, 2.6, -3.4); rig.add_child(r); r.look_at(Vector3(0, .6, 0))
	var g := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(12, 12); g.mesh = pm; var m := StandardMaterial3D.new(); m.albedo_color = Color(.16, .15, .14); m.roughness = 1; g.material_override = m; add_child(g)
	var c := Camera3D.new(); add_child(c); c.near = .02; var ims: Array = []
	for q: Array in L:
		var cl: String = q[0]; for nm in ap.get_animation_list(): if nm == cl or nm == cl + "-loop" or nm == cl + "_loop": cl = nm
		if ap.has_animation(cl): ap.play(cl); ap.seek(q[1], true); ap.pause()
		else: printerr("no clip ", cl, ap.get_animation_list())
		var y := deg_to_rad(q[2]); var p := deg_to_rad(q[3]); var t := Vector3(q[8] if q.size() > 8 else 0., q[5], q[7] if q.size() > 7 else 0.); rig.rotation.y = y; c.fov = q[6]; c.position = t + Vector3(sin(y) * cos(p), sin(p), cos(y) * cos(p)) * q[4]; c.look_at(t)
		for i in 3: await RenderingServer.frame_post_draw
		ims.append(get_viewport().get_texture().get_image())
	var W: int = ims[0].get_width(); var H: int = ims[0].get_height(); var R: int = ceili(ims.size() / float(cols)); var o := Image.create(W * cols, H * R, false, ims[0].get_format())
	for i in ims.size(): o.blit_rect(ims[i], Rect2i(0, 0, W, H), Vector2i((i % cols) * W, (i / cols) * H))
	o.save_jpg(a[1], .92); get_tree().quit()
