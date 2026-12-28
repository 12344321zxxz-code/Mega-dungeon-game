extends Node3D
class_name World
## Puts the canyon together from the generated files: rock, buildings, baked light, sun, fires.
static var L := "res://assets/level/"
const T := "res://assets/ph/tex/"
var lights: Dictionary
var gi: Dictionary
static var noise_tex: Texture2D

func tex(n: String, k: String) -> Texture2D:
	for e in [".jpg", ".png"]:
		var p: String = T + n + "_" + k + e
		if ResourceLoader.exists(p): return load(p)
	push_error("texture missing: " + n + "_" + k); return null

static func make_noise() -> Texture2D:
	if noise_tex: return noise_tex
	var ch: Array[Image] = []
	for i in 3:
		var f := FastNoiseLite.new(); f.seed = 5 + i; f.frequency = 0.012; f.fractal_octaves = 5
		ch.append(f.get_seamless_image(512, 512))
	var im := Image.create_empty(512, 512, false, Image.FORMAT_RGB8)
	var a := ch[0].get_data(); var b := ch[1].get_data(); var c := ch[2].get_data(); var o := PackedByteArray(); o.resize(512 * 512 * 3)
	for i in 512 * 512: o[i * 3] = a[i]; o[i * 3 + 1] = b[i]; o[i * 3 + 2] = c[i]
	im.set_data(512, 512, false, Image.FORMAT_RGB8, o); im.generate_mipmaps()
	noise_tex = ImageTexture.create_from_image(im); return noise_tex

static func jload(p: String) -> Variant: return JSON.parse_string(FileAccess.get_file_as_string(p))

func load_gi() -> void:
	gi = jload(L + "gi.json"); var n: Array = gi.n; var w := int(n[0]); var h := int(n[1]); var d := int(n[2])
	for q: Array in [["gi_a.bin", Image.FORMAT_RGBAH, 8, "gi_col"], ["gi_b.bin", Image.FORMAT_RGBA8, 4, "gi_dir"]]:
		var raw := FileAccess.get_file_as_bytes(L + q[0]); var s: int = w * h * int(q[2]); var im: Array[Image] = []
		for z in d: im.append(Image.create_from_data(w, h, false, q[1], raw.slice(z * s, (z + 1) * s)))
		var t := ImageTexture3D.new(); t.create(q[1], w, h, d, false, im); RenderingServer.global_shader_parameter_set(q[3], t); set_meta(q[3], t)
	RenderingServer.global_shader_parameter_set("gi_lo", Vector3(gi.lo[0], gi.lo[1], gi.lo[2])); RenderingServer.global_shader_parameter_set("gi_size", Vector3(gi.size[0], gi.size[1], gi.size[2])); RenderingServer.global_shader_parameter_set("gi_gain", gi.gain)
	var m := Image.load_from_file(L + "ground_mask.png") if not ResourceLoader.exists(L + "ground_mask.png") else (load(L + "ground_mask.png") as Texture2D).get_image()
	var mt := ImageTexture.create_from_image(m); RenderingServer.global_shader_parameter_set("ground_mask", mt); set_meta("gm", mt)

