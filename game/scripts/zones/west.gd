extends Zone
## The arch, the hall with the hole (W18), and the hidden base of the Third Share (W10-W17): 40 years old, a company of treasure hunters that wanted to own the dungeon.
const S2 := .70711
const DUST := Color(.60, .58, .52); const CHALK := Color(.66, .64, .58); const COAL := Color(.035, .032, .03); const KOB := Color(.42, .24, .10); const WHITE := Color(.60, .58, .51); const OX := Color(.24, .055, .035)
var breath: Array = []; var bugs: MultiMeshInstance3D; var bug := []; var sack: Node3D; var sack_t := -1.0; var door: Node3D; var secret: Node3D; var strip: MeshInstance3D; var ring_: MeshInstance3D; var falls := 0; var lean := 0.0; var open_secret := Callable(); var passed := false; var eclipse: Array = []
static func l10(a: float, b: float) -> Vector2: return Vector2(33.9183 + (a - b) * S2, 16.6266 + (a + b) * S2)
func build() -> void:
	for f: Dictionary in world.lights.fires: # "_x" is stored light only
		var l: OmniLight3D = world.get_node_or_null("fire_" + str(f.id)); if not l or l.position.x > 64 or not (str(f.id).begins_with("w1") or str(f.id).begins_with("hall") or str(f.id) == "below"): continue
		l.visible = not str(f.id).ends_with("_x"); l.distance_fade_begin = 22; l.distance_fade_shadow = 11; l.shadow_enabled = str(f.id) in ["hall_fire", "below", "w12_lamp", "w15_lamp", "w16_candles", "w14_lamp", "w17_candle"]; l.light_volumetric_fog_energy = .35
	own_looks(); unrock(); hide_behind_walls(); clear_plants(); arch(); hall(); below(); w10(); w11(); quarters(); w14(); w15(); w16(); w17()

# ------------------------------------------------------------------ tools of this zone
func own_looks() -> void:
	var own := {}; for q: Array in [["earth", Vector3(.225, .195, .155), Vector3(.235, .20, .155), Vector3(.17, .15, .125)], ["wood", Vector3(.30, .30, .295), Vector3(.28, .265, .245), Vector3(.20, .20, .20)], ["timber", Vector3(.27, .27, .27), Vector3(.26, .25, .235), Vector3(.21, .21, .21)]]:
		var s := (world.mat_of(q[0]) as ShaderMaterial).duplicate() as ShaderMaterial; own[q[0]] = s
		for i in 3: s.set_shader_parameter("tone_" + "abc"[i], q[i + 1])
	(own.earth as ShaderMaterial).set_shader_parameter("damp", .55); own.front = (world.mat_of("front") as ShaderMaterial).duplicate(); (own.front as ShaderMaterial).set_shader_parameter("moss", .62)
	for n in world.get_children():
		if n is MeshInstance3D and (str(n.name).begins_with("built_base") or str(n.name).begins_with("built_prison")) and n.get_aabb().position.x < 70: # calmer earth and mortar than elsewhere
			var k := "base" if str(n.name).begins_with("built_base") else "prison"
			if not own.has(k): var s2 := (world.kit_mat(k) as ShaderMaterial).duplicate() as ShaderMaterial; s2.set_shader_parameter("floor_tint", Vector3(.17, .155, .135)); s2.set_shader_parameter("wall_tint", Vector3(.30, .28, .245)); own[k] = s2
			n.material_override = own[k]
		if not str(n.scene_file_path).ends_with("stones_west.scn"): continue
		for mi: MeshInstance3D in n.get_children():
			match str(mi.get_meta("mat")):
				"gin": mi.material_override = paint()
				"shrine": mi.material_override = tiles()
				"earth", "wood", "timber", "front": mi.material_override = own[str(mi.get_meta("mat"))]
## rock that was not carved away: the pit of W16 and the way into W10. Does nothing once terrain.py is right
func unrock() -> void:
	var bad := func(p: Vector3) -> bool: var a := (p.x - 33.9183 + p.z - 16.6266) * S2; var b := (p.z - 16.6266 - p.x + 33.9183) * S2; return (p.x > 5.5 and p.x < 9.5 and p.z > 20.0 and p.z < 24.0 and p.y > -7.6 and p.y < .1) or (a > 4.2 and a < 9.7 and b > -1.25 and b < 1.75 and p.y > .0 and p.y < 2.85)
	for n in world.get_children():
		if not n is MeshInstance3D or not (str(n.name).begins_with("terrain") or str(n.name).begins_with("rockshadow")): continue
		var bb: AABB = n.mesh.get_aabb(); if not bb.intersects(AABB(Vector3(5.5, -7, 20), Vector3(4, 7, 4))) and not bb.intersects(AABB(Vector3(35, 0, 18), Vector3(9, 3, 9))): continue
		var a: Array = n.mesh.surface_get_arrays(0); var v: PackedVector3Array = a[0]; var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var out := PackedInt32Array(); var flag := PackedByteArray(); flag.resize(v.size()); var hit := 0
		for i in v.size(): if bad.call(v[i]): flag[i] = 1; hit += 1
		if hit == 0: continue
		for i in range(0, ix.size(), 3): if flag[ix[i]] + flag[ix[i + 1]] + flag[ix[i + 2]] == 0: out.append_array([ix[i], ix[i + 1], ix[i + 2]])
		a[Mesh.ARRAY_INDEX] = out; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); n.mesh = m
		for c: CollisionShape3D in n.find_children("*", "CollisionShape3D", true, false):
			var f := PackedVector3Array(); f.resize(out.size())
			for i in out.size(): f[i] = v[out[i]]
			var sh := ConcavePolygonShape3D.new(); sh.set_faces(f); c.shape = sh
## the walls of hall and base hide what lies behind them
func hide_behind_walls() -> void:
	var v := PackedVector3Array(); var ix := PackedInt32Array()
	for n in world.get_children():
		if not n is MeshInstance3D or not (str(n.name).begins_with("built_base") or str(n.name).begins_with("built_prison")) or n.get_aabb().position.x > 70: continue
		var a: Array = n.mesh.surface_get_arrays(0); var k := v.size(); var p: PackedVector3Array = a[0]; v.append_array(p); var q: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		for i in range(0, q.size(), 3):
			var e := (p[q[i + 1]] - p[q[i]]).cross(p[q[i + 2]] - p[q[i]]).length(); if e > .5: ix.append_array([q[i] + k, q[i + 1] + k, q[i + 2] + k])
	if ix.is_empty(): return
	var oc := ArrayOccluder3D.new(); oc.set_arrays(v, ix); var o := OccluderInstance3D.new(); o.occluder = oc; add_child(o)
func tex_into(s: ShaderMaterial, a: String, b: String) -> void:
	for i in 2: s.set_shader_parameter("ab"[i] + "_d", world.tex([a, b][i], "diff")); s.set_shader_parameter("ab"[i] + "_n", world.tex([a, b][i], "nor"))
	s.set_shader_parameter("grime_d", world.tex("worn_mossy_plasterwall", "diff")); s.set_shader_parameter("noise_t", World.make_noise())
func paint() -> ShaderMaterial:
	if has_meta("paint"): return get_meta("paint")
	var s := ShaderMaterial.new(); s.shader = load("res://shaders/west_paint.gdshader"); tex_into(s, "weathered_brown_planks", "weathered_brown_planks")
	for q: Array in [["along", 1.0], ["damp", .55], ["damp_h", .5], ["dust", .5], ["scale_m", 1.5], ["tone_a", Vector3(.34, .31, .27)], ["tone_b", Vector3(.34, .31, .27)], ["tone_c", Vector3(.27, .25, .22)]]: s.set_shader_parameter(q[0], q[1])
	set_meta("paint", s); return s
