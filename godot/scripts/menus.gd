class_name Menus extends CanvasLayer
## Titre, préparation, réglages, commandes, plan tactique, pause et écran de fin.
var jeu: Jeu
var racine := Control.new()
var th := Theme.new()
var ou := ""
var bureau: Bureau
const TOUCHES := [["Z Q S D", "Se déplacer"], ["Maj", "Courir"], ["C", "S’accroupir"], ["Souris", "Regarder"], ["Clic gauche", "Tirer"], ["Clic droit", "Viser"], ["1  2  3", "Changer d’arme (la même touche la range pendant l’entrée)"], ["R", "Recharger"], ["E", "Agir (rester appuyé)"], ["H", "Mettre le masque (rester appuyé)"], ["F", "Crier : tout le monde à terre"], ["G", "Lancer le sac"], ["X  /  B", "Fumigène / brouilleur portable (à acheter à l’établi)"], ["T", "Pixel coupe les caméras (petits casses) ; appeler Varga (banque)"], ["Tab", "Le plan"], ["V", "Vue derrière l’épaule"], ["1 à 4", "Répondre dans un dialogue"], ["Échap", "Pause"], ["F11", "Plein écran"]]

func _init(g: Jeu) -> void: jeu = g; bureau = Bureau.new(self); process_mode = Node.PROCESS_MODE_ALWAYS
func _ready() -> void:
	Hud.polices(); add_child(racine); racine.mouse_filter = Control.MOUSE_FILTER_IGNORE; racine.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); racine.theme = th; th.default_font = Hud.T3; th.default_font_size = 25
	var B := func(c: Color, g := 0.0, bord := Color.TRANSPARENT) -> StyleBoxFlat: var x := StyleBoxFlat.new(); x.bg_color = c; x.border_color = bord; x.border_width_left = int(g); x.content_margin_left = 20; x.content_margin_right = 20; x.content_margin_top = 9; x.content_margin_bottom = 9; return x
	for k in ["Button", "OptionButton"]:
		th.set_stylebox("normal", k, B.call(Color(1, 0.95, 0.85, 0.06))); th.set_stylebox("hover", k, B.call(Color(1, 0.95, 0.85, 0.16), 4, Hud.OR)); th.set_stylebox("pressed", k, B.call(Color(Hud.OR, 0.92))); th.set_stylebox("hover_pressed", k, B.call(Color(Hud.OR, 1.0))); th.set_stylebox("disabled", k, B.call(Color(1, 1, 1, 0.025))); var fo := StyleBoxFlat.new(); fo.draw_center = false; fo.border_color = Hud.OR; fo.set_border_width_all(2); th.set_stylebox("focus", k, fo)
		for q in [["font_color", Hud.IVOIRE], ["font_hover_color", Color.WHITE], ["font_focus_color", Color.WHITE], ["font_pressed_color", Color("10131f")], ["font_hover_pressed_color", Color("10131f")], ["font_disabled_color", Color(Hud.IVOIRE, 0.38)]]: th.set_color(q[0], k, q[1])
	th.set_color("font_color", "Label", Hud.IVOIRE); var pm := StyleBoxFlat.new(); pm.bg_color = Color("141a2b"); pm.set_content_margin_all(10); th.set_stylebox("panel", "PopupMenu", pm); th.set_font_size("font_size", "PopupMenu", 22)
	fenetre()
func fenetre() -> void:
	if DisplayServer.get_name() == "headless" or jeu.robot: return
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if Reglages.v.plein else DisplayServer.WINDOW_MODE_WINDOWED)
func fermer() -> void:
	ou = ""
	for c in racine.get_children(): racine.remove_child(c); c.queue_free()

# ───── petites pièces
func _fond(a: float, gauche := false) -> void:
	var g := Gradient.new(); g.set_color(0, Color(0.012, 0.018, 0.04, a)); g.set_color(1, Color(0.012, 0.018, 0.04, 0.0 if gauche else a)); var x := GradientTexture2D.new(); x.gradient = g; var r := TextureRect.new(); r.texture = x; r.stretch_mode = TextureRect.STRETCH_SCALE; r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; racine.add_child(r); r.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); if gauche: r.anchor_right = 0.72
