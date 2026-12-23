class_name Jeu extends Node3D
## Chef d'orchestre : titre, partie, commandes, tirs, interactions, plan, pause, fin.
const F := "user://partie.dat"
const FR := "user://records.cfg"
var decor: Node3D
var monde: Monde
var sons := Sons.new()
var hud := Hud.new()
var menus: Menus
var s: Braquage
var S: Dictionary
var j: Joueur
var camT := Camera3D.new()
var etat := "titre"
var t := 0.0
var tirT := 0.0
var act = null
var tenu := 0.0
var relache := false
var scan := 0.0
var masqT := 0.0
var criT := 0.0
var gardT := 20.0
var finT := 0.0
var mitraille := 0
var aide_vue := {}
var robot := false
var rampe := Node3D.new()   # projecteurs de l’écran titre

var mode := ""              # "" et "banque" : la banque ; "titre", "planque", "casse" : les autres lieux
var garde0 := {}
var ouvre := ""             # poste de la planque ouvert
var vise0 := Transform3D()
var vise1 := Transform3D()
var viseT := 1.0
signal voyage(lieu: String, mode: String, x: Dictionary)

func _init(d: Node3D, m := "", g := {}) -> void: decor = d; mode = m; garde0 = g
func vers_titre() -> void:
	get_tree().paused = false
	if mode == "": titre()
	else: voyage.emit("planque", "titre", {})
func petit() -> bool: return Carte.lieu != "banque"
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	monde = MondeLieu.new(decor) if petit() else Monde.new(decor); add_child(monde); monde.process_mode = Node.PROCESS_MODE_PAUSABLE; add_child(sons)
	var c := CanvasLayer.new(); c.layer = 1; add_child(c); c.add_child(hud); hud.process_mode = Node.PROCESS_MODE_PAUSABLE; menus = Menus.new(self); menus.layer = 5; add_child(menus); add_child(camT); camT.fov = 46; camT.far = 200
	Reglages.change.connect(_regle)
	match mode:
		"titre": titre_planque(); return
		"planque": planque(garde0); return
		"casse": casse(garde0); return
	add_child(rampe)
	for q in [[-0.6, 6.2, 11.6, -0.4, 1.0, 15.2, 9.0, 34.0, Color(1, 0.86, 0.68)], [4.6, 5.0, 12.6, 1.6, 1.2, 15.4, 5.0, 30.0, Color(1, 0.62, 0.36)], [-5.6, 5.0, 12.4, -2.4, 1.2, 15.2, 4.0, 30.0, Color(0.5, 0.66, 1)]]:
		var l := SpotLight3D.new(); rampe.add_child(l); l.look_at_from_position(Vector3(q[0], q[1], q[2]), Vector3(q[3], q[4], q[5])); l.light_energy = q[6]; l.spot_angle = q[7]; l.light_color = q[8]; l.spot_range = 14; l.spot_attenuation = 0.7; l.shadow_enabled = true; l.light_volumetric_fog_energy = 3.0
	if mode == "banque": _projos(false); partie(garde0)
	else: titre()
func _projos(o: bool) -> void: rampe.visible = o
func _regle() -> void: Reglages.appliquer(decor.env, decor.soleil, get_viewport())

# ───── la planque, les petits braquages
func titre_planque() -> void:
	etat = "titre"; hud.affiche = false; t = 0; s = Repaire.new({"graine": 5}, get_world_3d().direct_space_state); S = s.S
	for q in [["marteau", "Construction_Male_02", "v1"], ["velours", "Construction_Female_01", "v3"], ["machiniste", "Male_Adult_02", "v4"], ["enclume", "Male_Adult_08", "v5"]]:
		if s.crew(q[0]).is_empty(): s._pose_(q[0], q[0], q[1], Carte.d.points[q[2]], "phone" if q[2] == "v4" else "idle")
	monde.brancher(s); camT.make_current(); camT.fov = 52; sons.musique("titre"); menus.titre()
func _armes_moi() -> Array: var L: Array = Campagne.C.get("prises", []).duplicate(); L.append(Campagne.C.poche); return L
func _chiffres(o: bool) -> void:   # tes armes telles que tu les as montées
	Donnees.mienne = {}; if o: for a in Campagne.C.armes: Donnees.mienne[a] = Campagne.arme(a)
