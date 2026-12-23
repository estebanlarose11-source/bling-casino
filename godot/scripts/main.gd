extends Node3D
## Démarrage et changements de lieu : un carton, l'ancien lieu est libéré, le nouveau est lu sur le disque.
const CARTON := {"titre": ["Dernier Acte", "Le rideau se lève…"], "planque": ["La planque", "La porte se referme derrière toi"], "banque": ["Banque Centrale de Valmère", "Neuf masques, soixante coffres"]}
const ASTUCES := ["Une vitrine brisée réveille le quartier. Avec le coupe-verre de l’établi, personne n’entend rien.", "X lance un fumigène : la police ne voit plus à travers pendant 12 secondes.", "Une arme impressionnante garde les gens au sol plus longtemps, même sans tirer.", "Dans la penderie, choisis « Surprise » : l’équipe change de masques à chaque casse.", "Chaque rang de réputation ouvre de nouveaux lieux, de nouvelles armes et de meilleurs équipiers.", "Pixel coupe les caméras avec T. Garde la boucle pour le moment où tu passes devant.", "Le patron donne plus souvent le code si ton plan est « Menaçant ».", "Prendre l’enregistreur des caméras fait baisser l’attention de la police sur ce lieu.", "Les cours du bijoutier changent après chaque casse. Attends le bon jour pour vendre.", "Avec un décodeur meilleur, retourne dans les lieux déjà braqués : leurs coffres annexes t’attendent.", "Un coffre-fort trop petit fait perdre la moitié de ce qui dépasse.", "Un sac plein ne sert à rien si la voiture est trop petite. Pense au garage.", "Tiens les gens en joue : personne ne court vers le bouton d’alarme sous ton regard.", "Attacher quelqu’un prend deux secondes. C’est moins qu’une minute de police en avance.", "Un lieu trop souvent braqué est surveillé. Laisse-le refroidir."]
var decor: Node3D
var boite: Node3D
var c := CanvasLayer.new()
var f := ColorRect.new()
var l1 := Label.new()
var l2 := Label.new()
var l3 := Label.new()
var occupe := false
func _ready() -> void:
	var A := Array(OS.get_cmdline_user_args()); var arg := func(k: String) -> bool: return A.any(func(a): return a.begins_with(k))
	if arg.call("--regard="): add_child(load("res://outils/regard.gd").new()); return
	if "--chemins" in OS.get_cmdline_user_args(): Carte.charger("banque"); Carte.construire_murs(self); add_child(load("res://outils/chemins.gd").new()); return
	if arg.call("--inventaire="): add_child(load("res://outils/inventaire.gd").new()); return
	if arg.call("--robot="): Carte.charger("banque"); Carte.construire_murs(self); add_child(load("res://outils/robot.gd").new()); return
	if arg.call("--braqueur="): add_child(load("res://outils/braqueur.gd").new()); return
	_carton()
	if "--parcours" in OS.get_cmdline_user_args(): Campagne.essai = true; add_child(load("res://outils/parcours.gd").new(self)); return
	if arg.call("--scenes="): Campagne.essai = true; add_child(load("res://outils/scenes.gd").new(self)); return
	if arg.call("--vues=") or arg.call("--essai"):
		Campagne.essai = true; _dit("titre"); for i in 2: await RenderingServer.frame_post_draw
		var j := await _monter("banque", "", {}, arg.call("--vues=")); add_child(load("res://outils/vues.gd" if j.robot else "res://outils/essai.gd").new(j)); c.queue_free(); return
	aller("planque", "titre", {})
func _carton() -> void:
	Hud.polices(); c.layer = 9; add_child(c); f.color = Color("05070f"); c.add_child(f); f.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for q in [[l1, Hud.T1, 92, Hud.IVOIRE, 0, 0], [l2, Hud.T4, 30, Hud.OR, 170, 0], [l3, Hud.T3, 23, Color(Hud.IVOIRE, 0.75), 0, -110]]: var l: Label = q[0]; l.add_theme_font_override("font", q[1]); l.add_theme_font_size_override("font_size", q[2]); l.add_theme_color_override("font_color", q[3]); f.add_child(l); l.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); l.offset_top = q[4]; l.offset_bottom = q[5]; l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM if q[5] else VERTICAL_ALIGNMENT_CENTER
func _dit(k: String) -> void: var q: Array = CARTON[k] if CARTON.has(k) else [Casse.REG[k].n, Casse.REG[k].s]; l1.text = q[0]; l2.text = q[1]; l3.text = "" if k == "titre" else ASTUCES[randi() % ASTUCES.size()]
func aller(lieu: String, mode: String, x: Dictionary) -> void:
	if occupe: return
	occupe = true; get_tree().paused = false; _dit("titre" if mode == "titre" else lieu); f.mouse_filter = Control.MOUSE_FILTER_STOP; var t0 := Time.get_ticks_msec()
	if boite: var t := create_tween(); t.tween_property(f, "modulate:a", 1.0, 0.45); await t.finished; for i in 2: await get_tree().process_frame
	f.modulate.a = 1.0; for i in 2: await RenderingServer.frame_post_draw
	await _monter(lieu, mode, x, false); for i in 3: await get_tree().process_frame
	if mode != "titre": var r := 1.4 - (Time.get_ticks_msec() - t0) / 1000.0; if r > 0: await get_tree().create_timer(r).timeout   # le temps de lire l'astuce
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE; var t := create_tween(); t.tween_property(f, "modulate:a", 0.0, 0.9); occupe = false
func _monter(lieu: String, mode: String, x: Dictionary, robot: bool) -> Jeu:
	if boite: boite.queue_free(); boite = null; for i in 2: await get_tree().process_frame
	RenderingServer.global_shader_parameter_set("courant", 1.0); boite = Node3D.new(); add_child(boite); Carte.charger(lieu); decor = load("res://scripts/decor.gd").new(lieu); decor.name = "Decor"; boite.add_child(decor); Carte.construire_murs(boite); await get_tree().physics_frame; await get_tree().physics_frame
	var j := Jeu.new(decor, mode, x); j.robot = robot; j.voyage.connect(aller); boite.add_child(j); return j