func _colonne(x: float, w: float, haut := 0.0, bas := 0.0) -> VBoxContainer:
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 10); racine.add_child(v); v.anchor_top = 0; v.anchor_bottom = 1; v.offset_left = x; v.offset_right = x + w; v.offset_top = haut; v.offset_bottom = -bas; return v
func _txt(p: Node, t: String, z := 25, f: Font = null, c := Hud.IVOIRE, w := 0.0) -> Label:
	var l := Label.new(); l.text = t; l.add_theme_font_size_override("font_size", z); if f: l.add_theme_font_override("font", f)
	l.add_theme_color_override("font_color", c); if w > 0: l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.custom_minimum_size.x = w
	p.add_child(l); return l
func _bouton(p: Node, t: String, f: Callable, z := 27) -> Button:
	var b := Button.new(); b.text = t; b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.add_theme_font_size_override("font_size", z); b.add_theme_font_override("font", Hud.T2); p.add_child(b); b.pressed.connect(func(): jeu.sons.jouer("clic"); f.call()); return b
func _choix(p: Node, L: Array, val, f: Callable, z := 23) -> void: # L = [[valeur, texte]…]
	var h := HFlowContainer.new(); h.add_theme_constant_override("h_separation", 8); h.add_theme_constant_override("v_separation", 8); p.add_child(h); var g := ButtonGroup.new()
	for q in L: var b := _bouton(h, q[1], func(): f.call(q[0]), z); b.toggle_mode = true; b.button_group = g; b.set_pressed_no_signal(q[0] == val)
func _vide(p: Node, h: float) -> void: var c := Control.new(); c.custom_minimum_size.y = h; p.add_child(c)
func _premier(b: Button) -> void: if Input.get_connected_joypads(): b.grab_focus()

# ───── écran titre
func titre() -> void:
	fermer(); ou = "titre"; _fond(0.93, true); var v := _colonne(110, 640, 150, 60)
	_txt(v, "Dernier Acte", 128, Hud.T1); _txt(v, "De la laverie du coin aux 104 millions de la banque." if jeu.petit() else "Un seul braquage. Neuf masques. 104 millions.", 30, Hud.T4, Hud.OR); _vide(v, 60)
	var d := VBoxContainer.new(); d.add_theme_constant_override("separation", 10); d.custom_minimum_size.x = 470; d.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN; v.add_child(d); var g := jeu.gardee(); var b: Button
	if jeu.petit():
		var C: Dictionary = Campagne.C
		if Campagne.commencee(): b = _bouton(d, "Continuer   (%s)" % Campagne.gros(C.argent), func(): jeu.voyage.emit("planque", "planque", {}), 31)
		var n := _bouton(d, "Nouvelle carrière", nouvelle, 31 if not b else 27)
		if g: _bouton(d, "Reprendre la banque   (acte %s, %s)" % [Hud.ACT[g.S.act], Hud.mmss(g.S.t)], func(): jeu.voyage.emit("banque", "banque", g))
		_bouton(d, "Partie libre : la banque", prepare); _bouton(d, "Réglages", func(): reglages(titre)); _bouton(d, "Commandes", func(): commandes(titre)); _bouton(d, "Crédits", credits); _bouton(d, "Quitter", func(): get_tree().quit()); _premier(b if b else n)
	else:
		if g: b = _bouton(d, "Reprendre   (acte %s, %s)" % [Hud.ACT[g.S.act], Hud.mmss(g.S.t)], func(): jeu.partie(g), 31)
		var n := _bouton(d, "Préparer le braquage", prepare, 31); _bouton(d, "Réglages", func(): reglages(titre)); _bouton(d, "Commandes", func(): commandes(titre)); _bouton(d, "Quitter", func(): get_tree().quit()); _premier(b if b else n)
	var c := ConfigFile.new()
	if c.load(Jeu.FR) == OK: var f: Array = c.get_value("r", "fins", []).filter(func(k): return Donnees.FINS.has(k)); if f: _vide(v, 20); _txt(v, "Fins vues : %d / 7   %s" % [f.size(), "  ·  ".join(f.map(func(k): return Donnees.FINS[k].n))], 21, Hud.T3, Color(Hud.IVOIRE, 0.7), 640)

