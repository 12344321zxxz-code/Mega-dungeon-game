extends "res://scripts/world.gd"
## 7.d: the improved version. Stones as geometry, slate cliff, new light, air and picture curve.
const SKY_ROT := 2.6; var look: Node3D; var SOOT := PackedVector4Array()
const KITS := {
	"stone": [["rock_boulder_dry", "rock_08"], {"damp": .9, "damp_h": .9, "dust": .7}],
	"stone_v": [["rock_boulder_dry", "rock_08"], {"damp": .7, "damp_h": .9, "dust": 0.0, "paint": 1, "paint_box": Vector4(-99, 99, 3.45, 7.55)}],
	"stone_n": [["rock_boulder_dry", "rock_08"], {"damp": .3, "damp_h": .5, "dust": .3, "paint": 4}],
	"hemp": [["dirt_floor", "dirt_floor"], {"tone_a": Vector3(.30, .245, .165), "tone_b": Vector3(.30, .245, .165), "tone_c": Vector3(.24, .20, .14), "scale_m": .3, "damp": 0.0, "dust": 0.0}],
	"carved": [["rock_boulder_dry", "rock_boulder_dry"], {"damp": .7, "damp_h": .7, "dust": .5, "bump_k": .45, "scale_m": 1.9, "paint": 2}],
	"carvedf": [["rock_boulder_dry", "rock_boulder_dry"], {"damp": .5, "dust": .2, "moss": .6, "bump_k": .5, "scale_m": 1.9, "tone_a": Vector3(.27, .285, .285)}],
	"floor": [["rock_08", "rock_boulder_dry"], {"damp": 1.0, "dust": .35, "feet": 1.0, "tone_a": Vector3(.215, .225, .23), "tone_b": Vector3(.24, .23, .215), "tone_c": Vector3(.155, .17, .185)}],
	"rubble": [["rock_08", "worn_rock_natural_01"], {"damp": .6, "damp_h": .8, "dust": .7, "moss": .45, "tone_a": Vector3(.29, .288, .275), "tone_b": Vector3(.32, .29, .245), "tone_c": Vector3(.205, .21, .21)}],
	"front": [["rock_boulder_dry", "rock_08"], {"damp": .6, "damp_h": .9, "dust": .2, "moss": .95, "scale_m": 1.9, "tone_a": Vector3(.27, .285, .285), "tone_b": Vector3(.30, .29, .265), "tone_c": Vector3(.19, .205, .215)}],
	"mortar": [["dirt_floor", "worn_mossy_plasterwall"], {"tone_a": Vector3(.205, .198, .180), "tone_b": Vector3(.205, .198, .180), "tone_c": Vector3(.205, .198, .180), "damp": .7, "dust": 0.0}],
	"lime": [["worn_mossy_plasterwall", "worn_mossy_plasterwall"], {"tone_a": Vector3(.27, .26, .235), "tone_b": Vector3(.27, .26, .235), "tone_c": Vector3(.27, .26, .235), "damp": .7, "dust": .1, "scale_m": 2.2}],
	"plaster": [["worn_mossy_plasterwall", "worn_mossy_plasterwall"], {"tone_a": Vector3(.43, .39, .315), "tone_b": Vector3(.43, .385, .30), "tone_c": Vector3(.40, .365, .30), "damp": .8, "damp_h": 1.4, "dust": .1, "scale_m": 2.6, "bump_k": .7, "paint": 3}],
	"earth": [["dirt_floor", "rocky_trail"], {"tone_a": Vector3(.135, .125, .108), "tone_b": Vector3(.135, .125, .108), "tone_c": Vector3(.135, .125, .108), "damp": 1.0, "dust": .2}],
	"wood": [["weathered_brown_planks", "weathered_brown_planks"], {"along": 1.0, "damp": .25, "damp_h": .3, "dust": .5, "scale_m": 1.5, "tone_a": Vector3(.40, .385, .37), "tone_b": Vector3(.38, .34, .30), "tone_c": Vector3(.27, .26, .255)}],
	"timber": [["rough_wood", "rough_wood"], {"along": 1.0, "damp": .3, "damp_h": .4, "dust": .8, "scale_m": 1.2, "tone_a": Vector3(.36, .34, .32), "tone_b": Vector3(.34, .31, .28), "tone_c": Vector3(.28, .265, .25)}],
	"char": [["dark_rock", "dark_rock"], {"tone_a": Vector3(.05, .045, .042), "tone_b": Vector3(.05, .045, .042), "tone_c": Vector3(.07, .065, .06), "scale_m": .3, "damp": 0.0, "dust": .3}],
	"ember": [["dark_rock", "dark_rock"], {"ember": 1.0, "damp": 0.0}],
	"iron": [["rust_coarse_01", "rusty_metal_02"], {"metal": 1.0, "damp": .2, "dust": .1, "scale_m": .5}]}
