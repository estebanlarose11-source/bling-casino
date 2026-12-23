extends Node
## Robot : joue des parties entières en accéléré. godot --headless --path . -- --robot=bon --n=4 [--diff=dur] [--court]
var s: Braquage; var S: Dictionary; var p: Dictionary; var way := PackedVector2Array(); var wi := 0; var cle := ""; var hold := 0.0; var cur := ""; var st := "bon"; var bad := 0; var vu := {}; var journal := false
const DT := 1.0 / 12
func _ready() -> void:
	var n := 1; var diff := "normal"; var court := false
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--robot="): st = a.substr(8)
		if a.begins_with("--n="): n = int(a.substr(4))
		if a.begins_with("--diff="): diff = a.substr(7)
		if a == "--court": court = true
		if a == "--journal": journal = true
	var camp := ""   # --camp=arr,man,sor,niveau,équipe(0..2)
	for a in OS.get_cmdline_user_args(): if a.begins_with("--camp="): camp = a.substr(7)
	await get_tree().physics_frame; await get_tree().physics_frame
	var c := {}
	for i in n:
		var t0 := Time.get_ticks_msec(); jouer(_opt(camp, {"diff": diff, "court": court, "graine": 77 * (i + 1)})); var f = S.fin if S.fin != null else {"f": "AUCUNE", "why": "", "m": 0}
		c[f.f] = c.get(f.f, 0) + 1
		print("%s %s %s | %s %d M€ t %.1f coffres %d sacs %d press %d vagues %d morts %s conf %d délais %d blessés %d équipe %d nav! %d %d ms | %s" % [st, diff, "court" if court else "long", f.f, f.m, S.t / 60, S.ouverts, S.ch.size() + S.quai.size(), S.press, S.vague, S.morts.values(), S.conf, S.delais, S.blesses, s.ok().size(), bad, Time.get_ticks_msec() - t0, f.why])
	if camp and S.fin != null: var res := s.resultat(); var B := Campagne.encaisser(res); print("RETOUR brut %s part %d%% cash %s lingots %s perdu %s étoiles %d arrêtés %s" % [Campagne.eur(B.brut), B.part, Campagne.eur(B.cash), B.objets, Campagne.eur(B.brade), B.etoiles, res.pris])
	print("BILAN ", c); get_tree().quit()
func _opt(camp: String, o: Dictionary) -> Dictionary:
	if camp == "": return o
	Campagne.essai = true; Campagne.C = Campagne.neuve(); Campagne.C.cible = "banque"; var q := camp.split(","); Campagne.C.plan.banque = {"arr": q[0], "man": q[1], "sor": q[2]}; var n := int(q[3])
	for k in Campagne.C.niv: Campagne.C.niv[k] = mini(n, Campagne.AM[k].lv.size() - 1)
	Campagne.C.equipe = [{"perceur": "ferraille", "conducteur": "bitume", "tireur": "meche"}, {"perceur": "enclume", "conducteur": "machiniste", "tireur": "rempart"}, {"perceur": "marteau", "conducteur": "mistral", "tireur": "balcon"}][int(q[4])]
	var z := Campagne.options(); z.merge(o, true); z.camp = true; return z
func _va(x: float, y: float, z: float) -> bool:
	var kk := "%.1f %.1f %.1f" % [x, y, z]
	if Vector2(x - p.x, z - p.z).length() < 1.2 and absf(y - p.y) < 1.5: p.mv = 0.0; return true
	if kk != cle or way.is_empty():
		cle = kk; way = Carte.chemin(Vector3(p.x, p.y, p.z), Vector3(x, y, z)); wi = 1
		if way.is_empty(): bad += 1; cle = ""; return false
	var l := (3.0 if p.sac > 0 else 4.6) * DT * (0.1 if S.dlg != null else 1.0); p.mv = 4.0
	while l > 0 and wi < way.size():
		var d := way[wi] - Vector2(p.x, p.z); var e := d.length(); var m := minf(e, l)
		if e > 0.001: p.x += d.x / e * m; p.z += d.y / e * m
		l -= m
		if m >= e - 1e-6: wi += 1; l -= 1e-4
	var g := Carte.sol(p.x, p.z, p.y, 0.9)
	if g > -90: p.y = g
	if wi >= way.size(): way = PackedVector2Array()
	return false
func _sortir() -> Array:
	if S.exit == "":
		for e in (["otages", "tunnel", "fourgons"] if st == "otages" else ["tunnel", "fourgons", "otages"]): if s.choisir_sortie(e): break
	var e = Donnees.EXITS[S.exit]; var fini: bool = S.tFinal - S.t < 75 / s.k; var plein: bool = S.ch.size() >= e.cap or (S.quai.is_empty() and not S.crew.any(func(c): return c.cart != null and c.cart.s.size()) and not S.cof.any(func(c): return c.reste > 0))
	if fini or plein:
		if not S.rappel: s.rappeler()
		return ["partir" if S.coin == null and (S.crew.all(func(c): return c.st != "ok" or Vector2(c.x - e.x, c.z - e.z).length() < 12) or S.tFinal - S.t < 25) else "pos", e.x, e.y, e.z]
	return ["idle"]