func tiles() -> ShaderMaterial:
	var s := ShaderMaterial.new(); s.shader = load("res://shaders/stone.gdshader"); tex_into(s, "rock_boulder_dry", "worn_mossy_plasterwall")
	for q: Array in [["damp", .5], ["dust", .75], ["scale_m", 1.3], ["bump_k", .5], ["tone_a", Vector3(.235, .098, .055)], ["tone_b", Vector3(.37, .32, .225)], ["tone_c", Vector3(.060, .060, .062)]]: s.set_shader_parameter(q[0], q[1])
	return s
## a board or stone that can move: box in metres, grain along its longest side
func slab(mat: Material, s: Vector3, p := Vector3.ZERO, to: Node = null) -> MeshInstance3D:
	var v := PackedVector3Array(); var n := PackedVector3Array(); var u := PackedVector2Array(); var c := PackedColorArray(); var ix := PackedInt32Array(); var h := s / 2; var lax := s.max_axis_index(); var col := Color(randf(), 1, randf() * .45)
	for ax in 3:
		for sg: float in [-1.0, 1.0]:
			var a := (ax + 1) % 3; var b := (ax + 2) % 3; var i0 := v.size()
			for q: Array in [[-1, -1], [1, -1], [1, 1], [-1, 1]]:
				var w := Vector3.ZERO; w[ax] = sg * h[ax]; w[a] = q[0] * h[a]; w[b] = q[1] * h[b]; v.append(w); var nn := Vector3.ZERO; nn[ax] = sg; n.append(nn); u.append(Vector2(w[b], w[a]) if a == lax else Vector2(w[a], w[b])); c.append(col)
			ix.append_array([i0, i0 + 2, i0 + 1, i0, i0 + 3, i0 + 2] if sg > 0 else [i0, i0 + 1, i0 + 2, i0, i0 + 2, i0 + 3])
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[0] = v; arr[1] = n; arr[Mesh.ARRAY_TEX_UV] = u; arr[Mesh.ARRAY_COLOR] = c; arr[Mesh.ARRAY_INDEX] = ix; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var mi := MeshInstance3D.new(); mi.mesh = m; mi.material_override = mat; mi.position = p; (to if to else self).add_child(mi); return mi
## writing; height follows from the picture
func mark(id: String, x: float, y: float, z: float, dir: Vector3, w: float, col := CHALK, k := .75, turn := 0.0, glow := 0.0) -> Decal:
	var t: Texture2D = load("res://assets/decals/west_%s.png" % id); if not t: push_warning("no picture " + id); return null
	var d := scrawl("west_" + id, x, y, z, dir, w, w * t.get_height() / t.get_width(), col, k, glow, turn); d.distance_fade_begin = 24
	d.texture_emission = on_black(id, t); d.emission_energy = glow if glow > 0 else .05 * maxf(0, col.get_luminance() - .08); return d
static var black_ := {}
## the picture on black: the light of a decal does not look at its transparent parts
static func on_black(id: String, t: Texture2D) -> Texture2D:
	if black_.has(id): return black_[id]
	var im := t.get_image(); if im.is_compressed(): im.decompress()
	im.convert(Image.FORMAT_RGBA8); im.clear_mipmaps(); var e := Image.create_empty(im.get_width(), im.get_height(), false, Image.FORMAT_RGBA8); e.fill(Color.BLACK); e.blend_rect(im, Rect2i(Vector2i.ZERO, im.get_size()), Vector2i.ZERO); e.generate_mipmaps(); black_[id] = ImageTexture.create_from_image(e); return black_[id]
## something you bump into, not seen
func bump(x: float, y: float, z: float, sx: float, sy: float, sz: float, yaw := 0.0, node: Node = null) -> void:
	var b := StaticBody3D.new(); var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(sx, sy, sz); c.shape = s; b.add_child(c); b.position = Vector3(x, y + sy / 2, z); b.rotation_degrees.y = yaw; (node if node else self).add_child(b)
func bright(x: float, y: float, z: float, sx: float, sz: float, col: Color, yaw := 0.0) -> void:
	var q := QuadMesh.new(); q.size = Vector2(sx, sz); q.orientation = PlaneMesh.FACE_Y; q.flip_faces = true; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = col; var mi := MeshInstance3D.new(); mi.mesh = q; mi.material_override = m; mi.position = Vector3(x, y, z); mi.rotation_degrees.y = yaw; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi)
func rag(k: int, x: float, y: float, z: float, yaw: float, sc := .8, gray := .38) -> MeshInstance3D: var m := put("rag_" + "abcdefgh"[k], x, y, z, yaw, 0, 0, sc, false, 45); shade(m, Vector3(.82, .80, .76), gray, .3); return m
## the old plant list still has a few weeds under the floor of these rooms
func clear_plants() -> void:
	var R: Array[Rect2] = [Rect2(2.5, 2.5, 28, 25), Rect2(29, 2.5, 31.5, 7), Rect2(38.5, 5, 7, 7.5), Rect2(44.5, 8, 16, 13.5), Rect2(5.5, 38.5, 21, 13), Rect2(27, 43, 4.6, 4.2), Rect2(31.2, 46.2, 2.2, 2.4)]
	var inside := func(p: Vector3) -> bool:
		if p.y > 3.2 or p.y < -9: return false
		for r in R: if r.has_point(Vector2(p.x, p.z)): return true
		var a := (p.x - 33.9183 + p.z - 16.6266) * S2; var b := (p.z - 16.6266 - p.x + 33.9183) * S2; return absf(a) < 4.7 and absf(b) < 5.6 or (a > 4 and a < 9.6 and b > -1.2 and b < 1.8) or (b < -5 and b > -9.5 and a > -2.8 and a < .3)
	for mi: MultiMeshInstance3D in get_tree().root.find_children("*", "MultiMeshInstance3D", true, false):
		if not mi.has_meta("id") or mi.global_position.x > 84 or mi.global_position.z > 75: continue
		var mm := mi.multimesh
		for i in mm.instance_count: var tr := mm.get_instance_transform(i); if inside.call(tr.origin + mi.global_position): mm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * .001), Vector3(tr.origin.x, -30, tr.origin.z)))
	for c: CollisionShape3D in get_tree().root.find_children("*", "CollisionShape3D", true, false):
		if c.shape is ConvexPolygonShape3D and c.get_parent() is StaticBody3D and c.get_parent().get_parent().get_script() and str(c.get_parent().get_parent().get_script().resource_path).ends_with("dressing.gd") and inside.call(c.global_position): c.disabled = true