func mat_of(m: String) -> Material:
	if has_meta("s_" + m): return get_meta("s_" + m)
	var s := ShaderMaterial.new(); s.shader = load("res://shaders/stone.gdshader"); var P: Array = KITS[m][0]
	for i in 2: var n: String = P[i] if P[i] != "rough_wood" else "weathered_brown_planks"; s.set_shader_parameter("ab"[i] + "_d", tex(n, "diff")); s.set_shader_parameter("ab"[i] + "_n", tex(n, "nor"))
	s.set_shader_parameter("grime_d", tex("worn_mossy_plasterwall", "diff")); s.set_shader_parameter("noise_t", make_noise()); s.set_shader_parameter("soot", SOOT); s.set_shader_parameter("soot_n", SOOT.size())
	for k: String in KITS[m][1]: s.set_shader_parameter(k, KITS[m][1][k])
	set_meta("s_" + m, s); return s
func slate(_m := "") -> Material:
	if has_meta("slate"): return get_meta("slate")
	var s := ShaderMaterial.new(); s.shader = load("res://shaders/slate.gdshader")
	for q: Array in [["a", "dark_rock_02"], ["b", "dark_rock"], ["g", "rocky_trail"], ["m", "forrest_ground_01"]]: s.set_shader_parameter(q[0] + "_d", tex(q[1], "diff")); s.set_shader_parameter(q[0] + "_n", tex(q[1], "nor"))
	var im := Image.new(); im.load_png_from_buffer(FileAccess.get_file_as_bytes(L + "leaf.bin")); s.set_shader_parameter("leaf_mask", ImageTexture.create_from_image(im)); s.set_shader_parameter("leaf_box", Vector4(0, 8, 40, 32)); s.set_shader_parameter("l_d", load("res://assets/ph/tex/forest_leaves_02_diff.jpg") if ResourceLoader.exists("res://assets/ph/tex/forest_leaves_02_diff.jpg") else tex("brown_mud_leaves_01", "diff"))
	s.set_shader_parameter("noise_t", make_noise()); set_meta("slate", s); return s
func stones() -> void:
	var n: Node3D = (load(L + "stones.scn") as PackedScene).instantiate(); add_child(n)
	for mi: MeshInstance3D in n.get_children(): mi.material_override = mat_of(mi.get_meta("mat")); mi.layers = 1; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if mi.get_meta("mat") in ["wood", "iron", "timber"] else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
## simple hidden shapes throw the shadows of the building
func shells() -> void:
	var k := get_child_count(); meshes("built", func(_m: String) -> Material: return null)
	for i in range(k, get_child_count()): var mi: MeshInstance3D = get_child(i); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; var sm := StandardMaterial3D.new(); sm.cull_mode = BaseMaterial3D.CULL_DISABLED; mi.material_override = sm
func cliff() -> void:
	var k := get_child_count(); meshes("terrain", slate)
	for i in range(k, get_child_count()): (get_child(i) as MeshInstance3D).layers = 2 # only the sun looks at the rock for shadows
func spot(p: Vector3, to: Vector3, col: Color, e: float, ang: float, reach: float, fog: float) -> SpotLight3D:
	var l := SpotLight3D.new(); add_child(l); l.look_at_from_position(p, to, Vector3.UP if absf((to - p).normalized().y) < .95 else Vector3.RIGHT); l.light_color = col; l.light_energy = e; l.spot_angle = ang; l.spot_range = reach; l.spot_attenuation = .5; l.spot_angle_attenuation = .7; l.shadow_enabled = true; l.shadow_blur = 2.0; l.light_volumetric_fog_energy = fog; l.shadow_caster_mask = 1; l.light_projector = ragged_hole(); return l
