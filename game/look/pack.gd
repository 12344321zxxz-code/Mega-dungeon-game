extends Node
## Turns stones.bin into meshes with detail levels, once. godot --headless look/pack.tscn -- after
func _ready() -> void:
	var a0: String = OS.get_cmdline_user_args()[0]; var fn := "stones" if a0 in ["after", "before"] else "stones_" + a0; var L := "res://assets/level/" if fn != "stones" else "res://assets/look/%s/" % a0; var t := Time.get_ticks_msec(); var root := Node3D.new(); root.name = "Stones"; var full := 0; var raw := FileAccess.get_file_as_bytes(L + fn + ".bin"); var lodn := 0
	for m: Dictionary in World.jload(L + fn + ".json"):
		var o := int(m.o); var nv := int(m.nv); var a := []; a.resize(Mesh.ARRAY_MAX); a[0] = raw.slice(o, o + nv * 12).to_vector3_array(); o += nv * 12; a[1] = raw.slice(o, o + nv * 12).to_vector3_array(); o += nv * 12
		var cb := raw.slice(o, o + nv * 4); o += nv * 4; var col := PackedColorArray(); col.resize(nv)
		for i in nv: col[i] = Color8(cb[i * 4], cb[i * 4 + 1], cb[i * 4 + 2])
		a[Mesh.ARRAY_COLOR] = col; a[Mesh.ARRAY_TEX_UV] = raw.slice(o, o + nv * 8).to_vector2_array(); o += nv * 8; var ix := raw.slice(o, o + int(m.ni) * 4).to_int32_array()
		for i in range(0, ix.size(), 3): var s := ix[i + 1]; ix[i + 1] = ix[i + 2]; ix[i + 2] = s
		a[Mesh.ARRAY_INDEX] = ix; var im := ImporterMesh.new(); im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a)
		if m.mat in ["carved", "carvedf"]: im.generate_lods(20, 15, [])
		elif m.mat != "ember": im.generate_lods(40, 60, [])
		lodn += im.get_surface_lod_count(0); full += ix.size() / 3; var mi := MeshInstance3D.new(); mi.mesh = im.get_mesh(); mi.name = str(m.mat) + "_" + str(root.get_child_count()); mi.set_meta("mat", m.mat); root.add_child(mi); mi.owner = root
	var ps := PackedScene.new(); ps.pack(root); ResourceSaver.save(ps, L + fn + ".scn", ResourceSaver.FLAG_COMPRESS); print("cells ", root.get_child_count(), " triangles ", full, " levels ", lodn, " ms ", Time.get_ticks_msec() - t); get_tree().quit()
