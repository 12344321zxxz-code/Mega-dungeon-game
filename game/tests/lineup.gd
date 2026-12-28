extends Node3D
## Creatures in game light: outside and by lantern. Prints clips.
func _ready() -> void:
	var w: Node3D = load("res://scripts/world.gd").new(); add_child(w); var c := Camera3D.new(); add_child(c); c.near = .05; c.far = 500; var lan := Lib.lantern(); c.add_child(lan); lan.position = Vector3(-.35, -.2, -.3)
	var ids := ["goblin", "goblin_b", "skeleton", "kobold", "brigand", "bear", "wolf", "lion"]; var clip := ["atk1", "idle", "walk", "idle", "block", "roar", "run", "walk"]; var N: Array[Node3D] = []
	for i in ids.size():
		var n := CreatureLook.load_model(ids[i]); add_child(n); N.append(n); var ap: AnimationPlayer = n.find_children("*", "AnimationPlayer", true, false)[0]; ap.play(clip[i]); ap.seek(.35, true); ap.pause()
	for v: Array in [["out", Vector3(140, 0, 46), Vector3(1, 0, 0), 8, false], ["in", Vector3(163, .02, 31), Vector3(1, 0, 0), 5, true]]:
		for k in 2:
			for i in N.size():
				var j := i - k * 4; N[i].visible = j >= 0 and j < 4; if not N[i].visible: continue
				var x: float = [-1.9, -.6, .6, 1.9][j] if k == 0 else [-2.7, -1.0, .7, 2.6][j]; N[i].position = v[1] + Vector3(x if not v[4] else x * .85, 0, 0); N[i].rotation.y = [.35, -.2, .2, -.4][j]
			lan.visible = v[4]; c.position = v[1] + Vector3(0, 1.45, 3.6 if k == 0 else 4.6); c.rotation_degrees = Vector3(-7, 0, 0); c.fov = 62; if v[4]: c.position.z = minf(c.position.z, 34.9)
			w.adapt(c.position)
			for i in 4: await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg(OS.get_cmdline_user_args()[0] + "/%s%d.jpg" % [v[0], k], .92)
	get_tree().quit()
