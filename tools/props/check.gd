extends SceneTree
## every prop of props.json through Lib.inst, from the imported files. flock /tmp/godot.lock godot --headless --path game -s ../tools/props/check.gd
func _initialize() -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/props.json")); var bad := 0
	for id: String in d:
		var mi: MeshInstance3D = Lib.inst(id, Vector3.ZERO); if not mi.mesh: bad += 1; print("BAD ", id); continue
		var s := mi.mesh.get_aabb().size; var q: Array = d[id].size; var r := []
		for i in mi.mesh.get_surface_count(): var m := mi.mesh.surface_get_material(i) as ShaderMaterial; r.append(m.shader.resource_path.get_file().get_basename()); if m.get_shader_parameter("tex") == null: bad += 1; print("NO PICTURE ", id, i)
		if absf(s.x - float(q[0])) + absf(s.y - float(q[1])) + absf(s.z - float(q[2])) > .06: print("size differs ", id, s, q)
		mi.free()
	print("checked ", d.size(), " bad ", bad); quit()
