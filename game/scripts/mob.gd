extends CharacterBody3D
class_name Mob
## Every walking creature. States: idle, notice, talk, chase, circle, attack, block, hit, stagger, fallen, getup, flee, dead.
signal died(m: Mob)
var id := "goblin"; var d: Dictionary; var clips: Dictionary; var model: Node3D; var ap: AnimationPlayer; var hp := 20.0; var home: Vector3; var home_yaw := 0.0
var state := "idle"; var t := 0.0; var wait := 0.0; var hostile := false; var peaceful := false; var target: Node3D; var push := Vector3.ZERO; var did_hit := false; var clip_now := ""; var strafe := 1.0; var fall_from := 0.0; var air := 0.0; var pause_ := 0.0; var idle_clip := "idle"; var fled := false; var agent: NavigationAgent3D; var last_seen := Vector3.ZERO; var lost := 0.0; var meshes: Array[MeshInstance3D] = []; var tough := 0.0; var talk_id := ""; var step_t := 0.0; var use_nav := true; var poise := 1; var last_hit := -9.0; var clock := 0.0; var firm := false
static var all: Array[Mob] = []
static var DATA: Dictionary
static var IDX: Dictionary

static func spawn(parent: Node, id_: String, pos: Vector3, yaw := 0.0) -> Mob:
	var m := Mob.new(); m.id = id_; m.home = pos; m.home_yaw = yaw; parent.add_child(m); return m

func _enter_tree() -> void: all.append(self)
func _exit_tree() -> void: all.erase(self)

func _ready() -> void:
	if DATA.is_empty(): DATA = World.jload("res://data/creatures.json"); IDX = World.jload("res://assets/creatures/index.json")
	d = DATA[id]; clips = IDX[id].clips; hp = d.hp; poise = d.poise; name = id + str(get_instance_id() % 1000); add_to_group("mob")
	var r: float = minf(float(IDX[id].radius), .5); var h: float = maxf(float(IDX[id].height), r * 2 + .02); var c := CapsuleShape3D.new(); c.radius = r; c.height = h; var cs := CollisionShape3D.new(); cs.shape = c; cs.position.y = h / 2; add_child(cs); collision_layer = 2; collision_mask = 1 | 2 | 4 | 8; floor_max_angle = deg_to_rad(50); floor_snap_length = .35
	model = CreatureLook.load_model(id); add_child(model); ap = model.find_children("*", "AnimationPlayer", true, false)[0]
	for mi: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false): meshes.append(mi); mi.visibility_range_end = 75
	agent = NavigationAgent3D.new(); agent.path_desired_distance = .45; agent.target_desired_distance = .6; agent.path_max_distance = 2.0; add_child(agent)
	position = home; rotation.y = home_yaw; play(idle_clip); ap.seek(randf() * 3.0, true)

func play(c: String, blend := .16, speed := 1.0) -> void:
	if not ap.has_animation(c): c = "idle"
	if clip_now == c and clips[c].loop: ap.speed_scale = speed; return
	clip_now = c; ap.speed_scale = speed; ap.play(c, blend); if not clips[c].loop: ap.seek(0, false)

func go(s: String) -> void: state = s; t = 0; did_hit = false
func eye() -> Vector3: return global_position + Vector3(0, float(IDX[id].height) * .88, 0)
func voice(k: String, db := 0.0) -> void:
	if not Sfx.at(self, id + "_" + k, eye(), db): Sfx.at(self, id.trim_suffix("_b") + "_" + {"attack": "alert", "death": "hurt"}.get(k, k), eye(), db, .8 if k == "death" else 1.0)

func sees(n: Node3D) -> bool:
	var v := n.global_position - global_position; var dist := v.length(); var bright: float = n.get("visibility") if n.get("visibility") != null else 1.0
	if dist > float(d.see) * bright: return false
	if state == "idle" and dist > 2.5 and (global_basis.z).dot(v.normalized()) < .1 and not (n.get("noise") != null and dist < float(n.get("noise"))): return false
	var q := PhysicsRayQueryParameters3D.create(eye(), n.global_position + Vector3(0, 1.3, 0), 1); return get_world_3d().direct_space_state.intersect_ray(q).is_empty()

