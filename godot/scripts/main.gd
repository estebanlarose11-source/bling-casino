extends Node3D
var decor: Node3D
func _ready() -> void:
	var A := Array(OS.get_cmdline_user_args()); var arg := func(k: String) -> bool: return A.any(func(a): return a.begins_with(k))
	if "--chemins" in OS.get_cmdline_user_args(): Carte.construire_murs(self); add_child(load("res://outils/chemins.gd").new()); return
	if arg.call("--robot="): Carte.construire_murs(self); add_child(load("res://outils/robot.gd").new()); return
	# écran de chargement : un seul carton, le temps de lire le décor sur le disque
	Hud.polices(); var c := CanvasLayer.new(); c.layer = 9; add_child(c); var f := ColorRect.new(); f.color = Color("05070f"); c.add_child(f); f.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var l := Label.new(); l.text = "Dernier Acte"; l.add_theme_font_override("font", Hud.T1); l.add_theme_font_size_override("font_size", 92); l.add_theme_color_override("font_color", Hud.IVOIRE); f.add_child(l); l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var m := Label.new(); m.text = "Le rideau se lève…"; m.add_theme_font_override("font", Hud.T4); m.add_theme_font_size_override("font_size", 28); m.add_theme_color_override("font_color", Hud.OR); f.add_child(m); m.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); m.offset_top = 170; m.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; m.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	for i in 2: await RenderingServer.frame_post_draw
	RenderingServer.global_shader_parameter_set("courant", 1.0)
	decor = load("res://scripts/decor.gd").new(); decor.name = "Decor"; add_child(decor); Carte.construire_murs(self); await get_tree().physics_frame; await get_tree().physics_frame
	var j := Jeu.new(decor); j.robot = arg.call("--vues="); add_child(j)
	if j.robot: add_child(load("res://outils/vues.gd").new(j)); c.queue_free(); return
	if arg.call("--essai"): add_child(load("res://outils/essai.gd").new(j)); c.queue_free(); return
	for i in 3: await get_tree().process_frame
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE; var t := create_tween(); t.tween_property(f, "modulate:a", 0.0, 1.2); t.tween_callback(c.queue_free)
