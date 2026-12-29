class_name Lib
## Loads models once and gives them our materials.
static var cache := {}
static var LEAF := ["leaf", "grass", "weed", "nettle", "shrub", "fern"]
static var ROCK := ["rock_", "stone_", "cliff_", "boulder_"]

static func leaf_mat(src: StandardMaterial3D, id: String) -> Material:
	var s := ShaderMaterial.new(); s.shader = load("res://shaders/leaf.gdshader"); s.set_shader_parameter("tex", src.albedo_texture); var still := src.resource_name.begins_with("still"); var cards := still or src.resource_name.begins_with("leaf")
	s.set_shader_parameter("cards", cards); s.set_shader_parameter("sway", 0.0 if still else 1.0 if cards else .5)
	var t := {"oak_a": Vector3(.80, .84, .50), "maple_a": Vector3(.95, .86, .55), "fir_a": Vector3(.8, .95, .8), "fir_b": Vector3(.8, .95, .8), "pine_a": Vector3(.95, 1, .8), "pine_b": Vector3(.95, 1, .8)}
	if id.begins_with("maple") or id.begins_with("oak"): s.set_shader_parameter("autumn", 1.0 if id.begins_with("maple") else .8); s.set_shader_parameter("tint", Vector3.ONE); return s
	s.set_shader_parameter("tint", t.get(id.trim_suffix("_far"), Vector3.ONE if still else Vector3(.85, .85, .7))); return s

static func prop_mat(src: BaseMaterial3D, id: String, mesh_has_tan := true) -> ShaderMaterial:
	var s := ShaderMaterial.new(); s.shader = load("res://shaders/prop.gdshader"); s.set_shader_parameter("tex", src.albedo_texture); s.set_shader_parameter("noise_t", World.make_noise())
	if src.normal_texture and mesh_has_tan: s.set_shader_parameter("nrm", src.normal_texture)
	if src.roughness_texture: s.set_shader_parameter("orm", src.roughness_texture)
	elif src.metallic_texture: s.set_shader_parameter("orm", src.metallic_texture)
	if src.resource_name in ["litter", "straw", "rushes", "meat", "stew"]: s.set_shader_parameter("dust", 0.0)
	s.set_shader_parameter("metal_", 1.0 if src.metallic_texture else 0.0); if src.emission_enabled: s.set_shader_parameter("emi", src.emission_texture); s.set_shader_parameter("emi_k", 1.0)
	for r: String in ROCK:
		if id.begins_with(r): s.set_shader_parameter("gray", .75); s.set_shader_parameter("tint", Vector3(1.28, 1.20, 1.04) if not id.begins_with("rock_") else Vector3(1.35, 1.27, 1.1)); s.set_shader_parameter("moss", .55); s.set_shader_parameter("metal_", 0.0)
	return s

## cloth and hide (material names cloth_linen, cloth_wool, cloth_hide): two sides, torn edges, weave
static func cloth_mat(src: BaseMaterial3D) -> ShaderMaterial:
	var s := ShaderMaterial.new(); s.shader = load("res://shaders/prop2.gdshader"); s.set_shader_parameter("tex", src.albedo_texture); s.set_shader_parameter("noise_t", World.make_noise()); s.set_shader_parameter("nrm", src.normal_texture); s.set_shader_parameter("orm", src.roughness_texture)
	var w := {"cloth_linen": [1.0, .27], "cloth_wool": [1.15, .42], "cloth_sack": [1.0, .40]}.get(src.resource_name, [0.0, .27]) as Array; s.set_shader_parameter("weave", w[0]); s.set_shader_parameter("weave_m", w[1]); s.set_shader_parameter("weave_t", load("res://assets/models/cloth_weave%s.jpg" % ("_b" if src.resource_name == "cloth_sack" else "")))
	return s

static func mesh(id: String) -> Mesh:
	if cache.has(id): return cache[id]
	var p := "res://assets/models/" + id + ".glb"
	if not ResourceLoader.exists(p): push_error("no model " + id); return null
	var n: Node = (load(p) as PackedScene).instantiate(); var mi: MeshInstance3D = n if n is MeshInstance3D else n.find_children("*", "MeshInstance3D", true, false)[0]
	var m: Mesh = mi.mesh.duplicate()
	for i in m.get_surface_count():
		var src := m.surface_get_material(i) as StandardMaterial3D; var leafy := src.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED
		if src.resource_name.begins_with("cloth"): m.surface_set_material(i, cloth_mat(src)); continue
		m.surface_set_material(i, leaf_mat(src, id) if leafy else prop_mat(src, id, m.surface_get_format(i) & Mesh.ARRAY_FORMAT_TANGENT != 0))
	n.free(); cache[id] = m; return m

static func inst(id: String, pos: Vector3, yaw := 0.0, scale := 1.0, pitch := 0.0, roll := 0.0) -> MeshInstance3D:
	var mi := MeshInstance3D.new(); mi.mesh = mesh(id); mi.position = pos; mi.rotation_degrees = Vector3(pitch, yaw, roll); mi.scale = Vector3.ONE * scale; mi.name = id; return mi

## the player's lantern: one flame, soft and long fall-off, hardly any glow in the air
static func lantern() -> OmniLight3D:
	var l := OmniLight3D.new(); l.light_color = Color(1, .845, .66); l.light_energy = 2.3; l.omni_range = 19; l.omni_attenuation = 1.15; l.light_size = .04; l.light_volumetric_fog_energy = .12; l.shadow_enabled = true; l.shadow_bias = .03; l.shadow_caster_mask = 1 | 4; l.light_cull_mask = 0xFFFFF ^ 8; l.name = "Lantern"; return l
