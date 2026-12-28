extends Node3D
## Test camera. godot -- shots.json outdir  : renders a list of [name,x,y,z,yaw,pitch,fov,lantern]
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var L: Array = JSON.parse_string(FileAccess.get_file_as_string(a[0])); var w: Node3D
	get_viewport().msaa_3d = Viewport.MSAA_DISABLED if OS.has_environment("FAST") else Viewport.MSAA_2X
	var t := Time.get_ticks_msec(); w = load("res://scripts/world.gd").new(); add_child(w)
	if ResourceLoader.exists("res://scripts/dressing.gd"): add_child(load("res://scripts/dressing.gd").new())
	printerr("load ms ", Time.get_ticks_msec() - t); var c := Camera3D.new(); add_child(c); c.far = 600; c.near = .05
	var lan := OmniLight3D.new(); lan.light_color = Color(1, .66, .34); lan.light_energy = 1.7; lan.omni_range = 11; lan.omni_attenuation = 1.3; lan.shadow_enabled = true; c.add_child(lan); lan.position = Vector3(-.3, -.25, -.45)
	for s: Array in L:
		c.position = Vector3(s[1], s[2], s[3]); w.adapt(c.position); c.rotation_degrees = Vector3(s[5], s[4], 0); c.fov = s[6] if s.size() > 6 else 70; lan.visible = s.size() > 7 and s[7] == 1; 
		for i in (3 if OS.has_environment("FAST") else 6): await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg(a[1] + "/" + str(s[0]) + ".jpg", .9); printerr(s[0], " tris ", int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)) / 1000, "k draws ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), " t ", Time.get_ticks_msec() - t)
	printerr("draws ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), " prims ", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)); get_tree().quit()
