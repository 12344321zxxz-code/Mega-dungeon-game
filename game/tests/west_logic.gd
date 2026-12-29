extends Node
## Test of the west zone without pictures: every event once, and a body pushed along the ways. ZONE=west godot --headless tests/west_logic.tscn
var m: Main; var z: Zone
const WAYS := {"arch to hole": [[31, 45], [26, 45], [20, 45], [15, 45]], "around the hole": [[15, 45], [14.6, 41.8], [12, 41.2], [8.6, 42.4], [8.2, 45], [9, 48.4], [13, 48.8], [15, 45]], "way into W10": [[43.4, 26.5], [41, 24.1], [37.6, 20.7], [35.5, 18.6]],
	"W10 to W11": [[35.5, 18.6], [36.2, 14.4], [37.0, 11.4], [40.2, 8.8], [42, 6.6], [42, 4.6]], "W11 east": [[40.2, 8.8], [42.6, 7.5], [46.8, 7.5], [52.5, 7.5], [55, 7.5], [56.2, 8]], "to W13": [[52.5, 7.5], [52.5, 13.5], [55.2, 13.5], [57.2, 14.6]], "to W14": [[52.5, 13.5], [52.5, 16.5]], "W15": [[42, 4.6], [31, 4.5], [28, 4.5], [25, 6.4], [23.2, 9.2], [22.5, 12.4], [22.5, 22]], "W16": [[22.5, 22.6], [16, 22.5], [12, 22.5], [10.4, 19.4], [7.6, 19.2]]}
func ok(t: String, b: bool) -> void: print(("ok    " if b else "FAIL  ") + t)
func wait(s: float) -> void: await get_tree().create_timer(s).timeout
func _ready() -> void:
	Fx.no_stop = true; m = Main.new(); add_child(m)
	while not m.player or m.amb.is_empty(): await get_tree().process_frame
	z = m.get_node("Zone_west"); await wait(1.0); var p := m.player; p.god = true; p.frozen = true;
	ok("bugs", z.bugs.multimesh.instance_count == 42); var sp := p.get_world_3d().direct_space_state; var c := CapsuleShape3D.new(); c.radius = .30; c.height = 1.25
	for k: String in WAYS:
		var bad := ""; var w: Array = WAYS[k]
		for i in w.size() - 1:
			var a := Vector3(w[i][0], 1.10, w[i][1]); var b := Vector3(w[i + 1][0], 1.10, w[i + 1][1]); var q := PhysicsShapeQueryParameters3D.new(); q.shape = c; q.collision_mask = 1 | 4; q.transform.origin = a; q.motion = b - a; var r := sp.cast_motion(q)
			if r[0] < .99: q.transform.origin = a + (b - a) * minf(1, r[1] + .02); q.motion = Vector3.ZERO; var h := sp.intersect_shape(q, 3); bad += " %s at %s %s" % [str(w[i]), str((a + (b - a) * r[0]).snapped(Vector3.ONE * .1)), str(h.map(func(o: Dictionary) -> String: return str(o.collider.get_parent().name) + "/" + str(o.collider.name)))]
		ok("way " + k + bad, bad == "")
	var go := func(x: float, y: float, zz: float) -> void: p.global_position = Vector3(x, y, zz); p.velocity = Vector3.ZERO
	var press := func(x: float, y: float, zz: float) -> bool:
		var best: Dictionary = {}; for q: Dictionary in Zone.spots.duplicate(): if q.has("call") and q.p.distance_to(Vector3(x, y, zz)) < .6: best = q
		if best.is_empty(): return false
		best.call.call(); return true
	for i in 2: ok("strip", press.call(28.3, 2.0, 41.95)); 
	ok("strip off again", not z.strip.visible); go.call(12.6, -5.9, 44.2); await wait(.4); ok("stands on the grille y %.2f" % p.global_position.y, p.global_position.y > -6.1 and p.global_position.y < -5.6); ok("something passed", z.passed); ok("hatch", press.call(12.75, -5.95, 44.5))
	var hp := p.hp; go.call(43.0, .05, 11.2); await wait(1.2); ok("raccoon bites", m.flags.has("rabid_bite")); for q in z.get_children(): if q.has_method("smash") and q.has_method("bite"): q.smash(Vector3.RIGHT); ok("raccoon still", q.gone)
	go.call(51.6, .05, 16.5); ok("door", press.call(50.9, 1.2, 16.6)); await wait(2.2); ok("sack hit, x %.1f" % p.global_position.x, m.flags.has("west_nose")); ok("door open", z.door.rotation_degrees.y < -100)
	p.lantern_on = true; var b0: Vector3 = z.bug[4][0]; go.call(b0.x + .4, .05, b0.z); await wait(1.0); ok("bugs run %.2f" % b0.distance_to(z.bug[4][0]), b0.distance_to(z.bug[4][0]) > .3)
	go.call(24.4, .05, 6.4); for i in 4: z.fall()
	await wait(.6); ok("stones fall", z.falls > 0); ok("secret door", press.call(7.5, 1.2, 18.25)); await wait(1.8); var q2 := PhysicsShapeQueryParameters3D.new(); q2.shape = c; q2.transform.origin = Vector3(7.5, 1.1, 19.2); q2.motion = Vector3(0, 0, -5); ok("way into W17 %.2f" % sp.cast_motion(q2)[0], sp.cast_motion(q2)[0] > .98)
	go.call(9.3, .05, 11.3); ok("leg", press.call(9.12, .40, 10.45)); await wait(1.0); ok("take", press.call(9.12, .36, 10.45)); ok("bag " + str(Zone.bag), int(Zone.bag.get("silver", 0)) >= 50)
	go.call(7.5, -5.9, 22); await wait(.4); ok("pit floor y %.2f" % p.global_position.y, p.global_position.y < -5.5); p.frozen = false; ok("rope", press.call(6.45, -4.75, 23.0)); await wait(7.0); ok("out of the pit y %.2f" % p.global_position.y, p.global_position.y > -.2)
	var k := false; for o in Mob.all: if o.talk_id == "kobold_mason": m.begin_talk(o); k = m.hud.box.visible; m.end_talk()
	ok("kobold talks", k); print("spots ", Zone.spots.size(), " done"); get_tree().quit()
