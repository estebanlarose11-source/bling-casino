class_name Bureau extends RefCounted
## Les postes de la planque : plan, équipe, Pixel, téléphone, coffres, établi, arsenal, garage, bilan.
## La caméra montre le poste à gauche ; le menu occupe la droite de l'écran.
const L := 860.0
var m: Menus
var id := ""
var arg = null
var mot := ""       # dernière réplique au téléphone
func _init(x: Menus) -> void: m = x
func ouvrir(k: String, x = null) -> void:
	if k == "telephone" and id != k:   # ça sonne, puis il décroche
		var mots := "Monsieur Anselme, bijoutier. J’aurais bien racheté ces bijoux… Qu’est-ce que tu me proposes ?" if Campagne.pieces() else "Monsieur Anselme, bijoutier. Rappelle-moi quand tu auras quelque chose qui brille."
		m.jeu.sons.jouer("sonnerie"); m.get_tree().create_timer(1.2).timeout.connect(func(): if id == "telephone" and m.jeu.ouvre == "telephone": m.jeu.sons.dire("Monsieur Anselme", mots))
	id = k; if x != null: arg = x
	call("_" + k)
func refaire() -> void: ouvrir(id)

# ───── pièces communes
func _page(titre: String, sous := "") -> VBoxContainer:
	m.fermer(); m.ou = "bureau"; var g := Gradient.new(); g.set_color(0, Color(0.012, 0.018, 0.04, 0.0)); g.set_color(1, Color(0.012, 0.018, 0.04, 0.96)); g.add_point(0.22, Color(0.012, 0.018, 0.04, 0.93)); var t := GradientTexture2D.new(); t.gradient = g; var r := TextureRect.new(); r.texture = t; r.stretch_mode = TextureRect.STRETCH_SCALE; r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; m.racine.add_child(r); r.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); r.anchor_left = 1; r.offset_left = -L - 210
	var tete := HBoxContainer.new(); m.racine.add_child(tete); tete.anchor_left = 1; tete.anchor_right = 1; tete.offset_left = -L - 40; tete.offset_right = -50; tete.offset_top = 36
	var a := m._txt(tete, titre, 58, Hud.T1); a.size_flags_horizontal = Control.SIZE_EXPAND_FILL; var b := m._txt(tete, Campagne.gros(Campagne.C.argent), 40, Hud.T1, Hud.OR); b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var sc := ScrollContainer.new(); m.racine.add_child(sc); sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; sc.anchor_left = 1; sc.anchor_right = 1; sc.anchor_bottom = 1; sc.offset_left = -L - 40; sc.offset_right = -40; sc.offset_top = 118; sc.offset_bottom = -112
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 9); v.custom_minimum_size.x = L - 20; sc.add_child(v)
	if sous: m._txt(v, sous, 22, Hud.T3, Color(Hud.IVOIRE, 0.82), L - 20)
	return v
func _pied(L2: Array) -> void:   # boutons du bas : [texte, action, actif]
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 12); m.racine.add_child(h); h.anchor_left = 1; h.anchor_right = 1; h.anchor_top = 1; h.anchor_bottom = 1; h.offset_left = -L - 40; h.offset_right = -50; h.offset_top = -92; h.offset_bottom = -34; var un: Button = null
	for q in L2 + [["Fermer  (Échap)", m.jeu.fermer_bureau, true]]: var b := m._bouton(h, q[0], q[1], 26); b.disabled = not q[2]; if not un and q[2]: un = b
	if un: m._premier(un)
func _boite(p: Node, c := Color(1, 0.95, 0.85, 0.05)) -> VBoxContainer:
	var a := PanelContainer.new(); var s := StyleBoxFlat.new(); s.bg_color = c; s.content_margin_left = 20; s.content_margin_right = 20; s.content_margin_top = 13; s.content_margin_bottom = 14; a.add_theme_stylebox_override("panel", s); p.add_child(a); a.size_flags_horizontal = Control.SIZE_EXPAND_FILL; var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 5); a.add_child(v); return v
