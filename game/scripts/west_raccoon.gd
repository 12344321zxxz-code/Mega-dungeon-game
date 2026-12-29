extends StaticBody3D
## W11: a sick raccoon that came here to die. Lies on its side, breathes badly, bites whoever bends down. Sword, kick or a thrown thing end it (smash).
var zone: Zone; var body: Node3D; var home := Vector3.ZERO; var t := 0.0; var wait := 0.0; var gone := false; var spot := {}
static func make(z: Zone, p: Vector3, yaw: float) -> StaticBody3D:
	var r: StaticBody3D = (load("res://scripts/west_raccoon.gd") as GDScript).new(); r.zone = z; r.home = p; r.position = p; r.rotation_degrees.y = yaw; z.add_child(r); return r
func _ready() -> void:
	collision_layer = 4; collision_mask = 0; var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(.26, .22, .55); c.shape = s; c.position.y = .11; add_child(c)
	body = Node3D.new(); add_child(body); var m := Lib.inst("rat", Vector3(0, .10, .04), 0, 4.4, 0, 76); body.add_child(m); zone.shade(m, Vector3(1.05, 1.0, .95), .82, .1)
	var dark := StandardMaterial3D.new(); dark.albedo_color = Color(.035, .032, .03); dark.roughness = 1; var pale := StandardMaterial3D.new(); pale.albedo_color = Color(.24, .22, .19); pale.roughness = 1
	for i in 9: # the ringed tail
		var q := SphereMesh.new(); q.radius = .034 - absf(i - 3.5) * .0035; q.height = .062; q.radial_segments = 10; q.rings = 5; var n := MeshInstance3D.new(); n.mesh = q; n.material_override = dark if i % 2 == 0 else pale; n.position = Vector3(-.02 - .008 * i * i * .25, .035, -.27 - i * .036); body.add_child(n)
	spot = zone.read(home.x, home.y + .2, home.z, "A raccoon. Froth in the fur, eyes that follow nothing. It crept in here to be alone.", "Look: E", 2.4)
func _process(dt: float) -> void:
	if gone: return
	t += dt; wait -= dt; var br := sin(t * 5.2) * .5 + .5; body.scale = Vector3(1 + br * .03, 1 + br * .07, 1); body.rotation.z = .06 * sin(t * 31) * maxf(0, sin(t * .7) - .86) * 6
	if zone.player and wait < 0 and zone.player.hp > 0 and zone.player.global_position.distance_to(home) < 1.35:
		wait = 3.4; var v := zone.player.global_position - home; v.y = 0; Sfx.at(self, "wolf_hurt", home, -7, 1.9); rotation.y = atan2(v.x, v.z)
		var tw := create_tween(); tw.tween_property(self, "position", home + v.normalized() * .55 + Vector3(0, .10, 0), .16); tw.tween_callback(bite); tw.tween_property(self, "position", home, .9)
func bite() -> void:
	if gone or zone.player.global_position.distance_to(position) > 1.4: return
	if zone.player.hurt(4, (zone.player.global_position - home).normalized(), "hit", null) == "hit" and not zone.main.flags.has("rabid_bite"): zone.main.flags["rabid_bite"] = true; zone.say("It bit you. Small teeth. The place is hot already.", 5)
func smash(dir: Vector3) -> void:
	if gone: return
	gone = true; Sfx.at(self, "impact_cloth", home, -2); Sfx.at(self, "wolf_hurt", home, -12, 2.1); Fx.burst(zone, global_position + Vector3(0, .12, 0), dir, "blood"); body.scale = Vector3(1, .92, 1); body.rotation.z = 0; spot.text = "Still now. Nobody else would have done it."