func planque(x: Dictionary) -> void:
	s = Repaire.new({"diff": Reglages.v.diff, "ou": x.get("ou", "depart")}, get_world_3d().direct_space_state); S = s.S; _chiffres(true); _entrer([Campagne.C.poche])
	sons.musique("infiltration"); sons.brancher(s, j.cam)
	if x.has("bilan"): bureau("bilan", x.bilan)
	elif not Campagne.C.vu.has("accueil"): Campagne.C.vu.accueil = 1; Campagne.garder(); hud.carton = {"h": "La planque", "n": "On repart de zéro", "s": "Les billets étaient marqués, la Troupe s’est dispersée" if x.get("arrivee", false) else "Tout a été saisi, la Troupe s’est dispersée", "t": 6.0}; _pixel_dit(6.5, "Il ne reste que toi, moi, un vieux P trente-huit et quelques billets."); _pixel_dit(13.0, "On recommence par des petites boutiques. Laverie, boulangerie, épicerie."); _pixel_dit(20.0, "Avec l’argent, on achète du matériel, des armes, une équipe. Et un jour, on retourne à la banque.")
func _pixel_dit(q: float, x: String) -> void: _apres(q, func(): sons.dire("Pixel", x); hud._evt("dit", {"who": "Pixel", "txt": x.replace("P trente-huit", "P38"), "t": 6.0}))
func casse(x: Dictionary) -> void:
	s = Casse.new(x, get_world_3d().direct_space_state); S = s.S; _chiffres(true); _entrer(_armes_moi()); var L: Dictionary = s.L; hud.carton = {"h": "Le casse", "n": L.n, "s": L.s, "t": 4.5}; sons.jouer("sting"); sons.brancher(s, j.cam)
	if S.fait.is_empty() and Campagne.C.casses == 0: _apres(5.0, func(): astuce("casse", {"client": "Regarde où sont la caisse, les caméras et la porte du fond. Puis garde H appuyé pour mettre le masque.", "derriere": "Garde E appuyé devant la porte de derrière pour la crocheter.", "force": "Crie avec F : ceux qui te voient se couchent."}[x.arr]))
func _entrer(armes: Array) -> void:
	j = Joueur.new(S.pl); j.sorties = armes; j.forme = Campagne.tal("force"); add_child(j); j.process_mode = Node.PROCESS_MODE_PAUSABLE; j.tiers = Reglages.v.get("tiers", false); hud.j = j; hud.affiche = true; hud.brancher(s); monde.brancher(s); s.evt.connect(_evt); j.pied.connect(_pied); etat = "jeu"; finT = 0; aide_vue = {}; menus.fermer(); capturer(true); j.cam.make_current()
## partir de la planque : le lieu, le plan et l'équipe choisis
func partir() -> void:
	if Campagne.manque() != "": hud._evt("info", {"txt": Campagne.manque(), "cl": "bad"}); sons.jouer("non"); return
	Campagne.partir(); var o := Campagne.options()
	if o.lieu == "banque": o.court = Reglages.v.court; o.camp = true; oublier(); voyage.emit("banque", "banque", {"opt": o})
	else: voyage.emit(o.lieu, "casse", o)
func rentrer(res: Dictionary) -> void: var b := Campagne.encaisser(res); b.defis = res.get("defis", []); b.t = res.get("t", 0.0); voyage.emit("planque", "planque", {"ou": "voiture", "bilan": b})

# ───── les postes de la planque : la caméra se pose devant, le menu s'ouvre à droite
const VUES := {"plan": [-0.45, 1.78, -2.55, 0.0, 0.0], "equipe": [3.75, 1.78, -2.95, 0.0, 0.0], "pixel": [-5.75, 1.62, -3.85, 90.0, -6.0], "telephone": [-1.05, 1.42, 3.75, 180.0, -12.0], "argent": [0.75, 1.25, 3.45, 180.0, -5.0], "bijoux": [2.70, 1.35, 3.25, 180.0, -5.0], "etabli": [9.9, 1.62, -0.55, -90.0, -9.0], "armes": [12.0, 1.72, -2.75, 0.0, 0.0], "voiture": [10.9, 1.45, 4.6, 8.0, -7.0], "penderie": [-5.0, 1.62, 3.35, 180.0, -6.0], "bilan": [4.6, 1.8, 2.6, 62.0, -5.0]}
func bureau(k: String, x = null) -> void:
	if k == "sortie": partir(); return
	if ouvre == "": vise0 = j.cam.global_transform; camT.global_transform = vise0; camT.fov = j.cam.fov; viseT = 0.0
	else: vise0 = camT.global_transform; viseT = 0.0
	ouvre = k; etat = "bureau"; capturer(false); hud.affiche = false; hud.queue_redraw(); S.ouvert = [k]; if VUES.has(k): var q: Array = VUES[k]; vise1 = Transform3D(Basis.from_euler(Vector3(deg_to_rad(q[4]), deg_to_rad(q[3]), 0)), Vector3(q[0], q[1], q[2])); camT.make_current()
	if k != "bilan" and not Campagne.C.vu.has(k): Campagne.C.vu[k] = 1; Campagne.garder()
	sons.jouer({"pixel": "radio", "telephone": "radio", "argent": "coffre", "bijoux": "coffre", "armes": "meca", "etabli": "meca", "penderie": "zip"}.get(k, "clic"), null, -4); menus.bureau.ouvrir(k, x)
