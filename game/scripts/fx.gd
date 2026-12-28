class_name Fx
## Short effects: hit stop, sparks, blood, dust. Everything counts in real time, so hit stop cannot get stuck.
static var stop_until := 0
static var no_stop := false # automatic tests run faster than real time
static func hit_stop(node: Node, ms: int) -> void:
	if no_stop: return
	var end := Time.get_ticks_msec() + ms; if end <= stop_until: return
	stop_until = end; Engine.time_scale = .04
	node.get_tree().create_timer(ms / 1000.0, true, false, true).timeout.connect(func() -> void: if Time.get_ticks_msec() >= stop_until - 4: Engine.time_scale = 1.0)

static func burst(parent: Node, pos: Vector3, dir: Vector3, kind: String) -> void:
	var p := CPUParticles3D.new(); var m := StandardMaterial3D.new(); var q := QuadMesh.new(); p.one_shot = true; p.explosiveness = .95; p.direction = dir; p.emitting = true; m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.vertex_color_use_as_albedo = true; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_texture = dot()
	match kind:
		"spark": p.amount = 22; p.lifetime = .35; p.spread = 45; p.initial_velocity_min = 2; p.initial_velocity_max = 6; q.size = Vector2(.018, .018); p.color = Color(1, .75, .35); m.albedo_color = Color(4, 3, 2)
		"blood": p.amount = 26; p.lifetime = .55; p.spread = 32; p.initial_velocity_min = 1; p.initial_velocity_max = 4; q.size = Vector2(.035, .035); p.color = Color(.16, .008, .005)
		"bone": p.amount = 18; p.lifetime = .6; p.spread = 50; p.initial_velocity_min = 1; p.initial_velocity_max = 4; q.size = Vector2(.03, .03); p.color = Color(.38, .34, .26)
		_: p.amount = 16; p.lifetime = .9; p.spread = 70; p.initial_velocity_min = .3; p.initial_velocity_max = 1.3; p.gravity = Vector3(0, .1, 0); q.size = Vector2(.35, .35); p.color = Color(.22, .2, .17, .22)
	q.material = m; p.mesh = q; parent.add_child(p); p.global_position = pos; p.finished.connect(p.queue_free)

static var dot_: Texture2D
static func dot() -> Texture2D:
	if not dot_:
		var g := GradientTexture2D.new(); g.width = 32; g.height = 32; g.fill = GradientTexture2D.FILL_RADIAL; g.fill_from = Vector2(.5, .5); g.fill_to = Vector2(.5, 0); g.gradient = Gradient.new(); g.gradient.colors = [Color.WHITE, Color(1, 1, 1, 0)]; dot_ = g
	return dot_
