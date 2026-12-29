extends Node3D
## A robot walks every way through the gatehouse. godot --headless --fixed-fps 60 tests/gate_walk.tscn -- --bot
var m: Main; var p: Player; var bad := 0
func wait(s: float) -> void: for i in int(s * 60): await get_tree().physics_frame
func put(q: Vector3) -> void: p.global_position = q; p.velocity = Vector3.ZERO; await wait(.3)
func walk(name_: String, l: Array, limit := 7.0) -> bool:
	for i in l.size():
		var to: Array = l[i]; var t := 0.0; var best := 99.0
		while t < limit:
			var v := Vector2(to[0] - p.global_position.x, to[1] - p.global_position.z); best = minf(best, v.length()); if v.length() < .28: break
			p.rotation.y = atan2(-v.x, -v.y); p.bot = {"move": Vector2(0, -1), "x": 1}; await get_tree().physics_frame; t += 1 / 60.0
		if t >= limit or (to.size() > 2 and absf(p.global_position.y - to[2]) > .6): bad += 1; print("BLOCKED ", name_, " leg ", i, " to ", to, " stands at ", p.global_position.snappedf(.01)); p.bot = {"x": 1}; return false
	p.bot = {"x": 1}; print("ok ", name_, "  ", p.global_position.snappedf(.01)); return true
func _ready() -> void:
	Fx.no_stop = true; m = Main.new(); add_child(m)
	while not m.player or m.amb.is_empty(): await get_tree().process_frame
	p = m.player; p.god = true; await wait(1); print("start ", p.global_position)
	await put(Vector3(178, .2, 46.5)); await walk("passage", [[174, 46.5], [170.25, 46.35], [163, 46.5], [157, 47.0], [155.25, 46.7], [150, 46.5]])
	await walk("north rooms", [[151.8, 40], [152, 34.4], [158, 34.4], [162.8, 34.5], [162.8, 37.2, .05], [162.8, 34.5], [162.95, 30.6], [160.6, 30.6, .05], [160.0, 31.3], [162.95, 30.6], [162.95, 34.4], [166.8, 34.4], [166.8, 31.4, .05], [166.3, 27.0, .05]])
	await put(Vector3(152, .2, 58.9)); await walk("south rooms", [[158, 58.9], [162.8, 58.9], [162.8, 57.0, .05], [162.8, 58.9], [166, 59], [166, 62.5, .05], [166, 59], [160.9, 59.2], [160.9, 61.5], [158.6, 61.5, .05], [160.9, 61.5], [160.6, 64.6, .05], [160.6, 66.3], [157.6, 66.4], [157.4, 65.4]])
	var sp := []; 
	for i in 22: var a := 2.6 + i * .42 + .25; sp.append([159 + .74 * cos(a), 65 + .74 * sin(a), .19 * (i + 1)])
	await walk("spiral up", sp + [[159.9, 63.2, 4.2], [158.4, 60.6, 4.2], [158.35, 57.95, 4.2]]); sp.reverse(); await put(Vector3(160, 4.3, 63.2)); await walk("spiral down", sp + [[157.4, 65.8, .1]])
	await put(Vector3(162.9, .1, 28.5)); await walk("to the ladder", [[162.9, 26.75]]); m.find_use(); p.cam.rotation.x = 0; p.rotation.y = 0; await wait(.1); m.find_use(); print("hint ", m.hud.hint.text); if m.look_spot.has("call"): m.look_spot.call.call()
	await wait(6); print("after ladder ", p.global_position.snappedf(.01)); bad += int(p.global_position.y < 4)
	await walk("upper north", [[163.8, 28.6, 4.2], [165.65, 32.6, 4.2], [165.65, 35.5, 4.2], [165.3, 35.45], [161.2, 35.45, 8.2], [160.6, 38, 8.2], [157, 40, 8.2]]); await put(Vector3(161.0, 8.3, 35.45)); await walk("roof stair down", [[165.4, 35.45, 4.2]])
	await walk("gallery", [[164.25, 38, 4.2], [164.25, 42.5, 4.2], [164.25, 44.3, 4.2], [160.4, 46.5, 4.2], [161.35, 48.6, 4.2], [161.35, 50.4, 4.2], [162.4, 52.2, 4.2], [163.2, 55.6, 4.2], [160.0, 56.1], [159.7, 57.35, 4.2], [164.3, 57.35, 8.2], [163, 60, 8.2]]); await put(Vector3(164.3, 8.3, 57.35)); await walk("south stair down", [[159.6, 57.35, 4.2], [158.35, 58.6, 4.2], [158.6, 60.4, 4.2]])
	for q: Array in [["breach north", [178, 18], [[163, 18.2], [151.5, 20]]], ["breach south", [178, 75.4], [[163, 75.3], [151.5, 74]]]]: await put(Vector3(q[1][0], .6, q[1][1])); await walk(q[0], q[2], 12)
	p.god = false; p.hp = 100; await put(Vector3(162.3, 4.3, 52.6)); await walk("rotten floor", [[161.2, 53.9]], 3); p.bot = {"move": Vector2(0, -1), "x": 1}; p.rotation.y = PI; await wait(.5); p.bot = {"x": 1}; await wait(2.5); var z: Node; for c in m.get_children(): if c.name == "Zone_gate": z = c
	var r := m.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p.global_position + Vector3(0, .5, 0), p.global_position - Vector3(0, 1, 0), 1)); print("floor gone ", z.floor_gone, " t ", z.floor_t, " under me ", r.get("collider"), " ", r.get("collider").get_parent().name if r else "", " ", r.get("position")); print("fell to ", p.global_position.snappedf(.01), " hp ", p.hp, " haunt ", m.find_children("*", "Haunt", true, false).size()); bad += int(p.global_position.y > 1)
	await wait(6); print("BLOCKED ways: ", bad); get_tree().quit()
