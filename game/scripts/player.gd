extends CharacterBody3D
class_name Player
## First person body: walking, sword, block, parry, kick, lifting and throwing, lantern.
signal said(text: String)
const EYE := 1.62
const REACH := 2.15          # generous: distance is hard to judge in first person
var hp := 100.0; var stamina := 100.0; var cam: Camera3D; var hands: Node3D; var ap: AnimationPlayer; var lan: OmniLight3D; var lantern_on := false; var visibility := 1.0; var noise := 3.0; var swinging := false
var act := ""; var t := 0.0; var combo := 0; var last_swing := 0.0; var struck := {}; var wall_hit := false; var blocking := false; var block_t := 0.0; var held_down := 0.0; var lift: RigidBody3D; var shake := 0.0; var roll := 0.0; var pitch_kick := 0.0; var bob := 0.0; var step_d := 0.0; var crouch := 0.0; var fall_v := 0.0; var since_hurt := 99.0; var frozen := false; var god := false; var flask := 2; var shape: CapsuleShape3D; var col: CollisionShape3D; var bot := {}; var sens := .0022; var steady := Vector3.ZERO; var aim_mob: Mob; var arm_off := Vector3.ZERO; var step_smooth := 0.0; var mat_under := "dirt"; var glow: OmniLight3D; var watch: Node3D
# length, moment of contact, damage, name
const SW := {"slash_r": [.62, .24, 11.0], "slash_l": [.62, .22, 11.0], "chop": [.70, .28, 15.0], "heavy_hit": [.75, .16, 27.0], "kick": [.70, .22, 4.0]}
var T := SW.duplicate(true)

func _ready() -> void:
	add_to_group("player"); collision_layer = 8; collision_mask = 1 | 2 | 4; floor_max_angle = deg_to_rad(47); floor_snap_length = .3; shape = CapsuleShape3D.new(); shape.radius = .3; shape.height = 1.76; col = CollisionShape3D.new(); col.shape = shape; col.position.y = .88; add_child(col)
	cam = Camera3D.new(); cam.fov = 70; cam.near = .05; cam.far = 600; add_child(cam); cam.position.y = EYE; hands = Node3D.new(); cam.add_child(hands); lan = Lib.lantern(); lan.visible = false; cam.add_child(lan); lan.position = Vector3(-.32, -.22, -.42)
	if ResourceLoader.exists("res://assets/creatures/player_arms.glb"):
		var m := CreatureLook.load_model("player_arms"); hands.add_child(m); ap = m.find_children("*", "AnimationPlayer", true, false)[0]
		for mi: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false): mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.extra_cull_margin = 5; mi.layers = 8
		var ix: Dictionary = World.jload("res://assets/creatures/index.json").get("player_arms", {}).get("clips", {})
		for k: String in SW: if ix.has(k) and ix[k].hit != null: T[k][0] = float(ix[k].dur); T[k][1] = float(ix[k].hit)
	glow = OmniLight3D.new(); glow.light_cull_mask = 8; glow.light_color = Color(1, .80, .57); glow.omni_range = 2.5; glow.light_volumetric_fog_energy = 0; glow.omni_attenuation = .8; glow.position = Vector3(-.12, .10, -.35); cam.add_child(glow) # the lantern itself would burn out the sleeve that holds it
	for sk: Node in hands.find_children("*", "Skeleton3D", true, false): empty = EmptyHand.new(); empty.p = self; sk.add_child(empty)
	show_part("leg", false); show_part("flask", false); show_part("lantern", false); anim("idle")

func show_part(n: String, on: bool) -> void: for x: Node in hands.find_children(n + "*", "MeshInstance3D", true, false): x.visible = on
func anim(n: String, blend := .08, sp := 1.0) -> void: if ap and ap.has_animation(n): if ap.current_animation != n or not n in ["idle", "walk", "run", "block_up"]: ap.play(n, blend, sp); if not n in ["idle", "walk", "run"]: ap.seek(0)

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED and not frozen: rotation.y -= e.relative.x * sens; cam.rotation.x = clampf(cam.rotation.x - e.relative.y * sens, -1.45, 1.45); arm_off += Vector3(-e.relative.x, e.relative.y, 0) * .00006
	if frozen: return
	if e.is_action_pressed("lantern"): lantern(not lantern_on)
	if e.is_action_pressed("kick"): kick()
	if e.is_action_pressed("drink"): drink()
	if e.is_action_pressed("throw"): throw_()