func fermer_bureau() -> void:
	ouvre = ""; menus.bureau.id = ""; S.ouvert = []; etat = "jeu"; menus.fermer(); hud.affiche = true; capturer(true); j.cam.make_current(); if s is Repaire: s.equipe(); monde.renouer()

# ───── écran titre : la Troupe devant le grand rideau
func titre() -> void:
	etat = "titre"; get_tree().paused = false; _vider(); Input.mouse_mode = Input.MOUSE_MODE_VISIBLE; hud.affiche = false; t = 0
	s = Braquage.new({"graine": 5}, get_world_3d().direct_space_state); S = s.S; S.masque = true; S.occulte = true; S.act = 2; S.ot.clear(); S.drills.clear()
	var P := [[-0.62, 15.5], [0.72, 15.2], [-1.72, 14.7], [1.85, 14.5], [-2.85, 15.4], [2.95, 15.3], [-3.9, 14.6], [4.1, 14.8]]
	for i in 8: var q: Dictionary = S.crew[[3, 7, 0, 1, 6, 5, 2, 4][i]]; q.x = P[i][0]; q.z = P[i][1]; q.y = 0.0; q.yaw = PI - P[i][0] * 0.06; q.an = "idle"
	monde.brancher(s); rampe.visible = true; monde.lum_max = 0.10; monde.lum = 0.10; S.courant = 1.0; monde.expo = 1.15; camT.make_current(); sons.musique("titre"); menus.titre()
func _vider() -> void:
	sons.debrancher(); hud.s = null; hud.queue_redraw(); act = null; tenu = 0
	if j: j.queue_free(); j = null

func partie(garde := {}) -> void:
	_vider(); rampe.visible = false; monde.lum_max = 1.0; monde.lum = 1.0; monde.expo = 1.0; var opt: Dictionary = garde.S.opt if garde.has("S") else garde.get("opt", {"diff": Reglages.v.diff, "court": Reglages.v.court}); if not garde.has("S"): garde = {}
	for k in Carte.portes.keys(): Carte.porte(k, true)
	if not opt.has("look"): opt.look = Tenues.defaut()
	_chiffres(opt.get("camp", false)); s = Braquage.new(opt, get_world_3d().direct_space_state, garde.S if garde else {}); S = s.S; j = Joueur.new(S.pl)
	j.sorties = garde.sorties if garde else (_armes_moi() if opt.get("camp", false) else [Reglages.v.arme1, Reglages.v.arme2, "xd"]); j.forme = Campagne.tal("force") if opt.get("camp", false) else 0; add_child(j); j.process_mode = Node.PROCESS_MODE_PAUSABLE
	if garde: j.mun = garde.mun; j.prendre(garde.arme)
	hud.j = j; hud.affiche = true; hud.brancher(s); monde.brancher(s); sons.brancher(s, j.cam); s.evt.connect(_evt); j.pied.connect(_pied); etat = "jeu"; gardT = 25; finT = 0; aide_vue = {}
	menus.fermer(); capturer(true); j.cam.make_current()
	if not garde: hud._evt("acte", 1); sons.jouer("sting"); _apres(6.0, func(): sons.dire("recit", "Une banque, trente-deux otages, soixante coffres. Et personne ne doit mourir."))
## le premier coup d'une carrière : la banque, avec quelques conseils au bon moment
const GUIDE := [["Z Q S D pour marcher, Maj pour courir, la souris pour regarder. Les losanges dorés montrent où aller.", "t8"], ["E : agir. Reste appuyé devant une porte ou un objet jusqu’à ce que la barre soit pleine.", "t20"], ["Le poste de sécurité est à vous. Fais encore un tour, puis garde H appuyé : toute l’équipe met le masque.", "poste"],
	["F : crier. Tout le monde se couche. Un regard et une voix ferme évitent bien des coups de feu.", "masque"], ["Tab : le plan. Donne un travail à chacun : percer, garder les otages, tenir les fenêtres.", "acte3"], ["Les perceuses travaillent seules, mais elles chauffent. Va voir celles qui clignotent.", "perce"], ["Prends les sacs avec E, lance-les avec G et pose-les au quai. Chaque sac compte.", "porte"], ["C’est l’heure. Suis le losange doré jusqu’à la sortie et ne te retourne pas.", "acte5"]]
