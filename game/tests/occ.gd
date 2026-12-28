extends Node3D
## Debug: draws the engine's hidden-surface buffer, with blocker shapes as they really arrive.
func _ready() -> void:
	printerr("setting ", ProjectSettings.get_setting("rendering/occlusion_culling/use_occlusion_culling"), " viewport ", get_viewport().use_occlusion_culling)
	var w: Node3D = load("res://scripts/world.gd").new(); add_child(w); var c := Camera3D.new(); add_child(c); c.far = 600; c.near = .05
	var n: OccluderInstance3D = w.get_node("Blockers"); var oc: ArrayOccluder3D = n.occluder; var mx := 0
	for i in oc.indices: mx = maxi(mx, i)
	printerr("verts ", oc.vertices.size(), " indices ", oc.indices.size(), " max ", mx, " aabb ", AABB(oc.vertices[0], Vector3.ZERO))
	for s: Array in [["guard", 168, 1.7, 40.5, 65, 0], ["canyon", 151, 1.7, 46.5, 90, 4]]:
		c.position = Vector3(s[1], s[2], s[3]); c.rotation_degrees = Vector3(s[5], s[4], 0)
		for m: int in [Viewport.DEBUG_DRAW_OCCLUDERS, Viewport.DEBUG_DRAW_DISABLED]:
			get_viewport().debug_draw = m
			for i in 5: await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg("/tmp/occ/%s_%d.jpg" % [s[0], m])
			printerr(s[0], " ", m, " tris ", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
	get_tree().quit()