func nouvelle() -> void:
	fermer(); ou = "nouvelle"; _fond(0.95, true); var v := _colonne(110, 800, 200, 60); var vieux := Campagne.commencee(); _txt(v, "Tout recommencer ?" if vieux else "Le premier coup", 70, Hud.T1)
	if vieux: _txt(v, "Ta carrière actuelle sera effacée : %s, %d casses réussis et toutes les améliorations de la planque." % [Campagne.eur(Campagne.C.argent), Campagne.C.casses], 26, Hud.T3, Hud.ROUGE.lightened(0.25), 760); _vide(v, 10)
	_txt(v, "Tout commence par la Banque Centrale de Valmère, à neuf, avec la meilleure équipe de la ville. Tu y apprends le métier, 25 minutes environ. Ensuite tu arrives à la planque avec trois fois rien, et il faut tout reconstruire.", 26, Hud.T3, Color(Hud.IVOIRE, 0.88), 760); _vide(v, 16)
	var a := _bouton(v, "Commencer par la banque", func(): Campagne.recommencer(); jeu.oublier(); jeu.voyage.emit("banque", "banque", {"opt": {"diff": "normal" if Reglages.v.diff == "dur" else "facile", "court": true, "prologue": true}}), 32); _premier(a)
	_bouton(v, "Passer la banque, aller à la planque", func(): Campagne.recommencer(); Campagne.fin_prologue(false); jeu.voyage.emit("planque", "planque", {}), 27); _bouton(v, "Garder ma carrière" if vieux else "Retour", titre, 27)

func prepare() -> void:
	fermer(); ou = "prepare"; _fond(0.96, true); var v := _colonne(110, 900, 90, 50); var R: Dictionary = Reglages.v
	_txt(v, "Le plan", 76, Hud.T1); _txt(v, "Tu es le Metteur en scène. Vous entrez à neuf dans la Banque Centrale de Valmère, en bleu de travail. Trente-deux personnes sont à l’intérieur. Soixante coffres sont au sous-sol. La police arrivera, c’est prévu. Ce qui ne l’est pas : comment tu sortiras.", 25, Hud.T3, Color(Hud.IVOIRE, 0.88), 860); _vide(v, 6)
	_txt(v, "Difficulté", 25, Hud.T2, Hud.OR); _choix(v, [["facile", "Répétition (facile)"], ["normal", "Première (normal)"], ["dur", "Gala (difficile)"]], R.diff, func(k): R.diff = k)
	_txt(v, "Durée", 25, Hud.T2, Hud.OR); _choix(v, [[false, "Complète : 45 minutes"], [true, "Courte : 25 minutes"]], R.court, func(k): R.court = k)
	var A := [["m4a1", "Colt M4A1"], ["ak74", "AK-74M"], ["spas12", "Franchi SPAS-12"], ["scorpion", "CZ Scorpion Evo 3"]]
	_txt(v, "Arme principale", 25, Hud.T2, Hud.OR); _choix(v, A, R.arme1, func(k): R.arme1 = k)
	_txt(v, "Deuxième arme (le Springfield XD est toujours dans ta poche)", 25, Hud.T2, Hud.OR); _choix(v, A, R.arme2, func(k): R.arme2 = k); _vide(v, 14)
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 12); v.add_child(h); var b := _bouton(h, "Entrer dans la banque", func(): 
		if R.arme1 == R.arme2: R.arme2 = "spas12" if R.arme1 != "spas12" else "m4a1"
		Reglages.garder(); jeu.oublier(); if jeu.petit(): jeu.voyage.emit("banque", "banque", {})
		else: jeu.partie(), 32); _bouton(h, "Retour", titre, 32); _premier(b)

