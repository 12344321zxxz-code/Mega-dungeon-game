extends Node3D
## Quick look at the walkable map of the trail: which way does it go? godot --headless tests/wild_nav.tscn
func _ready() -> void:
	var rn := NavigationRegion3D.new(); rn.navigation_mesh = load("res://assets/level/nav.res"); add_child(rn); var map := get_world_3d().navigation_map; var g := 0
	while NavigationServer3D.map_get_iteration_id(map) < 2 and g < 900: g += 1; OS.delay_msec(5); await get_tree().physics_frame
	for q: Array in [[Vector3(58, 0, 61), Vector3(39, 36, 78.8)], [Vector3(58, 0, 61), Vector3(47.7, 25, 76.2)], [Vector3(58, 0, 61), Vector3(43.8, 22.6, 74.3)], [Vector3(95, 0, 22.5), Vector3(69.5, 23.6, 9.6)], [Vector3(58, 0, 61), Vector3(60, 17.6, 83)], [Vector3(80, 0, 58), Vector3(70, 0, 33)]]:
		var l := NavigationServer3D.map_get_path(map, q[0], q[1], true); var o: Array[String] = []; for i in range(1, l.size()): var a := l[i - 1]; var b := l[i]; if absf(b.y - a.y) > 1.3 * Vector2(b.x - a.x, b.z - a.z).length() + .5: o.append("JUMP %s to %s" % [a.snappedf(.1), b.snappedf(.1)])
		print(q[0], " -> ", q[1], " ends ", l[-1].snappedf(.1), " points ", l.size(), " ", o)
	get_tree().quit()