var guideT := 0.0
func _guide() -> void:
	if not S.opt.get("prologue", false): return
	for q in GUIDE:
		if aide_vue.has(q[1]): continue
		if {"t8": S.t > 8, "t20": S.t > 20, "poste": S.act == 1 and bool(S.poste) and S.t > 26, "masque": S.masque and S.act >= 2, "acte3": S.act >= 3, "perce": S.act >= 3 and S.drills.size() > 1, "porte": S.porte >= 1, "acte5": S.act >= 5}[q[1]]: guideT = 1.0 if robot else 9.0; aide_vue[q[1]] = 1; hud.conseil = {"txt": q[0], "l": 9.0}; return   # un conseil à la fois
## la fin du prologue : la Troupe se disperse, tu arrives à la planque presque les mains vides
func apres_prologue(bon: bool) -> void: Campagne.fin_prologue(bon); voyage.emit("planque", "planque", {"arrivee": bon})
func _apres(x: float, f: Callable) -> void: var q := s; get_tree().create_timer(x, false).timeout.connect(func(): if s == q: f.call())
func capturer(o: bool) -> void:
	if not robot: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if o else Input.MOUSE_MODE_VISIBLE

# ───── sauvegarde (toutes les 25 s)
func garder() -> void:
	if robot or petit() or not s or not j or S.fin != null or S.dlg != null: return
	var f := FileAccess.open(F, FileAccess.WRITE); if f: f.store_var({"v": 1, "S": S, "mun": j.mun, "arme": j.arme, "sorties": j.sorties})
func gardee() -> Dictionary:
	if not FileAccess.file_exists(F): return {}
	var f := FileAccess.open(F, FileAccess.READ); var d = f.get_var() if f else null
	return d if d is Dictionary and d.get("v", 0) == 1 else {}
func oublier() -> void: if FileAccess.file_exists(F): DirAccess.remove_absolute(F)
func record() -> Dictionary:
	var c := ConfigFile.new(); c.load(FR); var k: String = S.opt.get("diff", "normal") + ("_court" if S.opt.get("court", false) else ""); var b: float = c.get_value("r", k, 0.0); var n: bool = S.fin.m > b
	if n and not robot: c.set_value("r", k, S.fin.m)
	var fins: Array = c.get_value("r", "fins", []); if not S.fin.f in fins: fins.append(S.fin.f)
	if not robot: c.set_value("r", "fins", fins); c.save(FR)
	return {"bat": n and b > 0, "avant": b, "fins": fins.size()}

func _evt(n: String, d: Variant) -> void:
	match n:
		"bureau": bureau(d)
		"dlg": if d != null and etat == "plan": plan(false)
		"acte": garder()
		"masque": S.pl.arme = true; j.prendre(j.sorties[0]); astuce("combat", "Clic gauche : tirer  ·  Clic droit : viser  ·  1 2 3 : armes  ·  F : crier")
		"down": if is_same(d, S.pl): j.vise = false; tenu = 0
		"siege": if not petit(): astuce("tel", "T pour répondre à Varga ou l’appeler. Une bonne réponse peut acheter deux minutes.")
		"porte": if not petit(): astuce("sacs", "Prends des sacs avec E, lance-les avec G, et dépose-les au quai.")
		"panne": astuce("panne", "Une perceuse bloquée ne repart pas seule. Va la débloquer avec E." if petit() else "Une perceuse en panne ne repart pas seule. Va la réparer, ou laisse Marteau et Enclume s’en charger.")
		"fin": finT = 0.01; if not petit(): oublier()
		"coffre_l": astuce("sac", "Reste appuyé sur E et balaie du regard : tu ramasses tout ce qui passe.")
func astuce(k: String, x: String) -> void:
	if aide_vue.has(k): return
	aide_vue[k] = 1; _apres(1.5, func(): hud._evt("info", {"txt": x, "cl": "aide"}))
func _pied(court: bool) -> void:
	sons.jouer("pas_beton" if S.pl.y < -1 else "pas_marbre", null, (5 if court else 0) - (8 if S.pl.crouch else 0))

