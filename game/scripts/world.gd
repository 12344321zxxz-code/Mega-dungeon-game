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
		if not solid or OS.has_environment("NOCOL"): continue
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

const KIT := { # what is seen between the stones: mortar, earth. wall scan, metres; floor scan, metres; tints; grime, moss
	"gate": ["worn_mossy_plasterwall", 2.6, "dirt_floor", 2.2, Color(.50, .47, .41), Color(.40, .36, .31), .8, .7],
	"ruin": ["worn_mossy_plasterwall", 2.6, "dirt_floor", 2.2, Color(.50, .48, .42), Color(.42, .38, .32), .8, .8],
	"shrine": ["worn_mossy_plasterwall", 2.6, "dirt_floor", 2.2, Color(.62, .59, .52), Color(.5, .46, .4), .6, .6],
	"mosaic": ["old_mosaic_floor", 1.5, "old_mosaic_floor", 1.6, Color(.8, .78, .7), Color(.88, .84, .76), .5, .9],
	"prison": ["worn_mossy_plasterwall", 2.6, "dirt_floor", 2.2, Color(.42, .41, .38), Color(.36, .34, .31), .9, .3],
	"cut": ["worn_rock_natural_01", 3.1, "quarry_wall_02", 2.6, Color(.34, .32, .28), Color(.45, .42, .37), .9, .2],
	"dress": ["worn_mossy_plasterwall", 2.6, "dirt_floor", 1.7, Color(.42, .41, .37), Color(.4, .38, .34), .8, .5],
	"base": ["worn_mossy_plasterwall", 2.6, "dirt_floor", 2.6, Color(.60, .55, .46), Color(.46, .41, .34), .9, .2],
	"black": ["dark_rock", 2.3, "dark_rock", 2.3, Color(.42, .43, .47), Color(.42, .43, .47), .4, 0.0],
	"boards": ["weathered_brown_planks", 1.6, "old_wood_floor", 1.7, Color(.22, .20, .18), Color(.22, .20, .18), .7, .1],
	"beam": ["weathered_brown_planks", 1.5, "weathered_brown_planks", 1.5, Color(.22, .19, .16), Color(.22, .19, .16), .6, 0.0]}

func kit_mat(m: String) -> Material:
	if has_meta("k_" + m): return get_meta("k_" + m)
	var k: Array = KIT[m]; var s := ShaderMaterial.new(); s.shader = load("res://shaders/built.gdshader")
	for i in 2:
		var p: String = ["wall", "floor"][i]
		for q in [["_d", "diff"], ["_n", "nor"], ["_a", "arm"]]: s.set_shader_parameter(p + q[0], tex(k[i * 2], q[1]))
		s.set_shader_parameter(p + "_m", k[i * 2 + 1]); var c: Color = k[4 + i]; s.set_shader_parameter(p + "_tint", Vector3(c.r, c.g, c.b))
	s.set_shader_parameter("grime", k[6]); s.set_shader_parameter("moss", k[7]); s.set_shader_parameter("noise_t", make_noise()); s.set_shader_parameter("dirt_d", tex("dirt_floor", "diff"))
	s.set_shader_parameter("bump", 1.25); s.set_shader_parameter("gray", 0.0 if m in ["boards", "beam", "mosaic"] else .6); s.set_shader_parameter("top_as_wall", 0.0); s.set_shader_parameter("floor_dirt", 0.0 if m in ["boards", "beam", "black", "mosaic"] else .4); s.set_shader_parameter("gloss", 0.0)
	set_meta("k_" + m, s); return s

## ---- the look of plan 2 and 3: single stones, old paint, limestone cliff, fires
var SOOT := PackedVector4Array(); var leaf_box := Vector4(-10, -12, 220, 116); var exposure := 1.0 # set in the menu
const KITS := {
	"gin": [["rock_08", "rock_boulder_dry"], {"damp": .7, "damp_h": 1.1, "dust": .6, "tone_a": Vector3(.285, .275, .25), "tone_b": Vector3(.315, .285, .235), "tone_c": Vector3(.20, .205, .20)}],
	"hewn": [["rock_08", "rock_boulder_dry"], {"damp": .8, "damp_h": 1.2, "dust": .5, "bump_k": 1.25, "scale_m": 2.1, "tone_a": Vector3(.275, .262, .235), "tone_b": Vector3(.30, .262, .205), "tone_c": Vector3(.215, .212, .20)}],
	"hewnf": [["rock_08", "dirt_floor"], {"damp": 1.0, "dust": .5, "feet": .8, "scale_m": 1.9, "tone_a": Vector3(.215, .20, .175), "tone_b": Vector3(.23, .20, .16), "tone_c": Vector3(.17, .165, .155)}],
	"shrine": [["rock_boulder_dry", "rock_boulder_dry"], {"damp": .6, "damp_h": .8, "dust": .3, "moss": .8, "scale_m": 2.0, "bump_k": .7, "tone_a": Vector3(.40, .385, .345), "tone_b": Vector3(.43, .395, .33), "tone_c": Vector3(.30, .30, .285)}],
	"core": [["dirt_floor", "worn_mossy_plasterwall"], {"tone_a": Vector3(.205, .198, .180), "tone_b": Vector3(.205, .198, .180), "tone_c": Vector3(.205, .198, .180), "damp": .7, "dust": 0.0, "moss": .5}],
	"black": [["dark_rock", "dark_rock_02"], {"tone_a": Vector3(.085, .09, .10), "tone_b": Vector3(.085, .09, .10), "tone_c": Vector3(.07, .075, .085), "damp": .5, "dust": .2}],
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
	"charstone": [["rock_08", "dark_rock"], {"tone_a": Vector3(.085, .075, .068), "tone_b": Vector3(.11, .095, .08), "tone_c": Vector3(.06, .055, .052), "damp": 0.0, "dust": .5}],
	"ember": [["dark_rock", "dark_rock"], {"ember": 1.0, "damp": 0.0}],
	"iron": [["rust_coarse_01", "rusty_metal_02"], {"metal": 1.0, "damp": .2, "dust": .1, "scale_m": .5}]}