# ------------------------------------------------------------------ W18: the arch
func arch() -> void:
	# the verse is cut: a dark letter with a lit lower edge
	mark("verse", 28.23, 6.03, 45.0, Vector3.RIGHT, 3.28, Color(.50, .49, .44), .55); mark("verse", 28.23, 6.043, 45.004, Vector3.RIGHT, 3.28, Color(.012, .012, .012), .96)
	read(28.3, 3.4, 45.0, "Lay down your name and come below.\nThe rope is turned to face within.\nNo lock is here for those who go;\nthe knot is tied where you begin.", "Read the verse: E", 4.2)
	# strips of cloth, one per person, each on its own nail, ring or root. Nobody hangs a second one beside a first
	for q: Array in [[3, 28.27, 1.65, 42.0, 82, .95], [0, 28.27, 1.64, 42.03, 100, .8], [2, 28.27, 2.35, 41.88, 94, .8], [6, 28.27, 2.0, 48.05, 84, .95], [4, 28.27, 2.66, 47.95, 96, 1.0], [3, 28.27, 1.26, 47.98, 104, .8], [5, 28.27, 1.25, 47.95, 76, .75], [1, 28.27, 3.2, 42.05, 90, .9], [7, 28.32, 5.5, 42.45, 80, .8], [3, 28.30, 4.6, 41.95, 100, .9], [0, 28.30, 5.7, 47.7, 85, .85], [3, 28.30, 4.7, 48.1, 97, .8]]: rag(q[0], q[1], q[2], q[3], q[4], q[5])
	rag(6, 26.40, 2.52, 46.28, 180, .8); rag(3, 26.40, .66, 43.72, 0, .7); rag(0, 26.44, 2.5, 43.74, 10, .85)
	rag(4, 28.29, 1.27, 48.02, 60, .95, .0) # one is new
	read(28.3, 1.6, 48.0, "Strips of cloth, one knot each. You tie one before you go down and untie it when you come back up.\nMost are older than you. The green one is still damp from somebody's hands.", "Look: E", 2.3)
	strip = rag(1, 28.29, 2.62, 42.0, 88, .8, .1); strip.visible = main.flags.has("west_strip") and main.flags["west_strip"]
	var d := {}; d = use(28.3, 2.0, 41.95, "", func() -> void:
		var on := not strip.visible; strip.visible = on; main.flags["west_strip"] = on; d.hint = "Untie your strip: E" if on else "Tie a strip of cloth: E"; Sfx.ui(main, "impact_cloth", -10)
		say("You tie a strip from your sleeve to the ring. Somebody will see that you went in." if on else "You came back. You take your strip off the ring. There are not many places where one came off."), 2.4)
	d.hint = "Untie your strip: E" if strip.visible else "Tie a strip of cloth: E"
	# the gate of the prison, off its pins since the day the rescuers came
	var g := put("gate", 29.6, .10, 41.1, 64, -83, 0, 1.0, false, 60); shade(g, Vector3(.75, .55, .45), 0, .3); put("gate", 25.7, .02, 47.55, 176, -9, 0, 1.0, false, 40); bump(25.7, 0, 47.7, 1.4, 2.6, .35)
	bump(29.0, 0, 49.0, 1.6, .5, 1.6); bump(29.35, 0, 47.75, .7, .25, .5, 34)
	for q: Array in [["drift_a", 28.35, .02, 43.0, 90], ["leaves_flat", 28.9, .05, 44.3, 20], ["leaves_flat", 25.0, .02, 43.0, 70], ["drift_b", 23.2, .0, 42.06, 0], ["drift_c", 27.95, .02, 47.6, 90]]: shade(put(q[0], q[1], q[2], q[3], q[4], 0, 0, 1, false, 34), Vector3(.72, .70, .68), .28)
	# cold air that rolls out low
	for i in 3: var f := mist(24, .45, 45, 7.5, 1.1, 4.0, .0, Color(.78, .87, .95)); breath.append([f, i / 3.0])
	mist(24, .5, 45, 11, 1.4, 5.6, .030); mist(31, .25, 45, 8, .8, 7, .025)
	sound("wind_tunnel_far", 25, 1.5, 45, -8, 18)
	near(27.5, 1, 45, 2.2, func() -> void: Sfx.at(self, "wind_tunnel_far", Vector3(20, 1, 45), -2, .8, 22))
static var arch_: Texture2D
## the light keeps the shape of the mouth
static func arch_hole() -> Texture2D:
	if arch_: return arch_
	var im := Image.create_empty(256, 256, false, Image.FORMAT_RGB8)
	for i in 65536:
		var x := (i % 256 - 128) / 128.0; var y := (128 - i / 256) / 128.0; var e := absf(x) - .46 if y < .15 else sqrt(x * x + (y - .15) * (y - .15) * 1.3) - .46; e = maxf(e, -.86 - y); var k := 1.0 - smoothstep(-.10, .13, e); im.set_pixel(i % 256, i / 256, Color(k, k, k))
	arch_ = ImageTexture.create_from_image(im); return arch_
func hall() -> void:
	var s := beam(Vector3(27.3, 4.0, 45.3), Vector3(14.6, .0, 44.8), Color(.86, .92, 1.0), 3.0, 19, 24, .7); s.light_projector = arch_hole(); s.spot_attenuation = .35
	# the well of light: an air shaft the builders left in the top of the vault. It falls through the whole height of the hall into the hole
	bright(12, 9.5, 45, 1.2, 1.2, Color(1.9, 2.1, 2.3)); var o := beam(Vector3(12.0, 9.05, 45.0), Vector3(12.35, 0, 45.1), Color(.86, .93, 1.0), 17.0, 14.5, 17, 1.0); o.spot_attenuation = .25; o.distance_fade_begin = 45; mist(12, 4.4, 45, 5.4, 9, 5.4, .016)
	flames(14.75, 1.02, 48.2, .34, .50, 4); bump(14.75, 0, 48.2, .8, 1.1, .8); sound("fire_crackle", 14.75, 1.1, 48.2, -9, 13); bump(15.8, 0, 49.2, .8, .3, .5)
	for i in 9: candle(6.45 + .16 * absf(sin(i * 2.3)), .02, 43.3 + i * .43 + .10 * sin(i * 1.7), .05 + .035 * (i * 5 % 4), 0)
	read(6.7, .5, 45, "Candle ends along the foot of the wall, a few of them lit. The small ones who sweep here light one for each strip of cloth that nobody came back for.", "Look: E", 2.2)
	# the people who broke the prison open wrote it so large that nobody could miss it
	(mark("free", 6.05, 4.0, 45.0, Vector3.RIGHT, 6.0, WHITE, .85)).emission_energy = .035; mark("didnt", 6.05, 2.62, 47.3, Vector3.RIGHT, 1.05, COAL, .9)
	read(6.3, 2.2, 45.0, "Whitewash, letters as high as a child: YOU ARE FREE. COME UP.\nUnder it in charcoal, by another hand: they did not.", "Read: E", 3.0)
	var E := Vector3.RIGHT; var W := Vector3.LEFT; var S := Vector3.BACK; var N := Vector3.FORWARD
	for q: Array in [["names", 14.1, 3.1, 39.05, S, 1.25, CHALK, .75, 0], ["three", 11.2, 1.28, 39.05, S, 1.5, CHALK, .7, 2], ["two", 12.25, 1.02, 39.05, S, .5, COAL, .9, -4], ["tally", 11.4, 2.42, 39.05, S, 1.7, Color(.40, .38, .34), .7, 0], ["corvin", 9.3, 2.75, 39.05, S, 1.3, Color(.42, .40, .36), .7, 0], ["luck", 9.2, 1.1, 39.05, S, .85, CHALK, .7, 3], ["sleep", 11.9, 3.55, 39.05, S, 1.9, OX, .85, 0],
		["torches", 12.8, 1.15, 50.95, N, 1.35, COAL, .9, 0], ["hat", 9.8, 1.12, 50.95, N, 1.15, COAL, .9, 1], ["left", 14.3, 2.7, 50.95, N, 1.05, CHALK, .7, -3], ["spiral", 11.4, 2.95, 50.95, N, 1.5, COAL, .85, 0], ["rune", 9.2, 2.95, 50.95, N, .95, Color(.42, .40, .36), .7, 0], ["gold", 14.5, 1.05, 50.95, N, 1.15, CHALK, .6, 0], ["warm", 17.95, 2.55, 41.0, W, 1.2, CHALK, .75, 0],
		["kob1", 22.2, 1.05, 42.05, S, 1.55, KOB, .85, 0], ["kob2", 22.3, 2.75, 47.95, N, 1.45, KOB, .85, 0], ["down", 19.3, 1.05, 42.05, S, .55, OX, .85, 0], ["kob3", 17.95, 1.25, 49.7, W, 1.5, KOB, .85, 0], ["sorry", 17.94, .72, 49.2, W, .55, CHALK, .8, 6], ["home", 25.2, 2.85, 42.05, S, 1.9, COAL, .8, 0]]: mark(q[0], q[1], q[2], q[3], q[4], q[5], q[6], q[7], q[8])
	read(11.8, 1.9, 39.2, "Names on names, a hundred years of them. Many are crossed out. The lines were drawn by the friends, not by the writers.", "Read: E", 2.8); read(11.4, 1.6, 50.8, "\"If you meet my brother, he has a green hat. Tell him I waited.\"", "Read: E", 2.8)
	read(22.2, 1.3, 42.2, "Neat square letters, low on the wall:\nNO TRASH ON STAIR. WE SWEEP. YOU NOT SWEEP. WHY.", "Read: E", 2.4); read(22.3, 2.2, 47.8, "TALL ONES! BLOOD IS HARD TO GET OUT. USE BUCKET.", "Read: E", 2.4)
	# a kobold mends the corner by the light of one candle end
	put("bucket", 19.55, .0, 47.35, 30); put("mallet", 19.25, .03, 47.0, 200); put("spade", 20.05, .62, 47.72, 80, 14, 0, 1.0); candle(18.75, .16, 47.45, .07, .75); slab(world.mat_of("rubble"), Vector3(.22, .16, .18), Vector3(18.75, .08, 47.45))
	mob("kobold", 19.35, .03, 46.55, -52, true, "kobold_mason"); put("torch_dead", 16.9, .03, 43.2, 40); put("torch_dead", 9.0, .03, 49.9, 100); put("bone_a", 7.0, .02, 39.7, 30); put("apple", 13.4, .47, 46.45, 0, 20)
	sound("drip_cave", 8, 5, 41, -12, 16)
