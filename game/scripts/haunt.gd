extends Node3D
class_name Haunt
## G5, the haunted watch post. Five dead people sit at a cold fire and talk. Come close and they stop. Then they look at you.
## far -> murmur; near (or loud) -> silence, all turn; 1.6 s later the lights die; when light returns only their bones sit there.
const C := Vector3(163.4, 0, 54.4)
var ghosts: Array[Node3D] = []; var aps: Array[AnimationPlayer] = []; var bones: Array[Node3D] = []; var fire: OmniLight3D; var state := "talk"; var t := 0.0; var p: Player; var murmur: Array[AudioStreamPlayer3D] = []; var fade := 0.0; var yaw0: Array[float] = []; var next_word := 0.0; var hud: Hud

static func cloth_roll(seed_: int, col: Color) -> MeshInstance3D: # a sleeping place: flat blanket with folds
	var r := RandomNumberGenerator.new(); r.seed = seed_; var f := FastNoiseLite.new(); f.seed = seed_; f.frequency = 1.6; var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var nx := 14; var nz := 30
	for j in nz + 1:
		for i in nx + 1:
			var u := float(i) / nx - .5; var v := float(j) / nz - .5; var edge := smoothstep(0, .12, .5 - absf(u)) * smoothstep(0, .06, .5 - absf(v)); var h := .015 + edge * (.045 + .05 * absf(f.get_noise_2d(u * 2.2, v * 1.1)) * 2); if v < -.38: h += .10 * edge
			st.set_uv(Vector2(u, v)); st.add_vertex(Vector3(u * (.72 + .08 * f.get_noise_1d(v * 5)), h, v * 1.85 + .05 * f.get_noise_1d(u * 7 + 9)))
	for j in nz: for i in nx: var a := j * (nx + 1) + i; for k: int in [a, a + 1, a + nx + 1, a + 1, a + nx + 2, a + nx + 1]: st.add_index(k)
	st.generate_normals(); var mi := MeshInstance3D.new(); mi.mesh = st.commit(); var m := ShaderMaterial.new(); m.shader = load("res://shaders/cloth.gdshader"); m.set_shader_parameter("col", col); m.set_shader_parameter("noise_t", World.make_noise()); mi.material_override = m; return mi

func _ready() -> void:
	position = C; add_child(Lib.inst("firepit", Vector3(0, .0, 0), 20, .9)); var clips := ["talk", "idle", "talk", "idle2", "idle"]; var names := ["brigand", "brigand", "goblin", "brigand", "brigand"]
	for i in 5:
		var a := i * TAU / 5 + .5; var r := 1.55 + .15 * (i % 2); var pos := Vector3(sin(a) * r, 0, cos(a) * r); var yaw := atan2(-pos.x, -pos.z); yaw0.append(yaw)
		var g := CreatureLook.load_model("brigand"); add_child(g); g.position = pos + Vector3(0, -.42, 0); g.rotation.y = yaw; g.scale = Vector3.ONE * [1.0, .94, .9, 1.03, .97][i]; ghosts.append(g) # they sit: the legs are lost in the floor
		for mi: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			for k in mi.mesh.get_surface_count(): var m := ShaderMaterial.new(); m.shader = load("res://shaders/ghost.gdshader"); m.set_shader_parameter("tex", (mi.mesh.surface_get_material(k) as BaseMaterial3D).albedo_texture); m.set_shader_parameter("noise_t", World.make_noise()); mi.set_surface_override_material(k, m)
		var ap: AnimationPlayer = g.find_children("*", "AnimationPlayer", true, false)[0]; ap.play(clips[i]); ap.seek(i * .9); aps.append(ap)
		var b := CreatureLook.load_model("skeleton"); add_child(b); b.position = pos * 1.12 + Vector3(0, .03, 0); b.rotation.y = yaw + [.3, -.4, 2.6, .2, -.2][i]; var ba: AnimationPlayer = b.find_children("*", "AnimationPlayer", true, false)[0]; var cl := "die_back" if i != 2 else "die_fwd"; ba.play(cl); ba.seek(ba.get_animation(cl).length - .02, true); ba.pause(); bones.append(b)
		var roll := cloth_roll(i + 3, [Color(.17, .13, .09), Color(.10, .12, .10), Color(.16, .08, .06), Color(.13, .12, .11), Color(.09, .10, .13)][i]); add_child(roll); roll.position = pos * 2.0; roll.rotation.y = yaw + .25 * (i - 2)
	for q: Array in [["shield_a", 1.1, .10, -2.3, 40, -82, 1.0], ["sword", -1.2, .06, 1.9, 70, 0, 1.0], ["mace", 2.4, .06, .3, 200, 0, 1.0], ["bucket", -2.6, .0, -1.0, 10, 0, 1.0], ["barrel", -5.6, 0, -2.2, 30, 0, 1.0], ["barrel", -5.0, 0, -2.4, 140, 0, .9], ["lantern", .75, .02, -.95, 110, 84, 1.0]]:
		if q[0] in ["bucket", "barrel"]: Prop.make(self, q[0], Vector3(q[1], q[2] + .02, q[3]), q[4], 4.0 if q[0] == "bucket" else 26.0, "wood", 7.0, q[6])
		else: add_child(Lib.inst(q[0], Vector3(q[1], q[2], q[3]), q[4], q[6], q[5]))
	fire = OmniLight3D.new(); fire.light_color = Color(.55, .78, 1); fire.light_energy = 0; fire.omni_range = 7; fire.omni_attenuation = 1.2; fire.position = Vector3(0, .55, 0); fire.shadow_enabled = true; fire.shadow_caster_mask = 5; fire.light_volumetric_fog_energy = .4; add_child(fire)