func down(a: String) -> bool: return bot.get(a, false) if not bot.is_empty() else (Input.is_action_pressed(a) and not frozen)

func lantern(on: bool) -> void: lantern_on = on; lan.visible = on; show_part("lantern", on); Sfx.ui(self, "lantern_on" if on else "lantern_off", -8)

func swing(n: String) -> void:
	if stamina < 8: return
	act = n; t = 0; struck = {}; wall_hit = false; swinging = true; last_swing = 0; stamina -= 24 if n == "heavy_hit" else 11; anim(n, .05); Sfx.ui(self, "sword_swing", -7, .85 if n == "heavy_hit" else 1.0); noise = 9

func kick() -> void:
	if act != "" and act != "heavy_wind" or stamina < 15 or lift: return
	act = "kick"; t = 0; struck = {}; stamina -= 18; blocking = false; show_part("leg", true); anim("kick", .04); Sfx.ui(self, "kick_whoosh", -6); noise = 9

func drink() -> void:
	if flask < 1 or act != "" or hp > 99: return
	flask -= 1; act = "drink"; t = 0; show_part("flask", true); show_part("lantern", false); anim("drink")

func throw_() -> void:
	if not lift: return
	var b := lift; drop(); b.linear_velocity = -cam.global_basis.z * clampf(15.0 / sqrt(b.mass), 5, 14) + velocity * .5 + Vector3.UP; b.angular_velocity = Vector3(randf(), randf(), randf()) * 5; b.set_meta("thrown", Time.get_ticks_msec()); Sfx.ui(self, "throw_whoosh", -6); act = "throw"; t = 0; anim("throw")

func grab(b: RigidBody3D) -> void: lift = b; b.gravity_scale = 0; b.collision_mask = 1; b.set_meta("held", true); Sfx.ui(self, "pickup", -8)
func drop() -> void: lift.gravity_scale = 1; lift.collision_mask = 1 | 2 | 4 | 8; lift.remove_meta("held"); lift = null

## nearest creature in front, inside a wide cone
func in_front(reach: float, cone: float) -> Array[Mob]:
	var o: Array[Mob] = []; var f := -cam.global_basis.z; f.y *= .4; f = f.normalized()
	for m in Mob.all:
		if m.state == "dead": continue
		var r: float = m.IDX[m.id].radius; var v := m.global_position + Vector3(0, clampf(EYE, 0, float(m.IDX[m.id].height) * .7), 0) - cam.global_position; var flat := Vector3(v.x, v.y * .4, v.z); var dist := Vector2(v.x, v.z).length() - r
		if dist > reach or absf(v.y) > 2.0 or flat.normalized().dot(f) < cos(deg_to_rad(cone)) and dist > .5: continue
		var q := PhysicsRayQueryParameters3D.create(cam.global_position, m.global_position + Vector3(0, float(m.IDX[m.id].height) * .6, 0), 1)
		if get_world_3d().direct_space_state.intersect_ray(q).is_empty(): o.append(m)
	o.sort_custom(func(a: Mob, b: Mob) -> bool: return a.global_position.distance_squared_to(global_position) < b.global_position.distance_squared_to(global_position)); return o

func ray(l: float, mask := 1 | 2 | 4) -> Dictionary: var q := PhysicsRayQueryParameters3D.create(cam.global_position, cam.global_position - cam.global_basis.z * l, mask, [get_rid()]); return get_world_3d().direct_space_state.intersect_ray(q)