static var hole_: Texture2D
## the light keeps the shape of the broken roof
static func ragged_hole() -> Texture2D:
	if hole_: return hole_
	var f := FastNoiseLite.new(); f.seed = 4; f.frequency = .017; f.fractal_octaves = 4; var im := Image.create_empty(256, 256, false, Image.FORMAT_RGB8)
	for i in 65536:
		var x := i % 256; var y := i / 256; var u := (x - 128) / 128.0; var v := (y - 128) / 128.0; var r := sqrt(u * u * 1.5 + v * v * .85) + f.get_noise_2d(x, y) * .55; var k := 1.0 - smoothstep(.30, .80, r); if absf(u * .8 - v * .45 + .10) < .055: k *= .25
		im.set_pixel(x, y, Color(k, k, k))
	hole_ = ImageTexture.create_from_image(im); return hole_
func omni(p: Vector3, col: Color, e: float, reach: float, att := 1.2, shadow := false, fog := .5, spec := .5) -> OmniLight3D:
	var o := OmniLight3D.new(); o.position = p; o.light_color = col; o.light_energy = e; o.omni_range = reach; o.omni_attenuation = att; o.shadow_enabled = shadow; o.shadow_caster_mask = 1; o.shadow_blur = 1.6; o.light_volumetric_fog_energy = fog; o.light_specular = spec; add_child(o); return o
func flame(p: Vector3, w: float, h: float, seed_: float, ragged: float, power: float) -> void:
	var q := QuadMesh.new(); q.size = Vector2(1, 1); q.center_offset = Vector3(0, .5, 0); var mi := MeshInstance3D.new(); mi.mesh = q; mi.scale = Vector3(w, h, 1); mi.position = p; var m := ShaderMaterial.new(); m.shader = load("res://shaders/flame.gdshader"); m.set_shader_parameter("noise_t", make_noise()); m.set_shader_parameter("seed", seed_); m.set_shader_parameter("ragged", ragged); m.set_shader_parameter("power", power); m.set_shader_parameter("drop", 1.0 if ragged < .2 else 0.0); mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.extra_cull_margin = 2; add_child(mi)
func candle(p: Vector3, h: float, seed_: float) -> void:
	var c := CylinderMesh.new(); c.top_radius = .021; c.bottom_radius = .027; c.height = h; c.radial_segments = 12; var mi := MeshInstance3D.new(); mi.mesh = c; mi.position = p + Vector3(0, h / 2, 0); var m := StandardMaterial3D.new(); m.albedo_color = Color(.78, .70, .54); m.emission_enabled = true; m.emission = Color(1, .48, .16); m.emission_energy_multiplier = .22; m.roughness = .5; mi.material_override = m; add_child(mi)
	var pool := SphereMesh.new(); pool.radius = .05; pool.height = .022; var p2 := MeshInstance3D.new(); p2.mesh = pool; p2.position = p + Vector3(.006, .004, 0); p2.material_override = m; add_child(p2); flame(p + Vector3(0, h - .006, 0), .046, .098, seed_, .10, 4.0)
