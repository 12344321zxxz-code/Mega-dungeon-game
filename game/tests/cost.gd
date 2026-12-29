extends Node3D
class ShotHud extends Node:
	func tell(_t: String, _s := 4.0) -> void: pass
class ShotMain extends Node3D:
	var hud := ShotHud.new(); var flags := {}
## Where do the triangles come from? Same cameras as shot.gd, each group hidden in turn. Prints thousands of triangles and draw calls.
func count() -> Array:
	for i in 3: await RenderingServer.frame_post_draw
	return [int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)) / 1000, int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))]

func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var L: Array = JSON.parse_string(FileAccess.get_file_as_string("/tmp/cost.json"))
	var w: Node3D = load("res://scripts/world.gd").new(); add_child(w); var dr: Node3D = load("res://scripts/dressing.gd").new(); add_child(dr)
	var c := Camera3D.new(); add_child(c); c.far = 600; c.near = .05; var sun: DirectionalLight3D = w.get_node("Sun")
	var g := {"rock_near": [], "rock_far": [], "built": [], "grass": [], "trees_far": [], "trees_near": [], "small": [], "stones": [], "zones": []}
	var stub := ShotMain.new(); add_child(stub); Main.zones_in(stub, w, null); g["zones"].append(stub)
	for n in w.get_children(): if str(n.name).begins_with("Stones"): g["stones"].append(n)
	if OS.has_environment("LODT"): get_viewport().mesh_lod_threshold = float(OS.get_environment("LODT"))
	for n in w.get_children():
		if n is MeshInstance3D: g["rock_far" if str(n.name).begins_with("terrain_far") or str(n.name).begins_with("rockshadow") else "rock_near" if str(n.name).begins_with("terrain") else "built"].append(n)
	for n in dr.get_children():
		if not n is MultiMeshInstance3D: continue
		var m: MultiMesh = n.multimesh; var p := str(n.get_meta("id", "")); g["grass" if p == "grass" else "trees_far" if p.ends_with("_far") else "trees_near" if p.substr(0, 3) in ["oak", "map", "fir", "pin"] else "small"].append(n)
	for s: Array in L:
		c.position = Vector3(s[1], s[2], s[3]); w.adapt(c.position, 99); c.rotation_degrees = Vector3(s[5], s[4], 0); c.fov = s[6]
		var o := str(s[0]) + ": all " + str(await count()); sun.shadow_enabled = false; o += " | no sun shadow " + str(await count()); if not OS.has_environment("KEEPOCC"): get_viewport().use_occlusion_culling = false
		o += " | and no blockers " + str(await count()); get_viewport().use_occlusion_culling = true; sun.shadow_enabled = true
		var base: Array = await count()
		for k: String in g:
			for n: Node3D in g[k]: n.visible = false
			var r: Array = await count(); o += " | " + k + " " + str([base[0] - r[0], base[1] - r[1]])
			for n: Node3D in g[k]: n.visible = true
		printerr(o)
	get_tree().quit()