# the stair, the grille, and what shines through it
func below() -> void:
	var b := StaticBody3D.new(); var c := CollisionShape3D.new(); var cy := CylinderShape3D.new(); cy.radius = 1.6; cy.height = .10; c.shape = cy; b.add_child(c); b.position = Vector3(12, -6.04, 45); b.set_meta("mat", "iron"); add_child(b)
	eclipse = [lamp(12.7, -12.6, 45.9, Color(1, .58, .29), 5.0, 11, true, .5, 1.1, 2.0)]; mist(12, -11.5, 45, 3.3, 8, 3.3, .16, Color(1, .82, .62)); mist(12, -3.5, 45, 3.3, 7, 3.3, .035, Color(.95, .85, .75))
	var bo := put("board_a", 13.28, -4.72, 44.12, -56, -6, 3, 1.0); shade(bo, Vector3(1.1, 1.0, .85)); mark("shut", 13.25, -4.72, 44.14, Vector3(-.829, .10, .559), .80, KOB, .95)
	read(13.1, -4.7, 44.25, "A board, tied to the wall with very good knots:\nSTAIR SHUT FOR MENDING. COME BACK OTHER YEAR.", "Read: E", 2.4)
	use(12.75, -5.95, 44.5, "Try the hatch: E", func() -> void: Sfx.at(self, "chain_rattle", Vector3(12.6, -5.9, 44.3), 0); say("Chain, new lock, and somebody oiled it. The way down is not open yet.\nWarm air comes up through the bars. It smells of bread and iron."), 2.3)
	rag(3, 12.55, -5.98, 44.86, 20, .7)
	sound("amb_halls", 12, -11, 45, -4, 16); sound("fire_crackle", 12, -10, 45.5, -12, 12); near(12, -5.6, 45, 1.75, pass_by)
func pass_by() -> void:
	if passed or not is_inside_tree(): return
	passed = true; Sfx.at(self, "battle_far", Vector3(12, -14, 45), -2, .8, 40); var l: OmniLight3D = eclipse[0]; var e0: Array = []
	for f: Array in flicker: if f[0] == l: e0 = f
	var tw := create_tween(); tw.tween_interval(3.5); tw.tween_callback(func() -> void: Sfx.at(self, "ghoul_monk_sig_pray", Vector3(12, -15, 45), 0, .72, 40))
	if e0.size() > 1: tw.tween_method(func(v: float) -> void: e0[1] = v, 5.0, .25, 1.1); tw.tween_interval(1.6); tw.tween_method(func(v: float) -> void: e0[1] = v, .25, 5.0, 1.6)
	tw.tween_callback(func() -> void: say("Far down, something walked past the light. It took a long time."))

# ------------------------------------------------------------------ the hidden base
func w10() -> void:
	beam(Vector3(41.6, 2.45, 24.4), Vector3(34.4, .0, 17.2), Color(.93, .93, .74), 7.0, 20, 17, 1.6)
	for q: Array in [[-.6, 2.35, -45], [1.7, 2.3, 10], [-2.6, .2, 40]]: var p := l10(q[0], q[1]); put("bench", p.x, .0, p.y, q[2], 0, 0, 1, true)
	var a := l10(2.4, 3.2); put("arrows", a.x, .02, a.y, 20); quiver(l10(2.75, 2.6), 25)
	for q: Array in [["drift_a", 4.15, 3.2, 45 + 180], ["leaves_flat", 5.6, .3, 10], ["leaves_flat", 3.0, -.4, 80], ["leaves_flat", 1.2, 1.9, 150], ["leaves_flat", 7.6, .5, 40], ["drift_b", 4.1, -2.6, 225], ["drift_c", -3.4, 4.9, 135]]: var p := l10(q[1], q[2]); put(q[0], p.x, .015, p.y, q[3], 0, 0, 1, false, 30)
	var w := l10(-4.24, .62); mark("rules", w.x, 1.49, w.y, Vector3(S2, 0, S2), 1.98, Color(.46, .33, .12), .85); read(w.x + .2, 1.5, w.y + .2, "A painted board, green under the dirt:\nTHE THIRD SHARE\n1. What comes up is split.   2. What stays down is not talked about.\n3. No knives at table.   4. Ask Pell before you open it.", "Read: E", 2.6)
	var k := l10(-3.6, -4.4); put("crate", k.x, .0, k.y, 60); put("jug_a", k.x + .05, .34, k.y, 10); var h := l10(-3.9, 3.0); put("robe", h.x - .02, 1.95, h.y, 45); find(a.x, .15, a.y, "warped arrows", 5, "Arrows, bent like old men, rust on the heads. They would miss a barn.", null)
	corner_web(-4.3, -5.2)
func corner_web(a: float, b: float) -> void: var p := l10(a, b); put("net_web_a", p.x, 2.66, p.y, -45 + 180, 0, 0, 1.2)
func quiver(p: Vector2, yaw: float) -> void:
	var n := Node3D.new(); n.position = Vector3(p.x, .075, p.y); n.rotation_degrees = Vector3(90, yaw, 0); add_child(n); var m := StandardMaterial3D.new(); m.albedo_color = Color(.085, .052, .030); m.roughness = .9; var c := CylinderMesh.new(); c.top_radius = .068; c.bottom_radius = .050; c.height = .58; c.radial_segments = 14; c.cap_top = false; var q := MeshInstance3D.new(); q.mesh = c; m.cull_mode = BaseMaterial3D.CULL_DISABLED; q.material_override = m; n.add_child(q)
	for i in 6: var s := slab(world.mat_of("wood"), Vector3(.009, .74, .009), Vector3(.022 * sin(i * 2.2), .10 + .02 * (i % 3), .022 * cos(i * 2.2)), n); s.rotation_degrees = Vector3(2.5 * sin(i * 1.7), 0, 3 * cos(i * 2.9)); slab(world.mat_of("plaster"), Vector3(.030, .085, .003), Vector3(.022 * sin(i * 2.2), .42 + .02 * (i % 3), .022 * cos(i * 2.2)), n)
## a lamp the kobold crew left burning. The light itself comes from FIRES in west.py
func lamp_on(x: float, y: float, z: float, yaw := 0.0) -> void:
	put("lantern", x, y, z, yaw, 0, 0, .8); world.flame(Vector3(x, y + .13, z), .045, .10, x, .10, 3.0)