func act_step(dt: float) -> void:
	t += dt; last_swing += dt
	if act in ["slash_r", "slash_l", "chop", "heavy_hit"]:
		var c: Array = T[act]
		if t > c[1] - .05 and t < c[1] + .10:
			for m in in_front(REACH, 62 if act != "chop" else 35):
				if struck.has(m): continue
				struck[m] = true; if struck.size() > 2 and act != "heavy_hit": break
				var dir := m.global_position - global_position; dir.y = 0; var res := m.hurt(c[2], dir.normalized(), "heavy" if act == "heavy_hit" else "light", self); var p := m.eye() - Vector3(0, .25, 0) - dir.normalized() * .2
				match res:
					"blocked": Sfx.at(self, "sword_clash", p); Fx.burst(get_parent(), p, -dir.normalized(), "spark"); Fx.hit_stop(self, 50); shake += .25; act = "recoil"; t = 0; anim("block_hit"); return
					_: Sfx.at(self, "blade_bone" if m.d.blood == "bone" else "blade_flesh", p, 2); Fx.burst(get_parent(), p, dir.normalized() * .4 + Vector3.UP * .5, m.d.blood); Fx.hit_stop(self, 130 if act == "heavy_hit" or res == "killed" else 60); shake += .42 if act == "heavy_hit" else .2; roll += (.03 if act == "slash_l" else -.03)
			var h := ray(1.25, 1 | 4)
			if struck.is_empty() and not wall_hit and not h.is_empty():
				wall_hit = true
				if h.collider is RigidBody3D: h.collider.apply_impulse(-cam.global_basis.z * 3, h.position - h.collider.global_position); Sfx.at(self, "impact_wood", h.position)
				else: Sfx.at(self, "impact_metal", h.position, -4); Fx.burst(get_parent(), h.position, h.normal, "spark"); shake += .15
				noise = 16; if h.collider.has_method("smash"): h.collider.smash(-cam.global_basis.z)
		if t > c[0] * .78 and down("attack") and held_down < .2 and act != "heavy_hit" and stamina > 12: combo += 1; swing(["slash_r", "slash_l", "chop"][combo % 3]); return
		if t > c[0]: act = ""; swinging = false
	elif act == "kick":
		var c: Array = T.kick
		if t > c[1] - .04 and struck.is_empty():
			for m in in_front(1.75, 48):
				struck[m] = true; var dir := (m.global_position - global_position); dir.y = 0; dir = (dir.normalized() + -cam.global_basis.z * Vector3(1, 0, 1)).normalized(); m.hurt(c[2], dir, "kick", self); Sfx.at(self, "kick_thud", m.eye(), 2); Fx.hit_stop(self, 80); shake += .35; velocity -= dir * 1.0; break
			var h := ray(1.6, 1 | 4)
			if struck.is_empty() and not h.is_empty() and t < c[1] + .1:
				struck[h.collider] = true; Sfx.at(self, "kick_thud", h.position); shake += .2
				if h.collider.has_method("smash"): h.collider.smash(-cam.global_basis.z)
				elif h.collider is RigidBody3D: h.collider.apply_impulse((-cam.global_basis.z + Vector3(0, .25, 0)) * 34, h.position - h.collider.global_position); h.collider.set_meta("thrown", Time.get_ticks_msec())
		if t > c[0]: act = ""; show_part("leg", false)
	elif act == "heavy_wind":
		if not down("attack"):
			if t > .42: swing("heavy_hit")
			else: combo += 1; swing(["slash_r", "slash_l"][combo % 2])
	elif act == "recoil": if t > .35: act = ""; swinging = false
	elif act == "hurt": if t > .25: act = ""
	elif act == "throw": if t > .4: act = ""
	elif act == "drink":
		if t > .8 and t - dt <= .8: hp = minf(100, hp + 45); Sfx.ui(self, "splash_small", -14, 1.6)
		if t > 1.2: act = ""; show_part("flask", false); show_part("lantern", lantern_on)
	if last_swing > 1.3: combo = 0
	var want := down("block") and act == "" and not lift
	if want and not blocking: blocking = true; block_t = 0; anim("block_up", .04)
	elif not want and blocking: blocking = false
	block_t += dt
	if down("attack"):
		held_down += dt
		if act == "" and not blocking and held_down < .1 and not lift: act = "press"; t = 0
		if act == "press" and held_down > .22: act = "heavy_wind"; t = .22; anim("heavy_wind", .1)
	else:
		held_down = 0; if act == "press": swing("slash_r" if last_swing > 1.0 else ["slash_r", "slash_l", "chop"][combo % 3])