func mat_of(m: String) -> Material:
	if has_meta("s_" + m): return get_meta("s_" + m)
	var s := ShaderMaterial.new(); s.shader = load("res://shaders/stone.gdshader"); var P: Array = KITS[m][0]
	for i in 2: var n: String = P[i] if P[i] != "rough_wood" else "weathered_brown_planks"; s.set_shader_parameter("ab"[i] + "_d", tex(n, "diff")); s.set_shader_parameter("ab"[i] + "_n", tex(n, "nor"))
	s.set_shader_parameter("grime_d", tex("worn_mossy_plasterwall", "diff")); s.set_shader_parameter("noise_t", make_noise()); s.set_shader_parameter("soot", SOOT.slice(0, 12)); s.set_shader_parameter("soot_n", mini(12, SOOT.size()))
	for k: String in KITS[m][1]: s.set_shader_parameter(k, KITS[m][1][k])
	set_meta("s_" + m, s); return s
func slate(_m := "") -> Material:
	if has_meta("slate"): return get_meta("slate")
	var s := ShaderMaterial.new(); s.shader = load("res://shaders/slate.gdshader")
	for q: Array in [["a", "dark_rock_02"], ["b", "lichen_rock"], ["g", "rocky_trail"], ["m", "forrest_ground_01"]]: s.set_shader_parameter(q[0] + "_d", tex(q[1], "diff")); s.set_shader_parameter(q[0] + "_n", tex(q[1], "nor"))
	if FileAccess.file_exists(L + "leaf.bin"): var im := Image.new(); im.load_png_from_buffer(FileAccess.get_file_as_bytes(L + "leaf.bin")); s.set_shader_parameter("leaf_mask", ImageTexture.create_from_image(im)); s.set_shader_parameter("leaf_box", leaf_box)
	s.set_shader_parameter("l_d", tex("forest_leaves_02", "diff")); s.set_shader_parameter("noise_t", make_noise()); set_meta("slate", s); return s
func stones() -> void:
	for fn: String in ["stones", "stones_gate", "stones_east", "stones_west", "stones_wild"]:
		if not ResourceLoader.exists(L + fn + ".scn"): continue
		if OS.has_environment("ZONE") and not OS.has_environment("ALLSTONES") and fn != "stones" and not OS.get_environment("ZONE").contains(fn.trim_prefix("stones_")): continue # quick test pictures of one zone
		var n: Node3D = (load(L + fn + ".scn") as PackedScene).instantiate(); add_child(n)
		for mi: MeshInstance3D in n.get_children(): mi.material_override = mat_of(mi.get_meta("mat")); mi.layers = 1; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if mi.get_meta("mat") in ["iron"] or (mi.get_meta("mat") in ["wood", "timber"] and L.contains("look")) else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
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

## rooms with a roof: the sun's shadows need to reach only a few metres there
const INSIDE := [AABB(Vector3(156.5, -1, 25.5), Vector3(13, 9, 16.4)), AABB(Vector3(156.5, -1, 51.1), Vector3(13, 9, 16.4)), AABB(Vector3(0, -9, 0), Vector3(25.5, 12, 60)), AABB(Vector3(122, -2, 0), Vector3(40, 8, 16.5)), AABB(Vector3(122, -2, 79.2), Vector3(40, 8, 14)), AABB(Vector3(25.5, -1, 2.5), Vector3(35, 4.3, 19))]
static func indoors(p: Vector3) -> bool:
	for b: AABB in INSIDE: if b.has_point(p): return true
	return false