func _ready() -> void:
	lights = jload(L + "lights.json"); load_gi(); RenderingServer.global_shader_parameter_set("gi_floor", Vector3(.0090, .0165, .0230)); (RenderingServer).environment_set_volumetric_fog_volume_size(112, 96)
	SOOT = PackedVector4Array([Vector4(5.5, .9, 3.0, .95), Vector4(5.5, .5, 1.05, .55)]); for q: Array in [[4.7, 1.15, 4.68], [6.42, 1.2, 6.25], [2.5, .3, 8.4], [8.5, .35, 2.45], [9.40, .3, 4.98]]: SOOT.append(Vector4(q[0], q[1], q[2], .20))
	var d := Vector3(lights.sun[0], lights.sun[1], lights.sun[2]).normalized(); var sun := DirectionalLight3D.new(); sun.name = "Sun"; sun.light_color = Color(1, .93, .82); sun.light_energy = 8.6 / PI; sun.look_at_from_position(d, Vector3.ZERO); sun.shadow_enabled = true; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS; sun.directional_shadow_max_distance = 42; sun.directional_shadow_split_1 = .28; sun.shadow_bias = .05; sun.shadow_normal_bias = 1.4; sun.shadow_blur = 1.6; sun.light_volumetric_fog_energy = 1.1; sun.shadow_caster_mask = 1 | 2; add_child(sun)
	var e := Environment.new(); e.background_mode = Environment.BG_SKY; var sk := Sky.new(); var pm := PanoramaSkyMaterial.new(); pm.panorama = load("res://assets/ph/sky/kloofendal_48d_partly_cloudy_puresky.hdr"); pm.energy_multiplier = 1.35; sk.sky_material = pm; e.sky = sk; e.sky_rotation = Vector3(0, SKY_ROT, 0); e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color.BLACK; e.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	e.tonemap_mode = Environment.TONE_MAPPER_AGX; e.tonemap_exposure = 1.1; e.ssao_enabled = true; e.ssao_radius = .8; e.ssao_intensity = 3.2; e.ssao_light_affect = .3; e.glow_enabled = true; e.glow_intensity = .5; e.glow_bloom = .02; e.glow_hdr_threshold = 1.1
	e.fog_enabled = true; e.fog_light_color = Color(.50, .60, .70); e.fog_density = .0016; e.fog_sky_affect = .08; e.volumetric_fog_enabled = true; e.volumetric_fog_density = .0060; e.volumetric_fog_albedo = Color(.85, .89, .92); e.volumetric_fog_ambient_inject = 0; e.volumetric_fog_length = 34; e.volumetric_fog_anisotropy = .25; e.volumetric_fog_gi_inject = 0; e.adjustment_enabled = true; e.adjustment_contrast = 1.10; e.adjustment_saturation = 1.04
	var we := WorldEnvironment.new(); we.environment = e; we.name = "Env"; add_child(we); cliff(); shells(); stones()
	# crypt: one fire, thrown at the king from below
	omni(Vector3(5.5, .75, 3.05), Color(1, .775, .55), 3.4, 10.5, 1.25, true, .8); flames(); omni(Vector3(4.0, 2.3, 8.3), Color(.62, .80, 1), .42, 6.5, .9, false, .1, .2)
	for q: Array in [[4.62, 1.01, 4.75, .15], [4.8, 1.01, 4.62, .10], [4.74, 1.01, 4.86, .06], [6.42, 1.01, 6.25, .13], [6.32, 1.01, 6.33, .07], [2.45, .03, 8.3, .22], [2.6, .03, 8.45, .13], [2.52, .03, 8.12, .07], [8.6, .03, 2.5, .2], [8.35, .03, 2.4, .12], [9.38, .02, 4.98, .13], [9.50, .02, 4.95, .07], [9.44, .02, 5.07, .04], [6.15, .02, 7.35, .16], [6.3, .02, 7.22, .09], [6.02, .02, 7.24, .05], [4.42, .27, 7.05, .11]]: candle(Vector3(q[0], q[1], q[2]), q[3], q[0] * 3.1 + q[2])
	for q: Array in [[4.72, 1.28, 4.74, .40], [6.38, 1.24, 6.28, .40], [2.52, .34, 8.3, .55], [8.48, .33, 2.46, .45], [9.44, .27, 5.02, .62], [6.0, .38, 7.55, .75], [3.05, .98, 2.55, .5]]: omni(Vector3(q[0], q[1], q[2]), Color(1, .77, .52), q[3], 4.0, 1.5, false, .6)
	for q: Array in [[.006, .835, .006], [-.083, .758, .139], [-.081, .756, -.154], [.08, .756, .146], [.172, .751, -.009]]: flame(Vector3(3.05, .015, 2.55) + Vector3(q[0], q[1], q[2]).rotated(Vector3.UP, deg_to_rad(30)), .040, .085, q[0] * 40, .1, 4.0)
	# room: one beam from the broken roof to the far wall; weak grey helpers at the openings
	spot(Vector3(15.85, 4.55, 2.9), Vector3(21.6, 1.35, 6.4), Color(.93, .97, 1), 15.0, 21, 12, 1.9); spot(Vector3(15.7, 4.5, 3.1), Vector3(15.9, 0, 3.6), Color(.90, .95, 1), 6.0, 36, 6, 1.0)
	for q: Array in [[Vector3(15.8, 3.6, 3.2), .85, 7.5], [Vector3(15.4, 2.5, 8.9), .45, 4.8], [Vector3(20.6, 2.5, 8.9), .45, 4.8], [Vector3(18, 1.4, 8.9), .60, 5.5]]: omni(q[0], Color(.88, .94, 1), q[1], q[2], 1.0, false, .4, .3)
	omni(Vector3(14.7, 1.7, 5.7), Color(.88, .94, 1), .75, 6.0, 1.1, true, .5, .4)
	omni(Vector3(19.55, .55, 3.95), Color(1, .58, .28), 3.0, 7.0, 1.15, true, .8); for i in 2: flame(Vector3(19.52 + .10 * i, .10, 3.93 + .06 * i), .26, .34 - .08 * i, 9 + i * 1.7, .5, 1.6)
	# outside: a brazier that somebody keeps burning
	omni(Vector3(21.3, 1.45, 13.0), Color(1, .68, .38), 2.0, 6.5, 1.3, true, .7); for i in 3: flame(Vector3(21.3 + .10 * sin(i * 2.3), .98, 13.0 + .1 * cos(i * 2.9)), .40 - .05 * i, .55 + .1 * (i % 2), 5 + i * 1.3, .42, 2.6)
	for q: Array in [[Vector3(18, .25, 5.5), Vector3(8, .9, 8), .022], [Vector3(5.5, .2, 5.5), Vector3(7, .7, 7), .030], [Vector3(11, .3, 24), Vector3(26, 1.3, 20), .026], [Vector3(26, .3, 14.2), Vector3(16, 1.6, 5), .030]]: var fv := FogVolume.new(); fv.shape = RenderingServer.FOG_VOLUME_SHAPE_BOX; fv.size = q[1]; fv.position = q[0]; var fm := FogMaterial.new(); fm.density = q[2]; fm.edge_fade = .7; fm.height_falloff = 1.3; fm.albedo = Color(.80, .86, .9); fv.material = fm; add_child(fv)
	things(); motes(); var cl := CanvasLayer.new(); var cr := ColorRect.new(); cr.set_anchors_preset(Control.PRESET_FULL_RECT); var pm2 := ShaderMaterial.new(); pm2.shader = load("res://shaders/picture.gdshader"); cr.material = pm2; cl.add_child(cr); add_child(cl); get_viewport().use_taa = true; get_viewport().msaa_3d = Viewport.MSAA_DISABLED