func hurt(n: float, dir: Vector3, kind: String, from: Node) -> String:
	if hp <= 0: return "dead"
	var facing := (-cam.global_basis.z).dot(-dir) > .25
	if blocking and facing:
		if block_t < .24 and from is Mob and kind == "hit": Sfx.ui(self, "parry_ring", 0); Fx.hit_stop(self, 110); (from as Mob).hurt(0, -dir, "parry", self); Fx.burst(get_parent(), cam.global_position - cam.global_basis.z * .7, -dir, "spark"); shake += .15; stamina = minf(100, stamina + 20); return "parried"
		if stamina > 6: stamina -= n * 1.4; Sfx.ui(self, "block_shield" if kind == "arrow" else "sword_clash", -2); Fx.burst(get_parent(), cam.global_position - cam.global_basis.z * .7, -dir, "spark"); shake += .3; anim("block_hit", .03); velocity += dir * 1.5; return "blocked"
	hp -= 0.0 if god else n; since_hurt = 0; shake += .5; pitch_kick += .05; roll += .05 * signf(cam.global_basis.x.dot(dir) + .01); velocity += dir * 2.0; Sfx.ui(self, "impact_cloth", 0); Sfx.ui(self, "blade_flesh", -6)
	if act in ["press", "heavy_wind", ""]: act = "hurt"; t = 0; anim("hurt", .04)
	if hp <= 0: frozen = true; said.emit("dead"); return "killed"
	return "hit"

func _physics_process(dt: float) -> void:
	since_hurt += dt; var iv := Vector2.ZERO
	if not frozen: iv = bot.get("move", Vector2.ZERO) if not bot.is_empty() else Input.get_vector("left", "right", "fwd", "back")
	var cr := down("crouch") or watch != null or (crouch > .5 and test_move(global_transform, Vector3(0, .6, 0))); crouch = move_toward(crouch, 1.0 if cr else 0.0, dt * 5); shape.height = lerpf(1.76, 1.15, crouch); col.position.y = shape.height / 2
	var running := down("run") and iv.y < -.3 and not cr and not blocking and stamina > 1 and act == ""; var sp := 5.2 if running else 1.5 if cr else 1.9 if blocking or act == "heavy_wind" else 3.1
	if lift: sp *= clampf(1.15 - lift.mass * .012, .5, 1)
	var w := (global_basis * Vector3(iv.x, 0, iv.y)); w.y = 0; w = w.limit_length(1) * sp; var acc := (24.0 if iv != Vector2.ZERO else 18.0) if is_on_floor() else 4.0; velocity.x = move_toward(velocity.x, w.x, acc * dt); velocity.z = move_toward(velocity.z, w.z, acc * dt)
	stamina = clampf(stamina + dt * (-9.0 if running and velocity.length() > 3 else 26.0 if act == "" and not blocking else 5.0), 0, 100); if since_hurt > 9 and hp > 0 and hp < 35: hp += dt * 1.5
	if is_on_floor():
		if down("jump") and not cr and stamina > 8: velocity.y = 4.6; stamina -= 8; Sfx.ui(self, "jump_effort", -16)
	else: velocity.y -= 13.5 * dt; fall_v = minf(fall_v, velocity.y)
	var was := is_on_floor(); var wish := Vector3(velocity.x, 0, velocity.z) * dt
	if was and iv != Vector2.ZERO and wish.length() > .001: step_up(wish)
	move_and_slide()
	if not was and is_on_floor():
		Sfx.ui(self, "land_hard" if fall_v < -7 else "land_soft", -8); pitch_kick -= clampf(-fall_v * .008, 0, .08); if fall_v < -9.5: hurt((-fall_v - 9.5) * 9, Vector3.UP, "fall", null)
		fall_v = 0
	for i in get_slide_collision_count(): var b := get_slide_collision(i).get_collider(); if b is RigidBody3D: b.apply_central_impulse(-get_slide_collision(i).get_normal() * .6)
	act_step(dt); hold(dt)
	var hs := Vector2(velocity.x, velocity.z).length(); step_d += hs * dt; noise = move_toward(noise, 1.0 if cr else 7.0 if running else 3.5 if hs > .5 else 1.0, dt * 14)
	if is_on_floor() and step_d > (2.3 if running else 1.55): step_d = 0; mat_under = ground(); Sfx.ui(self, "step_" + mat_under, -22 if cr else -11 if running else -15)
	visibility = 1.0 if lantern_on or not World.indoors(global_position) else .55; visibility *= .65 if cr else 1.0