# ───── commandes
func _unhandled_input(e: InputEvent) -> void:
	if etat == "jeu" and e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED: j.regarder(e.relative)
	if e is InputEventKey and not e.echo and e.pressed: _touche(e.physical_keycode)
	elif e is InputEventMouseButton and e.pressed and etat == "jeu":
		if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED: capturer(true)
		elif e.button_index == MOUSE_BUTTON_WHEEL_UP: _roue(-1)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN: _roue(1)
		elif e.button_index == MOUSE_BUTTON_LEFT: _gachette()
	elif e is InputEventJoypadButton and e.pressed:
		var b: int = e.button_index
		if S and S.dlg != null and etat == "jeu":
			var k: int = {JOY_BUTTON_DPAD_UP: 0, JOY_BUTTON_DPAD_RIGHT: 1, JOY_BUTTON_DPAD_DOWN: 2, JOY_BUTTON_DPAD_LEFT: 3}.get(b, -1); if k >= 0: _choix(k)
			return
		var k: int = {JOY_BUTTON_START: KEY_ESCAPE, JOY_BUTTON_BACK: KEY_TAB, JOY_BUTTON_B: KEY_C, JOY_BUTTON_X: KEY_R, JOY_BUTTON_LEFT_SHOULDER: KEY_F, JOY_BUTTON_RIGHT_SHOULDER: KEY_G, JOY_BUTTON_DPAD_UP: KEY_T, JOY_BUTTON_DPAD_DOWN: KEY_H, JOY_BUTTON_RIGHT_STICK: KEY_V}.get(b, 0)
		if k: _touche(k)
		elif b == JOY_BUTTON_Y and etat == "jeu": _roue(1)
func _roue(d: int) -> void: if S.dlg == null and S.pl.arme: _arme(posmod(j.sorties.find(j.arme) + d, j.sorties.size()))
func _arme(i: int) -> void:
	if s is Repaire: return
	if i >= j.sorties.size() or S.pl.down > 0: return
	if not S.masque and S.pl.arme and j.sorties[i] == j.arme: S.pl.arme = false; return
	S.pl.arme = true
	if j.arme != j.sorties[i]: j.prendre(j.sorties[i]); sons.jouer("meca")
func _choix(i: int) -> void: if S.dlg != null and i < S.dlg.o.size(): s.choisir(i); sons.jouer("clic"); sons.voix.stop(); relache = true
func _touche(k: int) -> void:
	if k == KEY_F11: Reglages.v.plein = not Reglages.v.plein; Reglages.garder(); menus.fenetre(); return
	if etat == "pause" and k == KEY_ESCAPE: pause(false); return
	if etat == "plan" and k in [KEY_ESCAPE, KEY_TAB]: plan(false); return
	if etat == "bureau":
		if k == KEY_ESCAPE or k == KEY_TAB and ouvre == "plan":
			if menus.ou == "ville": menus.bureau.ouvrir("plan")
			else: fermer_bureau()
		return
	if etat != "jeu" or S.fin != null: return
	if S.dlg != null and k >= KEY_1 and k <= KEY_4: _choix(k - KEY_1); return
	if S.dlg != null and k >= KEY_KP_1 and k <= KEY_KP_4: _choix(k - KEY_KP_1); return
	match k:
		KEY_ESCAPE: pause(true)
		KEY_TAB:
			if s is Repaire: bureau("plan")
			elif S.dlg == null and not petit(): plan(true)
		KEY_1: _arme(0)
		KEY_2: _arme(1)
		KEY_3: _arme(2)
		KEY_C: S.pl.crouch = not S.pl.crouch
		KEY_V: j.tiers = not j.tiers; Reglages.v.tiers = j.tiers
		KEY_R: if j.recharger(): sons.jouer("meca"); _rechargee(j.arme)
		KEY_F: if S.masque and criT <= 0 and S.dlg == null: criT = 1.6; var n := s.crier(); sons.crier("moi", Sons.V.moi); if n: hud._evt("info", {"txt": ("%d personne%s à terre" % [n, "s" if n > 1 else ""] if petit() else "%d otage%s obéi%s" % [n, "s" if n > 1 else "", "ssent" if n > 1 else "t"]), "cl": ""})
		KEY_G: if S.pl.sac > 0: s.lacher(j.lacet, 3.6)
		KEY_T: s.appeler()
		KEY_X: if S.masque and s.has_method("fumiger") and (s is Casse or S.opt.get("camp", false)) and S.pl.down <= 0: sons.jouer("sac") if s.fumiger(j.lacet) else sons.jouer("non")
		KEY_B: if s is Casse: sons.jouer("panne" if s.brouiller() else "non")
