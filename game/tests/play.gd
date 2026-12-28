extends Node3D
## Plays a fixed script in the real game and takes pictures at key moments. Args: outdir [part ...]
var m: Main; var p: Player; var out: String; var parts: Array
func snap(n: String) -> void:
	RenderingServer.render_loop_enabled = true
	for i in 4: await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg(out + "/" + n + ".jpg", .92); printerr("pic ", n, " tris ", int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)) / 1000, "k"); RenderingServer.render_loop_enabled = false
func wait(s: float) -> void:
	var t := 0.0
	while t < s: await get_tree().physics_frame; t += 1 / 60.0
func put(x: float, y: float, z: float, yaw: float, pitch := 0.0) -> void: p.position = Vector3(x, y, z); p.velocity = Vector3.ZERO; p.rotation_degrees.y = yaw; p.cam.rotation_degrees.x = pitch
func want(k: String) -> bool: return parts.is_empty() or k in parts
func _ready() -> void:
	var a := Array(OS.get_cmdline_user_args()); out = a[0]; parts = a.slice(1).filter(func(x: String) -> bool: return not x.begins_with("--")); Fx.no_stop = true; m = Main.new(); add_child(m)
	while not m.player or not is_instance_valid(m.hud) or m.amb.is_empty(): await get_tree().process_frame
	p = m.player; p.god = true; m.hud.line_t = 0; RenderingServer.render_loop_enabled = false; await wait(2.0); m.quality = 1; get_viewport().scaling_3d_scale = 1.0; p.bot = {"x": 1}
	if want("start"): await snap("a_start")
	if want("arms"):
		put(163, .1, 34.4, 90); p.lantern(true); await wait(.6); await snap("b_arms_lantern")
		for q: Array in [["slash_r", .24], ["slash_l", .22], ["chop", .28], ["heavy_hit", .16]]: p.swing(q[0]); await wait(q[1]); await snap("c_" + str(q[0])); await wait(1)
		p.bot.block = true; await wait(.4); await snap("d_block"); p.bot.block = false; await wait(.3); p.lantern(false)
	if want("talk"):
		put(162.9, .1, 39.9, 0, -8); p.lantern(true); await wait(1.2); m.find_use(); printerr("hint: ", m.hud.hint.text); if m.look is Mob: m.begin_talk(m.look); await wait(.5); await snap("e_talk"); m.end_talk(); await wait(.2)
	if want("kick"):
		put(140, .3, 46.5, 90, -6); p.lantern(false); var g := Mob.spawn(m, "goblin", Vector3(138.4, .2, 46.5), PI / 2); await wait(.4); await snap("f_goblin"); p.kick(); await wait(.22); await snap("g_kick"); await wait(.45); await snap("h_flying"); await wait(1.2); g.queue_free()
		var b := Mob.spawn(m, "brigand", Vector3(137.6, .2, 46.5), PI / 2); await wait(.5); b.start_attack(); await wait(.45); await snap("i_brigand"); b.queue_free()
	if want("ghosts"):
		p.lantern(false); put(162.8, .1, 58.9, 0, -4); await wait(2.5); await snap("j_door"); put(163.4, .1, 57.3, 0, -10); await wait(1.0); await snap("k_ghosts"); put(163.2, .1, 57.0, 5, -8); p.lantern(true)
		var h: Haunt = m.find_children("*", "Haunt", true, false)[0] if m.find_children("*", "Haunt", true, false).size() else null
		for c in m.get_children(): if c is Haunt: h = c
		h.state = "look"; h.t = 0; for ap in h.aps: ap.pause()
		await wait(1.4); await snap("l_look"); await wait(3.4); p.lantern(true); await wait(.2); await snap("m_after"); put(163.2, .1, 57.0, 5, -24); await wait(.3); await snap("n_after_low")
	get_tree().quit()
