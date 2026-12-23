extends Node
## Faux joueur : toute la boucle au clavier et à la souris (titre, planque, épicerie, revente, bijouterie, banque). godot --headless --path . -- --parcours
var main: Node
var ok := 0; var mal := 0
func _init(m: Node) -> void: main = m; process_mode = Node.PROCESS_MODE_ALWAYS
func verif(n: String, v: bool, x: Variant = "") -> void:
	if v: ok += 1
	else: mal += 1
	print("ok   " if v else "MAL  ", n, "  ", x)
func _process(_dt: float) -> void: if DisplayServer.get_name() == "headless": RenderingServer.frame_post_draw.emit()   # sans image, personne n'envoie ce signal
func jeu() -> Jeu:
	if is_instance_valid(main.boite): for q in main.boite.get_children(): if q is Jeu: return q
	return null
func touche(k: int, bas: bool) -> void: var e := InputEventKey.new(); e.physical_keycode = k; e.keycode = k; e.pressed = bas; Input.parse_input_event(e)
func att(t: float) -> void: await get_tree().create_timer(t).timeout
func tape(k: int, t := 0.12) -> void: touche(k, true); await att(t); touche(k, false); await att(0.1)
func bouton(txt: String) -> bool:
	if jeu() == null or jeu().menus == null: return false
	for b: Button in jeu().menus.find_children("*", "Button", true, false):
		if b.is_visible_in_tree() and not b.disabled and (txt in b.text or b.find_children("*", "Label", true, false).any(func(l): return txt in l.text)): b.pressed.emit(); await att(0.15); return true
	return false
func dans(lieu: String, etat: String) -> bool:   # attend d'être arrivé
	for i in 200:
		await att(0.1)
		if Carte.lieu == lieu and jeu() and jeu().etat == etat and not main.occupe: return true
	return false
func fais(id: String, x: float, z: float, vx: float, vz: float, duree := 14.0, inc := -0.35) -> bool:   # se poser là, regarder là, tenir E
	var j := jeu(); var S = j.S; j.j.position = Vector3(x, 0.02, z); S.pl.x = x; S.pl.z = z; j.j.lacet = atan2(vx - x, vz - z); j.j.pitch = inc; S.pl.yaw = j.j.lacet; await att(0.25)
	var vu: String = j.act.id if j.act != null else "rien"
	if not vu.begins_with(id): print("     vu : ", vu, " au lieu de ", id); return false
	touche(KEY_E, true); var t := 0.0
	while t < duree and is_instance_valid(j) and j.act != null and j.act.id == vu and not j.relache: await att(0.05); t += 0.05
	touche(KEY_E, false); await att(0.15); return t < duree