func flames() -> void:
	for i in 5: flame(Vector3(5.48 + .11 * sin(i * 2.1), .16 + .02 * i, 3.08 + .09 * cos(i * 2.7)), .40 - .05 * i, .60 + .12 * (i % 3), i * 1.7, .46, 2.6)
## the eye gets used to each place
func eye(c: Camera3D) -> void:
	var p := c.position; var x := 1.0
	if p.z < 9.6: x = 1.42 if p.x < 9.0 else 1.0 if p.x < 14 else 1.25
	(get_node("Env") as WorldEnvironment).environment.tonemap_exposure = x; get_node("Sun").visible = p.x > 9.0 or p.z > 9.6
func motes() -> void:
	var r := RandomNumberGenerator.new(); r.seed = 3; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; var q := QuadMesh.new(); q.size = Vector2(.007, .007); var m := StandardMaterial3D.new(); m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; m.albedo_color = Color(.9, .9, .85, .55); m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_texture = Fx.dot(); q.material = m; mm.mesh = q; mm.instance_count = 900
	for i in 900: mm.set_instance_transform(i, Transform3D(Basis(), Vector3(r.randf_range(14.2, 21.8), r.randf_range(.1, 4.4), r.randf_range(1.7, 9.3)) if i < 700 else Vector3(r.randf_range(2.2, 8.8), r.randf_range(.2, 3), r.randf_range(2.2, 8.8))))
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi)
func put(id: String, x: float, y: float, z: float, yaw := 0.0, pitch := 0.0, roll := 0.0, sc := 1.0) -> MeshInstance3D: var m := Lib.inst(id, Vector3(x, y, z), yaw, sc, pitch, roll); add_child(m); return m
func has(id: String) -> bool: return ResourceLoader.exists("res://assets/models/%s.glb" % id)
func things() -> void:
	add_child(load("res://scripts/dressing.gd").new())
	look.model("skeleton", "die_back", 9, Vector3(7.5, .02, 5.3), 160); look.model("goblin", "idle", 1.0, Vector3(19.4, .02, 7.05), -78)
	var king := put("statue", 5.5, .42, 1.28, 0, 0, 0, 1.30); var flat := Image.create_empty(4, 4, false, Image.FORMAT_RGB8); flat.fill(Color(1, .96, 0)); var ft := ImageTexture.create_from_image(flat)
	for i in king.mesh.get_surface_count(): var s: ShaderMaterial = king.mesh.surface_get_material(i); s.set_shader_parameter("gray", 1.0); s.set_shader_parameter("metal_", 0.0); s.set_shader_parameter("orm", ft); s.set_shader_parameter("rough_", 1.0); s.set_shader_parameter("dust", .8); s.set_shader_parameter("tint", Vector3(1.25, 1.27, 1.27)); s.set_shader_parameter("pol", 1.0); s.set_shader_parameter("pol_y", 2.62)
	for q: Array in [["firepit", 5.5, .01, 3.1], ["shield_a", 4.75, .27, 7.02, 8, -66, 4], ["sword", 5.95, 1.035, 5.02, 14, 90, 0], ["mace", 3.2, .06, 6.7, 40, 90, 0], ["candle_c", 3.05, .015, 2.55, 30], ["barrel", 14.75, .01, 8.7, 20], ["barrel", 15.55, .01, 8.95, 140], ["wreck_2", 16.6, .02, 8.5, 40], ["wreck_5", 16.9, .03, 7.9, 75], ["wreck_6", 17.2, .03, 8.2, 20], ["bucket", 14.6, .01, 7.7, 0], ["crate", 21.45, .01, 1.95, 96], ["crate", 21.5, .36, 2.0, 80, 0, 0, .9], ["barrel", 21.2, .39, 8.5, 0, 90, 0], ["door_r", 18.83, .0, 10.15, 80, 0, 0, .80], ["log_a", 24, .05, 22, 70], ["boulder_d", 13.1, -.15, 13.6, 30, 0, 0, 1.0], ["boulder_d", 23.4, -.2, 13.9, 200, 0, 0, 1.25]]:
		put(q[0], q[1], q[2], q[3], q[4] if q.size() > 4 else 0.0, q[5] if q.size() > 5 else 0.0, q[6] if q.size() > 6 else 0.0, q[7] if q.size() > 7 else 1.0)
	life()
	for n in get_child(get_child_count() - 1).get_parent().get_children():
		if not n.get_script() or not str(n.get_script().resource_path).ends_with("dressing.gd"): continue
		for g in n.get_children():
			var gid := str(g.get_meta("id", "")) if g is MultiMeshInstance3D else ""
			if gid.substr(0, 3) in ["pin", "fir", "bus", "fer", "wee", "net", "shr"]:
				for i in g.multimesh.mesh.get_surface_count(): var lm := g.multimesh.mesh.surface_get_material(i) as ShaderMaterial; if lm and lm.shader.resource_path.ends_with("leaf.gdshader"): lm.set_shader_parameter("tint", Vector3(.58, .60, .44))
			if gid.substr(0, 3) in ["oak", "map"]:
				for i in g.multimesh.mesh.get_surface_count(): var am := g.multimesh.mesh.surface_get_material(i) as ShaderMaterial; if am and am.shader.resource_path.ends_with("leaf.gdshader"): am.set_shader_parameter("autumn", 1.0); am.set_shader_parameter("tint", Vector3.ONE)
			if gid == "grass": (g.multimesh.mesh.surface_get_material(0) as ShaderMaterial).set_shader_parameter("calm", .35)

