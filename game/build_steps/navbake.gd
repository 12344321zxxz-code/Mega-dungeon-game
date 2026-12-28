extends Node3D
## Works out where creatures can walk, from the real rock and buildings. Writes assets/level/nav.res
func _ready() -> void:
	var L := "res://assets/level/"; var src := NavigationMeshSourceGeometryData3D.new(); var t0 := Time.get_ticks_msec()
	for f: String in ["terrain", "built"]:
		var raw := FileAccess.get_file_as_bytes(L + f + ".bin")
		for m: Dictionary in World.jload(L + f + ".json"):
			var o := int(m.o); var nv := int(m.nv); var ni := int(m.ni); var v := raw.slice(o, o + nv * 12).to_vector3_array(); o += nv * 24; var ix := raw.slice(o, o + ni * 4).to_int32_array(); var fc := PackedVector3Array(); fc.resize(ni)
			for i in range(0, ni, 3): fc[i] = v[ix[i]]; fc[i + 1] = v[ix[i + 2]]; fc[i + 2] = v[ix[i + 1]]
			src.add_faces(fc, Transform3D.IDENTITY)
	var n := NavigationMesh.new(); n.cell_size = .15; n.cell_height = .1; n.agent_radius = .3; n.agent_height = 1.8; n.agent_max_climb = .45; n.agent_max_slope = 46; n.region_min_size = 6; n.edge_max_error = 1.1; n.detail_sample_distance = 3; n.detail_sample_max_error = .4; n.filter_baking_aabb = AABB(Vector3(0, -8, 0), Vector3(204, 48, 116))
	NavigationServer3D.bake_from_source_geometry_data(n, src); ResourceSaver.save(n, L + "nav.res", ResourceSaver.FLAG_COMPRESS); print("polygons ", n.get_polygon_count(), " ms ", Time.get_ticks_msec() - t0)
	# proof: can a creature get from A to B?
	var rn := NavigationRegion3D.new(); rn.navigation_mesh = n; add_child(rn); var map := get_world_3d().navigation_map; var gu := 0
	while NavigationServer3D.map_get_iteration_id(map) < 2 and gu < 600: gu += 1; OS.delay_msec(5); await get_tree().physics_frame
	print('map ready after ', gu)
	for i in 5: await get_tree().physics_frame
	var P := {"gate out": Vector3(180, 0, 46.5), "passage": Vector3(163, 0, 46.5), "canyon": Vector3(145, 0, 46.5), "G3": Vector3(159, 0, 29), "G4": Vector3(167, 0, 29), "G2": Vector3(163, 0, 39), "G5": Vector3(163, 0, 54.5), "G6": Vector3(166, 0, 64), "roof": Vector3(163, 8.2, 47), "upper": Vector3(163, 4.2, 38), "E2": Vector3(133.5, 0, 12), "E3": Vector3(135, 0, 6), "E4": Vector3(145, 0, 3), "E5": Vector3(123, 0, 7), "E10": Vector3(136.5, 0, 85), "E11": Vector3(126, 0, 85), "E12": Vector3(147, 0, 85.5), "hall": Vector3(9, 0, 42), "W10": Vector3(34, 0, 16.6), "W12": Vector3(57, 0, 6), "W13": Vector3(57, 0, 15), "W15": Vector3(24, 0, 7), "W16": Vector3(12, 0, 25), "W17": Vector3(10, 0, 11), "shrine": Vector3(102, 0, 31), "Coal": Vector3(105, 5.8, 83), "lion": Vector3(109.5, 17.6, 5.5), "spring": Vector3(69, 23.6, 5.3), "wolves": Vector3(60, 17.6, 84), "trail top": Vector3(39, 36, 78.8)}
	for k: String in P:
		var a: Vector3 = P["canyon"]; var b: Vector3 = P[k]; var qp := NavigationPathQueryParameters3D.new(); qp.map = map; qp.start_position = a; qp.target_position = b; qp.path_search_max_polygons = 0; var qr := NavigationPathQueryResult3D.new(); NavigationServer3D.query_path(qp, qr); var pt := qr.path; var e := pt[-1] if pt.size() else Vector3.ZERO; print("%s %s  end %.1f m away, breaks at %s" % ["ok  " if e.distance_to(b) < 1.6 else "NO  ", k, e.distance_to(b), str(e.snappedf(.1))])
	for q: Array in [["W10", "W11", Vector3(42, 0, 9)], ["W12", "W11", Vector3(42, 0, 9)], ["W12", "corridor W11e", Vector3(50, 0, 7.5)], ["W13", "W13c", Vector3(52.5, 0, 12)], ["W15", "W15n", Vector3(31.5, 0, 4.5)], ["W15", "W11n", Vector3(39, 0, 4.5)], ["W16", "W15", Vector3(24, 0, 7)], ["W17", "W16", Vector3(12, 0, 25)], ["wolves", "trail end", Vector3(62, 17.6, 77)], ["wolves", "trail middle", Vector3(50, 11.8, 67)], ["trail top", "trail end", Vector3(62, 17.6, 77)], ["E5", "E3", P["E3"]]]:
		var e := NavigationServer3D.map_get_path(map, P[q[0]], q[2], true)[-1]; print("link %s - %s: %s %s" % [q[0], q[1], "ok" if e.distance_to(q[2]) < 1.8 else "BROKEN", str(e.snappedf(.1))])
	get_tree().quit()