func meshes(file: String, mats: Callable, near := 0.0, far_ := 0.0, solid := true) -> void:
	var meta: Array = jload(L + file + ".json"); var raw := FileAccess.get_file_as_bytes(L + file + ".bin")
	var other := {} # near and far version must measure their distance from the same box, or there is a gap where neither is drawn
	if near + far_ > 0:
		for m: Dictionary in jload(L + ("terrain_far" if near > 0 else "terrain") + ".json"): other[[m.cx, m.cz, m.lv]] = AABB(Vector3(m.lo[0], m.lo[1], m.lo[2]), Vector3(m.hi[0] - m.lo[0], m.hi[1] - m.lo[1], m.hi[2] - m.lo[2]))
	for m: Dictionary in meta:
		var o := int(m.o); var nv := int(m.nv); var ni := int(m.ni); var a := []; a.resize(Mesh.ARRAY_MAX)
		var v := raw.slice(o, o + nv * 12).to_vector3_array(); o += nv * 12
		a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = raw.slice(o, o + nv * 12).to_vector3_array(); o += nv * 12
		var ix := raw.slice(o, o + ni * 4).to_int32_array(); var fl := PackedInt32Array(); fl.resize(ni)
		for i in range(0, ni, 3): fl[i] = ix[i]; fl[i + 1] = ix[i + 2]; fl[i + 2] = ix[i + 1]
		a[Mesh.ARRAY_INDEX] = fl
		var im := ImporterMesh.new(); im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a); 
		if ni > 6000 and OS.has_environment("LODS"): im.generate_lods(25, 60, [])
		var mi := MeshInstance3D.new(); mi.mesh = im.get_mesh(); mi.material_override = mats.call(m.get("mat", "")); mi.name = file + "_" + str(m.get("mat", "")) + str(get_child_count()); add_child(mi)
		if near + far_ > 0 and other.has([m.cx, m.cz, m.lv]):
			mi.custom_aabb = im.get_mesh().get_aabb().merge(other[[m.cx, m.cz, m.lv]]); mi.visibility_range_end = near; mi.visibility_range_begin = far_
		if near > 0.0: mi.layers = 4 # shadows for lantern and fires only
		if far_ > 0.0: # the coarse rock throws the sun's shadows for both versions
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var sm := MeshInstance3D.new(); sm.mesh = mi.mesh; sm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; sm.layers = 2; sm.name = "rockshadow" + str(get_child_count()); add_child(sm)
		if not solid: continue
		var f := PackedVector3Array(); f.resize(ni)
		for i in ni: f[i] = v[fl[i]]
		var sh := ConcavePolygonShape3D.new(); sh.set_faces(f); var sb := StaticBody3D.new(); var cs := CollisionShape3D.new(); cs.shape = sh; sb.add_child(cs); sb.set_meta("mat", m.get("mat", "rock")); mi.add_child(sb)

func blockers() -> void:
	## simple shapes inside rock and walls: what lies behind them is not drawn
	var v := PackedVector3Array(); var ix := PackedInt32Array(); var raw := FileAccess.get_file_as_bytes(L + "blocker.bin")
	for m: Dictionary in jload(L + "blocker.json"):
		var o := int(m.o); var nv := int(m.nv); var b0 := v.size(); v.append_array(raw.slice(o, o + nv * 12).to_vector3_array()); o += nv * 24
		for i in raw.slice(o, o + int(m.ni) * 4).to_int32_array(): ix.append(i + b0)
	raw = FileAccess.get_file_as_bytes(L + "blocker_built.bin"); var h := raw.slice(0, 8).to_int32_array(); var k := v.size(); v.append_array(raw.slice(8, 8 + h[0] * 12).to_vector3_array())
	for i in raw.slice(8 + h[0] * 12, 8 + h[0] * 12 + h[1] * 4).to_int32_array(): ix.append(i + k)
	var oc := ArrayOccluder3D.new(); oc.set_arrays(v, ix); var n := OccluderInstance3D.new(); n.occluder = oc; n.name = "Blockers"; add_child(n)

func rock_mat(_m := "") -> Material:
	if has_meta("rock"): return get_meta("rock")
	var s := ShaderMaterial.new(); s.shader = load("res://shaders/rock.gdshader")
	for q: Array in [["rock", "rock_face_03"], ["lime", "marble_cliff_04"], ["grass", "leafy_grass"], ["dirt", "rocky_trail"]]:
		s.set_shader_parameter(q[0] + "_d", tex(q[1], "diff")); s.set_shader_parameter(q[0] + "_n", tex(q[1], "nor"))
	s.set_shader_parameter("noise_t", make_noise()); set_meta("rock", s); return s