func _quoi() -> Array:
	var P := Donnees.POINTS
	if S.act == 1:
		if st == "brute": return ["mask"]
		if not S.poste: return ["poste"] + P.poste
		if st != "paresseux":
			if not S.fait.has("brouil"): return ["brouil"] + P.elec
			if not S.badge: return ["badge"] + P.badge
			if S.drills.size() < 4: return ["volet"] + P.volet
		return ["mask"]
	for c in S.crew: if c.st == "down": return ["rea:" + c.id, c.x, c.y, c.z]
	if S.act == 2:
		for o in S.ot: if o.t == "v" and not o.att and not o.st in ["parti", "mort"]: return ["att:%d" % o.id, o.x, o.y, o.z]
		for o in S.ot: if o.st in ["panique", "sol2", "fuite"]: return ["cri", o.x, o.y, o.z]
		if not S.occulte: return ["occulte"] + P.occulte
		if not S.eau: return ["eau"] + P.eau
		return ["idle"]
	if S.act == 5: return _sortir()
	if st == "paresseux": return ["idle"]
	if S.drills.size() < 4: return ["volet"] + P.volet
	if not S.occulte: return ["occulte"] + P.occulte
	if not S.eau: return ["eau"] + P.eau
	if not S.rails: return ["rails"] + P.rails
	if S.siege and S.vOn <= 0 and S.soinT < S.t and S.conf < 62: for o in S.ot: if o.st == "sol": return ["soin", o.x, o.y, o.z]
	if S.porte >= 1:
		if p.sac > 0: return ["jeter", 12, -5, -11.8]
		for d in S.drills: if d.st in ["panne", "casse"] and d.by == "": return ["rep:%d" % d.id, d.x, d.y, d.z]
		for q in S.sacs: if q.y < -3: return ["ram:%d" % q.id, q.x, q.y, q.z]
		for i in 60: if S.cof[i].s == 2 and S.cof[i].reste > 0: return ["sac:%d" % i, Carte.coffres[i].fx, -5, Carte.coffres[i].fz]
	return ["idle"]
func jouer(opt: Dictionary) -> void:
	for g in Carte.portes: Carte.porte(g, true)
	s = Braquage.new(opt, get_viewport().find_world_3d().direct_space_state); S = s.S; p = S.pl; way = PackedVector2Array(); cle = ""; hold = 0; vu = {}; bad = 0; var feu := 0.0; var ordre := false
	if journal: s.evt.connect(func(n, d): if n in ["info", "dit", "acte", "assaut", "fin"]: print("%.1f %s %s" % [S.t / 60, n, d.get("txt", d.get("f", "")) if d is Dictionary else str(d)]))
	while S.fin == null and S.t < 4200:
		s.pas(DT)
		if S.dlg != null and S.dlg.left < S.dlg.max - 2:
			var id: String = S.dlg.id; var c: int = {"ronde": 1}.get(id, 0)
			if st == "brute": c = {"malaise": 2, "ultimatum": 2, "fin": 1, "medecin": 1}.get(id, 0)
			if id == "tel":
				for i in S.dlg.o.size(): if S.dlg.o[i][2] == "telPreuve": c = i
			s.choisir(c); continue
		if S.dlg != null or p.down > 0: continue
		var ng := s.au_poste("negocier") > 0
		if ng and S.sonneOn > 0 and st != "brute": s.appeler()
		if ng and S.siege and S.delais < 3 and st in ["bon", "otages"] and S.t > S.negT and S.t > S.negB: s.appeler()
		if st != "paresseux" and not ordre and S.act >= 3 and S.tEnd - S.t < 420 / s.k: ordre = true; s.poste("marteau", "tunnel")
		feu -= DT
		if S.pol.size() and feu <= 0:
			for q in S.pol:
				if q.st == "va" and Vector2(q.x - p.x, q.z - p.z).length() < 30:
					var o := Vector3(p.x, p.y + 1.6, p.z); var d := (Vector3(q.x, q.y + (1.62 if st == "brute" else 1.2), q.z) - o + Vector3(randf() - 0.5, (randf() - 0.5) * 0.6, randf() - 0.5) * 0.5).normalized(); feu = 0.16; s.tirer(o, d, 30); break
		if S.vOn > 0 and st != "paresseux" and S.pol.any(func(q): return q.st == "va" and Vector2(q.x - p.x, q.z - p.z).length() < 14 and absf(q.y - p.y) < 2): p.mv = 0.0; continue
		var a := _quoi()
		if a[0] == "mask": s.masquer(false); continue
		if a[0] == "idle": p.mv = 0.0; continue
		if not _va(a[1], a[2], a[3]): hold = 0; continue
		if a[0] == "cri": s.crier(); continue
		if a[0] == "pos": continue
		if a[0] == "jeter": s.lacher(PI, 2); continue
		var act = null
		for q in s.actions(): if q.id == a[0]: act = q
		if act == null:
			if not vu.has(a[0]): vu[a[0]] = 1; if journal: print("   ? pas d’action ", a, " ", p.x, " ", p.y, " ", p.z)
			hold = 0; continue
		if cur != a[0]: cur = a[0]; hold = 0
		hold += DT
		if hold >= act.dur: hold = 0; s.faire(a[0])