func _rechargee(a: String) -> void:
	var r: float = Donnees.arme(a).rel; _apres(r * 0.45, func(): sons.jouer("meca")); _apres(r * 0.92, func(): if j.arme == a and j.recharge > 0: j.finir_recharge(); sons.jouer("meca"))
func pause(o: bool) -> void:
	etat = "pause" if o else "jeu"; get_tree().paused = o; capturer(not o); hud.affiche = not o; hud.queue_redraw()
	if o: garder(); menus.pause()
	else: menus.fermer()
func plan(o: bool) -> void:
	etat = "plan" if o else "jeu"; capturer(not o); hud.affiche = not o; hud.queue_redraw(); sons.jouer("radio")
	if o: menus.plan(s)
	else: menus.fermer()
func _notification(n: int) -> void:
	if n == NOTIFICATION_APPLICATION_FOCUS_OUT and etat == "jeu" and s and S.fin == null and not robot: pause(true)
	if n == NOTIFICATION_WM_CLOSE_REQUEST: garder()

# ───── tir
func _peut() -> bool: return etat == "jeu" and S.dlg == null and S.fin == null and S.pl.down <= 0 and S.pl.sac <= 0 and j.bloc <= 0
func _gachette() -> void:
	if not _peut(): return
	if not S.pl.arme: return
	if j.mun[j.arme][0] <= 0 and j.recharge <= 0 and tirT <= 0:
		sons.jouer("vide"); tirT = 0.25
		if j.recharger(): _rechargee(j.arme)
	elif not Donnees.arme(j.arme).auto: _feu()
func _feu() -> void:
	var a: Dictionary = Donnees.arme(j.arme); if tirT > 0 or j.recharge > 0 or j.pret > 0.15 or j.mun[j.arme][0] <= 0: return
	tirT = 60.0 / a.rpm; j.mun[j.arme][0] -= 1; j.jouer("fire", 0.0); mitraille += 1; var b := j.cam.global_basis; var o := j.cam.global_position; var m := j.bout()
	if j.tiers: o += -b.z * 1.6
	var e: float = a.spr * (0.4 if j.vise and a.pel == 1 else 1.0) * (1 + S.pl.mv * 0.14 + j.kick * 0.18) * (0.75 if S.pl.crouch else 1.0); var touche := ""
	for i in int(a.pel):
		var an := randf() * TAU; var r := sqrt(randf()) * e; var d := (-b.z + b.x * cos(an) * r + b.y * sin(an) * r).normalized(); var q := s.tirer(o, d, a.dmg); var p: Vector3 = o + d * float(q.t)
		if i < 4: monde.trace(m, p)
		if q.qui != null:
			touche = "tete" if q.tete else (touche if touche else "corps"); monde.bouffee(p, 3, 0.16, 0.3, 0.4); monde.etincelles(p, 2, 1.2)
		elif not q.mur.is_empty(): monde.impact(p, q.mur.normal); if i < 2: sons.jouer("impact", p)
	if touche: hud.touche_ = 1.0; hud.touche_k = touche; sons.jouer("touche", null, 3 if touche == "tete" else 0)
	monde.eclat(m, 7.0); sons.jouer("tir_" + j.arme); if randf() < 0.5: sons.jouer("douille")
	j.kick = minf(j.kick + (1.0 if a.pel == 1 else 2.4), 3.4); j.pitch = clampf(j.pitch + a.rec * (0.6 if j.vise else 1.0), -1.45, 1.45); j.lacet += randf_range(-0.4, 0.4) * a.rec
	if a.bruit > 0: s.bruit()
	else: s.feutre()

# ───── ce qu'on peut faire ici
func _actions() -> void:
	var L := s.actions(); var o := j.cam.global_position; var av := -j.cam.global_basis.z; var b = null; var bs := 1e9
	if not petit() and S.masque and S.pl.sac <= 0: for q in [[2.9, 0, 11.6], [15.5, -5, -18.5]]:
		var d := Vector2(q[0] - S.pl.x, q[2] - S.pl.z).length()
		if d < 1.9 and absf(S.pl.y - q[1]) < 1.5 and j.mun[j.arme][1] < Donnees.arme(j.arme).res: L.append({"id": "mun", "txt": "Prendre des munitions", "dur": 1.5, "x": q[0], "y": q[1] + 0.6, "z": q[2], "d": d})
	for q in L:
		var v := Vector3(q.x, q.y, q.z) - o; var c := av.dot(v.normalized()); var n: float = q.d * 0.4 + (1 - c) * 9.0 if petit() else q.d + (1 - c) * 2.2; if c < 0.2 and q.d > 1.0: continue
		if act != null and q.id == act.id: n -= 0.3
		if n < bs: bs = n; b = q
	if b == null or act == null or b.id != act.id: tenu = 0
	act = b