func _ligne(p: Node) -> HBoxContainer: var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 14); p.add_child(h); return h
func _etire(l: Control) -> void: l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
func _achat(p: Node, t: String, prix: float, f: Callable) -> Button:   # bouton doré : le prix, ou ce qui manque
	var ok: bool = Campagne.C.argent >= prix; var b := Button.new(); b.text = "%s   %s" % [t, Campagne.gros(prix)]; b.add_theme_font_override("font", Hud.T2); b.add_theme_font_size_override("font_size", 23); b.disabled = not ok; b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	if ok: for q in [["normal", 0.88], ["hover", 1.0], ["pressed", 0.7]]: var s := StyleBoxFlat.new(); s.bg_color = Color(Hud.OR, 1).darkened(1 - q[1]); s.content_margin_left = 20; s.content_margin_right = 20; s.content_margin_top = 9; s.content_margin_bottom = 9; b.add_theme_stylebox_override(q[0], s)
	if ok: for q in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color"]: b.add_theme_color_override(q, Color("10131f"))
	p.add_child(b); b.pressed.connect(func(): f.call()); return b
func _pastilles(p: Node, n: int, t: int) -> void:
	var l := m._txt(p, "●".repeat(n) + "○".repeat(t - n), 19, Hud.T3, Hud.OR); l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
## une amélioration : ce qu'on a, ce qu'on aurait, le prix
func _am(p: Node, k: String) -> void:
	var A: Dictionary = Campagne.AM[k]; var n := Campagne.niv(k); var v := _boite(p); var h := _ligne(v); var t := m._txt(h, A.n, 28, Hud.T2); _etire(t); _pastilles(h, n, A.lv.size() - 1)
	m._txt(v, A.d, 20, Hud.T3, Color(Hud.IVOIRE, 0.7), L - 70); var h2 := _ligne(v); var c := VBoxContainer.new(); c.add_theme_constant_override("separation", 0); _etire(c); h2.add_child(c); m._txt(c, "Maintenant : " + A.lv[n][2], 22, Hud.T3, Hud.IVOIRE, 460)
	var pr := Campagne.prix(k)
	if pr < 0: m._txt(h2, "Au maximum", 23, Hud.T2, Hud.OR); return
	m._txt(c, "Ensuite : " + A.lv[n + 1][2], 22, Hud.T2, Hud.OR, 460); _achat(h2, "Améliorer", pr, func(): if Campagne.ameliorer(k): m.jeu.sons.jouer("ok"); m.jeu.sons.jouer("billets"); refaire())
func _carte(p: Node, titre: String, txt: String, actif: bool, f: Callable, grise := "", haut := 118.0) -> void:   # une des trois cartes d'un choix
	var b := Button.new(); b.toggle_mode = true; b.set_pressed_no_signal(actif); b.disabled = grise != ""; b.custom_minimum_size = Vector2((L - 20 - 20) / 3, haut); b.clip_contents = true; p.add_child(b); var v := VBoxContainer.new(); v.mouse_filter = Control.MOUSE_FILTER_IGNORE; v.add_theme_constant_override("separation", 1); b.add_child(v); v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); v.offset_left = 16; v.offset_right = -10; v.offset_top = 9; var c := Color("10131f") if actif else (Color(Hud.IVOIRE, 0.45) if grise else Hud.IVOIRE); m._txt(v, titre, 25, Hud.T2, c); m._txt(v, grise if grise else txt, 18, Hud.T3, Color(c, c.a * 0.85), (L - 40) / 3 - 28); b.pressed.connect(func(): m.jeu.sons.jouer("clic"); f.call())
static func etoiles(n: int, t := 5) -> String: return "★".repeat(n) + "☆".repeat(t - n)

