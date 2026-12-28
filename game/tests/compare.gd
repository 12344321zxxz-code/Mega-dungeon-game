extends Node3D
## Round 1 comparisons, side by side in the real light. godot tests/compare.tscn -- outdir
var out: String; var cam := Camera3D.new(); var lan := OmniLight3D.new()
func snap(n: String, p: Vector3, yaw: float, pitch: float, fov := 70.0) -> void:
	cam.position = p; cam.rotation_degrees = Vector3(pitch, yaw, 0); cam.fov = fov
	for i in 4: await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg(out + "/" + n + ".jpg", .9); printerr(n, " prims ", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), " draws ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
func _ready() -> void:
	out = OS.get_cmdline_user_args()[0]; get_viewport().msaa_3d = Viewport.MSAA_DISABLED
	var w := World.new(); add_child(w); var d: Node3D = load("res://scripts/dressing.gd").new(); add_child(d); add_child(cam); cam.far = 600; cam.near = .05
	lan.light_color = Color(1, .70, .40); lan.omni_attenuation = 1.3; lan.shadow_enabled = true; lan.visible = false; cam.add_child(lan); lan.position = Vector3(-.3, -.25, -.45)
	# 1 cliffs: shaped terrain at 2, 15 and 80 m
	await snap("1a_2m", Vector3(120, 1.7, 21.5), 0, 5); await snap("1a_15m", Vector3(118, 1.7, 36), 5, 14); await snap("1a_80m", Vector3(150, 6, 60), 60, 10)
	# 1b the same places with scanned rock set into the face
	var g := Node3D.new(); add_child(g); var r := RandomNumberGenerator.new(); r.seed = 3
	for i in 26:
		var id: String = ["cliff_a", "cliff_b", "cliff_c", "cliff_a"][i % 4]; var x := r.randf_range(108, 131); var y := r.randf_range(-.5, 11)
		g.add_child(Lib.inst(id, Vector3(x, y, 19.2 - y * .46 + r.randf_range(-.6, .3)), r.randf_range(-50, 50), r.randf_range(.7, 1.25) if id != "cliff_c" else r.randf_range(.25, .4), r.randf_range(-15, 15), r.randf_range(-20, 20)))
	await snap("1b_2m", Vector3(120, 1.7, 21.5), 0, 5); await snap("1b_15m", Vector3(118, 1.7, 36), 5, 14); g.queue_free()
	# 3 sun: three heights
	var sun: DirectionalLight3D = w.get_node("Sun"); var keep := sun.transform
	for q: Array in [["3_dawn", Vector3(.9, .22, .25), Color(1, .66, .40)], ["3_morning", Vector3(.732, .559, .389), Color(1, .87, .70)], ["3_noon", Vector3(.25, .85, .45), Color(1, .96, .88)]]: sun.look_at_from_position(q[1], Vector3.ZERO); sun.light_color = q[2]; await snap(q[0], Vector3(150, 1.7, 46.5), 90, 5)
	sun.transform = keep; sun.light_color = Color(1, .87, .70)
	# 4 inside: no light, weak, middle, strong lantern, in the big hall and in the guard room
	for q: Array in [["off", 0.0, 1.0], ["weak", 1.2, 9.0], ["mid", 3.0, 13.0], ["strong", 7.0, 18.0]]:
		lan.visible = q[1] > 0; lan.light_energy = q[1]; lan.omni_range = q[2]; await snap("4_hall_" + str(q[0]), Vector3(19.5, 1.7, 45), 90, 6, 75); await snap("4_guard_" + str(q[0]), Vector3(168, 1.7, 40.5), 65, 0, 75)
	lan.visible = false
	# 6 corridor
	lan.visible = true; lan.light_energy = 3; lan.omni_range = 13; await snap("6_corridor", Vector3(168.4, 1.7, 34.4), 90, 0, 75)
	get_tree().quit()
