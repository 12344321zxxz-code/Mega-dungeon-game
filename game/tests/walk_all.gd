extends Node3D
## A robot starts at the beginning and walks to every place of the level, in the real game, with everything that lives there. godot --headless --fixed-fps 60 tests/walk_all.tscn -- --bot [from [to]]
var m: Main; var p: Player; var map: RID; var bad: Array[String] = []; var falls := 0
const TOUR := [["gate front", 178, 0, 46.5], ["passage", 163, 0, 46.5], ["canyon", 145, 0, 46.5], ["G2", 160, 0, 39], ["G3", 162, 0, 31], ["G6", 166, 0, 62], ["G5", 163, 0, 52], ["E2", 133.5, 0, 12], ["E3", 135, 0, 6], ["E5", 123, 0, 9], ["E10", 136.5, 0, 85], ["E11", 128, 0, 85], ["E12", 146, 0, 87], ["shrine", 102, 0, 31], ["Coal", 106, 5.8, 81], ["copse", 80, 0, 58], ["pool shore", 70, 0, 33], ["ruin", 52, 0, 51], ["arch", 30, 0, 45], ["hall", 19, 0, 41], ["W10", 34, 0, 16.6], ["W11", 45, 0, 7], ["W12", 56, 0, 6], ["W13", 56, 0, 14], ["W15", 24, 0, 6], ["W16", 13, 0, 26], ["W17", 10, 0, 12], ["lion", 109.5, 17.6, 6], ["wolves", 60, 17.6, 83], ["trail top", 39, 36, 78.8]]
func wait(s: float) -> void: for i in int(s * 60): await get_tree().physics_frame
func way(b: Vector3) -> PackedVector3Array: var q := NavigationPathQueryParameters3D.new(); q.map = map; q.start_position = p.global_position; q.target_position = b; q.path_search_max_polygons = 0; var r := NavigationPathQueryResult3D.new(); NavigationServer3D.query_path(q, r); return r.path
func _ready() -> void:
	Fx.no_stop = true; m = Main.new(); add_child(m)
	while not m.player or m.amb.is_empty(): await get_tree().process_frame
	p = m.player; p.god = true; map = get_world_3d().navigation_map; await wait(2); print("start ", p.global_position.snappedf(.1))
	var a := OS.get_cmdline_user_args(); var i0 := int(a[1]) if a.size() > 1 else 0; var i1 := int(a[2]) if a.size() > 2 else TOUR.size()
	if i0 > 0: var s: Array = TOUR[i0 - 1]; p.global_position = Vector3(s[1], s[2] + .4, s[3]); await wait(.5)
	for i in range(i0, i1):
		var g: Array = TOUR[i]; var to := Vector3(g[1], g[2], g[3]); var t := 0.0; var pts := way(to); var k := 1; var last := p.global_position; var tl := 0.0; var stuck := 0; var len_ := 0.0
		for j in range(1, pts.size()): len_ += pts[j].distance_to(pts[j - 1])
		var lim := len_ / 2.0 + 25
		while t < lim and k < pts.size():
			var v := Vector2(pts[k].x - p.global_position.x, pts[k].z - p.global_position.z)
			if v.length() < .30: k += 1; continue
			p.rotation.y = atan2(-v.x, -v.y); p.bot = {"move": Vector2(0, -1), "x": 1}; p.hp = 100; p.frozen = false; await get_tree().physics_frame; t += 1 / 60.0
			if t - tl > 2.5:
				if p.global_position.distance_to(last) < .7:
					stuck += 1; if stuck == 1 or stuck == 4: print("   stuck near ", p.global_position.snappedf(.1), " on the way to ", g[0], " next ", pts[k].snappedf(.1))
					if stuck > 6: break
					p.bot = {"move": Vector2([-1, 1][stuck % 2], -.3), "x": 1}; await wait(.7); pts = way(to); k = 1
				last = p.global_position; tl = t
			if p.global_position.y < -14: falls += 1; print("   FELL out of the world on the way to ", g[0]); break
		var d := p.global_position.distance_to(to); print("%s %-10s %.0f m in %.0f s, ends %.1f m away%s" % ["ok " if d < 2.2 else "NO ", g[0], len_, t, d, " (way ends %.1f m short)" % pts[-1].distance_to(to) if pts.size() and pts[-1].distance_to(to) > 1.5 else ""])
		if d >= 2.2: bad.append(g[0]); p.global_position = to + Vector3(0, .5, 0); p.velocity = Vector3.ZERO; await wait(.6)
	print("not reached: ", bad, "  falls: ", falls); get_tree().quit()
