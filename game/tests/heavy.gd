extends Node3D
## which things in the zones have the most triangles
class ShotH extends Node:
	func tell(_t: String, _s := 4.0) -> void: pass
class ShotM extends Node3D:
	var hud := ShotH.new(); var flags := {}
func tri(m: Mesh) -> int:
	var n := 0; for i in m.get_surface_count(): n += (m.get_faces().size() / 9 if not m is ArrayMesh else (m as ArrayMesh).surface_get_array_index_len(i)) / 3
	return n
func _ready() -> void:
	OS.set_environment("NOCOL", "1"); var w := World.new(); add_child(w)
	for z: String in ["gate", "east", "west", "wild"]:
		OS.set_environment("ZONE", z); var stub := ShotM.new(); add_child(stub); Main.zones_in(stub, w, null); var d := {}; var tot := 0; var cnt := 0; var sh := 0
		for n in stub.find_children("*", "GeometryInstance3D", true, false):
			var t := 0; var k := ""
			if n is MeshInstance3D and n.mesh: t = tri(n.mesh); k = "M " + str(n.mesh.resource_path.get_file() if n.mesh.resource_path else n.name) + (" far%d" % n.visibility_range_end)
			elif n is MultiMeshInstance3D and n.multimesh and n.multimesh.mesh: t = tri(n.multimesh.mesh) * n.multimesh.instance_count; k = "MM %s x%d far%d" % [n.name, n.multimesh.instance_count, n.visibility_range_end]
			else: continue
			k += "" if n.cast_shadow == 0 else " S"; tot += t; cnt += 1; if not d.has(k): d[k] = [0, 0]
			d[k][0] += t; d[k][1] += 1
		var l: Array = []; for k: String in d: l.append([d[k][0], d[k][1], k])
		l.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0]); var lamps := stub.find_children("*", "OmniLight3D", true, false).filter(func(o: OmniLight3D) -> bool: return o.shadow_enabled).size()
		printerr("== ", z, " tris k ", tot / 1000, " nodes ", cnt, " lamps with shadow ", lamps, " of ", stub.find_children("*", "Light3D", true, false).size()); for i in mini(12, l.size()): printerr("   ", l[i][0] / 1000, "k x", l[i][1], " ", l[i][2])
	get_tree().quit()
