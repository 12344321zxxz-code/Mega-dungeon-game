extends "res://tests/shot.gd"
## Pictures of the west canyon only: same as shot.gd, but the masonry of the far zones stays out, so it starts faster.
class W extends World:
	func stones() -> void:
		for fn: String in ["stones_west", "stones_wild"]:
			if not ResourceLoader.exists(L + fn + ".scn"): continue
			var n: Node3D = (load(L + fn + ".scn") as PackedScene).instantiate(); add_child(n)
			for mi: MeshInstance3D in n.get_children(): mi.material_override = mat_of(mi.get_meta("mat")); mi.layers = 1; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var l: Array = JSON.parse_string(FileAccess.get_file_as_string(a[0])); get_viewport().msaa_3d = Viewport.MSAA_DISABLED; get_viewport().use_taa = true
	var t := Time.get_ticks_msec(); var w := W.new(); add_child(w); add_child(load("res://scripts/dressing.gd").new()); var stub := ShotMain.new(); add_child(stub); Main.zones_in(stub, w, null); printerr("load ms ", Time.get_ticks_msec() - t)
	var c := Camera3D.new(); add_child(c); c.far = 600; c.near = .05; var lan := Lib.lantern(); c.add_child(lan); lan.position = Vector3(-.3, -.25, -.45)
	for s: Array in l:
		c.position = Vector3(s[1], s[2], s[3]); w.adapt(c.position, 99); c.rotation_degrees = Vector3(s[5], s[4], 0); c.fov = s[6]; lan.visible = s.size() > 7 and s[7] == 1
		for i in 9: await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg(a[1] + "/" + str(s[0]) + ".jpg", .9); printerr(s[0], " tris ", int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)) / 1000, "k draws ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), " t ", Time.get_ticks_msec() - t)
	get_tree().quit()
