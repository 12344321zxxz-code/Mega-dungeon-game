extends Node3D
## Automatic fights without pictures: a simple fighter against each creature. Looks for states that never end and measures length and winner.
## godot --headless --fixed-fps 60 tests/fight.tscn -- creature count
var p: Player; var log_: Array = []; var kicks := 0; var falls := 0; var flees := 0; var parries := 0; var blocks := 0; var longest := {}; var room: BoxRoom
func one(id: String, n: int, narrow: bool, seed_: int) -> Dictionary:
	seed(seed_); p = Player.new(); add_child(p); p.position = Vector3(0, .05, 3 if not narrow else -9); p.bot = {"on": true}; var ms: Array[Mob] = []
	for i in n: var m := Mob.spawn(self, id, Vector3((i - (n - 1) * .5) * 1.6 if not narrow else 0.0, .05, -4 - i * 1.4 if not narrow else -14 - i * 1.3), 0); m.use_nav = false; m.hostile = true; m.go("chase"); m.last_seen = p.position; ms.append(m)
	var time := 0.0; var prev := {}; var next := 0.0; var hold_ := 0.0; var guard := 0.0
	while time < 90 and p.hp > 0:
		await get_tree().physics_frame; time += 1 / 60.0; var foe: Mob = null
		for m in ms:
			if m.state != str(prev.get(m, "")): prev[m] = m.state; falls += int(m.state == "fallen"); flees += int(m.state == "flee")
			longest[m.state] = maxf(longest.get(m.state, 0.0), m.t); if m.state != "dead" and m.state != "idle" and not m.fled and (foe == null or m.global_position.distance_to(p.global_position) < foe.global_position.distance_to(p.global_position)): foe = m
		if foe == null: break
		var v := foe.global_position - p.global_position; p.rotation.y = lerp_angle(p.rotation.y, atan2(-v.x, -v.z), .18); p.cam.rotation.x = -.12; var dist := Vector2(v.x, v.z).length(); p.bot.move = Vector2(0, -1) if dist > 1.9 else Vector2(0, 1) if dist < 1.1 else Vector2(randf_range(-1, 1), 0); next -= 1 / 60.0; hold_ -= 1 / 60.0; guard -= 1 / 60.0; p.bot.attack = hold_ > 0; p.bot.block = guard > 0
		if foe.state == "attack" and foe.t > .28 and foe.t < .34 and randf() < .3: guard = .5; hold_ = 0
		if next < 0 and dist < 2.3 and guard < 0:
			next = randf_range(.45, 1.1)
			if randf() < .22: p.kick(); kicks += 1
			else: hold_ = .5 if randf() < .2 else .05
	var alive := 0
	for m in ms: alive += int(m.state != "dead"); m.queue_free()
	var r := {"t": snappedf(time, .1), "hp": int(p.hp), "alive": alive}; p.queue_free(); await get_tree().physics_frame; await get_tree().physics_frame; return r

func _ready() -> void:
	Fx.no_stop = true; Sfx.buses(); room = BoxRoom.new(); add_child(room)
	for q: Array in [["goblin", 1, false, 30], ["goblin", 1, true, 20], ["goblin", 3, false, 8], ["goblin_b", 1, false, 6], ["kobold", 2, false, 6], ["skeleton", 1, false, 10], ["brigand", 1, false, 10], ["wolf", 2, false, 8], ["bear", 1, false, 8], ["lion", 1, false, 6]]:
		kicks = 0; falls = 0; flees = 0; longest = {}; var win := 0; var tt := 0.0; var hp := 0.0; var stuck := 0
		for i in q[3]: var r: Dictionary = await one(q[0], q[1], q[2], i * 7 + 1); win += int(r.hp > 0 and r.t < 90); tt += r.t; hp += maxf(0, r.hp); stuck += int(r.t >= 89)
		print("%s x%d %s | won %d/%d | %.1f s | hp left %d | kicks %d falls %d fled %d | no end %d | longest %s" % [q[0], q[1], "corridor" if q[2] else "room", win, q[3], tt / q[3], hp / q[3], kicks, falls, flees, stuck, str(longest.keys())])
	get_tree().quit()