# ───── le plan
func _plan() -> void:
	var C: Dictionary = Campagne.C; var k: String = C.cible; var Q: Dictionary = Campagne.LIEUX[k]; var v := _page("Le plan"); var b := _boite(v); var h := _ligne(b); _etire(m._txt(h, Q.n, 32, Hud.T2)); m._txt(h, etoiles(Q.et), 27, Hud.T3, Hud.OR)
	m._txt(b, Q.d, 21, Hud.T3, Color(Hud.IVOIRE, 0.82), L - 70); var h2 := _ligne(b); var x := "Butin : %s" % Q.but; if C.faits.get(k, 0): x += "   ·   %s sur 3 défis   ·   record %s" % [int(C.etoiles.get(k, 0)), Campagne.gros(C.records.get(k, 0))]
	_etire(m._txt(h2, x, 21, Hud.T2, Hud.OR)); m._bouton(h2, "Choisir un autre lieu", func(): ouvrir("ville"), 21)
	if Campagne.vigi(k): m._txt(b, ["", "Surveillance légère depuis ton dernier passage.", "Surveillance renforcée : la police viendra plus vite, le butin est plus gros.", "Lieu très surveillé : un vigile en plus, la police est tout près.", "Lieu brûlant. Laisse-le refroidir en braquant ailleurs."][Campagne.vigi(k)], 20, Hud.T3, Hud.ROUGE.lightened(0.25), L - 70)
	var g := Campagne.genre()
	for e in ["arr", "man", "sor"]:
		m._txt(v, Campagne.ORDRE[g][e], 25, Hud.T2, Hud.OR); var li := HBoxContainer.new(); li.add_theme_constant_override("separation", 10); v.add_child(li)
		for o in Campagne.PLAN[g][e]: var q: Array = Campagne.PLAN[g][e][o]; _carte(li, q[0], q[1], C.plan[g][e] == o, func(): Campagne.choisir(e, o); refaire(), "Engage d’abord un conducteur au tableau de l’équipe." if o == "chauffeur" and C.equipe.conducteur == "" else "", 128)
	if g == "banque": m._txt(v, "Durée", 25, Hud.T2, Hud.OR); m._choix(v, [[false, "Complète : 45 minutes"], [true, "Courte : 25 minutes"]], Reglages.v.court, func(z): Reglages.v.court = z; Reglages.garder(), 21)
	var n := Campagne.engages(); m._txt(v, "Équipe : %s" % ("tu y vas seul" if n.is_empty() else "%s   ·   ils prennent %d %% du butin" % [", ".join(n.map(func(i): return Campagne.GENS[i].n)), Campagne.part()]), 22, Hud.T3); if Campagne.avance() > 0: m._txt(v, "À payer avant de partir : %s" % Campagne.eur(Campagne.avance()), 22, Hud.T2, Hud.OR)
	if g == "banque" and Campagne.place() < 40e6: m._txt(v, "Attention : il reste %s de place dans ton coffre-fort. La moitié de ce qui dépasse sera perdue." % Campagne.gros(Campagne.place()), 21, Hud.T2, Hud.ROUGE.lightened(0.2), 900)
	var w := Campagne.manque(); _pied([["Partir braquer" if w == "" else w, m.jeu.partir, w == ""], ["L’équipe", func(): m.jeu.bureau("equipe"), true]])