## stairs and stones up to knee height are climbed without a jump
func step_up(wish: Vector3) -> void:
	var fwd := wish.normalized() * maxf(wish.length(), .10); if not test_move(global_transform, fwd): return
	var up := global_transform; up.origin.y += .42; if test_move(global_transform, Vector3(0, .42, 0)) or test_move(up, fwd): return
	up.origin += fwd; var c := KinematicCollision3D.new(); if test_move(up, Vector3(0, -.45, 0), c) and c.get_normal().y > .68:
		var h := .42 + c.get_travel().y; if h > .03: global_position += fwd * .5 + Vector3(0, h + .005, 0); step_smooth += h

func ground() -> String:
	var q := PhysicsRayQueryParameters3D.create(global_position + Vector3(0, .3, 0), global_position - Vector3(0, .4, 0), 1); var r := get_world_3d().direct_space_state.intersect_ray(q); if r.is_empty(): return "dirt"
	var m := str(r.collider.get_meta("mat", "rock")); return "wood" if m in ["boards", "beam"] else "dirt" if m in ["", "rock"] and not World.indoors(global_position) else "stone"

func hold(dt: float) -> void:
	if not lift: return
	if not is_instance_valid(lift): lift = null; return
	var want := cam.global_position - cam.global_basis.z * 1.15 - Vector3(0, .25, 0); lift.linear_velocity = (want - lift.global_position) * 14; lift.angular_velocity *= .85; if lift.global_position.distance_to(want) > 1.6: drop()

func _process(dt: float) -> void:
	var hs := Vector2(velocity.x, velocity.z).length() if is_on_floor() else 0.0; bob += hs * dt * 2.05; shake = move_toward(shake, 0, dt * 1.9); roll = lerpf(roll, 0, 1 - exp(-7 * dt)); pitch_kick = lerpf(pitch_kick, 0, 1 - exp(-8 * dt)); step_smooth = lerpf(step_smooth, 0, 1 - exp(-11 * dt)); arm_off = arm_off.lerp(Vector3.ZERO, 1 - exp(-9 * dt)).limit_length(.04)
	var k := minf(shake, 1.0) ** 2 * .10; var tm := Time.get_ticks_msec() * .001; var a := clampf(hs / 5, 0, 1); var dead := 1.0 if hp <= 0 else 0.0; steady.y = lerpf(steady.y, dead, dt * 2)
	cam.position = Vector3(sin(bob) * .022 * a, lerpf(EYE, .98, crouch) - step_smooth + absf(cos(bob)) * .035 * a - steady.y * 1.2, 0); cam.rotation.z = roll + sin(tm * 41) * k + sin(bob) * .003 * a + steady.y * .9; cam.h_offset = sin(tm * 57) * k * .3; cam.v_offset = cos(tm * 49) * k * .3
	hands.position = Vector3(sin(bob) * .010 * a, -absf(cos(bob)) * .010 * a, 0) + arm_off; hands.rotation.x = pitch_kick
	var fl := 1 + .05 * sin(tm * 9.1) + .04 * sin(tm * 23.7); lan.light_energy = 2.3 * fl; glow.light_energy = (.34 if lantern_on else 0.0) * fl
	if watch and is_instance_valid(watch): # talk: eyes on the other, weapon down
		var v: Vector3 = watch.eye() + Vector3(0, .02, 0) - cam.global_position; rotation.y = lerp_angle(rotation.y, atan2(-v.x, -v.z), 1 - exp(-6 * dt)); cam.rotation.x = lerpf(cam.rotation.x, atan2(v.y, Vector2(v.x, v.z).length()) - .10, 1 - exp(-6 * dt)); crouch = maxf(crouch, minf(crouch + dt * 6, .45)); hands.position.y -= .30 * minf(1, watch.get("t") * 3); return
	if act == "" and not blocking: anim("run" if hs > 4 else "walk" if hs > .6 else "idle", .2)

## the left arm hangs down, out of the picture, while it holds nothing
var empty: EmptyHand
class EmptyHand extends SkeletonModifier3D:
	var p: Player; var w := 1.0
	func _process_modification_with_delta(dt: float) -> void:
		var free_ := not p.lantern_on and not p.act in ["drink", "throw", "use", "lift"] and not p.lift; w = move_toward(w, 1.0 if free_ else 0.0, dt * 3.5); var s := get_skeleton(); var i := s.find_bone("uparm_l")
		if i >= 0 and w > 0: var g := s.get_bone_global_pose(i); g.origin += Vector3(-.04, -.30, .06) * smoothstep(0, 1, w); s.set_bone_global_pose(i, g)
