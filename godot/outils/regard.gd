extends Node3D
## Regarder un décor seul : -- --regard=planque --cams=x,y,z,lacet,tangage;... --sortie=/tmp/r   (lacet en degrés, 0 = vers le nord)
func _ready() -> void:
	var l := ""; var cs := []; var f := "/tmp/r"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--regard="): l = a.substr(9)
		if a.begins_with("--cams="): cs = Array(a.substr(7).split(";"))
		if a.begins_with("--sortie="): f = a.substr(9)
	RenderingServer.global_shader_parameter_set("courant", 1.0); Carte.charger(l); var d: Node3D = load("res://scripts/decor.gd").new(l); add_child(d); Carte.construire_murs(self)
	var c := Camera3D.new(); c.fov = 74; add_child(c); c.current = true; var i := 0
	for q: String in cs:
		var v := q.split_floats(","); c.position = Vector3(v[0], v[1], v[2]); c.rotation_degrees = Vector3(v[4], v[3], 0)
		for k in (14 if i == 0 else 5): await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s_%d.png" % [f, i]); i += 1
	get_tree().quit()
