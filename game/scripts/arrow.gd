extends Node3D
class_name Arrow
var vel: Vector3; var dmg := 8.0; var by: Node; var life := 0.0; var stuck := false
static func shoot(parent: Node, from: Vector3, to: Vector3, dmg_: float, by_: Node) -> void:
	var a := Arrow.new(); a.dmg = dmg_; a.by = by_; var m := MeshInstance3D.new(); var c := CylinderMesh.new(); c.top_radius = .006; c.bottom_radius = .006; c.height = .62; var mt := StandardMaterial3D.new(); mt.albedo_color = Color(.3, .23, .15); c.material = mt; m.mesh = c; m.rotation.x = PI / 2; a.add_child(m); parent.add_child(a); a.global_position = from
	var tt := from.distance_to(to) / 19.0; a.vel = (to + Vector3(randf_range(-.42, .42), randf_range(-.2, .25), randf_range(-.42, .42)) - from) / tt + Vector3(0, 4.9 * tt, 0); Sfx.at(parent, "blade_swing", from, -4, 1.6)
func _physics_process(dt: float) -> void:
	life += dt; if life > 14: queue_free()
	if stuck: return
	vel.y -= 9.8 * dt; var to := global_position + vel * dt; var q := PhysicsRayQueryParameters3D.create(global_position, to, 1 | 4 | 8); var r := get_world_3d().direct_space_state.intersect_ray(q); look_at(to + vel * .01 + Vector3(.0001, 0, 0))
	if r.is_empty(): global_position = to; return
	global_position = r.position; stuck = true; Sfx.at(get_parent(), "arrow_hit", global_position, -2)
	if r.collider.has_method("hurt"): r.collider.hurt(dmg, vel.normalized(), "arrow", by); queue_free()
