extends Node
## Captures de la campagne : godot --path . -- --scenes=titre,planque,plan,epi_client… --sortie=dossier
var main: Node
var dos := "/tmp/cap"
var riche := false
func _init(m: Node) -> void: main = m; process_mode = Node.PROCESS_MODE_ALWAYS
func _ready() -> void:
	var L := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--scenes="): L = a.substr(9)
		if a.begins_with("--sortie="): dos = a.substr(9)
		if a == "--riche": riche = true
	DirAccess.make_dir_recursive_absolute(dos); seed(4); Campagne.C = Campagne.neuve(); Campagne.C.vu.accueil = 1; var C: Dictionary = Campagne.C; main.c.visible = false
	if riche: C.argent = 2340500.0; C.niv = {"coffre": 3, "ecrins": 3, "cameras": 4, "antenne": 3, "decodeur": 3, "outils": 3, "sac": 3, "gilet": 2, "garage": 2, "contacts": 1}; C.armes = Campagne.ARSENAL.keys(); C.prises = ["m4a1", "spas12"]; C.casses = 14; C.gagne = 5200000.0; C.equipe = {"perceur": "enclume", "conducteur": "mistral", "tireur": "rempart"}; C.stock = {"bague": 14, "bague_saphir": 8, "collier": 9, "collier_rubis": 5, "montre_or": 12, "diamants": 14, "lingot": 6, "bouteille": 20}; C.etoiles = {"epicerie": 3, "bijouterie": 2}; C.faits = {"epicerie": 6, "bijouterie": 4}; C.cours.montres = 1.18; C.cours.lingots = 0.88
	else: C.argent = 4820.0; C.stock = {"montre": 1, "champagne": 6, "produit": 5, "terminal": 1}; C.casses = 1
	var ici := ""; var j: Jeu
	for v in L.split(","):
		var t0 := Time.get_ticks_msec(); var lieu: String = "epicerie" if v.begins_with("epi_") else ("bijouterie" if v.begins_with("bij_") else "planque"); var n := 14
		if lieu == "planque":
			if ici != "planque" or v == "titre" or j.etat == "titre": j = await main._monter("planque", "titre" if v == "titre" else "planque", {}, true); ici = lieu
			if v == "bilan": j.bureau("bilan", {"lieu": "bijouterie", "ok": true, "why": "Au volant, sans se retourner.", "brut": 184300.0, "part": 21, "cash": 31200.0, "objets": {"bague": 12, "montre_or": 7, "diamants": 4}, "perdu": 0.0, "brade": 0.0, "caution": 0.0, "etoiles": 2, "nouv": 1, "bonus": 22500.0, "pris": [], "notes": ["L’enregistreur est avec toi : aucune image de vous."], "defis": [[true, "Sortir avec plus de 150 000 €"], [false, "Sans un coup de feu, sans un blessé"], [true, "Tous les coffres ouverts (hors annexe)"]], "t": 411.0})
			elif v == "ville": j.bureau("plan"); j.menus.bureau.ouvrir("ville")
			elif v != "titre" and v != "planque" and not v.begins_with("pl_"): j.bureau(v)
			elif v.begins_with("pl_"):
				if j.etat == "bureau": j.fermer_bureau()
				var q: Array = {"pl_garage": [6.4, 4.6, 2.4, -0.05], "pl_coffres": [2.2, 1.0, 0.1, -0.08], "pl_pixel": [-4.6, 0.6, -2.3, -0.02], "pl_murs": [0.4, 2.2, PI, 0.0]}[v]; _va(j, q[0], q[1], q[2], q[3])
		else:
			C.cible = lieu; var o := Campagne.options(); o.arr = "derriere" if "arr" in v else "client"; o.graine = 7; if lieu == "bijouterie": o.sor = "chauffeur" if riche else "voiture"
			j = await main._monter(lieu, "casse", o, true); ici = lieu; await _casse(j, v); n = 10
		j.hud.carton.t = 0.0; j.viseT = 1.0 if j.etat == "bureau" else j.viseT
		for i in n: await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dos, v]); print("CAPTURE ", v, " ", Time.get_ticks_msec() - t0, " ms, vidéo ", int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576), " Mo, ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000, " k triangles, ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " dessins")
		if "--ombres" in OS.get_cmdline_user_args():   # essai : d'où vient une tache de soleil
			var d: Node = j.decor; var so: DirectionalLight3D = d.soleil
			var T := {"dure": func(): so.light_angular_distance = 0.0, "biais": func(): so.shadow_normal_bias = 0.2, "vus": func(): for q in d.get_children(): if q is MeshInstance3D and q.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY: q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON, "sondes": func(): for q in d.get_children(): if q is ReflectionProbe: q.visible = false, "sans": func(): so.visible = false}
			for k in T:
				T[k].call()
				for i in 5: await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png("%s/%s_%s.png" % [dos, v, k])
	get_tree().quit()
