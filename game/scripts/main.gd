extends Node3D
class_name Main
## The game: world, player, creatures, talk, menu. "F9" runs the speed test.
var world: World; var player: Player; var hud: Hud; var flags := {}; var talk_with: Mob; var node_ := ""; var TALK: Dictionary; var look: Object; var look_spot := {}; var spawn_at := Vector3(192, .3, 48.6); var spawn_yaw := 86.0; var amb := {}; var quality := 1; var benching := false; var room_k := 0.0; var bot := false
const KEYS := {"fwd": [KEY_W, KEY_UP], "back": [KEY_S, KEY_DOWN], "left": [KEY_A, KEY_LEFT], "right": [KEY_D, KEY_RIGHT], "run": [KEY_SHIFT], "jump": [KEY_SPACE], "crouch": [KEY_C, KEY_CTRL], "kick": [KEY_F], "use": [KEY_E], "lantern": [KEY_Q], "drink": [KEY_R], "throw": [KEY_G], "menu": [KEY_ESCAPE], "bench": [KEY_F9], "bag": [KEY_TAB, KEY_I]}

static func keys() -> void:
	for a: String in KEYS:
		if InputMap.has_action(a): continue
		InputMap.add_action(a); for k: int in KEYS[a]: var e := InputEventKey.new(); e.physical_keycode = k as Key; InputMap.action_add_event(a, e)
	for q: Array in [["attack", MOUSE_BUTTON_LEFT], ["block", MOUSE_BUTTON_RIGHT]]: if not InputMap.has_action(q[0]): InputMap.add_action(q[0]); var e := InputEventMouseButton.new(); e.button_index = q[1]; InputMap.action_add_event(q[0], e)

func _ready() -> void:
	keys(); Sfx.buses(); var a := OS.get_cmdline_user_args(); bot = "--bot" in a; hud = Hud.new(); add_child(hud); hud.black.modulate.a = 1; hud.tell("Loading", 60); TALK = World.jload("res://data/talk.json"); await get_tree().process_frame; await get_tree().process_frame
	world = World.new(); add_child(world); add_child(load("res://scripts/dressing.gd").new()); var nr := NavigationRegion3D.new(); nr.navigation_mesh = load("res://assets/level/nav.res"); add_child(nr)
	player = Player.new(); player.position = spawn_at; player.rotation_degrees.y = spawn_yaw; add_child(player); hud.player = player; player.said.connect(func(q: String) -> void: if q == "dead": died())
	Zone.bag = {}; Zone.taken = {}; load_game()
	player.process_mode = Node.PROCESS_MODE_DISABLED   # one part after the other, with a picture between them: less memory at once, and he sees that it goes on
	for z: String in ZONES: hud.tell("Loading  %d %%" % (20 + 20 * ZONES.find(z)), 60); await get_tree().process_frame; await get_tree().process_frame; zones_in(self, world, player, [z])
	await get_tree().process_frame; player.process_mode = Node.PROCESS_MODE_INHERIT; place_saved(); people(); var ti := Timer.new(); ti.wait_time = 60; ti.autostart = true; ti.timeout.connect(save_game); add_child(ti); load_settings(); apply_quality()
	amb = {"out": Sfx.loop(self, "amb_forest", -80), "wind": Sfx.loop(self, "wind_forest", -80), "in": Sfx.loop(self, "amb_crypt", -80), "deep": Sfx.loop(self, "wind_tunnel_far", -80)}
	if DisplayServer.get_name() != "headless" and not "--bot" in a: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	var tw := create_tween(); tw.tween_property(hud.black, "modulate:a", 0.0, 1.6); hud.tell("Move: W A S D    Look: mouse    Lantern: Q\nSword: left button (hold for a heavy blow)    Guard: right button    Kick: F    Use: E    Bag: Tab", 9)
	if "--bench" in a: bench()