# ───── réglages, commandes, crédits
func reglages(retour: Callable) -> void:
	fermer(); ou = "reglages"; _fond(0.94, jeu.etat == "titre"); var v := _colonne(110, 860, 110, 50); var R: Dictionary = Reglages.v; _txt(v, "Réglages", 76, Hud.T1); _vide(v, 8)
	if jeu.etat == "titre" or jeu.s is Repaire: _txt(v, "Difficulté", 25, Hud.T2, Hud.OR); _choix(v, [["facile", "Répétition (facile)"], ["normal", "Première (normal)"], ["dur", "Gala (difficile)"]], R.diff, func(k): R.diff = k, 21)
	_txt(v, "Qualité de l’image", 25, Hud.T2, Hud.OR); var L := []; for i in 4: L.append([i, Reglages.NOMS[i]])
	_choix(v, L, R.q, func(k): R.q = k; Reglages.garder(), 21)
	for q in [["Souris", "souris", 0.2, 3.0], ["Champ de vision", "fov", 60.0, 100.0], ["Musique", "musique", 0.0, 1.0], ["Sons et voix", "sons", 0.0, 1.0]]:
		var h := HBoxContainer.new(); v.add_child(h); var l := _txt(h, q[0], 25, Hud.T2); l.custom_minimum_size.x = 260; var c := HSlider.new(); c.min_value = q[2]; c.max_value = q[3]; c.step = (q[3] - q[2]) / 40; c.value = R[q[1]]; c.custom_minimum_size = Vector2(420, 44); c.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(c)
		var fmt := func(x: float) -> String: return "%d°" % x if q[1] == "fov" else "%d %%" % roundi(x * 100)
		var n := _txt(h, "  " + fmt.call(R[q[1]]), 25)
		c.value_changed.connect(func(x: float): R[q[1]] = x; n.text = "  " + fmt.call(x); if q[1] in ["musique", "sons"]: jeu.sons.regler(); if q[1] == "fov" and jeu.j: jeu.j.fov = x)
	_txt(v, "Écran", 25, Hud.T2, Hud.OR); _choix(v, [[true, "Plein écran"], [false, "Fenêtre"]], R.plein, func(k): R.plein = k; fenetre()); _vide(v, 14)
	var b := _bouton(v, "Enregistrer et revenir", func(): Reglages.garder(); retour.call()); b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN; _premier(b)
func commandes(retour: Callable) -> void:
	fermer(); ou = "commandes"; _fond(0.95, jeu.etat == "titre"); var v := _colonne(110, 900, 70, 40); _txt(v, "Commandes", 76, Hud.T1); var g := GridContainer.new(); g.columns = 2; g.add_theme_constant_override("h_separation", 34); g.add_theme_constant_override("v_separation", 5); v.add_child(g)
	for q in TOUCHES: var l := _txt(g, q[0], 24, Hud.T2, Hud.OR); l.custom_minimum_size.x = 170; _txt(g, q[1], 24)
	_txt(v, "Une manette Xbox ou PlayStation marche aussi.", 21, Hud.T3, Color(Hud.IVOIRE, 0.7)); var b := _bouton(v, "Retour", retour); b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN; _premier(b)
func credits() -> void:
	fermer(); ou = "credits"; _fond(0.96); var v := _colonne(110, 1500, 80, 40); _txt(v, "Crédits", 76, Hud.T1); var sc := ScrollContainer.new(); sc.size_flags_vertical = Control.SIZE_EXPAND_FILL; v.add_child(sc); var f := "res://data/credits.txt"; _txt(sc, FileAccess.get_file_as_string(f) if FileAccess.file_exists(f) else "", 21, Hud.T3, Color(Hud.IVOIRE, 0.9), 1460); var b := _bouton(v, "Retour", titre); b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN; _premier(b)

# ───── pause
func pause() -> void:
	fermer(); ou = "pause"; _fond(0.8); var v := _colonne(110, 560, 190, 60); var cs: bool = jeu.s is Casse; _txt(v, "Entracte", 90, Hud.T1); _txt(v, ("Si tu pars maintenant, tu perds ce que tu portes." if jeu.S.masque else "Personne ne t’a vu : tu peux repartir sans risque.") if cs else "Partie enregistrée.", 24, Hud.T4, Hud.OR, 540); _vide(v, 24); _premier(_bouton(v, "Reprendre", func(): jeu.pause(false), 31)); _bouton(v, "Réglages", func(): reglages(pause)); _bouton(v, "Commandes", func(): commandes(pause))
	if cs: _bouton(v, "Abandonner et rentrer à la planque", func(): get_tree().paused = false; jeu.s.finir("arrete" if jeu.S.masque else "rate", "Tu as abandonné en plein casse." if jeu.S.masque else "Tu as préféré repartir."); jeu.rentrer(jeu.s.resultat()))
	if jeu.S.opt.get("prologue", false): _bouton(v, "Passer la banque, aller à la planque", func(): get_tree().paused = false; jeu.oublier(); jeu.apres_prologue(false))
	_bouton(v, "Revenir au titre", func(): jeu.garder(); jeu.vers_titre())

