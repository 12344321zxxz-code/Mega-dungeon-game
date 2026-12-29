extends Node3D
class_name Zone
## One part of the level, dressed by hand. scripts/zones/<name>.gd extends this and fills build().
## Everything here can be used from build(); see tools/level/zones/README.md
static var spots: Array[Dictionary] = []      # things you can read or use: {p, r, hint, text | call, node}
static var taken := {}                        # finds that are gone, by place (kept in the save file)
static var bag := {}                          # what the player carries: "copper": 12, "potion": 1 …
var main: Node; var world: World; var player: Player; var flicker: Array = []; var watch: Array = []
func build() -> void: pass
func tick(_dt: float) -> void: pass
func start(m: Node, w: World) -> void: main = m; world = w; build()
func _process(dt: float) -> void:
	var tm := Time.get_ticks_msec() * .001
	for f: Array in flicker: if is_instance_valid(f[0]): f[0].light_energy = f[1] * (1 + f[2] * .30 * sin(tm * 9.7 + f[3]) * sin(tm * 6.1 + f[3] * 2) + f[2] * .10 * sin(tm * 23 + f[3]))
	if player:
		for q: Dictionary in watch.duplicate():
			if player.global_position.distance_to(q.p) < q.r and absf(player.global_position.y - q.p.y) < 2.6: 
				if q.once: watch.erase(q)
				if q.once or Time.get_ticks_msec() - int(q.get("last", -99999)) > 4000: q.last = Time.get_ticks_msec(); q.call.call()
	tick(dt)
# ---- things
static func has(id: String) -> bool: return ResourceLoader.exists("res://assets/models/%s.glb" % id)
## a model without weight. solid = the player bumps into it. far = metres until it is no longer drawn
func put(id: String, x: float, y: float, z: float, yaw := 0.0, pitch := 0.0, roll := 0.0, sc := 1.0, solid := false, far := 30.0) -> MeshInstance3D:
	if not has(id): push_warning("no model " + id); return MeshInstance3D.new()
	var m := Lib.inst(id, Vector3(x, y, z), yaw, sc, pitch, roll); var big := (m.mesh.get_aabb().size * sc).length() if m.mesh else 1.0; m.visibility_range_end = minf(far, 9 + big * 22) if far > 0 else 60.0; m.layers = 1 # small things vanish earlier
	if big < .42: m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)
	if solid: var b := StaticBody3D.new(); var c := CollisionShape3D.new(); c.shape = m.mesh.create_convex_shape(true, true); b.add_child(c); m.add_child(b)
	return m
func many(l: Array) -> void: for q: Array in l: callv("put", q)
## change colour of one placed model only: tint, 0..1 grey, 0..1 dust
func shade(m: MeshInstance3D, tint: Vector3, gray := 0.0, dust := -1.0) -> MeshInstance3D:
	for i in m.mesh.get_surface_count():
		var s := m.mesh.surface_get_material(i) as ShaderMaterial; if not s: continue
		s = s.duplicate(); s.set_shader_parameter("tint", tint); s.set_shader_parameter("gray", gray); if dust >= 0: s.set_shader_parameter("dust", dust)
		m.set_surface_override_material(i, s)
	return m
## a thing with weight that can be lifted, thrown, kicked, broken
func loose(id: String, x: float, y: float, z: float, yaw := 0.0, kg := 5.0, mat := "wood", breaks := 7.0, sc := 1.0) -> Prop: return Prop.make(self, id, Vector3(x, y, z), yaw, kg, mat, breaks, sc)
# ---- light
func lamp(x: float, y: float, z: float, col: Color, e: float, reach: float, shadow := false, flick := 0.0, att := 1.3, fog := .5) -> OmniLight3D:
	var o := world.omni(Vector3(x, y, z), col, e, reach, att, shadow, fog); o.reparent(self); o.distance_fade_enabled = true; o.distance_fade_begin = 26; o.distance_fade_length = 8; o.distance_fade_shadow = 13; o.shadow_caster_mask = 1 | 4
	if flick > 0: flicker.append([o, e, flick, x * 3.1 + z]); 
	return o
func beam(from: Vector3, to: Vector3, col: Color, e: float, angle: float, reach: float, fog := 1.5) -> SpotLight3D: var s := world.spot(from, to, col, e, angle, reach, fog); s.reparent(self); s.distance_fade_enabled = true; s.distance_fade_begin = 30; s.distance_fade_shadow = 16; s.shadow_caster_mask = 1 | 4; return s
func candle(x: float, y: float, z: float, h := .13, light := .0) -> void: world.candle(Vector3(x, y, z), h, x * 3.1 + z); if light > 0: lamp(x, y + h + .16, z, Color(1, .77, .52), light, 4.0, false, .25, 1.5)
func flames(x: float, y: float, z: float, w := .3, h := .4, n := 3) -> void: for i in n: world.flame(Vector3(x + w * .35 * sin(i * 2.4), y, z + w * .35 * cos(i * 2.1)), w * (1 - .1 * i), h * (1 - .15 * (i % 3)), x + i * 1.7, .45, 2.4)
func mist(x: float, y: float, z: float, sx: float, sy: float, sz: float, dens := .03, col := Color(.80, .87, .92)) -> FogVolume: var f := FogVolume.new(); f.shape = RenderingServer.FOG_VOLUME_SHAPE_BOX; f.size = Vector3(sx, sy, sz); f.position = Vector3(x, y, z); var m := FogMaterial.new(); m.density = dens; m.edge_fade = .7; m.height_falloff = 1.0; m.albedo = col; f.material = m; add_child(f); return f
# ---- writing on stone. tex = file in assets/decals (made with tools/graffiti.py). dir = direction in which the wall looks. glow: 0 = paint or chalk, more = shines by itself
static var shines := {}
## a decal's own light ignores see-through parts, so it needs the shape on black
static func shine(tex: String) -> Texture2D:
	if not shines.has(tex):
		var im: Image = (load("res://assets/decals/%s.png" % tex) as Texture2D).get_image(); im = im.duplicate(); if im.is_compressed(): im.decompress()
		im.clear_mipmaps(); im.convert(Image.FORMAT_RGBA8); var e := Image.create_empty(im.get_width(), im.get_height(), false, Image.FORMAT_RGBA8); e.fill(Color.BLACK); e.blend_rect(im, Rect2i(Vector2i.ZERO, im.get_size()), Vector2i.ZERO); e.resize(maxi(8, im.get_width() / 2), maxi(8, im.get_height() / 2)); e.generate_mipmaps(); shines[tex] = ImageTexture.create_from_image(e)
	return shines[tex]