## the parts of the level that are dressed by hand
const ZONES := ["gate", "east", "west", "wild"]
static func zones_in(m: Node, w: World, p: Player, list: Array = ZONES) -> void:
	if "gate" in list: Zone.spots.clear()
	var only := OS.get_environment("ZONE")
	for z: String in list:
		var f := "res://scripts/zones/%s.gd" % z; if not ResourceLoader.exists(f) or (only != "" and not z in only.split(",")): continue
		var n: Zone = load(f).new(); n.name = "Zone_" + z; m.add_child(n); n.player = p; n.start(m, w)
func people() -> void:
	var g := Mob.spawn(self, "goblin", Vector3(162.9, .05, 38.2), PI); g.peaceful = true; g.talk_id = "goblin_watch"
	var b := Mob.spawn(self, "goblin_b", Vector3(158.4, .05, 39.6), PI * .8); b.peaceful = true
	for q: Array in [["bucket", 157.4, 37.1, 4.0], ["barrel", 168.3, 36.8, 26.0], ["barrel", 168.2, 38.0, 26.0], ["stone_b", 164.8, 41.0, 5.0], ["stone_c", 165.3, 40.9, 4.0]]: Prop.make(self, q[0], Vector3(q[1], .05, q[2]), randf() * 360, q[3], "stone" if str(q[0]).begins_with("stone") else "wood", 0.0 if str(q[0]).begins_with("stone") else 7.0)

func _process(dt: float) -> void:
	if not player or benching: return
	world.adapt(player.global_position, dt); var inside := World.indoors(player.global_position); room_k = move_toward(room_k, 1.0 if inside else 0.0, dt * .8); Sfx.room(room_k)
	for k: String in amb: if amb[k]: amb[k].volume_db = linear_to_db(maxf(.0001, {"out": (1 - room_k) * .35 + .04, "wind": (1 - room_k) * .22, "in": room_k * .30, "deep": room_k * .22}[k]))
	var tm := Time.get_ticks_msec() * .001
	for f: Dictionary in world.lights.fires: var l: OmniLight3D = world.get_node("fire_" + str(f.id)); l.light_energy = float(f.e) / PI * 1.3 * (1 + float(f.flicker) * .35 * sin(tm * 11 + l.position.x) * sin(tm * 7.3))
	find_use()
	if talk_with and (talk_with.hostile or talk_with.global_position.distance_to(player.global_position) > 4.5): end_talk()

func find_use() -> void:
	look = null; var h := ""; if player.lift: h = "Throw: left button or G     Put down: E"
	elif not player.frozen:
		for m in player.in_front(2.3, 22): if m.peaceful and m.talk_id != "": look = m; h = "Talk: E"; break
		if not look: var r := player.ray(2.2, 4); if not r.is_empty() and r.collider is Prop: look = r.collider; h = "Lift: E"
		if not look:
			var best := 9.0; var eye := player.cam.global_position; var fw := -player.cam.global_basis.z
			for q: Dictionary in Zone.spots:
				var v: Vector3 = q.p - eye; var l := v.length(); if l < q.r and l < best and (l < .5 or fw.dot(v / l) > .72): best = l; look_spot = q; h = q.hint
			if best > 8.9: look_spot = {}
		else: look_spot = {}
	hud.hint.text = h

func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("menu"): menu(not hud.menu.visible)
	if e.is_action_pressed("bag") and hud.box.visible == false: hud.tell(bag_text(), 6)
	if e.is_action_pressed("bench") and not benching: bench()
	if e.is_action_pressed("use") and not player.frozen and player.hp > 0:
		if player.lift: player.drop()
		elif look is Mob: begin_talk(look)
		elif look is Prop: player.grab(look)
		elif look_spot.has("text"): hud.tell(look_spot.text, clampf(str(look_spot.text).length() * .06 + 2, 3.5, 12))
		elif look_spot.has("call"): look_spot.call.call()
	if e.is_action_pressed("attack") and player and player.lift: player.throw_(); get_viewport().set_input_as_handled()

func bag_text() -> String:
	var t: Array[String] = ["Potions: %d" % player.flask]
	for k: String in Zone.bag: t.append("%s: %d" % [k.replace("_", " ").capitalize(), int(Zone.bag[k])])
	return "     ".join(t)