var pupil := 1.1
func adapt(p: Vector3, dt := 9.0) -> void:
	var inside := indoors(p)
	var sun: DirectionalLight3D = get_node("Sun"); var want := 34.0 if inside else 110.0
	if sun.directional_shadow_max_distance != want:
		sun.directional_shadow_max_distance = want; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if inside else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	var o := EYE_IN if inside else 1.08 # the eye gets used to the dark in about two seconds
	pupil = move_toward(pupil, o, dt * .35); (get_node("Env") as WorldEnvironment).environment.tonemap_exposure = pupil * exposure
const EYE_IN := 2.1

func environment() -> void:
	var d := Vector3(lights.sun[0], lights.sun[1], lights.sun[2]).normalized(); var sun := DirectionalLight3D.new(); sun.name = "Sun"
	var c := Color(lights.sun_color[0], lights.sun_color[1], lights.sun_color[2]); sun.light_color = c; sun.light_energy = lights.sun_energy / PI * 1.0; sun.look_at_from_position(d, Vector3.ZERO); sun.shadow_enabled = true; sun.shadow_caster_mask = 1 | 2
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; sun.directional_shadow_max_distance = 110; sun.directional_shadow_split_1 = .06; sun.directional_shadow_split_2 = .18; sun.directional_shadow_split_3 = .45; sun.shadow_bias = .04; sun.shadow_normal_bias = 1.3; sun.shadow_blur = 1.4; sun.light_volumetric_fog_energy = 1.2; add_child(sun)
	var e := Environment.new(); e.background_mode = Environment.BG_SKY; var sk := Sky.new(); var pm := PanoramaSkyMaterial.new(); pm.panorama = load("res://assets/ph/sky/kloofendal_48d_partly_cloudy_puresky.hdr"); pm.energy_multiplier = 1.2; sk.sky_material = pm; sk.radiance_size = Sky.RADIANCE_SIZE_64; e.sky = sk; e.sky_rotation = Vector3(0, -1.431, 0)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color.BLACK; e.ambient_light_energy = 0; e.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	e.tonemap_mode = Environment.TONE_MAPPER_AGX; e.tonemap_exposure = 1.1; e.ssao_enabled = true; e.ssao_radius = .9; e.ssao_intensity = 3.0; e.ssao_light_affect = .25
	e.glow_enabled = true; e.glow_intensity = .5; e.glow_bloom = .02; e.glow_hdr_threshold = 1.1
	e.fog_enabled = true; e.fog_light_color = Color(.50, .60, .70); e.fog_density = .0014; e.fog_sky_affect = .06; e.fog_sun_scatter = .12
	e.volumetric_fog_enabled = true; e.volumetric_fog_density = .0032; e.volumetric_fog_albedo = Color(.80, .88, .95); e.volumetric_fog_ambient_inject = 0; e.volumetric_fog_length = 60; e.volumetric_fog_anisotropy = .35; e.volumetric_fog_gi_inject = 0
	e.adjustment_enabled = true; e.adjustment_contrast = 1.10; e.adjustment_saturation = 1.04
	var we := WorldEnvironment.new(); we.environment = e; we.name = "Env"; add_child(we); RenderingServer.global_shader_parameter_set("gi_floor", Vector3(.0065, .0118, .0162)); RenderingServer.environment_set_volumetric_fog_volume_size(96, 80)
	var cl := CanvasLayer.new(); cl.layer = 0; cl.name = "Picture"; var cr := ColorRect.new(); cr.set_anchors_preset(Control.PRESET_FULL_RECT); cr.mouse_filter = Control.MOUSE_FILTER_IGNORE; var m2 := ShaderMaterial.new(); m2.shader = load("res://shaders/picture.gdshader"); cr.material = m2; cl.add_child(cr); add_child(cl)

func _ready() -> void:
	var t := Time.get_ticks_msec(); var say := func(q: String) -> void: if OS.has_environment("TIMES"): printerr(q, " ", Time.get_ticks_msec() - t)
	lights = jload("res://data/lights.json" if not FileAccess.file_exists(L + "lights.json") else L + "lights.json"); load_gi(); say.call("gi"); environment(); say.call("env")
	if FileAccess.file_exists(L + "terrain_far.json"): meshes("terrain", slate, 34.0); meshes("terrain_far", slate, 0.0, 34.0, false); blockers()
	else: meshes("terrain", slate)
	say.call("terrain"); meshes("built", kit_mat); say.call("built"); stones(); say.call("stones")
	for f: Dictionary in lights.fires:
		var o := OmniLight3D.new(); o.position = Vector3(f.p[0], f.p[1], f.p[2]); o.light_color = Color(f.c[0], f.c[1], f.c[2]); o.light_energy = float(f.e) / PI * 1.3; o.omni_range = f.r; o.omni_attenuation = 1.4; o.shadow_enabled = true; o.shadow_caster_mask = 1 | 4; o.name = "fire_" + str(f.id); o.distance_fade_enabled = true; o.distance_fade_begin = 28; o.distance_fade_length = 8; o.distance_fade_shadow = 15; add_child(o)