const KIT := { # wall scan, metres; floor scan, metres; tints; grime, moss, bump
	"gate": ["castle_wall_slates", 3.0, "rock_tile_floor", 3.2, Color(.86, .82, .74), Color(.62, .58, .50), .7, .8],
	"ruin": ["castle_wall_varriation", 3.0, "castle_wall_varriation", 3.0, Color(.86, .83, .75), Color(.8, .78, .7), .8, .6],
	"shrine": ["large_sandstone_blocks_01", 2.7, "rock_tile_floor", 3.0, Color(.84, .86, .86), Color(.80, .79, .75), .8, .38],
	"mosaic": ["cobblestone_floor_08", 1.2, "cobblestone_floor_08", 1.1, Color(.8, .78, .7), Color(.95, .85, .72), .5, 1.2],
	"prison": ["medieval_blocks_03", 3.6, "monastery_stone_floor", 3.4, Color(1.0, .95, .86), Color(.85, .8, .74), .8, .35],
	"cut": ["worn_rock_natural_01", 3.1, "quarry_wall_02", 2.6, Color(.66, .63, .57), Color(.9, .87, .8), .9, .3],
	"dress": ["worn_rock_natural_01", 1.7, "worn_rock_natural_01", 1.7, Color(.70, .69, .65), Color(.74, .72, .67), .8, .55],
	"base": ["rough_block_wall", 2.8, "dirt_floor", 2.6, Color(.66, .62, .55), Color(.46, .43, .38), .9, .2],
	"black": ["quarry_wall_02", 2.3, "quarry_wall_02", 2.3, Color(.42, .43, .47), Color(.42, .43, .47), .4, 0.0],
	"boards": ["weathered_brown_planks", 1.6, "old_wood_floor", 1.7, Color(.5, .45, .4), Color(.62, .55, .48), .7, .1],
	"beam": ["weathered_brown_planks", 1.5, "weathered_brown_planks", 1.5, Color(.36, .30, .25), Color(.36, .30, .25), .6, 0.0]}

func kit_mat(m: String) -> Material:
	if has_meta("k_" + m): return get_meta("k_" + m)
	var k: Array = KIT[m]; var s := ShaderMaterial.new(); s.shader = load("res://shaders/built.gdshader")
	for i in 2:
		var p: String = ["wall", "floor"][i]
		for q in [["_d", "diff"], ["_n", "nor"], ["_a", "arm"]]: s.set_shader_parameter(p + q[0], tex(k[i * 2], q[1]))
		s.set_shader_parameter(p + "_m", k[i * 2 + 1]); var c: Color = k[4 + i]; s.set_shader_parameter(p + "_tint", Vector3(c.r, c.g, c.b))
	s.set_shader_parameter("grime", k[6]); s.set_shader_parameter("moss", k[7]); s.set_shader_parameter("noise_t", make_noise()); s.set_shader_parameter("dirt_d", tex("dirt_floor", "diff"))
	s.set_shader_parameter("bump", 1.25); s.set_shader_parameter("gray", {"dress": .8, "shrine": .6}.get(m, 0.0)); s.set_shader_parameter("top_as_wall", 1.0 if m == "gate" else 0.0); s.set_shader_parameter("floor_dirt", 0.0 if m in ["boards", "beam", "black"] else .75); s.set_shader_parameter("gloss", .5 if m == "prison" else 0.0)
	set_meta("k_" + m, s); return s

## rooms with a roof: the sun's shadows need to reach only a few metres there
const INSIDE := [AABB(Vector3(156.5, -1, 25.5), Vector3(13, 9, 16.4)), AABB(Vector3(156.5, -1, 51.1), Vector3(13, 9, 16.4)), AABB(Vector3(0, -9, 0), Vector3(25.5, 12, 60)), AABB(Vector3(122, -2, 0), Vector3(40, 8, 16.5)), AABB(Vector3(122, -2, 79.2), Vector3(40, 8, 14))]
static func indoors(p: Vector3) -> bool:
	for b: AABB in INSIDE: if b.has_point(p): return true
	return false