func w11() -> void:
	lamp_on(47.6, 1.36, 6.42, 20); slab(world.mat_of("wood"), Vector3(.06, .05, .42), Vector3(47.6, 1.33, 6.30))
	well(43.3, 10.4, 3.0, Vector3(43.0, 0, 10.3), 7.5, 15); (load("res://scripts/west_raccoon.gd") as GDScript).make(self, Vector3(43.0, .0, 10.25), 205)
	for q: Array in [["torch_dead", 40.3, .03, 7.0, 70], ["torch_dead", 40.7, .03, 7.3, 20], ["torch_dead", 40.1, .03, 7.5, 140], ["spikes", 39.7, .02, 9.1, 40], ["bone_b", 42.2, .02, 11.4, 10], ["bowl", 44.4, .02, 7.0], ["torch_dead", 36.0, .03, 3.7, 15], ["leaves_flat", 40.6, .02, 10.7, 30], ["sack_b", 44.4, .0, 11.4, 200], ["torch_dead", 49.6, .03, 8.6, 5], ["net_web_a", 39.06, 2.70, 6.08, 0, 0, 0, 1.2], ["net_web_a", 45.06, 2.62, 6.08, 0, 0, 0, 1.2]]: callv("put", q)
	mark("arrow", 41.0, 1.45, 3.05, Vector3.BACK, .95, CHALK, .75); sound("rat_scratch_far", 43, .3, 10.3, -16, 7)
## daylight from a shaft in the ceiling
func well(x: float, z: float, h: float, to: Vector3, e: float, ang: float, fog := 2.2) -> void: bright(x, h + .44, z, .68, .68, Color(1.5, 1.75, 2.0)); beam(Vector3(x, h - .05, z), to, Color(.84, .92, 1.0), e, ang, 9, fog)
func quarters() -> void:
	# W12: six slept here. A place in the wall for each, with a name; four names are crossed out
	for i in 6: mark(["n_marla", "n_oswin", "n_bigpell", "n_littlepell", "n_quill", "n_dunmore"][i], 59.92, [2.16, 2.16, 2.16, 2.16, 1.16, 1.16][i], [8.25, 6.7, 5.3, 3.75, 8.25, 6.7][i], Vector3.LEFT, .46, Color(.40, .34, .22) if i > 3 else Color(.46, .33, .12), .95)
	for q: Array in [["bowl", 60.2, .46, 5.2], ["bedroll_a", 60.2, 1.46, 3.75, 90], ["skull", 60.2, 1.46, 6.7, -90], ["jug_b", 60.2, .46, 8.35, 10], ["trinkets", 59.90, 1.95, 5.62, -90, 0, 0, .6], ["dagger", 60.15, .47, 3.8, 90, 90], ["stool", 57.0, .20, 4.9, 30, 84], ["bowl", 57.3, .02, 6.3], ["jug_a", 58.7, .06, 6.6, 60, 88], ["apple", 60.2, 1.46, 8.2], ["net_web_a", 54.06, 2.74, 3.06, 0, 0, 0, 1.3], ["net_web_b", 60.2, 2.0, 5.3, 180], ["sack_b", 58.9, .0, 3.55, 170], ["rushes", 58.9, .01, 8.0, 20]]: callv("put", q)
	put("table", 58.0, -.17, 5.6, 72, 0, 14, 1.0, true); hammock(Vector3(55.1, 1.60, 3.75), Vector3(57.5, .12, 4.0))
	read(59.6, 1.5, 7.0, "Six places in the wall and a name over each. Oswin, Big Pell, Little Pell, Dunmore: crossed out, in the same green paint, with the same brush. Marla and Quill are not.", "Look: E", 2.4)
	well(55.2, 3.8, 3.0, Vector3(56.0, 0, 5.4), 6.5, 15)
	put("crate", 58.75, .0, 7.95, 12, 0, 0, 1, true); lamp_on(58.75, .345, 7.9, 40); put("brass_b", 58.1, .02, 7.6, 60); put("bowl", 57.9, .02, 8.15); put("bedroll_b", 56.9, .01, 8.3, 88, 0, 0, .72); put("mallet", 58.45, .365, 7.98, 160)
	read(58.5, .5, 7.8, "A lamp, trimmed today. A blanket for somebody small. The crew sleeps here when the wall is far from home.", "Look: E", 2.2)
	# W13: rushes, a fallen bed, and the ones who live here now
	well(58.1, 13.4, 3.0, Vector3(57.3, 0, 14.2), 7.0, 17)
	for q: Array in [["rushes", 56.4, .012, 14.6, 10, 0, 0, 1.1], ["rushes", 57.8, .016, 15.4, 130, 0, 0, 1.0], ["rushes", 55.6, .014, 13.4, 70, 0, 0, .9], ["pot_a", 60.2, 1.16, 14.4, 30], ["bone_b", 60.2, 1.17, 12.75, 90], ["sack_b", 56.9, .28, 16.9, 20, 8], ["jug_b", 60.2, 1.16, 17.3, 80], ["net_web_a", 54.06, 2.74, 12.06, 0, 0, 0, 1.3], ["bucket", 55.0, .16, 17.5, 40, 90], ["bowl", 58.6, .03, 14.2]]: callv("put", q)
	bump(57.0, 0, 16.9, 2.0, .3, 1.1); make_bugs(); read(57.4, .5, 14.6, "Pill bugs, big as fists. They do nothing but be somewhere else.", "Look: E", 2.0)
## a torn hammock of sailcloth; one end has come down
func hammock(a: Vector3, b: Vector3) -> void:
	var src := (Lib.mesh("sack_b").surface_get_material(0) as ShaderMaterial).duplicate() as ShaderMaterial; src.set_shader_parameter("tint", Vector3(1.05, 1.02, .92)); src.set_shader_parameter("gray", .35); src.set_shader_parameter("dust", .3); src.set_shader_parameter("wind", .4)
	var v := PackedVector3Array(); var u := PackedVector2Array(); var c := PackedColorArray(); var n := PackedVector3Array(); var ix := PackedInt32Array(); var d := b - a; var side := Vector3(-d.z, 0, d.x).normalized(); var nu := 26; var nw := 11; var r := FastNoiseLite.new(); r.frequency = .35; r.seed = 5
	for i in nu + 1:
		var t := i / float(nu); var w := .05 + .34 * sin(PI * clampf(t * .94 + .03, 0, 1)) ** .6
		for j in nw + 1:
			var s := j / float(nw) * 2 - 1; var edge := 1 + .16 * r.get_noise_2d(i * 1.3, s * 40) * absf(s); var p := a + d * t + side * s * w * edge; p.y += -.42 * sin(PI * t) * (1 - .55 * s * s) + .035 * r.get_noise_2d(i * 2.0, j * 3.0) + .10 * s * s * sin(PI * t); p.y = maxf(p.y, .04 + .02 * absf(r.get_noise_2d(i * 3, j * 3))); v.append(p); u.append(Vector2(.30 + .38 * t, .42 + .20 * s)); c.append(Color(.12 * sin(PI * t), .25, .25))
	for i in v.size():
		var x := i / (nw + 1); var y := i % (nw + 1); var du := v[mini(x + 1, nu) * (nw + 1) + y] - v[maxi(x - 1, 0) * (nw + 1) + y]; var dv := v[x * (nw + 1) + mini(y + 1, nw)] - v[x * (nw + 1) + maxi(y - 1, 0)]; n.append(-du.cross(dv).normalized() if du.cross(dv).y < 0 else du.cross(dv).normalized())
	for i in nu:
		for j in nw:
			if (i in [15, 16, 17] and j in [2, 3, 4]) or (i in [19, 20, 21, 22] and j > 8) or (i in [8, 9] and j < 2): continue # holes and tears
			var q := i * (nw + 1) + j; ix.append_array([q, q + nw + 1, q + 1, q + 1, q + nw + 1, q + nw + 2])
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[0] = v; arr[1] = n; arr[Mesh.ARRAY_TEX_UV] = u; arr[Mesh.ARRAY_COLOR] = c; arr[Mesh.ARRAY_INDEX] = ix; var st := SurfaceTool.new(); var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr); st.create_from(m, 0); st.generate_tangents(); var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.material_override = src; add_child(mi)
func bug_mesh() -> ArrayMesh:
	var v := PackedVector3Array(); var ix := PackedInt32Array(); var nl := 27; var nr := 9
	for i in nl + 1:
		var t := i / float(nl) * 2 - 1; var w := sqrt(maxf(0, 1 - t * t * .98)); var seg := fposmod((t + 1) * 4.5, 1.0); w *= .90 + .13 * seg
		for j in nr + 1: var a := PI * j / nr; v.append(Vector3(cos(a) * .040 * w, sin(a) * .036 * w + .006, t * .062))
	for i in nl:
		for j in nr: var q := i * (nr + 1) + j; ix.append_array([q, q + 1, q + nr + 1, q + 1, q + nr + 2, q + nr + 1])
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); for p in v: st.add_vertex(p)
	for i in ix: st.add_index(i)
	st.generate_normals(); return st.commit()
