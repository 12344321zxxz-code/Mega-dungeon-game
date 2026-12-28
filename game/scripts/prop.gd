extends RigidBody3D
class_name Prop
## Things that can be lifted, thrown, kicked and broken.
var id := "bucket"; var mat := "wood"; var tough := 0.0; var last := 0
static func make(parent: Node, id_: String, pos: Vector3, yaw: float, kg: float, mat_: String, breaks_at := 0.0, sc := 1.0) -> Prop:
	var p := Prop.new(); p.id = id_; p.mat = mat_; p.mass = kg; p.tough = breaks_at; var m := Lib.mesh(id_); var mi := MeshInstance3D.new(); mi.mesh = m; mi.scale = Vector3.ONE * sc; p.add_child(mi); var cs := CollisionShape3D.new(); cs.shape = m.create_convex_shape(true, true); cs.scale = Vector3.ONE * sc; p.add_child(cs)
	p.collision_layer = 4; p.collision_mask = 1 | 2 | 4 | 8; p.contact_monitor = true; p.max_contacts_reported = 3; p.position = pos; p.rotation_degrees.y = yaw; p.continuous_cd = true; parent.add_child(p); p.body_entered.connect(p.bump); p.sleeping = true; return p
func bump(b: Node) -> void:
	var now := Time.get_ticks_msec(); var sp := linear_velocity.length(); if sp < 1.0 or now - last < 120: return
	last = now; Sfx.at(get_parent(), "impact_" + mat, global_position, clampf(sp * 1.5 - 14, -16, 2))
	if has_meta("thrown") and now - int(get_meta("thrown")) < 2500 and sp > 3.5:
		if b is Mob: remove_meta("thrown"); (b as Mob).hurt(clampf(sp * mass * .28, 3, 26), linear_velocity.normalized(), "heavy" if mass > 6 else "throw", null); Fx.hit_stop(self, 60)
		if tough > 0 and sp > tough: smash(linear_velocity.normalized())
func smash(_dir: Vector3) -> void:
	if tough <= 0: return
	Sfx.at(get_parent(), "break_" + mat, global_position, 2); Fx.burst(get_parent(), global_position, Vector3.UP, "dust"); queue_free()