func _ville() -> void:
	m.fermer(); m.ou = "ville"; var n := ColorRect.new(); n.color = Color(0.012, 0.018, 0.04, 0.97); m.racine.add_child(n); n.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var r := TextureRect.new(); r.texture = load("res://assets/tex/plan_ville.webp"); r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED; r.modulate = Color(0.62, 0.60, 0.58); m.racine.add_child(r); r.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); r.offset_left = 50; r.offset_right = -50; r.offset_top = 130; r.offset_bottom = -110; r.clip_contents = true
	var t := m._txt(m.racine, "Valmère", 64, Hud.T1); t.position = Vector2(60, 30); var u := m._txt(m.racine, "Du plus simple au plus dur. D’autres lieux ouvriront.", 24, Hud.T4, Hud.OR); u.position = Vector2(370, 62)
	for k in Campagne.LIEUX:
		var Q: Dictionary = Campagne.LIEUX[k]; var pr: bool = Q.get("bientot", false); var b := Button.new(); b.disabled = pr; r.add_child(b); b.anchor_left = Q.x; b.anchor_right = Q.x; b.anchor_top = Q.y; b.anchor_bottom = Q.y; b.custom_minimum_size = Vector2(286, 92); b.offset_left = -143; b.offset_top = -46
		for z in [["normal", Color(0.03, 0.04, 0.08, 0.9)], ["hover", Color(0.10, 0.11, 0.17, 0.97)], ["disabled", Color(0.03, 0.04, 0.08, 0.62)], ["pressed", Color(0.2, 0.17, 0.1, 1)]]: var s := StyleBoxFlat.new(); s.bg_color = z[1]; s.border_width_left = 5; s.border_color = Hud.OR if Campagne.C.cible == k else (Color(Hud.IVOIRE, 0.15) if pr else Color(Hud.IVOIRE, 0.6)); b.add_theme_stylebox_override(z[0], s)
		var v := VBoxContainer.new(); v.mouse_filter = Control.MOUSE_FILTER_IGNORE; v.add_theme_constant_override("separation", -2); b.add_child(v); v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); v.offset_left = 18; v.offset_top = 7; var c := Color(Hud.IVOIRE, 0.5 if pr else 1.0); var no := m._txt(v, Q.n, 22 if Q.n.length() < 22 else 18, Hud.T2, c); no.clip_text = true; m._txt(v, etoiles(Q.et), 18, Hud.T3, Color(Hud.OR, c.a)); m._txt(v, "Bientôt" if pr else Q.but, 17, Hud.T3, Color(c, c.a * 0.8)); b.pressed.connect(func(): Campagne.C.cible = k; Campagne.garder(); m.jeu.sons.jouer("clic"); ouvrir("plan"))
	var f := m._bouton(m.racine, "Retour au plan  (Échap)", func(): ouvrir("plan"), 26); f.anchor_top = 1; f.anchor_bottom = 1; f.offset_left = 60; f.offset_top = -88; f.offset_bottom = -34; m._premier(f)

# ───── l'équipe
func _equipe() -> void:
	var C: Dictionary = Campagne.C; var v := _page("L’équipe", "Plus ils sont chers, meilleurs ils sont. Chacun touche une avance à chaque casse, puis sa part du butin.")
	for k in Campagne.METIERS:
		var h := _ligne(v); m._txt(h, Campagne.METIERS[k][0], 27, Hud.T2, Hud.OR); var d := m._txt(h, Campagne.METIERS[k][1], 20, Hud.T3, Color(Hud.IVOIRE, 0.65)); d.size_flags_vertical = Control.SIZE_SHRINK_CENTER; var li := HBoxContainer.new(); li.add_theme_constant_override("separation", 10); v.add_child(li)
		for i in Campagne.GENS:
			var g: Dictionary = Campagne.GENS[i]; if g.m != k: continue
			if C.prison.has(i): _carte(li, g.n, "Arrêté. Caution : %s, ou libre dans %d casse%s." % [Campagne.eur(Campagne.caution(i)), C.prison[i], "s" if C.prison[i] > 1 else ""], false, func(): if Campagne.liberer(i): m.jeu.sons.jouer("ok"); refaire(), "", 166)
			else: _carte(li, "%s   %s" % [g.n, "★".repeat(1 + int(g.q > 1) + int(g.q > 1.5))], "%s\nPart %d %%  ·  avance %s" % [g.d, g.part, Campagne.eur(g.avance)], C.equipe[k] == i, func(): Campagne.engager(i); refaire(), "", 166)
	m._txt(v, "Part totale de l’équipe : %d %%.   Avance : %s." % [Campagne.part(), Campagne.eur(Campagne.avance() - Campagne.LIEUX[C.cible].get("prep", 0))], 23, Hud.T2); _pied([["Le plan", func(): m.jeu.bureau("plan"), true]])