func make_bugs() -> void:
	var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.mesh = bug_mesh(); var k := StandardMaterial3D.new(); k.albedo_color = Color(.075, .080, .092); k.roughness = .42; k.metallic_specular = .6; k.cull_mode = BaseMaterial3D.CULL_DISABLED; m.instance_count = 42; bugs = MultiMeshInstance3D.new(); bugs.multimesh = m; bugs.material_override = k; bugs.custom_aabb = AABB(Vector3(54, -.2, 12), Vector3(6, 1, 6)); add_child(bugs)
	var r := RandomNumberGenerator.new(); r.seed = 9
	for i in 42:
		var p := Vector3(r.randf_range(54.4, 59.5), .0, r.randf_range(12.4, 17.6)); if i % 3 > 0: p = Vector3(clampf(57.6 + r.randfn(0, .8), 54.4, 59.5), 0, clampf(14.6 + r.randfn(0, .7), 12.4, 17.6))
		bug.append([p, r.randf() * TAU, r.randf_range(.8, 1.3), r.randf() * 9, 0.0]); set_bug(i)
func set_bug(i: int) -> void: var b: Array = bug[i]; bugs.multimesh.set_instance_transform(i, Transform3D(Basis(Vector3.UP, b[1]).scaled(Vector3.ONE * b[2]), b[0] + Vector3(0, .018, 0)))
func run_bugs(dt: float) -> void:
	var pp := player.global_position; if pp.distance_to(Vector3(57, 0, 15)) > 12: return
	for i in bug.size():
		var b: Array = bug[i]; var v: Vector3 = b[0] - pp; v.y = 0; var d := v.length(); b[3] -= dt; var want := 0.0; var fear := 3.4 if player.lantern_on else 1.3
		if d < fear: want = 1.7; var a := atan2(v.x, v.z) + sin(i * 2.7) * .7; b[1] = lerp_angle(b[1], a, 1 - exp(-9 * dt)); b[3] = .5
		elif b[3] < 0: b[3] = randf_range(.6, 4); b[1] += randf_range(-1.6, 1.6); b[4] = .12 if randf() < .5 else 0.0
		b[4] = move_toward(b[4], want, dt * (9.0 if want > 0 else 1.2)); if b[4] < .01: continue
		var q: Vector3 = b[0] + Vector3(sin(b[1]), 0, cos(b[1])) * float(b[4]) * dt; var w := Vector3(clampf(q.x, 54.25, 59.72), 0, clampf(q.z, 12.25, 17.72)); if w != q: b[1] += dt * 6 * (1 if i % 2 else -1)
		b[0] = w; set_bug(i)
# ------------------------------------------------------------------ W14: the joke
func w14() -> void:
	door = AnimatableBody3D.new(); (door as AnimatableBody3D).sync_to_physics = false; door.position = Vector3(50.72, .015, 15.89); add_child(door); var wd := (world.mat_of("wood") as ShaderMaterial).duplicate() as ShaderMaterial
	for q: String in ["tone_a", "tone_b", "tone_c"]: wd.set_shader_parameter(q, Vector3(.62, .50, .34))
	wd.set_shader_parameter("damp", 0.0); wd.set_shader_parameter("dust", 0.0)
	for i in 5: slab(wd, Vector3(.05, 2.26, .236), Vector3(0, 1.135, .12 + i * .242), door)
	for y: float in [.42, 1.18, 1.92]: slab(wd, Vector3(.045, .15, 1.16), Vector3(.047, y, .605), door); slab(wd, Vector3(.045, .15, 1.16), Vector3(-.047, y, .605), door)
	var ir := world.mat_of("iron")
	for y: float in [.42, 1.92]: slab(ir, Vector3(.012, .05, .62), Vector3(.076, y, .33), door)
	slab(ir, Vector3(.05, .16, .03), Vector3(.09, 1.18, 1.06), door); var c := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = Vector3(.10, 2.26, 1.2); c.shape = bx; c.position = Vector3(0, 1.13, .605); door.add_child(c)
	for s: float in [-1.0, 1.0]: for y: float in [.7, 1.7]: slab(wd, Vector3(.05, .10, .10), Vector3(51.34, y, 16.5 + s * .70)) # pegs in the new frame
	# the sack waits under the ceiling
	sack = Node3D.new(); sack.position = Vector3(49.62, 2.60, 16.5); add_child(sack); var sm := Lib.inst("sack_a", Vector3(0, -1.72, 0), 20, .74); sack.add_child(sm); var rp := MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.top_radius = .012; cy.bottom_radius = .012; cy.height = 1.30; cy.radial_segments = 6; rp.mesh = cy; rp.position.y = -.65; rp.material_override = world.mat_of("hemp"); sack.add_child(rp); sack.rotation_degrees.z = -82
	lamp_on(53.35, .02, 17.45, 10); candle(45.72, .0, 18.0, .09); candle(45.62, .0, 18.22, .05); mark("face", 45.05, 1.45, 17.9, Vector3.RIGHT, 1.7, CHALK, .85); read(45.3, 1.5, 17.9, "A laughing face with ears. HA HA. ONLY SAND. BIG BABY.", "Read: E", 2.8)
	for q: Array in [["mallet", 45.7, .02, 20.2, 30], ["saw", 46.0, .09, 20.5, 60, 0, 90], ["apple", 46.2, .02, 19.9]]: callv("put", q)
	var u := {}; u = use(50.9, 1.2, 16.6, "Open: E", func() -> void: spots.erase(u); open_door(), 2.3)
func open_door() -> void:
	Sfx.at(self, "door_open_creak", Vector3(50.7, 1.2, 16.4), -6, 1.25); var tw := create_tween(); tw.tween_property(door, "rotation_degrees:y", -104.0, .55).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN); tw.parallel().tween_callback(func() -> void: sack_t = 0.0).set_delay(.28)
	tw.tween_callback(func() -> void: Sfx.at(self, "impact_wood", Vector3(50, 1.2, 15.8), -4))