func _interagir(dt: float) -> void:
	var e := Input.is_physical_key_pressed(KEY_E) or Input.is_joy_button_pressed(0, JOY_BUTTON_A) or robot and Input.is_action_pressed("ui_accept")
	if not e: relache = false
	if s.masquable() and (Input.is_physical_key_pressed(KEY_H) or Input.is_joy_button_pressed(0, JOY_BUTTON_DPAD_DOWN)):
		masqT += dt; hud.act = {"txt": "Mettre le masque et lancer le braquage" if petit() else "Mettre les masques et lancer le braquage", "k": "H"}; hud.tenu = minf(1, masqT / 0.9)
		if masqT > 0.9: masqT = 0; s.masquer(false)
		return
	masqT = 0
	if act != null and e and not relache and S.dlg == null and S.pl.down <= 0:
		if tenu == 0 and act.dur > 1: sons.jouer("meca", null, -4)
		tenu += dt / maxf(0.05, act.dur); j.bloc = minf(1, j.bloc + dt * 7)
		if tenu >= 1:
			tenu = 0; relache = true
			if act.id == "mun": for a in j.sorties: j.mun[a][1] = Donnees.arme(a).res; sons.jouer("meca")
			else: s.faire(act.id)
			if act != null and act.get("raf", false): relache = false   # ramassage en continu
			act = null; scan = 0
	else: tenu = maxf(0, tenu - dt * 3); j.bloc = maxf(0, j.bloc - dt * 7)
	hud.act = act; hud.tenu = tenu
func _reperes() -> void:
	var R := []; var p: Dictionary = S.pl; var O := Hud.OR; var V := Hud.ROUGE; var I := Color("cfe0f2")
	var a := func(q, n: String, c: Color, h := 1.4): var y := float(q[1]) + h; R.append({"x": float(q[0]), "y": y, "z": float(q[2]), "t": n, "c": c, "d": Vector3(q[0] - p.x, q[1] - p.y, q[2] - p.z).length()})
	if petit(): for q in s.reperes(): a.call(q[0], q[1], {"or": O, "rouge": V, "clair": I}[q[2]], q[3])
	if petit(): hud.reperes = R; return
	var P := Donnees.POINTS
	match int(S.act):
		1:
			if not S.poste: a.call(P.poste, "Poste de sécurité", O)
			else:
				if not S.fait.has("brouil"): a.call(P.elec, "Brouilleur", I)
				if not S.badge: a.call(P.badge, "Badge", I)
				if S.drills.size() < 4: a.call(P.volet, "4e perceuse", I)
		2:
			for o in S.ot: if o.t == "v" and not o.att and not o.st in ["parti", "mort"]: a.call([o.x, o.y, o.z], "Vigile", V, 2.0)
			if not S.lignes: a.call(P.poste, "Couper les lignes", O)
			if not S.occulte: a.call(P.occulte, "Façade", I)
			if not S.eau: a.call(P.eau, "Eau", I)
		3, 4:
			if S.porte < 1: a.call(P.porteC, "Porte blindée", O)
			if S.vOn > 0: for k in S.barr: if S.barr[k] > 0 and S.barr[k] < 60: a.call(Donnees.BARR[k], "Barricade %d %%" % S.barr[k], V)
		5: if S.exit != "": var e: Dictionary = Donnees.EXITS[S.exit]; a.call([e.x, e.y, e.z], e.n, O)
	if p.sac > 0: a.call([11.5, -5, -14], "Quai", O)
	for d in S.drills: if d.st in ["panne", "casse"]: a.call([d.x, d.y, d.z], "En panne", V)
	for c in S.crew: if c.st == "down": a.call([c.x, c.y, c.z], c.n + " à terre", V)
	if S.sonneOn > 0: a.call(P.tel, "Téléphone", O)
	hud.reperes = R

