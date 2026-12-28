extends Node3D
## Floor height along lines. /tmp/profile.json: [[name,[x,z],[x,z],...]]
func _ready() -> void:
	add_child(load("res://scripts/world.gd").new()); await get_tree().physics_frame; await get_tree().physics_frame; var sp := get_world_3d().direct_space_state
	for q: Array in JSON.parse_string(FileAccess.get_file_as_string("/tmp/profile.json")):
		var y0: float = q[1]; var o := str(q[0]) + ": "
		for i in range(2, q.size() - 1):
			var a := Vector2(q[i][0], q[i][1]); var b := Vector2(q[i + 1][0], q[i + 1][1]); var n := int(a.distance_to(b) / .5)
			for k in n:
				var p := a.lerp(b, float(k) / n); var r := sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, y0 + 1.3, p.y), Vector3(p.x, y0 - 4, p.y), 1))
				if r.is_empty(): o += " ---"
				else: o += " %.2f%s" % [r.position.y, str(r.collider.get_meta("mat", ""))[0] if str(r.collider.get_meta("mat", "")) != "" else "t"]; y0 = r.position.y
		print(o)
	get_tree().quit()