func swing_sack(dt: float) -> void:
	var t0 := sack_t; sack_t += dt; sack.rotation_degrees.z = -82.0 * cos(2.65 * sack_t) * exp(-.17 * sack_t) + sin(sack_t * 5) * 1.5 * exp(-.3 * sack_t); sack.rotation_degrees.x = 6 * sin(sack_t * 1.9) * exp(-.15 * sack_t)
	if t0 < .80 and sack_t >= .80 and player:
		Sfx.at(self, "throw_whoosh", Vector3(50.6, 1.6, 16.5), 2, .6); var p := player.global_position
		if p.x > 48.6 and p.x < 52.35 and absf(p.z - 16.5) < .85 and player.crouch < .5:
			var res := player.hurt(5, Vector3.RIGHT, "hit", null); player.velocity += Vector3(4.2, 1.2, 0); Sfx.at(self, "impact_cloth", p + Vector3(0, 1.5, 0), 5, .7); Fx.burst(self, p + Vector3(-.2, 1.5, 0), Vector3.RIGHT, "dust"); main.flags["west_nose"] = true
			if res == "hit": get_tree().create_timer(1.4).timeout.connect(func() -> void: say("A sack of sand, full in the face. Somewhere far off, somebody small is laughing.", 5); Sfx.at(self, "kobold_idle", Vector3(55, 1, 10), -6, 1.2, 40))
		else: say("A sack of sand swings past, with great force, at nobody.")
# ------------------------------------------------------------------ W15: the roof listens
func w15() -> void:
	for q: Array in [[24.35, 8.5, 1.05, .10, 24], [24.6, 8.75, .5, .07, -40], [24.0, 8.3, .4, .06, 70]]: bright(q[0], 2.985, q[1], q[2], q[3], Color(1.5, 1.75, 2.0), q[4])
	beam(Vector3(24.35, 2.9, 8.5), Vector3(24.6, 0, 9.7), Color(.74, .86, 1.0), 9.0, 19, 9, 2.6); mist(24.4, 1.4, 9.0, 4, 2.6, 4, .05)
	lamp_on(27.2, 1.50, 5.2, 15); slab(world.mat_of("hemp"), Vector3(.012, .80, .012), Vector3(27.2, 2.28, 5.2))
	bump(24.6, 0, 10.1, 1.7, .55, 1.0); bump(19.2, 0, 4.4, 1.1, .4, .8); bump(28.9, 0, 10.9, .9, .3, .7); for q: Array in [[22.4, 5.55], [22.45, 10.95], [26.6, 5.25], [26.65, 10.75]]: bump(q[0], 0, q[1], .2, 2.3, .2)
	mark("roof", 29.94, 1.75, 6.9, Vector3.LEFT, 1.45, Color(.46, .33, .12), .85); read(29.8, 1.7, 6.9, "Painted, with care: walk soft. the roof is listening.", "Read: E", 2.4)
	for q: Array in [["net_web_a", 18.06, 2.6, 3.06, 0, 0, 0, 1.2], ["spade", 28.2, .10, 10.3, 60, 0, 86], ["bone_b", 20.6, .02, 10.9, 50]]: callv("put", q)
	read(20.4, .2, 5.3, "A snake's skin, dry as paper, in one piece. Whoever left it has grown.", "Look: E", 2.0); near(20.2, 0, 5.2, 1.9, func() -> void: Sfx.at(self, "crab_spider_sig_hiss", Vector3(18.9, .2, 4.2), -3, 1.5, 12))
	near(24.4, .5, 7.6, 3.0, fall, false); sound("root_creak", 24.4, 3, 8, -14, 9)
	mark("wait", 18.6, 1.54, 23.87, Vector3.FORWARD, .92, Color(.46, .33, .12), .9); put("bench", 18.9, 0, 23.58, 0, 0, 0, 1, true); put("bench", 17.1, 0, 23.60, 2, 0, 0, 1, true); put("skull", 16.8, .41, 23.60, 170); read(18.6, 1.4, 23.7, "WAIT HERE UNTIL CALLED. The bench is worn in four places. Somebody is still waiting.", "Read: E", 2.4)
	put("torch_dead", 22.0, .03, 16.4, 80); put("rushes", 22.6, .01, 20.6, 0, 0, 0, .7)
func fall() -> void:
	if randf() < .35: return
	var p := Vector3(player.global_position.x + randf_range(-1.6, 1.6), 2.3, player.global_position.z + randf_range(-1.4, 1.4)); p.x = clampf(p.x, 21.5, 27.5); p.z = clampf(p.z, 4.5, 11); Sfx.at(self, "root_creak", p, -2, .8)
	for i in 3: Fx.burst(self, p + Vector3(randf_range(-.4, .4), .1, randf_range(-.4, .4)), Vector3.DOWN, "dust")
	if falls < 7: falls += 1; var s := loose("stone_" + ["b", "c", "e"][randi() % 3], p.x, p.y, p.z, randf() * 360, 3.0, "stone", 0.0, .16 + randf() * .10); s.sleeping = false
# ------------------------------------------------------------------ W16: where the Third Share asked its questions
func w16() -> void:
	bright(7.25, 3.84, 22.05, .7, .7, Color(1.7, 1.95, 2.2)); beam(Vector3(7.2, 3.36, 22.1), Vector3(4.2, 1.25, 22.52), Color(.90, .95, 1.0), 8.5, 24, 8, 2.4); beam(Vector3(7.28, 3.36, 22.05), Vector3(8.6, .0, 22.6), Color(.74, .86, 1.0), 5.0, 22, 8, 1.2)
	mist(6.4, 1.6, 22.3, 5, 3.4, 4, .045); mist(7.5, -3.6, 22, 2.8, 4, 2.8, .08, Color(.55, .62, .66))
	mark("judge", 3.99, 1.52, 22.5, Vector3.RIGHT, 1.15, CHALK, .85); mark("turn", 4.98, .72, 22.62, Vector3.RIGHT, .55, CHALK, .8, -6); mark("bored", 4.3, .96, 22.45, Vector3.UP, .74, Color(.42, .40, .36), .8, 90); mark("button", 4.35, 1.03, 23.22, Vector3.BACK, .62, COAL, .9); mark("king", 4.35, .60, 23.20, Vector3.BACK, .62, CHALK, .8); mark("who", 3.98, 1.80, 22.45, Vector3.RIGHT, .95, Color(.10, .09, .08), .8); mark("corvin", 4.35, .60, 21.81, Vector3.FORWARD, .8, CHALK, .7)
	read(5.0, 1.3, 22.5, "A chair of prison stone, dragged up here for a small king. Forty years of wits have written on it.\nThere is a button under the left hand. It does nothing now. The floor is already open.", "Look: E", 2.6)
	mark("score", 14.87, 1.98, 25.15, Vector3.LEFT, 1.32, Color(.05, .07, .05), .9); read(14.7, 1.9, 25.15, "Two rows of strokes. TAKEN ON: six. TURNED AWAY: thirty-eight.", "Read: E", 2.6)
	for q: Array in [["net_web_a", 3.62, 2.86, 21.86, 62, 0, 0, .9], ["net_web_a", 4.1, 2.32, 21.80, 0, 0, 0, .8], ["net_web_a", 3.08, 3.1, 18.08, 0, 0, 0, 1.5], ["net_web_a", 14.9, 3.1, 18.08, -90, 0, 0, 1.5], ["net_web_b", 5.0, 1.24, 23.0, 90, 0, 0, .7], ["bones_a", 7.9, -5.98, 21.4, 30], ["ribs", 6.9, -5.7, 22.6, 80], ["skull", 8.3, -5.96, 22.9, 200], ["clothes_a", 7.3, -5.95, 21.9, 30], ["stool", 11.9, .0, 25.9, 40], ["stool", 12.6, .19, 26.2, 110, 90], ["candle_c", 4.95, .02, 24.25, 10], ["rushes", 12.8, .03, 19.4, 0, 0, 0, .8], ["bone_a", 10.2, .04, 24.5, 70]]: callv("put", q)
	for q: Array in [[4.98, .34, 23.32, .10], [4.90, .34, 21.72, .06], [5.02, .34, 21.85, .12], [4.78, 1.27, 21.95, .07]]: candle(q[0], q[1], q[2], q[3])
	shade(put("shield_a", 14.72, .05, 18.9, -90, -12), Vector3(.8, .8, .75), .3)
	climb(Vector3(6.45, -5.95, 23.0), Vector3(5.2, .05, 23.95), "Climb the rope: E"); bump(4.32, 0, 22.5, 1.5, .95, 1.4); find(8.2, -5.7, 21.6, "silver", 7, "Seven silver pieces, in the hand of one who was turned away.", null)
	# a piece of wall that is a door, and hates it
	secret = AnimatableBody3D.new(); (secret as AnimatableBody3D).sync_to_physics = false; secret.position = Vector3(6.96, .02, 18.20); add_child(secret); slab(world.mat_of("wood"), Vector3(1.05, 2.02, .06), Vector3(.545, 1.03, -.05), secret); var y := .03; var r := RandomNumberGenerator.new(); r.seed = 4
	while y < 1.95:
		var h := r.randf_range(.16, .27); var x := .02
		while x < .98: var w := minf(r.randf_range(.18, .42), 1.05 - x); var s := slab(world.mat_of("rubble"), Vector3(w - .03, h - .03, .09), Vector3(x + w / 2, y + h / 2, .03 + r.randf_range(-.015, .03)), secret); s.rotation_degrees = Vector3(r.randf_range(-4, 4), r.randf_range(-4, 4), r.randf_range(-3, 3)); x += w
		y += h
	var c := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = Vector3(1.05, 2.04, .18); c.shape = bx; c.position = Vector3(.545, 1.02, 0); secret.add_child(c); secret.rotation_degrees.y = 3.5
	var u := {}; open_secret = func() -> void:
		if not spots.has(u): return
		spots.erase(u); Sfx.at(self, "door_secret_fall", Vector3(7.5, 1, 18), 0); say("Stones glued to a plank. The wall opens like a cupboard."); for i in 3: Fx.burst(self, Vector3(7 + i * .4, 1.9, 18.2), Vector3.DOWN, "dust")
		var tw := create_tween(); tw.tween_property(secret, "rotation_degrees:y", 96.0, 1.1).set_trans(Tween.TRANS_QUAD)
	u.merge(use(7.5, 1.2, 18.25, "Push the wall: E", open_secret, 1.9)); spots[spots.size() - 1] = u
	sound("wind_tunnel_far", 7.4, -4, 22, -16, 9)