func _pixel() -> void:
	var v := _page("Pixel", "« Je ne bouge pas d’ici. Offre-moi de meilleures machines et je t’ouvre tout ce qui a un fil. »"); for k in ["cameras", "antenne", "decodeur"]: _am(v, k)
	if Campagne.niv("decodeur") < 3: m._txt(v, "Dans l’épicerie et la bijouterie, un coffre annexe reste fermé tant que Pixel n’a pas le décodeur niveau 3. Il contient plus que tout le reste réuni.", 21, Hud.T4, Hud.OR, L - 30)
	_pied([])

# ───── le téléphone : revendre
func _telephone() -> void:
	var C: Dictionary = Campagne.C; var v := _page("Le téléphone"); m._txt(v, mot if mot else ("« Monsieur Anselme, bijoutier. J’aurais bien racheté ces bijoux… Qu’est-ce que tu me proposes ? »" if Campagne.pieces() else "« Monsieur Anselme, bijoutier. Rappelle-moi quand tu auras quelque chose qui brille. »"), 24, Hud.T4, Hud.OR, L - 30); mot = ""
	for q in [["Monsieur Anselme, bijoutier", ["bagues", "colliers", "montres", "diamants", "lingots"], true], ["Odette, brocanteuse", ["divers"], false]]:
		var b := _boite(v); var h := _ligne(b); _etire(m._txt(h, q[0], 27, Hud.T2)); var tot := 0.0; for f in q[1]: tot += Campagne.valeur(f)
		if tot > 0:
			if not C.nego: m._bouton(h, "Négocier", func(): var ok := Campagne.negocier(q[2]); mot = "« Bon… Tu as l’œil. Je monte un peu. »" if ok else "« Tu exagères. Pour la peine, je baisse. »"; m.jeu.sons.jouer("ok" if ok else "non"); m.jeu.sons.dire("Monsieur Anselme" if q[2] else "Odette", mot.trim_prefix("« ").trim_suffix(" »")); refaire(), 21)
			_achat2(h, "Tout vendre", tot, func(): var t := 0.0; for f in q[1]: t += Campagne.vendre(f).t; _vendu(t, q[2]))
		for f in q[1]:
			var n := Campagne.combien(f); var co: float = C.cours[f]; var l := _ligne(b); var a := m._txt(l, "%s" % Campagne.FAM[f], 22, Hud.T3, Color(Hud.IVOIRE, 1.0 if n else 0.45)); a.custom_minimum_size.x = 190; var e := m._txt(l, "× %d" % n if n else "", 22, Hud.T2); e.custom_minimum_size.x = 70; var c2 := m._txt(l, "%s %+d %%" % ["▲" if co >= 1.0 else "▼", roundi((co - 1) * 100)], 21, Hud.T2, Color("9fd8a4") if co >= 1.0 else Hud.ROUGE.lightened(0.2)); c2.custom_minimum_size.x = 120; var w := m._txt(l, Campagne.eur(Campagne.valeur(f)) if n else "", 22, Hud.T2); _etire(w); if n: m._bouton(l, "Vendre", func(): _vendu(Campagne.vendre(f).t, q[2]), 19)
	m._txt(v, "Les prix changent après chaque casse. Place dans le coffre-fort : %s." % Campagne.eur(Campagne.place()), 21, Hud.T3, Color(Hud.IVOIRE, 0.75)); _am(v, "contacts"); _pied([])
func _achat2(p: Node, t: String, x: float, f: Callable) -> void:
	var a := Campagne.C.argent as float; Campagne.C.argent = 1e12; _achat(p, t, x, f); Campagne.C.argent = a
