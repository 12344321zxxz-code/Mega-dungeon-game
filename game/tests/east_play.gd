extends "res://tests/play.gd"
## Robot for the east zone. godot tests/east_play.tscn -- outdir --bot logic | pics
var z: Zone
func ok(n: String, c: bool, more := "") -> void: printerr("ok   " if c else "FAIL ", n, "  ", more)
func walk(n: String, a: Vector3, way: Array) -> void:
	p.position = a; p.velocity = Vector3.ZERO; await wait(.4); var y0 := p.position.y
	for w: Vector3 in way:
		var s := 0.0
		while Vector2(p.position.x - w.x, p.position.z - w.z).length() > .35 and s < 14: var v := w - p.position; p.rotation.y = atan2(-v.x, -v.z); p.bot.move = Vector2(0, -1); await get_tree().physics_frame; s += 1 / 60.0
		if s >= 14:
			var by := ""; for i in p.get_slide_collision_count(): var c := p.get_slide_collision(i); by += "%s %s n%s; " % [c.get_collider().name, c.get_collider().get_parent().name, c.get_normal().snapped(Vector3.ONE * .1)]
			p.bot.move = Vector2.ZERO; ok("walk " + n, false, "stuck at %s on the way to %s by %s" % [p.position.snapped(Vector3.ONE * .1), w, by]); return
	p.bot.move = Vector2.ZERO; ok("walk " + n, true, "from y %.1f to %.1f" % [y0, p.position.y])
