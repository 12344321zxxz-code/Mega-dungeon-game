extends Node
## First thing that runs: takes small fixes from "patch.pck" beside the program, then starts the game.
func _ready() -> void:
	var d := OS.get_executable_path().get_base_dir()
	for f: String in [d + "/patch.pck", d + "/../../../patch.pck"]: if not OS.has_feature("editor") and FileAccess.file_exists(f): ProjectSettings.load_resource_pack(f, true); break
	get_tree().change_scene_to_file.call_deferred("res://main.tscn")
