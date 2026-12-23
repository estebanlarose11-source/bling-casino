class_name Perso extends Node3D
## Un personnage Rocketbox avec les animations de data/anims.json
static var biblio: AnimationLibrary
var sq: Skeleton3D
var ap: AnimationPlayer

static func charger() -> void:
	if biblio: return
	biblio = AnimationLibrary.new(); var J: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/anims.json"))
	for n in J:
		var c: Dictionary = J[n]; var a := Animation.new(); a.length = c.dur; a.loop_mode = Animation.LOOP_LINEAR
		var q := Marshalls.base64_to_raw(c.q); var N := int(c.n)
		for b in c.bones.size():
			var t := a.add_track(Animation.TYPE_ROTATION_3D); a.track_set_path(t, NodePath("S:" + str(c.bones[b])))
			for i in N:
				var o: int = (b * N + i) * 8
				a.rotation_track_insert_key(t, c.dur * i / (N - 1), Quaternion(q.decode_s16(o), q.decode_s16(o + 2), q.decode_s16(o + 4), q.decode_s16(o + 6)).normalized())
		var p := a.add_track(Animation.TYPE_POSITION_3D); a.track_set_path(p, NodePath("S:Bip01"))
		for i in N: a.position_track_insert_key(p, c.dur * i / (N - 1), Vector3(0, c.p[i * 3 + 1], 0))
		biblio.add_animation(n, a)

func _init(modele: String) -> void:
	charger()
	var s: Node3D = load("res://assets/persos/%s.glb" % modele).instantiate(); add_child(s)
	sq = s.find_children("*", "Skeleton3D", true, false)[0]; sq.name = "S"
	for mi: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false): mi.layers = 2
	ap = AnimationPlayer.new(); add_child(ap); ap.root_node = ap.get_path_to(sq.get_parent()) if false else NodePath("../" + str(get_path_to(sq.get_parent())))
	ap.add_animation_library("", biblio); ap.playback_default_blend_time = 0.22

func jouer(n: String, v := 1.0) -> void:
	if ap.current_animation != n: ap.play(n)
	ap.speed_scale = v