func face(p: Vector3, dt: float, rate := 7.0) -> void:
	var v := p - global_position; if Vector2(v.x, v.z).length() > .05: rotation.y = lerp_angle(rotation.y, atan2(v.x, v.z), 1.0 - exp(-rate * dt))

func move_to(p: Vector3, speed: float, dt: float, look := true) -> void:
	var nxt := p
	if use_nav and NavigationServer3D.map_get_iteration_id(agent.get_navigation_map()) > 0:
		if agent.target_position.distance_to(p) > .5: agent.target_position = p
		nxt = agent.get_next_path_position()
	var v := nxt - global_position; v.y = 0; if v.length() > .05: v = v.normalized() * speed
	velocity.x = move_toward(velocity.x, v.x, 14 * dt); velocity.z = move_toward(velocity.z, v.z, 14 * dt); if look: face(global_position + v, dt)

func attackers() -> int:
	var n := 0
	for m in all: if m != self and m.state == "attack": n += 1
	return n

func start_attack() -> void:
	go("attack"); var c := "atk1" if randf() < .6 or not clips.has("atk2") else "atk2"; if d.get("shoots") and global_position.distance_to(target.global_position) > 3.0: c = "atk1"
	elif d.get("shoots"): c = "atk2"
	play(c, .12); if randf() < .6: voice("attack")