func _va(j: Jeu, x: float, z: float, l: float, p := 0.0) -> void: j.j.position = Vector3(x, 0, z); j.S.pl.x = x; j.S.pl.z = z; j.j.lacet = l; j.j.pitch = p; j.S.pl.yaw = l
func _casse(j: Jeu, v: String) -> void:
	var s: Casse = j.s; var S := s.S; var k := v.get_slice("_", 1); var P: Dictionary = Carte.d.points
	if k == "client": return
	if k == "arr": _va(j, P.arriere[0], P.arriere[2] - 0.6, 0.0); return
	s.masquer(false); j.j.prendre("xd"); for i in 40: s.pas(0.05)
	s.crier()
	for o in S.ot: if o.st != "parti": o.st = "sol"; o.w = 99.0; if o.id % 2: o.att = true
	if k == "caisse": S.caisse = 1; _va(j, P.devant[0], P.devant[2] + 0.3, atan2(Carte.d.caisses[0].x - P.devant[0], Carte.d.caisses[0].z - P.devant[2]), -0.15)
	if k == "vitrine": S.vit[1] = 1; S.ver += 1; s.alerte(true, "Vitrine brisée"); var q: Dictionary = Carte.d.vitrines[1]; _va(j, q.x + 1.35, q.z, -PI / 2, -0.35)
	if k == "coffre": s.ouvrir_porte("arriere"); if S.portes.has("chambre"): s.ouvrir_porte("chambre")
	if k == "coffre": s._ouvre(0); var q: Dictionary = S.surs[0]; var w := s.devant(q, 1.05); _va(j, w.x, w.z, q.r + PI, -0.12)
	if k == "perce": s._pose(1 if S.surs.size() > 2 else 0, ""); S.drills[0].chk = 99; var i: int = S.drills[0].c; S.surs[i].p = 0.42; if S.portes.has("chambre"): s.ouvrir_porte("chambre")
	if k == "perce": var q: Dictionary = S.surs[S.drills[0].c]; var w := s.devant(q, 1.9); _va(j, w.x + 0.5, w.z, q.r + PI + 0.1, -0.12)
	if k == "police": S.tSiege = S.t; s.siege(); for i in 60: s.pas(0.05)
	if k == "police": S.pl.hp = 74.0; _va(j, 0.2, -3.0, 0.2 if S.lieu == "epicerie" else 0.0)
	if k == "fuite": S.sacC = 3400.0; S.sacP = 9.5; S.sacO = {"montre_or": 5}; s.ouvrir_porte("arriere"); var q: Array = s.sortie(); _va(j, q[0] - 2.4, q[2] + 1.2, 2.2)
	if k == "tiers": j.j.tiers = true; _va(j, P.devant[0] - 0.4, P.devant[2] + 1.6, PI - 0.5)
	j.monde.temps = 3.0
	await get_tree().process_frame