## 7.j: who lived here, who passed, what is left. Groups, with empty floor between them.
func life() -> void:
	for q: Array in LIFE:
		if has(q[0]): put(q[0], q[1], q[2], q[3], q[4] if q.size() > 4 else 0.0, q[5] if q.size() > 5 else 0.0, q[6] if q.size() > 6 else 0.0, q[7] if q.size() > 7 else 1.0)
	look.model("goblin_b", "idle2", 1.2, Vector3(20.55, .02, 4.75), -128)
	# the ribbons on the line
	var ln: Dictionary = jload(L + "lines.json"); var r := RandomNumberGenerator.new(); r.seed = 11; var rags := ["rag_a", "rag_d", "rag_b", "rag_c", "rag_f", "rag_a", "rag_e", "rag_d"]
	if not has("rag_a"): return
	for q: Array in ln.rag:
		var a := Vector3(q[0][0], q[0][1], q[0][2]); var b := Vector3(q[1][0], q[1][1], q[1][2]); var t := .06; var i := 0
		while t < .95:
			var p := a.lerp(b, t); p.y -= float(q[2]) * 4 * t * (1 - t); put(rags[i % rags.size()], p.x, p.y, p.z, r.randf_range(-40, 40) + 45, 0, 0, r.randf_range(.75, 1.2)); t += r.randf_range(.035, .11); i += 1
	for i in 9: var an := -.6 + i * .42; put(rags[(i * 3 + 1) % rags.size()], 16.16 + .56 * cos(an), 2.62 + .05 * (i % 2), 12.0 + .51 * sin(an), 90 - rad_to_deg(an), 0, 0, r.randf_range(.8, 1.25))
