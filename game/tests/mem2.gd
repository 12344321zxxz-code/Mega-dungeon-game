extends "res://tests/mem.gd"
## memory of the first pictures: sky, then parts switched on one after the other
func f(t: String) -> void:
	for i in 3: await RenderingServer.frame_post_draw
	p(t + " %dk" % (int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)) / 1000)); printerr("   pipelines ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_DRAW), " mesh ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_MESH), " surf ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_SURFACE), " spec ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_SPECIALIZATION))
func _ready() -> void:
	p("start"); var c := Camera3D.new(); add_child(c); c.far = 600; c.position = Vector3(181, 1.6, 46.5); c.rotation_degrees = Vector3(89, 0, 0)
	var w := World.new(); add_child(w); w.adapt(c.position, 99); await f("world sky"); c.rotation_degrees = Vector3(0, 90, 0); await f("world a1")
	c.rotation_degrees = Vector3(89, 0, 0)
	for z: String in ["gate", "east", "west", "wild"]:
		OS.set_environment("ZONE", z); var stub := ShotM.new(); add_child(stub); Main.zones_in(stub, w, null); await f("zone " + z + " sky")
		c.rotation_degrees = Vector3(0, 90, 0); await f("zone " + z + " a1"); c.rotation_degrees = Vector3(89, 0, 0)
	add_child(load("res://scripts/dressing.gd").new()); await f("dressing sky"); c.rotation_degrees = Vector3(0, 90, 0); await f("dressing a1"); get_tree().quit()
