extends Node3D
class_name BoxRoom
## Grey rooms for fighting tests: an open floor, the 2.2 m corridor, a ledge and a pit.
func box(p: Vector3, s: Vector3, c := Color(.42, .42, .44)) -> void:
	var b := StaticBody3D.new(); var cs := CollisionShape3D.new(); var sh := BoxShape3D.new(); sh.size = s; cs.shape = sh; b.add_child(cs); var mi := MeshInstance3D.new(); var m := BoxMesh.new(); m.size = s; mi.mesh = m; var mt := StandardMaterial3D.new(); mt.albedo_color = c; mi.material_override = mt; b.add_child(mi); add_child(b); b.position = p
func _init() -> void:
	box(Vector3(0, -.5, 0), Vector3(14, 1, 14)); for q: Array in [[7.25, 0, .5, 15], [-7.25, 0, .5, 15], [0, 7.25, 15, .5]]: box(Vector3(q[0], 1.5, q[1]), Vector3(q[2], 5, q[3]))
	box(Vector3(-4.05, 1.5, -7.25), Vector3(5.9, 5, .5)); box(Vector3(4.05, 1.5, -7.25), Vector3(5.9, 5, .5))
	box(Vector3(0, -.5, -13), Vector3(2.2, 1, 12)); box(Vector3(-1.35, 1.5, -13.25), Vector3(.5, 5, 11.5)); box(Vector3(1.35, 1.5, -13.25), Vector3(.5, 5, 11.5)); box(Vector3(0, 1.5, -19.25), Vector3(3.2, 5, .5))
