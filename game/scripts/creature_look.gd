class_name CreatureLook
## Loads a creature model and gives it the world's light. Eyes and flames keep their own glow.
static func load_model(id: String) -> Node3D:
	var n: Node3D = (load("res://assets/creatures/" + id + ".glb") as PackedScene).instantiate()
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var src := mi.mesh.surface_get_material(i) as BaseMaterial3D
			if not src: continue
			var s := ShaderMaterial.new(); var cut := src.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED
			s.shader = load("res://shaders/creature_cut.gdshader" if cut else "res://shaders/creature.gdshader"); s.set_shader_parameter("tex", src.albedo_texture); s.set_shader_parameter("tint", src.albedo_color)
			if src.normal_texture: s.set_shader_parameter("nrm", src.normal_texture)
			if src.roughness_texture: s.set_shader_parameter("orm", src.roughness_texture)
			s.set_shader_parameter("rough", src.roughness); s.set_shader_parameter("metal", src.metallic)
			if src.emission_enabled: s.set_shader_parameter("emi", src.emission_texture); s.set_shader_parameter("emi_k", 1.5)
			mi.set_surface_override_material(i, s)
	for ap: AnimationPlayer in n.find_children("*", "AnimationPlayer", true, false): ap.deterministic = true
	return n
