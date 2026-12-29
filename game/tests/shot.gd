extends Node3D
## no player here: a stand-in for main
class ShotHud extends Node:
	func tell(_t: String, _s := 4.0) -> void: pass
class ShotMain extends Node3D:
	var hud := ShotHud.new(); var flags := {}
## Test camera. godot -- shots.json outdir  : renders a list of [name,x,y,z,yaw,pitch,fov,lantern]
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var L: Array = JSON.parse_string(FileAccess.get_file_as_string(a[0])); var w: Node3D
	get_viewport().msaa_3d = Viewport.MSAA_DISABLED; get_viewport().use_taa = not OS.has_environment("FAST")
	get_viewport().mesh_lod_threshold = 2.0
	if OS.has_environment("NOOCC"): get_viewport().use_occlusion_culling = false
	var c := Camera3D.new(); add_child(c); c.far = 600; c.near = .05; c.position = Vector3(181, 1.6, 46.5); c.rotation_degrees.x = 89   # looks up while it loads: the shaders are built part by part, else the memory runs out
	var t := Time.get_ticks_msec(); w = load("res://scripts/world.gd").new(); add_child(w)
	await RenderingServer.frame_post_draw
	if ResourceLoader.exists("res://scripts/dressing.gd"): add_child(load("res://scripts/dressing.gd").new())
	if not OS.has_environment("NOZONE"): var stub := ShotMain.new(); add_child(stub); for z: String in Main.ZONES: await RenderingServer.frame_post_draw; Main.zones_in(stub, w, null, [z])
	printerr("load ms ", Time.get_ticks_msec() - t)
	var lan := Lib.lantern(); c.add_child(lan); lan.position = Vector3(-.3, -.25, -.45)
	for s: Array in L:
		c.position = Vector3(s[1], s[2], s[3]); w.adapt(c.position, 99); c.rotation_degrees = Vector3(s[5], s[4], 0); c.fov = s[6] if s.size() > 6 else 70; lan.visible = s.size() > 7 and s[7] == 1; 
		for i in (3 if OS.has_environment("FAST") else 9): await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg(a[1] + "/" + str(s[0]) + ".jpg", .9); printerr(s[0], " tris ", int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)) / 1000, "k draws ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), " t ", Time.get_ticks_msec() - t)
	printerr("draws ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), " prims ", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)); get_tree().quit()