func at(x: float, y: float, zz: float, lookat: Vector3) -> void: p.position = Vector3(x, y, zz); p.velocity = Vector3.ZERO; var v := lookat - Vector3(x, y + 1.62, zz); p.rotation.y = atan2(-v.x, -v.z); p.cam.rotation.x = atan2(v.y, Vector2(v.x, v.z).length()); await wait(.3); m.find_use()
func _ready() -> void:
	var a := Array(OS.get_cmdline_user_args()); out = a[0]; parts = a.slice(1).filter(func(x: String) -> bool: return not x.begins_with("--")); Fx.no_stop = true; m = Main.new(); add_child(m)
	while not m.player or not is_instance_valid(m.hud) or m.amb.is_empty(): await get_tree().process_frame
	p = m.player; p.god = true; RenderingServer.render_loop_enabled = false; await wait(1.0); m.quality = 1; get_viewport().scaling_3d_scale = 1.0; p.bot = {"x": 1}; z = m.get_node("Zone_east")
	if want("walk"):
		await walk("E2-E3-E5", Vector3(133.5, .2, 22), [Vector3(133.5, 0, 16), Vector3(133.4, 0, 10.2), Vector3(133.35, 0, 8), Vector3(130.5, 0, 7.5), Vector3(125.4, 0, 7.5)])
		await walk("E2-E4", Vector3(134, .2, 12), [Vector3(137, 0, 10.6), Vector3(145.4, 0, 10.5), Vector3(145.5, 0, 7.5), Vector3(145.4, 0, 4.4)])
		await walk("shrine", Vector3(104.1, .3, 38.5), [Vector3(104.1, 0, 34.5), Vector3(102.4, 0, 30), Vector3(102.0, 0, 28.0)]); await walk("shrine door 2", Vector3(99.9, .3, 38.5), [Vector3(99.9, 0, 33.5)])
		await walk("E10-E12", Vector3(136.5, .3, 75), [Vector3(136.5, 0, 80), Vector3(136.5, 0, 83), Vector3(139.4, 0, 85.5), Vector3(145.6, 0, 85.5), Vector3(147.2, 0, 89), Vector3(151, 0, 89)])
		await walk("Coal", Vector3(113.6, .4, 73.6), [Vector3(111.1, 0, 75.4), Vector3(108.3, 0, 76.6), Vector3(107, 0, 77.8), Vector3(107, 0, 81), Vector3(106.9, 0, 82.4), Vector3(104, 0, 82.2), Vector3(101.6, 0, 84.7), Vector3(97.2, 0, 83.9)]); await walk("E15", Vector3(101.6, 6.3, 84.7), [Vector3(101, 0, 86.6), Vector3(99.4, 0, 88.2)])
		await walk("lion", Vector3(116.6, .4, 22.4), [Vector3(112.5, 0, 20.6), Vector3(104, 0, 19.6), Vector3(97.8, 0, 18.6), Vector3(95.9, 0, 16.5), Vector3(98.6, 0, 15.4), Vector3(104, 0, 14.6), Vector3(109.3, 0, 12.6), Vector3(109.3, 0, 8), Vector3(106, 0, 6.9), Vector3(102, 0, 6.6), Vector3(97, 0, 4.8)]); await walk("store 2", Vector3(101, 18.4, 7.3), [Vector3(98, 0, 9.3)])
	if want("dbg"):
		p.position = Vector3(107, 5.4, 19.9); p.velocity = Vector3.ZERO; await wait(.3); var v := Vector3(104, 0, 19.6) - p.position; p.rotation.y = atan2(-v.x, -v.z); p.bot.move = Vector2(0, -1)
		for i in 60: await get_tree().physics_frame; if i % 4 == 0: printerr("ok dbg ", p.position.snapped(Vector3.ONE * .01), " v ", p.velocity.snapped(Vector3.ONE * .1), " floor ", p.is_on_floor(), " wall ", p.is_on_wall(), " ceil ", p.is_on_ceiling(), " n ", p.get_floor_normal().snapped(Vector3.ONE * .01))
	if want("logic"):
		p.lantern(true); await at(131.5, .1, 11, Vector3(129.2, 1.6, 10.9)); await wait(.5); ok("chalk hidden", z.chalk < .05, m.hud.hint.text); p.lantern(false); await wait(2.6); m.find_use(); ok("chalk glows", z.chalk > .9, m.hud.hint.text); if m.look_spot.has("call"): m.look_spot.call.call(); ok("chalk read", m.flags.has("flame_message"))
		await at(135.6, .1, 6.6, Vector3(134.4, .6, 6.0)); ok("lid hint", m.hud.hint.text.begins_with("Lift"), m.hud.hint.text); var hp := p.hp; p.god = false; if m.look_spot.has("call"): m.look_spot.call.call(); await wait(1.4); ok("slime hurts", p.hp < hp, str(p.hp)); p.god = true
		await at(143.6, .1, 2.2, Vector3(143.55, .1, 1.05)); if m.look_spot.has("call"): m.look_spot.call.call(); ok("chalk taken", Zone.bag.has("flame_chalk")); await at(142.4, .1, 1.7, Vector3(142.0, .3, .7)); if m.look_spot.has("call"): m.look_spot.call.call(); ok("food taken", Zone.bag.has("food"), str(Zone.bag))
		await at(125.2, .1, 7.6, z.beetle.global_position); ok("beetle eats", z.beetle.peaceful, str(p.global_position.distance_to(z.beetle.global_position))); await at(123.6, .1, 7.4, z.beetle.global_position); await wait(1.0); ok("beetle angry", z.beetle.hostile, z.beetle.state); for i in 6: z.beetle.hurt(10, Vector3.FORWARD, "light", p)
		await wait(2.5); ok("beetle dead, dim glow", z.beetle.state == "dead" and z.red.light_energy < 1, str(z.red.light_energy))
		await at(136.5, .1, 84, Vector3(136, 1, 88)); await wait(1); ok("bones lie still", not z.up); await at(128.2, .1, 85.5, Vector3(124, 1, 85.5)); await wait(.5); ok("lantern weak", z.lk < .7); await wait(6.5); ok("six rise", z.up, " ".join(z.six.map(func(q: Mob) -> String: return q.state)))
		await at(136.5, .1, 79.0, Vector3(136.5, 1, 86)); await wait(8); await at(136.5, .3, 73, Vector3(136.5, 1, 80)); await wait(5); var mn := 99.0; for q: Mob in z.six: mn = minf(mn, q.global_position.z)
		ok("they stay inside", mn > 79.2, "nearest z %.1f" % mn); await at(100, .3, 45, Vector3(100, 1, 30)); await wait(5); ok("they lie down again", not z.up)
		await at(149.9, .1, 88.9, Vector3(149.2, .5, 88.4)); ok("trap hint", m.hud.hint.text.begins_with("Reach"), m.hud.hint.text); if m.look_spot.has("call"): m.look_spot.call.call(); ok("trap", z.trap_t > 0)
		await at(102, .2, 28.2, Vector3(102, 1.4, 26)); ok("kneel hint", m.hud.hint.text.begins_with("Kneel"), m.hud.hint.text); z.kneel_down(); await wait(8.6); ok("oath asked", m.hud.box.visible); z.sworn(0); await wait(7); ok("oath", m.flags.get("st_ras") == "return" and not p.frozen, str(m.flags))
		await at(106.4, 5.9, 82.6, z.coal.global_position + Vector3.UP * .6); await wait(1); m.find_use(); ok("coal hint", m.hud.hint.text != "", m.hud.hint.text + " clip " + z.coal_clip); z.give_food(); await wait(11); ok("coal friend", m.flags.has("coal_friend"), z.coal_clip); z.coal.hurt(5, Vector3.FORWARD, "light", p); await wait(1.5); ok("coal fights", z.coal.state != "idle", z.coal.state)
		if is_instance_valid(z.rabbit): await at(148.4, .2, 57, z.rabbit.global_position); ok("rabbit sits", z.hop < 0); await at(146, .2, 57.4, z.rabbit.global_position); await wait(.4); ok("rabbit runs", z.hop >= 0 or not is_instance_valid(z.rabbit)); await wait(3); ok("rabbit gone", not is_instance_valid(z.rabbit))
	if want("pics"):
		await at(102.2, .2, 28.6, Vector3(102, 1.4, 26)); z.kneel_down(); await wait(6.8); await snap("p_oath"); z.sworn(3); await wait(1); p.lantern(true)
		await at(128.4, .1, 85.5, Vector3(124, .8, 85.4)); await wait(2.6); await snap("p_rising"); await wait(2.0); await snap("p_six")
		p.lantern(false); await at(106.2, 5.9, 82.2, z.coal.global_position + Vector3.UP * .5); await wait(1.2); await snap("p_coal"); await at(125.0, .1, 7.7, z.beetle.global_position); await wait(.5); await snap("p_beetle")
	get_tree().quit()