func _physics_process(dt: float) -> void:
	t += dt; clock += dt; pause_ -= dt; if clock - last_hit > 2.2: poise = d.poise; firm = false
	if is_instance_valid(target) == false: target = get_tree().get_first_node_in_group("player")
	var slow := Vector3(velocity.x, 0, velocity.z); var dist := 99.0; if target: dist = global_position.distance_to(target.global_position)
	if dist > 90: return # far from the player, creatures rest
	var brake := func(k: float) -> void: velocity.x = move_toward(velocity.x, 0, k * dt); velocity.z = move_toward(velocity.z, 0, k * dt)
	match state:
		"idle":
			brake.call(8); play(idle_clip); wait -= dt
			if wait < 0 and target:
				wait = .25
				if not (target.get("hp") != null and target.hp <= 0) and sees(target): go("notice"); voice("alert"); last_seen = target.global_position
				elif clips.has("idle2") and idle_clip == "idle" and randf() < .02: play("idle2")
		"notice":
			brake.call(8); face(target.global_position, dt); play("idle" if not clips.has("talk") or not peaceful else "talk")
			if peaceful and not hostile:
				if dist > float(d.see) + 3 or not sees(target): go("idle")
			elif t > .55: hostile = true; go("chase"); rouse()
		"talk": brake.call(8); face(target.global_position, dt); play("talk")
		"chase":
			if target.get("hp") != null and target.hp <= 0: go("home"); return
			if sees(target): last_seen = target.global_position; lost = 0
			else: lost += dt
			if lost > 9: go("home")
			var near: float = float(d.reach) * .82; if d.get("shoots") and dist > 3.0 and lost == 0: near = 9.0
			if dist < near and lost == 0: go("circle"); pause_ = randf_range(d.pause[0], d.pause[1]) * .5
			else: play("run", .2, clampf(slow.length() / maxf(.1, float(clips.run.speed)), .5, 1.5)); move_to(last_seen, d.run, dt); if lost > .3 and global_position.distance_to(last_seen) < 1.0: lost += dt * 3
		"circle":
			face(target.global_position, dt, 9); var v := (target.global_position - global_position); v.y = 0; var side := v.normalized().cross(Vector3.UP) * strafe; var keep: float = float(d.reach) * .8; if d.get("shoots") and dist > 3.0: keep = 8.0
			var w := side * .45 + v.normalized() * clampf(dist - keep, -1, 1) * 1.6; velocity.x = move_toward(velocity.x, w.x * d.walk, 8 * dt); velocity.z = move_toward(velocity.z, w.z * d.walk, 8 * dt); play("walk" if slow.length() > .15 else "idle", .2, clampf(slow.length() / maxf(.1, float(clips.walk.speed)), .6, 1.6))
			if randf() < dt * .4: strafe = -strafe
			if dist > keep * 1.9 + .6 or not sees(target): go("chase")
			elif clips.has("block") and dist < 2.6 and target.get("swinging") == true and randf() < float(d.block) * dt * 9: go("block"); play("block", .06)
			elif pause_ < 0 and attackers() < 2: start_attack()
		"attack":
			var c: Dictionary = clips[clip_now]; brake.call(9); var hit := float(c.hit)
			if t < hit - .12: face(target.global_position, dt, 6); if dist > float(d.reach) * .8 and not d.get("shoots"): velocity += global_basis.z * 9 * dt
			if t >= hit and not did_hit: did_hit = true; poise = d.poise; firm = false; strike(dist)
			if t > float(c.dur): pause_ = randf_range(d.pause[0], d.pause[1]); go("circle")
		"block":
			brake.call(9); face(target.global_position, dt, 9)
			if t > .8: pause_ = .15; go("circle")
		"hit":
			brake.call(7)
			if t > .36: # out of balance no longer: strike back, guard, or give ground
				if firm and dist < float(d.reach) + .6 and randf() < .75: start_attack()
				elif clips.has("block") and randf() < float(d.block): go("block"); play("block", .06)
				else: pause_ = randf_range(.0, .5); go("circle"); velocity -= global_basis.z * 2.2
		"stagger": brake.call(5); if t > float(clips.stagger.dur): pause_ = .3; go("circle")
		"fallen":
			brake.call(6.5)
			if t > float(clips.get("fall_back", clips.stagger).dur) + .45 and is_on_floor(): go("getup"); play("getup" if clips.has("getup") else "stagger", .1)
		"getup": brake.call(9); if t > float(clips.get("getup", clips.stagger).dur): pause_ = .5; go("circle")
		"flee":
			play("flee" if clips.has("flee") else "run", .15); var away := (global_position - target.global_position); away.y = 0; var goal := home if home.distance_to(target.global_position) > 14 else global_position + away.normalized() * 7
			move_to(goal, float(d.run) * 1.12, dt); if t > 9 or dist > 26: fled = true; go("home")
			if slow.length() < .3 and t > 1.5 and dist < 2.2: go("circle"); pause_ = 0 # cornered: fights again
		"home":
			if global_position.distance_to(home) < 1.0 or t > 40: go("idle"); hostile = hostile and not fled; rotation.y = home_yaw
			else: play("walk", .2, 1.2); move_to(home, float(d.walk) * 1.2, dt); wait -= dt; if wait < 0: wait = .4; if not fled and sees(target): go("chase")
		"dead": brake.call(6)
	if not is_on_floor(): velocity.y -= 14 * dt; if air == 0: fall_from = global_position.y; 
	air = 0.0 if is_on_floor() else air + dt
	var before := velocity; var was_air := not is_on_floor(); if state != "dead" or t < 3: move_and_slide()
	# thrown against a wall: that hurts
	var sp := Vector2(before.x, before.z).length()
	if sp > 3.4 and state in ["fallen", "stagger", "hit"] and is_on_wall() and get_wall_normal().dot(before.normalized()) < -.5: hurt(6 + sp * 1.6, get_wall_normal(), "wall", null); Fx.burst(get_parent(), global_position + Vector3(0, .8, 0), get_wall_normal(), "dust"); velocity = get_wall_normal() * 1.0
	if was_air and is_on_floor() and fall_from - global_position.y > 2.2: hurt((fall_from - global_position.y - 1.6) * 12, Vector3.UP, "fall", null)
	step_t -= slow.length() * dt; if step_t < 0 and is_on_floor(): step_t = .7; if dist < 22: Sfx.at(self, "step_stone" if World.indoors(global_position) else "step_dirt", global_position, -14 + float(d.weight) * 4, 1.25 - float(d.weight) * .15, 18)
	for m in meshes: m.set_instance_shader_parameter("hurt", maxf(0, tough)); 
	tough = move_toward(tough, 0, dt * 4)

