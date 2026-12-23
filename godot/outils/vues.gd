extends Node
## Captures : godot --path . -- --vues=hall,coffre --sortie=dossier
const V := {"hall": [[-10.5, 2.2, 18.0], [3, 1.6, 4], 68], "hall2": [[9.5, 1.65, 3.0], [-6, 2.4, 20], 72], "coffre": [[-6, -3.3, 1.2], [-20, -3.9, 1.0], 70], "anti": [[8.5, -3.3, 8.6], [-4, -3.5, 4.6], 70], "quai": [[23, -2.6, -6], [10, -4.0, -17], 70], "galerie": [[-12.5, 6.3, -2.6], [4, 1.5, 14], 72], "directeur": [[12, 6.2, -6], [19, 5.4, -16], 68], "facade": [[-15, 2.0, 43], [2, 4.4, 18], 62], "secu": [[15.2, 1.7, 18.6], [21, 1.0, 11], 72], "tunnel": [[8.6, -3.4, 14], [7.8, -3.8, 40], 70]}
func _ready() -> void:
	var vues := "hall"; var dos := "/tmp/cap"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--vues="): vues = a.substr(7)
		if a.begins_with("--sortie="): dos = a.substr(9)
	DirAccess.make_dir_recursive_absolute(dos)
	var c := Camera3D.new(); add_child(c); c.make_current(); c.near = 0.05; c.far = 250
	var P := ["Construction_Male_02", "Construction_Female_01", "Police_Male_02", "Business_Female_02", "Male_Adult_02", "Security_Male_01"]; var A := ["idle_neutral_01", "walk_neutral_01", "run_neutral_01", "gestic_talk_angry_01", "idle_nervous_01", "work_mid"]
	for i in 6:
		var p := Perso.new(P[i]); p.position = Vector3(-4 + i * 1.5, 0, 9.5 + (i % 2) * 1.5); p.rotation.y = -0.6; get_parent().add_child(p); p.jouer(A[i])
	print('prêt ', Time.get_ticks_msec())
	for v in vues.split(","):
		var q: Array = V[v]; c.fov = q[2]; c.look_at_from_position(Vector3(q[0][0], q[0][1], q[0][2]), Vector3(q[1][0], q[1][1], q[1][2]))
		for i in (8 if v == vues.get_slice(",", 0) else 4):
			await RenderingServer.frame_post_draw; print(' image ', i, ' ', Time.get_ticks_msec())
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dos, v]); print("CAPTURE ", v)
	get_tree().quit()
