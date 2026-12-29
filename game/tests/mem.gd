extends Node3D
## where the memory goes: godot tests/mem.tscn
func p(t: String) -> void: printerr("%-14s ram %5d MB  tex %5d  buf %5d  nodes %d" % [t, rss(), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) >> 20, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED) >> 20, get_tree().get_node_count()])
func rss() -> int:
	var f := FileAccess.open("/proc/self/status", FileAccess.READ)
	while not f.eof_reached(): var l := f.get_line(); if l.begins_with("VmRSS"): return int(l) >> 10
	return 0
func _ready() -> void:
	p("start"); var w := World.new(); add_child(w); await get_tree().process_frame; p("world")
	for z: String in ["gate", "east", "west", "wild"]:
		OS.set_environment("ZONE", z); var stub := ShotM.new(); add_child(stub); var t := Time.get_ticks_msec(); Main.zones_in(stub, w, null); await get_tree().process_frame; p("zone " + z); printerr("   ms ", Time.get_ticks_msec() - t)
	if OS.has_environment("DRESS"): var ds: Node = load("res://scripts/dressing.gd").new(); add_child(ds); p("dressing"); await get_tree().process_frame; p("dressing drawn")
	if OS.has_environment("SHOTS"):
		var c := Camera3D.new(); add_child(c); c.far = 600; get_viewport().use_taa = true; if OS.has_environment("LODT"): get_viewport().mesh_lod_threshold = float(OS.get_environment("LODT"))
		for s: Array in JSON.parse_string(FileAccess.get_file_as_string("res://../tests/tour.json")): c.position = Vector3(s[1], s[2], s[3]); w.adapt(c.position, 99); c.rotation_degrees = Vector3(s[5], s[4], 0); await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; p(s[0]); printerr("    tris %d k draws %d" % [Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1000, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])
	var big: Array = []; var seen := {}
	for n in find_children("*", "MeshInstance3D", true, false) + find_children("*", "Decal", true, false):
		var l: Array = []
		if n is Decal: l.append(n.texture_albedo)
		elif n.mesh: for i in n.mesh.get_surface_count(): var m: Material = n.get_active_material(i); if m is ShaderMaterial and m.shader: for u: Dictionary in m.shader.get_shader_uniform_list(): var v: Variant = m.get_shader_parameter(u.name); if v is Texture2D: l.append(v)
		for v: Variant in l: if v and not seen.has(v): seen[v] = 1; var im: Image = v.get_image(); if im: big.append([im.get_data_size() >> 10, "%s %dx%d f%d mip%s" % [v.resource_path, v.get_width(), v.get_height(), im.get_format(), im.has_mipmaps()]])
	big.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0]); var s := 0; for b: Array in big: s += b[0]
	printerr("textures ", big.size(), " sum MB ", s >> 10); for i in mini(25, big.size()): printerr(big[i])
	get_tree().quit()
class ShotH extends Node:
	func tell(_t: String, _s := 4.0) -> void: pass
class ShotM extends Node3D:
	var hud := ShotH.new(); var flags := {}
