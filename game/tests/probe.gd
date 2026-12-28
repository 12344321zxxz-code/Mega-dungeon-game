extends Node3D
## What blocks the light between two points? Args: json list of [x,y,z, x,y,z]
func _ready() -> void:
	var w: Node3D = load("res://scripts/world.gd").new(); add_child(w); await get_tree().physics_frame; await get_tree().physics_frame
	for q: Array in JSON.parse_string(FileAccess.get_file_as_string("/tmp/probe.json")):
		var p := PhysicsRayQueryParameters3D.create(Vector3(q[0], q[1], q[2]), Vector3(q[3], q[4], q[5])); p.hit_back_faces = true; var o := str(q) + " ->"
		for i in 6:
			var r := get_world_3d().direct_space_state.intersect_ray(p)
			if r.is_empty(): break
			o += " [%s %s n%s]" % [r.collider.get_parent().name, r.position.snappedf(.01), r.normal.snappedf(.1)]; p.from = r.position + (p.to - p.from).normalized() * .02
		printerr(o)
	get_tree().quit()