# ---- the game is kept every minute and when it is closed
func save_game() -> void:
	if bot or player.hp <= 0 or not player.is_on_floor(): return
	var c := ConfigFile.new(); c.set_value("g", "pos", player.position); c.set_value("g", "yaw", player.rotation_degrees.y); c.set_value("g", "hp", player.hp); c.set_value("g", "flask", player.flask); c.set_value("g", "bag", Zone.bag); c.set_value("g", "taken", Zone.taken); c.set_value("g", "flags", flags); c.save("user://game.cfg")
func load_game() -> bool:
	var c := ConfigFile.new(); if bot or c.load("user://game.cfg") != OK: return false
	Zone.bag = c.get_value("g", "bag", {}); Zone.taken = c.get_value("g", "taken", {}); flags = c.get_value("g", "flags", {}); set_meta("saved", c); return true
func place_saved() -> void:
	if not has_meta("saved"): return
	var c: ConfigFile = get_meta("saved"); player.position = c.get_value("g", "pos", spawn_at) + Vector3(0, .1, 0); player.rotation_degrees.y = c.get_value("g", "yaw", spawn_yaw); player.hp = c.get_value("g", "hp", 100.0); player.flask = c.get_value("g", "flask", 2)
func new_game() -> void: DirAccess.remove_absolute(ProjectSettings.globalize_path("user://game.cfg")); set_meta("nosave", true); get_tree().reload_current_scene()
func _notification(w: int) -> void:
	if w == NOTIFICATION_WM_CLOSE_REQUEST and player: save_game()
func begin_talk(m: Mob) -> void: talk_with = m; m.go("talk"); player.frozen = true; player.watch = m; Sfx.at(self, "goblin_idle", m.eye()); show_node("start")
func show_node(n: String) -> void:
	if n == "end": end_talk(); return
	node_ = n; var d: Dictionary = TALK[talk_with.talk_id][n]; if d.has("set"): flags[d.set] = true
	Sfx.at(self, "goblin_idle", talk_with.eye(), -2); hud.talk(str(TALK[talk_with.talk_id].get("name", "Goblin watchman")), d.say, d.opt, func(i: int) -> void: show_node(d.opt[i][1]))
func end_talk() -> void:
	hud.close(); player.frozen = player.hp <= 0; player.watch = null
	if talk_with and talk_with.state == "talk": talk_with.go("notice")
	talk_with = null

func died() -> void:
	hud.tell("You died.", 5); var tw := create_tween(); tw.tween_interval(1.6); tw.tween_property(hud.black, "modulate:a", 1.0, 1.4); tw.tween_callback(revive); tw.tween_property(hud.black, "modulate:a", 0.0, 1.5)
func revive() -> void:
	player.hp = 100; player.stamina = 100; player.flask = 2; player.frozen = false; player.position = spawn_at; player.velocity = Vector3.ZERO; player.rotation_degrees.y = spawn_yaw
	for m in Mob.all.duplicate(): if m.state != "dead": m.position = m.home; m.hp = m.d.hp; m.go("idle"); m.hostile = false

# ---- menu and settings
func menu(on: bool) -> void:
	hud.menu.visible = on; get_tree().paused = false; player.frozen = on or talk_with != null or player.hp <= 0; Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if on else Input.MOUSE_MODE_CAPTURED
	for c in hud.menu_box.get_children(): c.queue_free()
	if not on: save_settings(); return
	var bt := func(t: String, f: Callable) -> void: var b := Button.new(); b.text = t; b.add_theme_font_size_override("font_size", 22); b.custom_minimum_size = Vector2(420, 46); b.pressed.connect(f); hud.menu_box.add_child(b)
	bt.call("Continue", func() -> void: menu(false)); bt.call("Picture quality: " + ["Low", "Medium", "High"][quality], func() -> void: quality = (quality + 1) % 3; apply_quality(); menu(true))
	var l := hud.lab(18); l.text = "Mouse speed"; hud.menu_box.add_child(l); var s := HSlider.new(); s.min_value = .0006; s.max_value = .006; s.step = .0001; s.value = player.sens; s.value_changed.connect(func(v: float) -> void: player.sens = v); hud.menu_box.add_child(s)
	var l2 := hud.lab(18); l2.text = "Brightness"; hud.menu_box.add_child(l2); var s2 := HSlider.new(); s2.min_value = .7; s2.max_value = 1.8; s2.step = .02; s2.value = world.exposure; s2.value_changed.connect(func(v: float) -> void: world.exposure = v); hud.menu_box.add_child(s2)
	bt.call("Full screen / window", func() -> void: DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN else DisplayServer.WINDOW_MODE_FULLSCREEN)); bt.call("Speed test (30 seconds)", func() -> void: menu(false); bench()); bt.call("Start from the beginning", new_game); bt.call("Save and quit", func() -> void: save_settings(); save_game(); get_tree().quit())