func _vendu(t: float, bijou: bool) -> void:
	if t <= 0: mot = "« Ton coffre-fort est plein. Agrandis-le, je ne garde pas l’argent des autres. »"; m.jeu.sons.jouer("non"); m.jeu.sons.dire("Pixel", "Ton coffre-fort est plein. Agrandis-le, je ne garde pas l’argent des autres.")
	else: mot = "« Marché conclu : %s. Mon coursier passe dans l’heure. »" % Campagne.eur(t); m.jeu.sons.jouer("billets"); m.jeu.sons.jouer("ok"); m.jeu.sons.dire("Monsieur Anselme" if bijou else "Odette", "Marché conclu. Mon coursier passe dans l’heure.")
	refaire()

# ───── les coffres, l'établi, l'arsenal, la voiture
func _argent() -> void:
	var C: Dictionary = Campagne.C; var v := _page("Le coffre-fort"); var b := _boite(v); m._txt(b, Campagne.eur(C.argent), 58, Hud.T1, Hud.OR); m._txt(b, "Place restante : %s" % Campagne.eur(Campagne.place()), 23); _am(v, "coffre"); m._txt(v, "Gagné depuis le début : %s   ·   %d casse%s réussi%s   ·   %d raté%s" % [Campagne.gros(C.gagne), C.casses, "s" if C.casses > 1 else "", "s" if C.casses > 1 else "", C.rates, "s" if C.rates > 1 else ""], 22, Hud.T3, Color(Hud.IVOIRE, 0.8)); _pied([])
func _bijoux() -> void:
	var C: Dictionary = Campagne.C; var n := Campagne.pieces(); var v := _page("Le coffre à bijoux", "%d pièce%s sur %d." % [n, "s" if n > 1 else "", int(Campagne.val("ecrins"))])
	var b := _boite(v); if n == 0: m._txt(b, "Les plateaux sont vides. Une bijouterie changerait tout.", 23, Hud.T4, Hud.OR)
	for k in C.stock: if Campagne.bijou(k): var l := _ligne(b); _etire(m._txt(l, Campagne.OBJ[k].n, 23)); m._txt(l, "× %d" % C.stock[k], 23, Hud.T2); var p := m._txt(l, Campagne.eur(C.stock[k] * Campagne.cote(k)), 23, Hud.T2, Hud.OR); p.custom_minimum_size.x = 170; p.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_am(v, "ecrins"); _pied([["Appeler le bijoutier", func(): m.jeu.bureau("telephone"), true]])
func _etabli() -> void: var v := _page("L’établi"); for k in ["outils", "sac", "gilet"]: _am(v, k); _pied([])
func _armes() -> void:
	var C: Dictionary = Campagne.C; var v := _page("L’arsenal", "Tu emportes deux armes au plus, en plus du Springfield XD qui ne quitte pas ta poche. Personne ne doit mourir : elles servent surtout à être montrées.")
	for a in Campagne.ARSENAL:
		var A: Dictionary = Donnees.ARMES[a]; var b := _boite(v); var h := _ligne(b); var c := VBoxContainer.new(); c.add_theme_constant_override("separation", 0); _etire(c); h.add_child(c); m._txt(c, A.n, 27, Hud.T2); m._txt(c, "Chargeur %d   ·   %s" % [A.mag, "automatique" if A.auto else ("fusil à pompe" if A.pel > 1 else "coup par coup")], 20, Hud.T3, Color(Hud.IVOIRE, 0.75))
		if a == "xd": m._txt(h, "Toujours avec toi", 22, Hud.T2, Hud.OR)
		elif a in C.armes: var p: bool = a in C.prises; var z := m._bouton(h, "Emportée" if p else "Emporter", func(): Campagne.prendre(a); refaire(), 22); z.toggle_mode = true; z.set_pressed_no_signal(p)
		else: _achat(h, "Acheter", Campagne.ARSENAL[a], func(): if Campagne.acheter(a): m.jeu.sons.jouer("ok"); m.jeu.sons.jouer("meca"); refaire())
	_pied([])
