extends Main
## Robot test of zone wild without pictures: walks, swims, climbs, wakes everybody. godot --headless --fixed-fps 60 tests/wild_walk.tscn -- --bot
var z: Zone
func _ready() -> void:
	await super(); await get_tree().physics_frame; for n in get_children(): if n is Zone and str(n.name) == "Zone_wild": z = n
	Fx.no_stop = true; player.god = true; player.bot = {"move": Vector2.ZERO}; await steps(30); printerr("start mobs ", Mob.all.size(), " spots ", Zone.spots.size())
	await go("trail foot to W6", [Vector3(58, .3, 61), Vector3(53.6, 0, 62.4), Vector3(50, 0, 62.3), Vector3(47.7, 0, 62.3), Vector3(42.1, 0, 60.1), Vector3(37, 0, 58.3)])
	await go("W6 to W7", [Vector3(35.5, 9.6, 59.9), Vector3(31.2, 0, 62.0), Vector3(27.7, 0, 62.1), Vector3(22.2, 0, 62.4), Vector3(18.3, 0, 60.6)])
	await go("W7 to W8", [Vector3(22.2, 9.9, 62.5), Vector3(20.6, 0, 66.5), Vector3(17.7, 0, 71.5)])
	await go("W8 to W9", [Vector3(17.5, 9.9, 74.0), Vector3(21.1, 0, 74.8), Vector3(26.6, 0, 76.5), Vector3(30, 0, 75.5), Vector3(29.6, 0, 73.4), Vector3(29.7, 0, 68.6), Vector3(31.6, 0, 66.3)])
	await go("trail to W4", [Vector3(36.5, 9.6, 60.8), Vector3(39.9, 0, 63.2), Vector3(46.6, 0, 66.5), Vector3(50.2, 0, 69), Vector3(56, 0, 71.5), Vector3(61, 0, 74.8), Vector3(61.6, 0, 78), Vector3(60.5, 0, 82)])
	await go("upper trail", [Vector3(50.2, 12.8, 69), Vector3(50.2, 0, 72.4), Vector3(49.6, 0, 73), Vector3(46.8, 0, 72.0), Vector3(41.2, 0, 71.5), Vector3(43.8, 0, 74.3), Vector3(47.7, 0, 76.2), Vector3(51.4, 0, 78.3), Vector3(46, 0, 78.7), Vector3(42.4, 0, 78)])
	await go("spring ledge", [Vector3(78, 22.6, 11.6), Vector3(71.2, 0, 12.2), Vector3(68.9, 0, 11.6), Vector3(69.3, 0, 9.2), Vector3(69.5, 0, 5)]); var h0 := player.hp; await steps(200); printerr("hot: hp ", h0, " -> ", player.hp, " at ", player.position)
	player.position = Vector3(67, .3, 33); player.velocity = Vector3.ZERO; await aim(Vector3(67, 0, 24), 330); printerr("swim: at ", player.position.snapped(Vector3.ONE * .1), " eye over water ", snappedf(player.cam.global_position.y + .24, .01)); player.bot = {"move": Vector2.ZERO, "crouch": true}; await steps(330); printerr("dive: y ", snappedf(player.position.y, .1), " veil ", z.veil and z.veil.visible); player.bot = {"move": Vector2.ZERO}; await steps(240); printerr("up: y ", snappedf(player.position.y, .1)); await aim(Vector3(67, 0, 34), 500); printerr("out: ", player.position.snapped(Vector3.ONE * .1))
	player.position = Vector3(67.2, 23.9, 14.6); player.velocity = Vector3(0, 0, 4); player.god = false; player.hp = 100; await steps(240); printerr("jump down the fall: hp ", player.hp, " at ", player.position.snapped(Vector3.ONE * .1)); player.god = true
	var t0: int = z.tree_now; player.position = Vector3(76, .3, 57.6); await steps(20); player.position = Vector3(90, .3, 48); await steps(20); printerr("copse tree ", t0, " -> ", z.tree_now, " quiet ", snappedf(z.quiet, .01))
	player.position = Vector3(18, .3, 45); await steps(10); player.position = Vector3(36, .3, 45); await steps(260); var n := 0; for m: Mob in z.watchers: if m.hostile: n += 1
	printerr("ambush ", z.struck, " hostile ", n, " dist ", [snappedf(z.watchers[0].position.distance_to(player.position), .1), snappedf(z.watchers[1].position.distance_to(player.position), .1)])
	var s := {}; for m in Mob.all: s[m.id] = int(s.get(m.id, 0)) + 1
	printerr("spider ", z.spider_state, " wolves up ", z.wolves_up, " mobs ", s); for q: Array in [["gold", 50.6, 50.4]]: for d: Dictionary in Zone.spots.duplicate(): if d.has("call") and Vector2(d.p.x - q[1], d.p.z - q[2]).length() < 1: d.call.call()
	printerr("bag ", Zone.bag); z.fetch_light(Vector3(50, 1.5, 30), 1.0); await steps(90); printerr("DONE"); get_tree().quit()
func steps(n: int) -> void: for i in n: await get_tree().physics_frame
func aim(to: Vector3, n: int) -> float:
	var best := 99.0
	for i in n:
		var v := to - player.position; v.y = 0; best = minf(best, v.length()); if v.length() < .45: break
		player.rotation.y = atan2(-v.x, -v.z); player.bot = {"move": Vector2(0, -1)}; await get_tree().physics_frame
	player.bot = {"move": Vector2.ZERO}; return best
func go(name_: String, l: Array) -> void:
	player.position = l[0] + Vector3(0, .2, 0); player.velocity = Vector3.ZERO; await steps(20); var o: Array[String] = []; var ok := true
	for k in range(1, l.size()): var d := await aim(l[k], 420); if d > .5: ok = false; o.append("STUCK before %d (%.1f m away) at %s" % [k, d, player.position.snapped(Vector3.ONE * .1)]); player.position = l[k] + Vector3(0, player.position.y + 1.5 - l[k].y, 0); await steps(40)
	printerr(name_, ": ", "ok" if ok else str(o), " y ", snappedf(player.position.y, .1))