func apply_quality() -> void:
	var v := get_viewport(); var e: Environment = world.get_node("Env").environment; v.msaa_3d = Viewport.MSAA_DISABLED; v.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if quality == 0 else Viewport.SCALING_3D_MODE_FSR2; v.scaling_3d_scale = [.62, .72, 1.0][quality]; v.mesh_lod_threshold = [4.0, 2.5, 1.5][quality]; v.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA if quality == 0 else Viewport.SCREEN_SPACE_AA_DISABLED
	e.ssao_enabled = quality > 0; e.volumetric_fog_enabled = quality > 0; RenderingServer.directional_shadow_atlas_set_size([2048, 3072, 4096][quality], true); v.positional_shadow_atlas_size = [1024, 2048, 4096][quality]
func save_settings() -> void: var c := ConfigFile.new(); c.set_value("s", "quality", quality); c.set_value("s", "sens", player.sens); c.set_value("s", "light", world.exposure); c.save("user://settings.cfg")
func load_settings() -> void: var c := ConfigFile.new(); if c.load("user://settings.cfg") == OK: quality = c.get_value("s", "quality", 1); player.sens = c.get_value("s", "sens", .0022); world.exposure = c.get_value("s", "light", 1.0)

# ---- speed test: eight fixed places, three quality levels; result on screen and in a file
const SPOTS := [[194, 1.7, 49, 84, 7], [151, 1.7, 46.5, 90, 4], [118, 1.7, 40, 250, 0], [80, 1.7, 46, 90, 9], [157, 10.6, 40, 100, -6], [168, 1.7, 40.5, 65, 0], [19.5, 1.7, 45, 90, 6], [106, 1.7, 43, 17, 6]]
func bench() -> void:
	benching = true; var old := quality; var c := Camera3D.new(); c.far = 600; c.near = .05; c.fov = 70; add_child(c); c.make_current(); player.frozen = true; var vs := DisplayServer.window_get_vsync_mode(); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); var o := "%s | %s | %s\n" % [RenderingServer.get_video_adapter_name(), str(get_window().size), OS.get_processor_name()]
	for q in 3:
		quality = q; apply_quality(); var row: Array[String] = []; var sum := 0.0
		for s: Array in SPOTS:
			c.position = Vector3(s[0], s[1], s[2]); c.rotation_degrees = Vector3(s[4], s[3], 0); world.adapt(c.position); for i in 12: await get_tree().process_frame
			var t0 := Time.get_ticks_usec(); var n := 0
			while Time.get_ticks_usec() - t0 < 1000000 and n < 400: n += 1; await get_tree().process_frame
			var fps := n * 1e6 / (Time.get_ticks_usec() - t0); row.append(str(int(fps))); sum += 1 / fps
		o += "%s: average %d pictures per second   (%s)\n" % [["Low", "Medium", "High"][q], int(SPOTS.size() / sum), " ".join(row)]
	quality = old; apply_quality(); DisplayServer.window_set_vsync_mode(vs); c.queue_free(); player.cam.make_current(); player.frozen = false; benching = false; hud.tell(o, 60); print(o); var f := FileAccess.open("user://speedtest.txt", FileAccess.WRITE); f.store_string(o); f.close()
	if "--bench" in OS.get_cmdline_user_args(): get_tree().quit()