func _voiture() -> void: var v := _page("La voiture"); _am(v, "garage"); m._txt(v, "Ta voiture sert quand le plan prévoit « Ta voiture » ou « Le conducteur ». Un meilleur conducteur charge plus de sacs et sème mieux la police.", 21, Hud.T3, Color(Hud.IVOIRE, 0.75), L - 30); var w := Campagne.manque(); _pied([["Partir braquer" if w == "" else w, m.jeu.partir, w == ""]])

# ───── retour de casse
func _bilan() -> void:
	var B: Dictionary = arg; var ok: bool = B.ok; var v := _page("Le bilan"); m._txt(v, Campagne.LIEUX[B.lieu].n, 30, Hud.T4, Hud.OR); m._txt(v, B.why, 25, Hud.T2, Hud.IVOIRE, L - 30)
	if not ok:
		var b := _boite(v, Color(0.5, 0.08, 0.05, 0.25)); m._txt(b, "Arrêté : tout le butin est perdu" if B.arrete else "Aucun butin cette fois", 34, Hud.T1, Hud.ROUGE.lightened(0.15)); if B.caution > 0: m._txt(b, "Avocat et caution : %s" % Campagne.eur(B.caution), 24)
		m._txt(b, "Rien n’est fini : la planque, les machines et l’équipe sont toujours là.", 22, Hud.T3, Color(Hud.IVOIRE, 0.8))
	else:
		var b := _boite(v); m._txt(b, Campagne.eur(B.brut), 62, Hud.T1, Hud.OR); m._txt(b, "de butin en %s" % Hud.mmss(B.get("t", 0.0)), 22, Hud.T3, Color(Hud.IVOIRE, 0.8)); var R := func(t: String, x: String, c := Hud.IVOIRE): var l := _ligne(b); _etire(m._txt(l, t, 23)); m._txt(l, x, 23, Hud.T2, c)
		if B.part: R.call("Part de l’équipe", "%d %%" % B.part)
		R.call("Billets dans le coffre-fort", Campagne.eur(B.cash)); if B.bonus: R.call("Prime pour %d nouveau%s défi%s" % [B.nouv, "x" if B.nouv > 1 else "", "s" if B.nouv > 1 else ""], "+ " + Campagne.eur(B.bonus), Hud.OR)
		if B.brade > 0: R.call("Coffre-fort trop petit : perdu", "− " + Campagne.eur(B.brade), Hud.ROUGE.lightened(0.2))
		if not B.objets.is_empty(): var L2: Array = B.objets.keys(); L2.sort_custom(func(x, y): return Campagne.OBJ[x].v > Campagne.OBJ[y].v); m._txt(b, "À revendre : " + ", ".join(L2.map(func(k): return "%s × %d" % [Campagne.OBJ[k].n, B.objets[k]])), 21, Hud.T3, Color(Hud.IVOIRE, 0.85), L - 70)
		if B.get("trop", 0): m._txt(b, "Coffre à bijoux plein : %d pièce%s abandonnée%s (%s)." % [B.trop, "s" if B.trop > 1 else "", "s" if B.trop > 1 else "", Campagne.eur(B.perdu)], 21, Hud.T3, Hud.ROUGE.lightened(0.2), L - 70)
		var d := _boite(v); for q in B.get("defis", []): m._txt(d, ("★  " if q[0] else "☆  ") + q[1], 23, Hud.T3, Hud.OR if q[0] else Color(Hud.IVOIRE, 0.55))
	for x in B.notes: m._txt(v, x, 21, Hud.T3, Color(Hud.IVOIRE, 0.8), L - 30)
	for i in B.pris: m._txt(v, "%s a été arrêté. Tu peux payer sa caution au tableau de l’équipe." % Campagne.GENS[i].n, 22, Hud.T2, Hud.ROUGE.lightened(0.2), L - 30)
	var co := Repaire.conseil(); if co: m._txt(v, "Tu peux déjà améliorer : %s." % co, 22, Hud.T4, Hud.OR, L - 30)
	_pied([["Appeler le bijoutier" if Campagne.pieces() else "Vendre la marchandise", func(): m.jeu.bureau("telephone"), not Campagne.C.stock.is_empty()]])