# ───── plan tactique
func plan(s: Braquage, niveau := -1) -> void:
	fermer(); ou = "plan"; _fond(0.9); var S := s.S; var P := Plan.new(); P.s = s; P.lv = niveau if niveau >= 0 else (0 if S.pl.y < -2 else (2 if S.pl.y > 3 else 1)); racine.add_child(P); P.anchor_right = 1; P.anchor_bottom = 1; P.offset_left = 60; P.offset_top = 150; P.offset_right = -760; P.offset_bottom = -50
	var h := HBoxContainer.new(); h.position = Vector2(60, 50); h.add_theme_constant_override("separation", 26); racine.add_child(h); _txt(h, "Le plan", 60, Hud.T1); var hh := HBoxContainer.new(); hh.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(hh); _choix(hh, [[0, "Sous-sol"], [1, "Rez-de-chaussée"], [2, "Étage"]], P.lv, func(k): P.lv = k); hh.get_child(0).custom_minimum_size.x = 480
	var sc := ScrollContainer.new(); racine.add_child(sc); sc.anchor_left = 1; sc.anchor_right = 1; sc.anchor_bottom = 1; sc.offset_left = -720; sc.offset_right = -50; sc.offset_top = 50; sc.offset_bottom = -40; sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 7); v.custom_minimum_size.x = 650; sc.add_child(v); var refaire := func(): plan(s, P.lv)
	_txt(v, "La Troupe", 26, Hud.T2, Hud.OR); var J := Donnees.JOBS.keys().filter(func(k): return k != "tunnel" or (S.act >= 3 and S.tunnel < 1))
	for c in S.crew:
		var l := HBoxContainer.new(); l.add_theme_constant_override("separation", 12); v.add_child(l); var n := _txt(l, c.n, 25, Hud.T2, Hud.IVOIRE if c.st in ["ok", "distance"] else Hud.ROUGE); n.custom_minimum_size.x = 160
		var e := _txt(l, "Moral %d · Fatigue %d" % [c.moral, c.fat] if c.st == "ok" else {"down": "À terre", "mort": "Mort", "capture": "Capturé", "distance": "À la planque"}[c.st], 19, Hud.T3, Color(Hud.IVOIRE, 0.72)); e.custom_minimum_size.x = 180; e.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		if c.st != "ok": continue
		var o := OptionButton.new(); o.custom_minimum_size.x = 280; o.add_theme_font_size_override("font_size", 21); l.add_child(o)
		for i in J.size(): o.add_item(Donnees.JOBS[J[i]].n + ("  ★" if J[i] in Donnees.SPEC.get(c.id, [c.job]) else "")); o.set_item_tooltip(i, Donnees.JOBS[J[i]].d); if J[i] == c.job: o.select(i)
		o.item_selected.connect(func(i: int): s.poste(c.id, J[i]); jeu.sons.jouer("clic"))
	_txt(v, "★ son métier. Hors de son métier, un équipier travaille moins vite.", 18, Hud.T3, Color(Hud.IVOIRE, 0.65))
	_txt(v, "Régime des perceuses", 26, Hud.T2, Hud.OR); _choix(v, [["doux", "Doux"], ["normal", "Normal"], ["force", "Forcé (chauffe)"]], S.mode, func(k): s.regime(k), 21)
	_txt(v, "Coffres en priorité", 26, Hud.T2, Hud.OR); _choix(v, [["proche", "Au plus près"], ["std", "Les petits"], ["or", "L’or d’abord"]], S.prio, func(k): S.prio = k, 21)
	if S.act >= 3:
		_txt(v, "Sortie" + ("" if S.act >= 5 else " : la choisir lance le dernier acte"), 26, Hud.T2, Hud.OR)
		for k in Donnees.EXITS: var w := s.sortie_bloquee(k); var x: Dictionary = Donnees.EXITS[k]; var b := _bouton(v, x.n + "\n" + (x.d if w == "" else w), func(): s.choisir_sortie(k); refaire.call(), 20); b.disabled = w != ""; b.toggle_mode = true; b.set_pressed_no_signal(S.exit == k)
		if S.exit != "": var b := _bouton(v, "Troupe rappelée" if S.rappel else "Rappeler toute la Troupe à la sortie", func(): s.rappeler(); refaire.call(), 25); b.disabled = S.rappel
	_bouton(v, "Fermer le plan  (Tab)", func(): jeu.plan(false), 25)