func adapt(p: Vector3) -> void:
	var inside := indoors(p)
	var sun: DirectionalLight3D = get_node("Sun"); var want := 34.0 if inside else 110.0
	if sun.directional_shadow_max_distance != want:
		sun.directional_shadow_max_distance = want; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if inside else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS

func environment() -> void:
	var d := Vector3(lights.sun[0], lights.sun[1], lights.sun[2]).normalized(); var sun := DirectionalLight3D.new(); sun.name = "Sun"
	var c := Color(lights.sun_color[0], lights.sun_color[1], lights.sun_color[2]); sun.light_color = c; sun.light_energy = lights.sun_energy / PI * 1.0; sun.look_at_from_position(d, Vector3.ZERO); sun.shadow_enabled = true; sun.shadow_caster_mask = 1 | 2
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; sun.directional_shadow_max_distance = 110; sun.directional_shadow_split_1 = .06; sun.directional_shadow_split_2 = .18; sun.directional_shadow_split_3 = .45; sun.shadow_bias = .04; sun.shadow_normal_bias = 1.2; sun.light_angular_distance = .5; sun.light_volumetric_fog_energy = 1.3; add_child(sun)
	var e := Environment.new(); e.background_mode = Environment.BG_SKY; var sk := Sky.new(); var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/sky.gdshader"); sm.set_shader_parameter("noise_t", make_noise()); sk.sky_material = sm; sk.radiance_size = Sky.RADIANCE_SIZE_64; e.sky = sk
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color.BLACK; e.ambient_light_energy = 0; e.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	e.tonemap_mode = Environment.TONE_MAPPER_AGX; e.tonemap_exposure = 1.0; e.ssao_enabled = true; e.ssao_radius = 1.4; e.ssao_intensity = 2.6; e.ssao_light_affect = .15
	e.glow_enabled = true; e.glow_intensity = .5; e.glow_bloom = .03; e.glow_hdr_threshold = 1.2
	e.fog_enabled = true; e.fog_light_color = Color(.62, .68, .74); e.fog_density = .0016; e.fog_sky_affect = .0; e.fog_aerial_perspective = .0; e.fog_sun_scatter = .15
	e.volumetric_fog_enabled = true; e.volumetric_fog_density = .0035; e.volumetric_fog_albedo = Color(.9, .9, .9); e.volumetric_fog_ambient_inject = 0; e.volumetric_fog_length = 90; e.volumetric_fog_anisotropy = .55; e.volumetric_fog_gi_inject = 0
	e.adjustment_enabled = true; e.adjustment_contrast = 1.06; e.adjustment_saturation = 1.02
	var we := WorldEnvironment.new(); we.environment = e; we.name = "Env"; add_child(we)

func _ready() -> void:
	var t := Time.get_ticks_msec(); var say := func(q: String) -> void: if OS.has_environment("TIMES"): printerr(q, " ", Time.get_ticks_msec() - t)
	lights = jload("res://data/lights.json" if not FileAccess.file_exists(L + "lights.json") else L + "lights.json"); load_gi(); say.call("gi"); environment(); say.call("env")
	if FileAccess.file_exists(L + "terrain_far.json"): meshes("terrain", rock_mat, 42.0); meshes("terrain_far", rock_mat, 0.0, 42.0, false); blockers()
	else: meshes("terrain", rock_mat)
	say.call("terrain"); meshes("built", kit_mat); say.call("built")
	for f: Dictionary in lights.fires:
		var o := OmniLight3D.new(); o.position = Vector3(f.p[0], f.p[1], f.p[2]); o.light_color = Color(f.c[0], f.c[1], f.c[2]); o.light_energy = float(f.e) / PI * 1.3; o.omni_range = f.r; o.omni_attenuation = 1.4; o.shadow_enabled = true; o.shadow_caster_mask = 1 | 4; o.name = "fire_" + str(f.id); o.distance_fade_enabled = true; o.distance_fade_begin = 28; o.distance_fade_length = 8; add_child(o)