func strike(dist: float) -> void:
	if d.get("shoots") and clip_now == "atk1": Arrow.shoot(get_parent(), eye() + global_basis.z * .4, target.global_position + Vector3(0, 1.2, 0), d.dmg, self); return
	Sfx.at(self, "sword_swing" if id in ["goblin", "skeleton", "brigand"] else "blade_swing", eye(), -5)
	if dist < float(d.reach) + .35 and global_basis.z.dot((target.global_position - global_position).normalized()) > .55 and absf(target.global_position.y - global_position.y) < 1.4: target.hurt(d.dmg, (target.global_position - global_position).normalized(), "hit", self)

func rouse() -> void:
	for m in all: if m != self and m.d.foe == d.foe and not m.hostile and m.state in ["idle", "notice"] and m.global_position.distance_to(global_position) < 12: m.hostile = true; m.last_seen = target.global_position; m.go("chase")

## kinds: light, heavy, kick, throw, wall, fall, parry
func hurt(n: float, dir: Vector3, kind: String, from: Node) -> String:
	if state == "dead": return "dead"
	peaceful = false; hostile = true; var w: float = d.weight; last_seen = target.global_position if target else global_position
	if kind == "parry": go("stagger"); play("stagger", .06); velocity += dir * 2 / w; return "stagger"
	if state == "block" and kind in ["light", "throw"] and global_basis.z.dot(-dir) > .2: velocity += dir * 1.2; t = .45; return "blocked"
	if state in ["fallen", "stagger"] and kind in ["light", "heavy"]: n *= 1.5
	if state in ["idle", "notice"] and kind in ["light", "heavy"]: n *= 2.0 # taken by surprise
	hp -= n; tough = 1.0; last_hit = clock
	if hp <= 0: die(dir, kind); return "killed"
	if randf() < .7: voice("hurt")
	match kind:
		"kick":
			velocity = dir * (6.6 / sqrt(w)) + Vector3(0, 1.4 / w, 0)
			if w < 2 or state in ["attack", "stagger"]: go("fallen" if w < 2 else "stagger"); play("fall_back" if clips.has("fall_back") and w < 2 else "stagger", .05)
		"heavy" when state == "attack" and w >= 2: pass
		"heavy", "wall", "fall": velocity += dir * 2.6 / w; if w < 2 or randf() < .4: go("stagger"); play("stagger", .06)
		_:
			velocity += dir * 1.3 / w
			if state in ["fallen", "getup", "stagger"]: pass
			elif poise > 0: poise -= 1; firm = poise <= 0; go("hit"); play("hit_l" if global_basis.x.dot(dir) > 0 else "hit_r", .05)
			elif state != "attack": start_attack() # used to the pain: answers at once
	if hp < float(d.hp) * .4 and randf() < float(d.morale) and state in ["hit", "circle"]: go("flee"); voice("alert")
	rouse(); return "hit"

func die(dir: Vector3, kind: String) -> void:
	var front := global_basis.z.dot(-dir) > 0; go("dead"); voice("death", 2); collision_layer = 0; collision_mask = 1; velocity = dir * (4.5 if kind == "kick" else 1.8) / sqrt(float(d.weight)); play("die_back" if front and clips.has("die_back") else "die_fwd" if clips.has("die_fwd") else "die", .08); died.emit(self)
	get_tree().create_timer(.75).timeout.connect(func() -> void: if is_inside_tree(): Sfx.at(self, "body_fall", global_position))
	for m in all: if m != self and m.d.foe == d.foe and m.hostile and m.state in ["chase", "circle"] and m.global_position.distance_to(global_position) < 14 and randf() < float(m.d.morale): m.go("flee"); m.voice("alert")