# ------------------------------------------------------------------ W17: the store of the company
func w17() -> void:
	mark("plan", 7.6, 1.66, 6.14, Vector3.BACK, 1.62, COAL, .92); read(7.6, 1.6, 6.3, "Their plan of the whole place, five floors deep. OURS. OURS. Half ours. A question mark.\nThe last floor is crossed out so hard that the board has split.", "Look: E", 2.8)
	for q: Array in [["fox", 11.60, .52, 7.3, Vector3.LEFT, .9, 0], ["fox", 11.62, 1.06, 7.2, Vector3.LEFT, .7, 8], ["fox", 11.1, .12, 9.6, Vector3.UP, .9, 30], ["fox", 11.6, .5, 8.8, Vector3.LEFT, .7, -8]]: mark(q[0], q[1], q[2], q[3], q[4], q[5], Color(.20, .85, .68), .25, q[6], .55)
	lamp(11.2, .8, 8.0, Color(.25, .9, .72), .22, 3.6, false, .1, 1.3, 0); lamp(10.9, .3, 9.7, Color(.25, .9, .72), .10, 2.2, false, 0, 1.3, 0); read(11.4, .8, 8.0, "Wet wood gone rotten. It shines by itself, a little. Best with the lantern off.", "Look: E", 2.2)
	for q: Array in [["pot_a", 11.7, .47, 6.95, 30], ["vase_a", 11.0, .11, 10.6, 60, 88], ["jug_a", 10.6, .05, 8.6, 20, 90], ["bowl", 10.9, .03, 11.2], ["basket", 4.0, .01, 7.1, 40], ["chest", 3.75, .0, 9.0, 90], ["wreck_2", 4.1, .02, 10.7, 20], ["bowl", 6.1, 1.005, 8.2, 0], ["bowl", 7.0, 1.005, 9.9], ["goblet", 7.35, 1.07, 9.7, 40, 84], ["net_web_a", 3.06, 2.72, 6.08, 0, 0, 0, 1.4], ["net_web_a", 11.94, 2.72, 6.08, -90, 0, 0, 1.3], ["stool", 5.2, .0, 11.2, 15]]: callv("put", q)
	candle(6.3, 1.0, 8.6, .13); candle(6.45, 1.0, 8.72, .06)
	bump(11.75, 0, 8.6, .4, 1.8, 4.6); read(3.9, .5, 9.0, "The chest was opened with an axe, by somebody who had the key.", "Look: E", 2.0)
	# the hollow foot of the table
	var plate := slab(world.mat_of("stone"), Vector3(.30, .27, .05), Vector3(9.12, .36, 10.325)); plate.rotation_degrees.z = 1.5
	slab(world.mat_of("char"), Vector3(.27, .24, .012), Vector3(9.12, .36, 10.312))
	if taken.has("west_leg"): plate.position = Vector3(9.35, .03, 10.62); plate.rotation_degrees = Vector3(88, 20, 0); return
	var u := {}; u = use(9.12, .40, 10.45, "Feel along the stone: E", func() -> void:
		spots.erase(u); Sfx.at(self, "scrape_stone", plate.position, 0, 1.2); var tw := create_tween(); tw.tween_property(plate, "position", Vector3(9.35, .03, 10.62), .5).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT); tw.parallel().tween_property(plate, "rotation_degrees", Vector3(88, 20, 0), .4)
		ring_ = MeshInstance3D.new(); var t := TorusMesh.new(); t.inner_radius = .016; t.outer_radius = .023; ring_.mesh = t; var m := StandardMaterial3D.new(); m.metallic = .3; m.roughness = .25; m.emission_enabled = true; ring_.material_override = m; ring_.position = Vector3(9.10, .30, 10.345); ring_.rotation_degrees = Vector3(70, 0, 0); add_child(ring_)
		get_tree().create_timer(.7).timeout.connect(func() -> void: loot()), 2.1)
func loot() -> void:
	var u := {}; say("A hollow in the foot of the table. Everybody looked on it. Nobody looked in it.")
	u = use(9.12, .36, 10.45, "Take: E", func() -> void:
		spots.erase(u); taken["west_leg"] = 1; give("silver", 50); give("healing potion", 1); give("ring with rainbow enamel", 1); Sfx.ui(main, "coins_spill", -6); if ring_: ring_.queue_free(); ring_ = null
		say("Fifty silver pieces, a potion that is still red, and a brass ring with bands of enamel in every colour.\nIt feels as if it were waiting for you to arrive somewhere.", 8), 2.1)
# ------------------------------------------------------------------ every frame
func tick(dt: float) -> void:
	var tm := Time.get_ticks_msec() * .001
	for q: Array in breath: var k := fposmod(q[1] + tm * .055, 1.0); var f: FogVolume = q[0]; f.position.x = 20.0 + 13.0 * k; f.position.y = .50 - .22 * k; (f.material as FogMaterial).density = .15 * sin(PI * k)
	if ring_: (ring_.material_override as StandardMaterial3D).albedo_color = Color.from_hsv(fposmod(tm * .15, 1), .7, .8); (ring_.material_override as StandardMaterial3D).emission = Color.from_hsv(fposmod(tm * .15, 1), .8, .25)
	if not player: return
	if sack_t >= 0 and sack_t < 25: swing_sack(dt)
	run_bugs(dt); var pp := player.global_position; lean = lean + dt if absf(pp.x - 7.5) < .55 and pp.z > 18.2 and pp.z < 18.95 and player.is_on_wall() else 0.0
	if lean > .7: lean = -99; open_secret.call()