# ───── fin
func fin(S: Dictionary, r: Dictionary) -> void:
	fermer(); ou = "fin"; _fond(0.0); var fd: TextureRect = racine.get_child(0); fd.modulate.a = 1; var nuit := ColorRect.new(); nuit.color = Color(0.01, 0.014, 0.03, 0.0); racine.add_child(nuit); nuit.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); create_tween().tween_property(nuit, "color:a", 0.9, 1.4)
	var f: Dictionary = S.fin; var q: Dictionary = Donnees.FINS[f.f]; var bad: bool = f.f in ["echec", "carnage"]; var v := _colonne(150, 1100, 90, 40); v.modulate.a = 0; create_tween().tween_property(v, "modulate:a", 1.0, 1.6).set_delay(0.8)
	_txt(v, q.s, 32, Hud.T4, Hud.OR); _txt(v, q.n, 130, Hud.T1, Hud.ROUGE if bad else Hud.IVOIRE); _txt(v, f.why, 28, Hud.T2, Color(Hud.IVOIRE, 0.9), 1000); _vide(v, 10)
	var g := GridContainer.new(); g.columns = 4; g.add_theme_constant_override("h_separation", 40); g.add_theme_constant_override("v_separation", 12); v.add_child(g); var n: int = S.crew.filter(func(c): return c.st in ["ok", "distance"]).size() + 1
	var L := [["Butin sorti", Braquage.nb(f.m) + " M€"], ["Par personne", Braquage.nb(f.m / f.libres) + " M€" if f.libres and f.m else "Rien"], ["La Troupe", "Tous morts" if f.f == "carnage" else ("Arrêtée" if f.f == "echec" else "%d sur %d libres" % [n, S.crew.size() + 1])], ["Coffres ouverts", "%d / 60" % S.ouverts], ["Otages libérés", str(S.stat.liberes)], ["Morts", str(S.morts.otages + S.morts.police + S.morts.equipe)], ["Assauts repoussés", str(S.vague)], ["Durée", Hud.mmss(f.t)]]
	for x in L: var c := VBoxContainer.new(); c.custom_minimum_size.x = 220; g.add_child(c); _txt(c, x[1], 40, Hud.T1); _txt(c, x[0], 21, Hud.T3, Color(Hud.IVOIRE, 0.7))
	if r.bat: _txt(v, "Nouveau record pour cette difficulté : avant, %s M€." % Braquage.nb(r.avant), 24, Hud.T2, Hud.OR)
	_vide(v, 8); _txt(v, q.e, 30, Hud.T4, Hud.IVOIRE, 980); _vide(v, 12); var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 12); v.add_child(h); if jeu.S.opt.get("prologue", false): _premier(_bouton(h, "La suite : la planque", func(): jeu.apres_prologue(not jeu.S.fin.f in ["echec", "carnage"]), 32))
	elif jeu.S.opt.get("camp", false): _premier(_bouton(h, "Rentrer à la planque", func(): jeu.rentrer(jeu.s.resultat()), 32))
	else: _premier(_bouton(h, "Refaire le braquage", prepare2, 30)); _bouton(h, "Revenir au titre", jeu.vers_titre, 30)
	; _txt(v, "Fins vues : %d / 7" % r.fins, 21, Hud.T3, Color(Hud.IVOIRE, 0.65))
func prepare2() -> void: jeu.voyage.emit("banque", "banque", {"opt": jeu.S.opt})