const LIFE := [
	# goblins: five beds around the fire, food on a rope, their cloth on the wall, a stolen cloak against the wind
	["bed_a", 21.15, .01, 4.75, 84], ["bed_b", 20.6, .01, 2.35, 12], ["bed_c", 18.35, .01, 2.35, -20], ["bed_a", 18.0, .01, 5.0, 60], ["banner_gob", 19.75, 3.25, 1.66], ["haunch", 19.6, 2.76, 5.75, 30], ["curtain_blue", 20.6, 3.62, 9.40, 180],
	["furniture_stack", 21.2, .01, 6.0, 90], ["basket", 21.55, .01, 3.75, 30], ["brass_b", 19.95, .02, 3.45, 50], ["bowl", 20.15, .02, 4.45, 0], ["bones_b", 18.95, .02, 4.85, 20], ["skull", 21.45, .74, 1.95, 200], ["jug_a", 17.75, .02, 2.0, 0], ["sack_b", 21.55, .01, 7.45, -70], ["arrows", 16.9, .02, 6.2, 20],
	# tomb: the pall, and what people brought
	["pall_red", 5.5, .035, 5.5], ["pot_a", 2.55, .02, 6.35, 30], ["vase_a", 2.42, .02, 5.85, 0], ["jug_a", 2.75, .06, 5.95, 80, 90], ["pot_a", 8.45, .02, 8.35, 100, 0, 0, 1.15], ["vase_a", 8.55, .02, 7.85, 0, 0, 0, .9], ["goblet", 5.1, .44, 2.05, 0], ["bowl", 5.85, .44, 1.98, 0], ["brass_a", 4.75, .02, 2.55, 0], ["fl_dry", 5.45, .44, 2.0, 0],
	# corridor
	["torch_dead", 11.4, .03, 5.0, 70], ["spikes", 12.7, .02, 6.35, 0],
	# outside
	["drift_a", 14.4, -.02, 13.4, 15], ["drift_b", 22.3, -.02, 12.75, 170], ["drift_c", 17.05, .02, 12.45, 80], ["leaves_flat", 18.6, .0, 13.6, 0], ["leaves_flat", 18.3, .02, 10.2, 90], ["leaves_flat", 11.5, 0, 20.0, 40], ["drift_b", 9.8, -.05, 20.2, 60], ["fl_yellow", 15.6, 0, 19.5], ["fl_yellow", 15.1, 0, 19.0, 60], ["fl_blue", 21.8, 0, 19.8], ["fl_blue", 22.3, 0, 20.1, 80], ["fl_red", 14.8, 0, 22.2], ["fl_blue2", 22.0, 0, 20.6, 10]]
