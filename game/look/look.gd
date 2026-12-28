extends Node3D
## 7.a look test. Args: outdir which(before|after) [camera ...]. Same cameras and same models for both versions.
var which := "before"
func model(id: String, clip: String, at: float, pos: Vector3, yaw: float) -> Node3D:
	var n := CreatureLook.load_model(id); add_child(n); n.position = pos; n.rotation_degrees.y = yaw; var ap: AnimationPlayer = n.find_children("*", "AnimationPlayer", true, false)[0]; ap.play(clip); ap.seek(minf(at, ap.get_animation(clip).length - .02), true); ap.pause(); return n
func props() -> void:
	model("skeleton", "die_back", 9, Vector3(7.4, .02, 5.4), 160); model("goblin", "idle", 1.0, Vector3(18.6, 0, 6.0), -62)
	for q: Array in [["shield_a", 5.0, .42, 6.75, 0, -72, 0], ["sword", 6.2, .97, 5.3, 78, 0, 0], ["firepit", 5.5, 0, 3.1, 0, 0, 0], ["barrel", 14.8, 0, 8.6, 20, 0, 0], ["barrel", 15.7, 0, 8.8, 140, 0, 0], ["bucket", 16.4, 0, 8.3, 0, 0, 0], ["barrel", 21.2, .38, 8.4, 0, 90, 0], ["spade", 21.55, .75, 5.4, 90, 75, 0], ["stone_a", 15.4, 0, 3.4, 0, 0, 0], ["stone_b", 16.3, 0, 2.9, 70, 0, 0], ["stone_c", 15.8, 0, 4.1, 130, 0, 0], ["stone_d", 15.0, 0, 2.8, 200, 0, 0], ["stone_e", 16.9, 0, 3.8, 20, 0, 0], ["rock_c", 15.6, -.05, 2.6, 50, 0, 0], ["mace", 3.6, .03, 6.2, 100, 0, 0], ["log_a", 24, 0, 22, 70, 0, 0]]: add_child(Lib.inst(q[0], Vector3(q[1], q[2], q[3]), q[4], 1.0, q[5], q[6]))
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); which = a[1] if a.size() > 1 else "before"; var only := Array(a.slice(2)); World.L = "res://assets/look/%s/" % which; get_viewport().msaa_3d = Viewport.MSAA_2X
	var w: Node3D; if which == "before": w = load("res://scripts/world.gd").new(); add_child(w); add_child(load("res://scripts/dressing.gd").new()); props()
	else: w = load("res://look/after.gd").new(); w.look = self; add_child(w)
	var c := Camera3D.new(); add_child(c); c.near = .05; c.far = 500
	for s: Array in JSON.parse_string(FileAccess.get_file_as_string("res://look/cams.json")):
		if only.size() and not only.any(func(x: String) -> bool: return str(s[0]).begins_with(x)): continue
		c.position = Vector3(s[1], s[2], s[3]); c.rotation_degrees = Vector3(s[5], s[4], 0); c.fov = s[6]; if w.has_method("eye"): w.eye(c)
		for i in (5 if which == "before" else 9): await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg(a[0] + "/" + str(s[0]) + ".jpg", .93); printerr(s[0], " tris ", int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)) / 1000, "k draws ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	get_tree().quit()