func scrawl(tex: String, x: float, y: float, z: float, dir: Vector3, w: float, h: float, col := Color(.8, .78, .72), strength := .8, glow := 0.0, turn := 0.0) -> Decal:
	var d := Decal.new(); d.texture_albedo = load("res://assets/decals/%s.png" % tex); d.size = Vector3(w, .5, h); d.modulate = col; d.albedo_mix = strength; d.position = Vector3(x, y, z); d.upper_fade = .2; d.lower_fade = .2; d.normal_fade = .4
	var up := Vector3.UP if absf(dir.y) < .9 else Vector3.FORWARD; d.basis = Basis(up.cross(dir).normalized(), dir.normalized(), -up).orthonormalized(); d.rotate_object_local(Vector3.UP, deg_to_rad(turn))
	var bright := maxf(col.r, maxf(col.g, col.b)) > .35; if glow > 0 or bright: d.texture_emission = shine(tex)
	d.emission_energy = glow if glow > 0 else (.035 if bright else 0.0); d.distance_fade_enabled = true; d.distance_fade_begin = 34; add_child(d); return d
# ---- sound
func sound(id: String, x: float, y: float, z: float, db := -6.0, reach := 14.0) -> AudioStreamPlayer3D: return Sfx.loop_at(self, id, Vector3(x, y, z), db, reach)
# ---- creatures. peaceful ones do not attack; talk = key in data/talk.json
func mob(id: String, x: float, y: float, z: float, yaw := 0.0, peaceful := false, talk := "") -> Mob: var m := Mob.spawn(main, id, Vector3(x, y, z), deg_to_rad(yaw)); m.peaceful = peaceful; m.talk_id = talk; return m
# ---- use, read, find, notice
func read(x: float, y: float, z: float, text: String, hint := "Read: E", r := 2.2) -> Dictionary: var d := {"p": Vector3(x, y, z), "r": r, "hint": hint, "text": text}; spots.append(d); return d
func use(x: float, y: float, z: float, hint: String, call: Callable, r := 2.0) -> Dictionary: var d := {"p": Vector3(x, y, z), "r": r, "hint": hint, "call": call}; spots.append(d); return d
## something to take. node (optional) disappears
func find(x: float, y: float, z: float, what: String, n: int, text: String, node: Node3D = null, hint := "Take: E") -> void:
	var key := "%d_%d_%d" % [roundi(x * 4), roundi(y * 4), roundi(z * 4)]
	if taken.has(key):
		if node: node.queue_free()
		return
	var d := {"p": Vector3(x, y, z), "r": 1.9, "hint": hint}; d.call = func() -> void:
		spots.erase(d); taken[key] = 1; give(what, n); main.hud.tell(text, 4.5); Sfx.ui(main, "coins_spill" if what == "copper" or what == "silver" else "pickup", -8); if node: node.queue_free()
	spots.append(d)
## potions go to the belt (R), everything else in the bag (Tab)
func give(what: String, n := 1) -> void:
	if what.contains("potion") and player: player.flask += n; return
	bag[what] = int(bag.get(what, 0)) + n
## when the player comes near
func near(x: float, y: float, z: float, r: float, call: Callable, once := true) -> void: watch.append({"p": Vector3(x, y, z), "r": r, "call": call, "once": once})
## ladder, rope: takes the player from a to b (and back when used at b)
func climb(a: Vector3, b: Vector3, hint := "Climb: E") -> void:
	use(a.x, a.y + 1.2, a.z, hint, func() -> void: go_up(a, b), 1.7); use(b.x, b.y + .6, b.z, hint, func() -> void: go_up(b, a), 1.7)
func go_up(a: Vector3, b: Vector3) -> void:
	if player.frozen: return
	player.frozen = true; player.velocity = Vector3.ZERO; player.set_physics_process(false); var tw := create_tween(); var mid := Vector3(a.x, b.y + .15, a.z) if b.y > a.y else Vector3(b.x, a.y + .15, b.z); var l := a.distance_to(mid)
	tw.tween_property(player, "global_position", a, .25); tw.tween_property(player, "global_position", mid, maxf(.2, l / 1.5)); tw.tween_property(player, "global_position", b, maxf(.2, mid.distance_to(b) / 1.8)); tw.tween_callback(func() -> void: player.set_physics_process(true); player.frozen = false)
	for i in int(maxf(l, mid.distance_to(b)) / .75): get_tree().create_timer(.25 + i * .5).timeout.connect(func() -> void: Sfx.ui(main, "step_wood", -14, randf_range(.8, 1.1)))
func say(t: String, secs := 4.0) -> void: main.hud.tell(t, secs)