func set_ghosts(f: float, stir := 0.0) -> void:
	for g in ghosts:
		g.visible = f > .01
		for mi: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false): mi.set_instance_shader_parameter("fade", f); mi.set_instance_shader_parameter("stir", stir)

func _process(dt: float) -> void:
	if not p: p = get_tree().get_first_node_in_group("player"); return
	t += dt; var d := p.global_position.distance_to(global_position); var inroom := p.global_position.z > 51.2 and p.global_position.z < 57.6 and p.global_position.x > 156 and p.global_position.x < 169.6 and p.global_position.y < 3
	for b in bones: b.visible = state == "done"
	var tm := Time.get_ticks_msec() * .001
	match state:
		"talk":
			fade = move_toward(fade, 1.0 if d < 13 else 0.0, dt * .8); set_ghosts(fade * (.8 + .2 * sin(tm * 1.3))); fire.light_energy = fade * (.85 + .15 * sin(tm * 5.1) * sin(tm * 3.3)); next_word -= dt
			if next_word < 0 and d < 16: next_word = randf_range(.7, 2.2); var i := randi() % 5; Sfx.at(self, "ghoul_monk_sig_pray" if randf() < .35 else "brigand_idle", ghosts[i].global_position + Vector3(0, 1, 0), -13, randf_range(.72, .92), 16)
			if inroom and (d < 3.1 or (d < 6 and p.noise > 8)): state = "look"; t = 0; for a in aps: a.pause()
		"look": # silence. All of them turn.
			set_ghosts(1.0 + t * .4, clampf(t - .8, 0, 1)); fire.light_energy = 1.0 - t * .3; AudioServer.set_bus_volume_db(AudioServer.get_bus_index("World"), -10)
			for i in 5: var v := p.global_position - ghosts[i].global_position; ghosts[i].rotation.y = lerp_angle(ghosts[i].rotation.y, atan2(v.x, v.z), 1 - exp(-9 * dt * clampf(t * 3 - i * .12, 0, 1)))
			if t > 1.7: state = "dark"; t = 0; AudioServer.set_bus_volume_db(AudioServer.get_bus_index("World"), 0); set_ghosts(0); fire.light_energy = 0; Sfx.ui(p, "adrenaline", -4); Sfx.ui(p, "bone_rattle", 0, .7); set_meta("lan", p.lantern_on); if p.lantern_on: p.lantern(false)
		"dark":
			if t > .9 and t - dt <= .9: Sfx.at(self, "ghoul_bride_sig_sob", p.global_position + p.global_basis.z * .7 + Vector3(0, 1.5, 0), -4, .8, 12)
			if t > 2.6:
				state = "done"; if hud: hud.tell("The fire has been cold for a hundred years." if get_meta("lan") else "Dark. Your lantern (Q) is the only light here.", 6)
				if get_meta("lan"): p.lantern(true)
		"done": pass
