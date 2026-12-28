class_name Sfx
## One-shot and looping sounds. Names without number; a random variant is used.
static var idx: Dictionary
static var last := {}
static func stream(n: String) -> AudioStream:
	if idx.is_empty(): idx = JSON.parse_string(FileAccess.get_file_as_string("res://data/sounds.json"))
	if not idx.has(n): return null
	var l: Array = idx[n]; var i := randi() % l.size()
	if l.size() > 1 and last.get(n, -1) == i: i = (i + 1) % l.size()
	last[n] = i; return load("res://assets/snd/" + str(l[i]))

static func at(parent: Node, n: String, pos: Vector3, db := 0.0, pitch := 1.0, reach := 30.0) -> AudioStreamPlayer3D:
	var s := stream(n); if not s or not parent.is_inside_tree(): return null
	var p := AudioStreamPlayer3D.new(); p.stream = s; p.volume_db = db; p.pitch_scale = pitch * randf_range(.95, 1.05); p.max_distance = reach; p.unit_size = 5.0; p.attenuation_filter_cutoff_hz = 9000; p.bus = "World"
	parent.add_child(p); p.global_position = pos; p.finished.connect(p.queue_free); p.play(); return p

static func ui(parent: Node, n: String, db := 0.0, pitch := 1.0) -> void:
	var s := stream(n); if not s: return
	var p := AudioStreamPlayer.new(); p.stream = s; p.volume_db = db; p.pitch_scale = pitch * randf_range(.96, 1.04); parent.add_child(p); p.finished.connect(p.queue_free); p.play()

static func loop(parent: Node, n: String, db := 0.0) -> AudioStreamPlayer:
	var s := stream(n); if not s: return null
	s = s.duplicate(); if s is AudioStreamMP3: s.loop = true
	var p := AudioStreamPlayer.new(); p.stream = s; p.volume_db = db; parent.add_child(p); p.play(); return p

static func loop_at(parent: Node, n: String, pos: Vector3, db := 0.0, reach := 18.0) -> AudioStreamPlayer3D:
	var s := stream(n); if not s: return null
	s = s.duplicate(); if s is AudioStreamMP3: s.loop = true
	var p := AudioStreamPlayer3D.new(); p.stream = s; p.volume_db = db; p.max_distance = reach; p.unit_size = 3.0; p.bus = "World"; parent.add_child(p); p.global_position = pos; p.play(); return p

static func buses() -> void:
	if AudioServer.get_bus_index("World") >= 0: return
	AudioServer.add_bus(); var i := AudioServer.bus_count - 1; AudioServer.set_bus_name(i, "World"); var r := AudioEffectReverb.new(); r.room_size = .2; r.wet = .06; r.damping = .6; AudioServer.add_bus_effect(i, r)

## how large and hard the room sounds: 0 = open air, 1 = stone hall
static func room(k: float) -> void:
	var i := AudioServer.get_bus_index("World"); if i < 0: return
	var r: AudioEffectReverb = AudioServer.get_bus_effect(i, 0); r.room_size = .15 + .65 * k; r.wet = .03 + .27 * k; r.damping = .75 - .35 * k
