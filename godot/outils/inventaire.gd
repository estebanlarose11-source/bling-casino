extends Node3D
## Planche des modèles : godot --path . -- --inventaire=meubles/gondole,objets:collier --sortie=/tmp/x.png
func _ready() -> void:
	var L := []; var f := "/tmp/inventaire.png"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--inventaire="): L = Array(a.substr(13).split(","))
		if a.begins_with("--sortie="): f = a.substr(9)
	var w := WorldEnvironment.new(); var e := Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color(0.35, 0.37, 0.4); e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color.WHITE; e.ambient_light_energy = 0.7; e.tonemap_mode = Environment.TONE_MAPPER_AGX; w.environment = e; add_child(w)
	var s := DirectionalLight3D.new(); s.rotation = Vector3(-0.8, 0.5, 0); s.light_energy = 1.6; add_child(s); var n := ceili(sqrt(L.size() * 1.6)); var i := 0
	for q: String in L:
		var o: Node3D
		if ":" in q: var g: Node3D = load("res://assets/decor/%s.glb" % q.get_slice(":", 0)).instantiate(); o = g.get_node(q.get_slice(":", 1)).duplicate(); g.free()
		else: o = load("res://assets/%s.glb" % q).instantiate()
		add_child(o); var bb := AABB(); var un := true
		for m: MeshInstance3D in ([o] if o is MeshInstance3D else []) + o.find_children("*", "MeshInstance3D", true, false): var a := (o.global_transform.affine_inverse() * m.global_transform) * m.get_aabb(); bb = a if un else bb.merge(a); un = false
		var k := 1.0 / maxf(0.01, bb.size[bb.size.max_axis_index()]); var r := i / n; var c := i % n; var p := Node3D.new(); add_child(p); o.reparent(p); o.transform = Transform3D(Basis.IDENTITY, -bb.get_center()); p.scale = Vector3.ONE * k; p.rotation = Vector3(0.35, -0.5, 0); p.position = Vector3(c * 1.35, -r * 1.35, 0)
		var l := Label3D.new(); l.text = "%s\n%.2f x %.2f x %.2f" % [q.get_file(), bb.size.x, bb.size.y, bb.size.z]; l.font_size = 22; l.pixel_size = 0.003; l.position = p.position + Vector3(0, -0.62, 0.6); add_child(l); i += 1
	var cam := Camera3D.new(); add_child(cam); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; var rr := ceili(float(L.size()) / n); cam.size = maxf(rr * 1.35, n * 1.35 * 9 / 16.0) + 0.1; cam.position = Vector3((n - 1) * 0.675, -(rr - 1) * 0.675, 5)
	for k in 8: await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(f); get_tree().quit()