func _process(dt: float) -> void:
	dt = minf(dt, 0.06); t += dt
	if etat == "titre" and petit():
		var x := sin(t * 0.07); camT.look_at_from_position(Vector3(1.6 + x * 1.1, 1.62 + 0.06 * sin(t * 0.11), 3.9), Vector3(0.9 + x * 0.5, 1.45, -5.5)); s.pas(dt); monde.pas(dt, camT, {}); return
	if etat == "bureau":
		viseT = minf(1, viseT + dt * 1.9); var e := smoothstep(0, 1, viseT); camT.global_transform = vise0.interpolate_with(vise1, e); camT.fov = lerpf(camT.fov, 56.0, minf(1, dt * 4)); s.t_(dt); monde.pas(dt, camT, {}); return
	if etat == "titre":
		var x := sin(t * 0.09) * 1.5; camT.look_at_from_position(Vector3(x + 1.0, 1.35 + 0.12 * sin(t * 0.13), 11.2), Vector3(1.35, 1.52, 16)); monde.pas(dt, camT, {}); return
	if etat == "fin" or not s or not j: 
		if s and etat == "fin": monde.pas(dt, j.cam, {})
		return
	if get_tree().paused: return
	var lent := 0.1 if etat == "plan" or S.dlg != null else 1.0; var g := dt * lent; S.pl.yaw = j.lacet
	s.pas(g if etat == "plan" and S.dlg == null else dt)
	j.vise = _peut() and S.pl.arme and j.recharge <= 0 and (Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT) or Input.get_joy_axis(0, JOY_AXIS_TRIGGER_LEFT) > 0.4)
	if etat == "jeu" and not robot:
		var v := Vector2.ZERO; for q in [[KEY_W, 0, 1], [KEY_S, 0, -1], [KEY_D, 1, 0], [KEY_A, -1, 0], [KEY_UP, 0, 1], [KEY_DOWN, 0, -1], [KEY_RIGHT, 1, 0], [KEY_LEFT, -1, 0]]: if Input.is_physical_key_pressed(q[0]): v += Vector2(q[1], q[2])
		var m := Vector2(Input.get_joy_axis(0, JOY_AXIS_LEFT_X), -Input.get_joy_axis(0, JOY_AXIS_LEFT_Y)); if m.length() > 0.2: v += m
		var r := Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y)); if r.length() > 0.14: j.regarder(r * r.length() * dt * 1300)
		j.bouge = v
		if S.fin == null: j.court_ = Input.is_physical_key_pressed(KEY_SHIFT) or Input.is_joy_button_pressed(0, JOY_BUTTON_LEFT_STICK)
	elif etat != "jeu": j.bouge = Vector2.ZERO
	if S.fin != null: j.bouge = Vector2.ZERO
	tirT = maxf(0, tirT - dt); criT = maxf(0, criT - dt)
	if etat == "jeu" and _peut() and S.pl.arme:
		var gj := Input.get_joy_axis(0, JOY_AXIS_TRIGGER_RIGHT) > 0.4
		if (Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED) or gj:
			if Donnees.arme(j.arme).auto: _feu() if j.mun[j.arme][0] > 0 else _gachette()
			elif gj and mitraille == 0: _gachette()
		else: mitraille = 0
	j.bouger(dt, lent); j.image(dt, monde.secousse); scan -= dt
	if scan <= 0 and S.fin == null: scan = 0.05 if petit() else 0.1; _actions(); _reperes()
	if etat == "jeu" and S.fin == null: _interagir(dt)
	else: hud.act = null
	var moi := {}
	if j.tiers: moi = {"x": S.pl.x, "y": S.pl.y, "z": S.pl.z, "yaw": S.pl.yaw, "mv": S.pl.mv, "an": "lie" if S.pl.down > 0 else ("work" if j.bloc > 0.3 else ("crouch" if S.pl.crouch and S.pl.mv < 0.3 else ("aim" if j.vise or tirT > 0 else "idle"))), "arme": j.arme if S.pl.arme and S.pl.sac <= 0 else "", "k": j.arme, "masque": S.masque, "port": 1 if S.pl.sac > 0 else 0, "pit": j.pitch}
	monde.pas(dt, j.cam, moi); gardT -= dt; guideT -= dt; if not petit() and guideT <= 0: guideT = 0.5; _guide()
	if gardT <= 0: gardT = 25; garder()
	if S.fin != null:
		finT += dt; hud.queue_redraw()
		if finT > 2.6 and etat == "jeu":
			etat = "fin"
			if petit(): rentrer(s.resultat())
			else: capturer(false); menus.fin(S, record())