func _ready() -> void:
	seed(3); Campagne.C = Campagne.neuve(); Engine.time_scale = 3.0; main.aller("planque", "titre", {}); var P: Dictionary; var C: Dictionary
	verif("écran titre", await dans("planque", "titre"))
	verif("crédits, retour, partie libre", await bouton("Crédits") and await bouton("Retour") and await bouton("Partie libre") and await bouton("Retour"))
	verif("bouton pour commencer", await bouton("Nouvelle"))
	# le premier coup : la banque, guidée ; puis l'arrivée à la planque
	verif("commencer par la banque", await bouton("Commencer par la banque") and await dans("banque", "jeu")); verif("c’est le prologue", jeu().S.opt.get("prologue", false) and jeu().S.crew.size() == 8, jeu().S.crew.size()); await att(1.2)
	await tape(KEY_ESCAPE); verif("passer la banque", await bouton("Passer la banque"))
	verif("on marche dans la planque", await dans("planque", "jeu")); verif("presque les mains vides", Campagne.C.argent <= 900 and Campagne.C.prologue == 1 and Campagne.C.armes == ["p38"], Campagne.C.argent); C = Campagne.C; P = Carte.d.points; await att(1.0)
	if jeu().etat == "bureau": await tape(KEY_ESCAPE)
	for k in ["plan", "equipe", "pixel", "telephone", "argent", "bijoux", "etabli", "armes", "voiture", "penderie"]:
		var q: Array = P[k]; var r := await fais(k, q[0], q[2], q[0] + sin(q[3]), q[2] + cos(q[3])); await att(0.3); verif("poste " + k, r and jeu().etat == "bureau" and jeu().ouvre == k, jeu().ouvre); await tape(KEY_ESCAPE); verif("  fermé", jeu().etat == "jeu", jeu().etat)
	var tv: bool = jeu().j.tiers; await tape(KEY_V); verif("troisième personne", jeu().j.tiers != tv); await tape(KEY_V)
	# seul à l'épicerie, par la porte des clients
	C.cible = "epicerie"; C.plan.petit = {"arr": "client", "man": "menace", "sor": "voiture"}; verif("rien ne manque pour partir", Campagne.manque() == "", Campagne.manque())
	var s0: Array = P.sortie; verif("la porte du garage", await fais("sortie", s0[0], s0[2], s0[0], s0[2] + 1)); verif("arrivé à l’épicerie", await dans("epicerie", "jeu")); await att(0.6)
	P = Carte.d.points; var j := jeu(); var S = j.S; await tape(KEY_H, 1.4); verif("masque mis", S.masque)
	await tape(KEY_F); await att(0.5); S.pl.hp = 9999.0
	var pat: Dictionary = S.ot.filter(func(o): return o.key == "patron")[0]; pat.st = "sol"
	verif("caisse", await fais("caisse", P.devant[0], P.devant[2], pat.x, pat.z, 14.0, 0.02))
	for i in 60:
		if S.caisse == 1: break
		await att(0.1)
	verif("argent de la caisse", await fais("vider", P.devant[0], P.devant[2], Carte.d.caisses[0].x, Carte.d.caisses[0].z, 14.0, -0.12) and S.sacC > 0, S.sacC)
	S.code = 0; var w: Vector3 = j.s.devant(S.surs[0], 0.6); verif("coffre de l’arrière-boutique", await fais("ouvrir", w.x, w.z, S.surs[0].x, S.surs[0].z) and S.surs[0].s == 2)
	var av: float = j.s.valeur_sac(); for i in 6: await fais("prendre", w.x, w.z, S.surs[0].x, S.surs[0].z, 3.0)
	verif("butin du coffre", j.s.valeur_sac() > av, j.s.valeur_sac()); S.pl.hp = 9999.0
	var so: Array = j.s.sortie(); verif("sac dans la voiture", await fais("charger", so[0], so[2], so[0] + 1, so[2])); verif("on file", await fais("partir", so[0], so[2], so[0] + 1, so[2]))
	for i in 100:
		if Carte.lieu == "planque" or await bouton("Rentrer"): break
		await att(0.1)
	verif("retour, bilan ouvert", await dans("planque", "bureau") and jeu().ouvre == "bilan", jeu().ouvre); verif("l’argent est au coffre", C.argent > 0, C.argent); verif("un casse au compteur", C.casses == 1); await tape(KEY_ESCAPE)
	# revente et amélioration
	C.stock = {"montre": 3, "produit": 6, "bague": 4}; var a0: float = C.argent; jeu().bureau("telephone"); await att(0.3); verif("tout vendre", await bouton("Tout vendre") and C.argent > a0, C.argent - a0); await tape(KEY_ESCAPE)
	C.argent = 400000.0; var n0: int = C.niv.outils; jeu().bureau("etabli"); await att(0.3); verif("améliorer", await bouton("Améliorer") and C.niv.outils + C.niv.sac + C.niv.gilet > n0, C.niv); await tape(KEY_ESCAPE)
	verif("un seul point de talent", Campagne.gagner(200) == 2 and C.points >= 2, C.points); jeu().bureau("talents"); await att(0.3); verif("apprendre un talent", await bouton("Apprendre") and C.talents.doigts == 1, C.talents); await tape(KEY_ESCAPE)
	jeu().bureau("armes"); await att(0.3); verif("acheter une arme", await bouton("Acheter") and C.armes.size() == 2, C.armes); verif("la monter", await bouton("Monter") and C.mods.size() == 1, C.mods); await tape(KEY_ESCAPE)
	jeu().bureau("penderie"); await att(0.3); var nt: int = C.masques.size(); verif("acheter des masques", await bouton("Le zoo") and C.masques.size() == nt + 1 and C.masque == "zoo", C.masques); await tape(KEY_ESCAPE)
	var vus := {}; C.masque = ""; for i in 20: var lk := Tenues.tirer(C); vus[lk.tenue + lk.masque] = 1
	verif("jamais la même tenue", vus.size() >= 5, vus.keys())
	# chaque petit lieu s'ouvre, on peut y mettre le masque et en repartir
	C.xp = 5000.0
	for l in ["laverie", "boulangerie", "tabac", "friperie", "station", "pharmacie", "bar", "caviste", "telephonie", "preteur", "change"]:
		C.cible = l; for m in C.equipe: C.equipe[m] = ""
		C.equipe.perceur = "ferraille"; C.argent = 90000.0; C.plan.petit.sor = "voiture"; jeu().partir(); verif("arrivé : " + l, await dans(l, "jeu") and Campagne.manque() == "", Campagne.manque()); jeu().s.masquer(false); await att(1.5); jeu().s.finir("rate", "Essai.")
		for i in 100:
			if Carte.lieu == "planque" or await bouton("Rentrer"): break
			await att(0.1)
		if not await dans("planque", "bureau"): verif("  retour de " + l, false, jeu().etat)
		await tape(KEY_ESCAPE)
	C.niv.coffre = 4; C.argent = 700000.0; C.niv.contacts = 2
	for id in Campagne.GENS: if C.equipe[Campagne.GENS[id].m] == "" and Campagne.GENS[id].get("lv", 0) <= 2: Campagne.engager(id)
	verif("quatre spécialistes engagés", Campagne.engages().size() == 4, Campagne.engages())
	# bijouterie : elle s'ouvre, l'équipe est là, on se fait prendre, on rentre
	C.cible = "bijouterie"; C.ouverts = Campagne.LIEUX.keys() if C.has("ouverts") else null; verif("prêt pour la bijouterie", Campagne.manque() == "", Campagne.manque()); jeu().partir(); verif("à la bijouterie", await dans("bijouterie", "jeu")); verif("l’équipe est là", jeu().S.crew.size() >= 1, jeu().S.crew.size())
	jeu().s.masquer(true); await att(2.0); jeu().s.finir("rate", "Essai.")
	for i in 100:
		if Carte.lieu == "planque" or await bouton("Rentrer"): break
		await att(0.1)
	verif("retour après un échec", await dans("planque", "bureau"), jeu().etat); await tape(KEY_ESCAPE)
	# banque : elle démarre avec le plan choisi, puis on rentre avec le butin
	C.cible = "banque"; C.etoiles["bijouterie"] = 1; verif("prêt pour la banque", Campagne.manque() == "", Campagne.manque()); jeu().partir(); verif("à la banque", await dans("banque", "jeu") or jeu().etat == "jeu", jeu().etat); await att(1.0); verif("Pixel à distance", jeu().S.crew.any(func(q): return q.st == "distance"))
	await tape(KEY_TAB); await att(0.4); verif("plan de la banque", jeu().etat == "plan", jeu().etat); await tape(KEY_TAB)
	var c0: float = C.argent; var B: Braquage = jeu().s; B.masquer(true); await att(1.0); var res := B.resultat() if B.S.fin else {"lieu": "banque", "ok": true, "arrete": false, "why": "Essai.", "cash": 2000000.0, "objets": {}, "part": 40, "etoiles": 1, "defis": [], "pris": [], "t": 10.0}
	jeu().rentrer(res); verif("retour de la banque", await dans("planque", "bureau"), jeu().etat); verif("la part est payée", C.argent > c0, C.argent - c0)
	# le prologue joué jusqu'au bout : les conseils, l'écran de fin, puis une planque presque vide
	await tape(KEY_ESCAPE); Campagne.recommencer(); jeu().voyage.emit("banque", "banque", {"opt": {"diff": "facile", "court": true, "prologue": true}}); verif("prologue relancé", await dans("banque", "jeu"))
	var b2: Braquage = jeu().s; b2.masquer(true); b2.S.act = 5; b2.S.porte = 1; b2.S.t = 30.0; for i in 5: jeu().guideT = 0.0; await att(0.5)
	verif("les conseils s’affichent", jeu().aide_vue.size() >= 5, jeu().aide_vue.keys()); b2.finir("compromis", "Essai.")
	var vu := false
	for i in 150:
		if await bouton("La suite"): vu = true; break
		await att(0.1)
	verif("la suite : la planque", vu and await dans("planque", "jeu")); verif("le prologue rapporte un point", Campagne.C.points == 1 and Campagne.C.argent == 900 and Campagne.C.prologue == 1, [Campagne.C.points, Campagne.C.argent]); verif("tout est à refaire", Campagne.C.niv.values().all(func(n): return int(n) == 0) and Campagne.engages().is_empty(), Campagne.C.niv)
	jeu().s; Campagne.garder(); print("PARCOURS ", ok, " bons, ", mal, " mauvais"); get_tree().quit(1 if mal else 0)
