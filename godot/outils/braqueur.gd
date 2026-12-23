extends Node
## Robot des petits lieux : joue des casses entiers en accéléré.
## godot --headless --path . -- --braqueur=epicerie --n=20 [--niv=0..5] [--equipe] [--diff=dur] [--style=prudent|bete] [--arr=client] [--man=discret] [--sor=voiture] [--journal]
const DT := 1.0 / 12
var s: Casse; var S: Dictionary; var p: Dictionary; var way := PackedVector2Array(); var wi := 0; var cle := ""; var hold := 0.0; var cur := ""; var bad := 0; var journal := false; var rate := {}; var vise := ""; var visT := 0.0
var A := {"n": "10", "niv": "0", "diff": "normal", "style": "prudent", "arr": "", "man": "", "sor": "", "braqueur": "epicerie", "equipe": "", "graine": "0"}
func _ready() -> void:
	Campagne.essai = true
	for a in OS.get_cmdline_user_args(): var k := a.trim_prefix("--").get_slice("=", 0); if A.has(k): A[k] = a.get_slice("=", 1) if "=" in a else "oui"
	journal = "--journal" in OS.get_cmdline_user_args(); if A.braqueur == "carriere": Carte.charger("epicerie"); await _carriere(); get_tree().quit(); return
	var murs := Node3D.new(); add_child(murs); Carte.charger(A.braqueur); Carte.construire_murs(murs); await get_tree().physics_frame; await get_tree().physics_frame
	Campagne.C = Campagne.neuve(); Campagne.C.cible = A.braqueur; var v := []; var ok := 0; var t := 0.0; var nv := int(A.niv); Campagne.C.xp = 9999.0; for k in Campagne.C.niv: Campagne.C.niv[k] = mini(nv, Campagne.AM[k].lv.size() - 1)
	if A.equipe: Campagne.C.equipe = [{"perceur": "ferraille", "conducteur": "bitume", "tireur": "meche"}, {"perceur": "enclume", "conducteur": "machiniste", "tireur": "rempart"}, {"perceur": "marteau", "conducteur": "mistral", "tireur": "balcon"}][clampi(int(A.equipe) - 1, 0, 2)]
	for i in int(A.n):
		var ty: Array = ["client", "derriere", "force"]; var o := Campagne.options(); o.diff = A.diff; o.graine = 31 * i + 5; o.arr = A.arr if A.arr else ty[i % 3]; o.man = A.man if A.man else ["menace", "discret", "eclair"][(i / 3) % 3]; o.sor = A.sor if A.sor else ("chauffeur" if A.equipe else ["voiture", "pied"][i % 2])
		var r := jouer(o); var val: float = r.cash + Casse._cote(r.objets); if r.ok: ok += 1; v.append(val); t += S.t
		print("%-9s %-8s %-9s | %-7s %9s  t %5.1f s  police %s  étoiles %d  tirs %d  coffres %d  sacs %d  arrêtés %d  nav! %d | %s" % [o.arr, o.man, o.sor, S.fin.f, Campagne.eur(val), S.t, "sur place" if S.siege else ("alerte" if S.tSiege < 1e8 else "non"), r.etoiles, S.stat.tirs, S.surs.filter(func(q): return q.s == 2).size(), S.chP, r.pris.size(), bad, S.fin.why])
	v.sort(); print("BILAN %s niv %d %s : %d/%d réussis, médiane %s, moyenne %s, durée %.0f s" % [A.braqueur, nv, A.diff, ok, int(A.n), Campagne.eur(v[v.size() / 2] if v else 0.0), Campagne.eur(v.reduce(func(a, b): return a + b, 0.0) / maxf(1, v.size())), t / maxi(1, ok)]); get_tree().quit()

func jouer(o: Dictionary) -> Dictionary:
	Carte.portes_neuves(); for k in Carte.d.gates: Carte.portes[k] = true
	s = Casse.new(o, get_viewport().world_3d.direct_space_state); S = s.S; p = S.pl; way = PackedVector2Array(); cle = ""; hold = 0; cur = ""; bad = 0; rate = {}; vise = ""; visT = 0
	if journal: s.evt.connect(func(n, d): if n in ["info", "dit"]: print("   %.1f %s %s" % [S.t, n, d.txt]))
	var cri := 0.0; var tir := 0.0; var mun := 45
	while S.fin == null and S.t < 900:
		s.pas(DT); if S.fin != null: break
		cri -= DT; tir -= DT; if p.down > 0: continue
		if S.masque and A.style != "bete":
			if S.camT <= 0 and S.camR <= 0 and not S.video: s.appeler()
			if cri <= 0 and S.ot.any(func(q): return q.st in ["panique", "bouton", "fuite", "arme"]): cri = 1.6; s.crier()
		var ti = null; var bs := 18.0
		for q in S.pol: if q.st != "hors" and q.w <= 0 and s.ecart(q, p) < bs and s.voit(s.oeil(p), s.oeil(q)): bs = s.ecart(q, p); ti = q
		if ti == null: for q in S.ot: if q.st == "arme" and s.voit(s.oeil(p), s.oeil(q)): ti = q
		if ti != null and mun > 0 and A.style != "bete":   # un joueur moyen : une balle sur trois touche
			p.arme = true; s.face(p, ti); p.mv = 0.0
			if tir <= 0: tir = 0.32; mun -= 1; s.bruit(); if s.h() < 0.36: if ti.has("tt"): s.toucher_policier(ti, 30, false, true)
			if ti.get("st", "") == "arme" and tir > 0.3 and s.h() < 0.4: ti.hp -= 30
			if bs < 14: continue
		var g := _quoi(); if g.is_empty(): continue
		if g[0] == "mask": s.masquer(false); continue
		if visT > 25: rate[vise] = 1; visT = 0; continue
		if g[0] != vise:
			vise = g[0]; visT = 0
			if journal: print("      %.1f > %s" % [S.t, vise])
		visT += DT
		var pr := false
		for a in s.actions(): if a.id == g[0]:
			pr = true; p.mv = 0.0; if cur != a.id: cur = a.id; hold = 0
			hold += DT; p.yaw = atan2(a.x - p.x, a.z - p.z); if hold >= a.dur: hold = 0; cur = ""; s.faire(a.id); visT = 0
			break
		if not pr: cur = ""; hold = 0; if g.size() > 1: if _va(g[1], g[2]): p.yaw = atan2(g[3] - p.x, g[4] - p.z) if g.size() > 3 else p.yaw + 0.3
	if S.fin == null: s.finir("rate", "BLOQUÉ : " + str(vise))
	return s.resultat()
func _va(x: float, z: float) -> bool:
	var kk := "%.1f %.1f" % [x, z]; if Vector2(x - p.x, z - p.z).length() < 0.35: p.mv = 0.0; return true
	if kk != cle or way.is_empty(): cle = kk; way = Carte.chemin(Vector3(p.x, 0, p.z), Vector3(x, 0, z)); wi = 1; if way.size() < 2: if bad < 3 and journal: print("NAV ", Vector2(p.x, p.z), " -> ", Vector2(x, z), " ", vise)
	if way.size() < 2 and wi == 1 and cle == kk: bad += 1; cle = ""; return true
	var l := 3.6 * DT; p.mv = 3.6
	while l > 0 and wi < way.size():
		var d := way[wi] - Vector2(p.x, p.z); var e := d.length(); var m := minf(e, l); if e > 0.001: p.x += d.x / e * m; p.z += d.y / e * m; p.yaw = atan2(d.x, d.y)
		l -= m; if m >= e - 1e-6: wi += 1; l -= 1e-4
	if wi >= way.size(): way = PackedVector2Array(); return true
	return false
func _coffre(i: int, id: String) -> Array: var v := s.devant(S.surs[i], 0.75); return [id, v.x, v.z, S.surs[i].x, S.surs[i].z]
func _quoi() -> Array:
	var P: Dictionary = Carte.d.points; var L := []
	if not S.masque:
		if s.opt.arr == "derriere" and S.portes.get("arriere", false): return ["porte:arriere", P.arriere[0], P.arriere[2] + 0.75, P.porte[0], P.porte[2]]
		if S.t < 3 and s.opt.arr == "client": return ["x", P.devant[0], P.devant[2]]
		return ["mask"]
	var rl := s.reste(); var fini: bool = S.siege and S.t - S.fait.sg > 4 or S.t > 600; var so := s.sortie(); var peut: bool = S.chP < s.nplaces() and s.opt.sor != "pied"
	for q in S.crew: if q.st == "down": return ["rea:" + q.id, q.x, q.z]
	if (fini or rl < 0.5) and S.portes.get("arriere", false): return ["porte:arriere", P.porte[0], P.porte[2] + 0.85, P.porte[0], P.porte[2] - 1]
	if fini or rl < 0.5:
		if S.sacP > 0 and peut: return ["charger", so[0], so[2]]
		return ["partir", so[0], so[2]]
	for q in S.ot: if q.st == "sol" and not q.att and s.ecart(q, p) < 7 and A.style != "bete" and not rate.has("lier:%d" % q.id) and not (q.key == "patron" and (not S.caisse or not S.demande)): L.append(["lier:%d" % q.id, q.x, q.z])
	for q in S.ot: if q.key == "patron" and q.st in ["sol", "panique"] and not q.att:
		if not S.caisse: L.push_front(["caisse", q.x, q.z])
		elif not S.demande: L.push_front(["code", q.x, q.z])
	var pc: Dictionary = Carte.d.caisses[0]; if S.caisse == 1: L.append(["vider", P.caissier[0], P.caissier[2], pc.x, pc.z])
	if S.portes.get("arriere", false) and S.t - S.tc > 20: L.append(["porte:arriere", P.porte[0], P.porte[2] + 0.8, P.porte[0], P.porte[2] - 1])
	if S.portes.get("chambre", false): L.append(["porte:chambre" if s.N.decodeur < 1 else "hack:chambre", P.chambre[0], P.chambre[2]])
	if not S.portes.get("chambre", false): for i in S.surs.size():
		var q: Dictionary = S.surs[i]; if q.s: continue
		if S.code == i: L.push_front(_coffre(i, "ouvrir:%d" % i)); continue
		if q.t == "annexe" or q.t == "electronique" and s.N.decodeur >= 2:
			if s.N.decodeur >= (3 if q.t == "annexe" else 2) and not S.hacks.any(func(w): return w.k == str(i)): L.append(_coffre(i, "hack:%d" % i))
		elif not S.drills.any(func(d): return d.by == "" and d.st != "fini"): L.append(_coffre(i, "percer:%d" % i))
	for d in S.drills: if d.st == "panne": L.push_front(["rep:%d" % d.id, d.x + sin(d.r + PI) * 0.8, d.z + cos(d.r + PI) * 0.8, d.x, d.z])
	for q in L: if not rate.has(q[0]): return q
	# butin : le plus rentable au kilo, puis le plus près
	var b := []; var bs := -1.0
	for i in S.but.size():
		var q: Dictionary = S.but[i]; if q.p or rate.has("prendre:%d" % i) or q.vit >= 0 and not S.vit[q.vit]: continue
		var ki: float = 0.5 if q.k == "liasse" else Campagne.OBJ[q.k].p; var v: float = q.v if q.k == "liasse" else Campagne.cote(q.k); if ki > rl: continue
		var sc: float = v / ki / (3.0 + s.ecart(q, p)); if sc > bs: bs = sc; b = [i, q]
	var vi := -1; for i in S.vit.size(): if not S.vit[i] and not rate.has("casser:%d" % i): vi = i; break
	if b and (vi < 0 or bs > 150):
		var q: Dictionary = b[1]; var d := Vector2(p.x - q.x, p.z - q.z); var at: Vector2 = Vector2(q.x, q.z) + d.normalized() * 0.8
		if q.s >= 0: var w := s.devant(S.surs[q.s], 0.7); at = Vector2(w.x, w.z)
		return ["prendre:%d" % b[0], at.x, at.y, q.x, q.z]
	if vi >= 0: var q: Dictionary = Carte.d.vitrines[vi]; return [("couper:%d" if s.N.verre >= 1 else "casser:%d") % vi, q.x, q.z]
	if S.drills.any(func(d): return d.st == "run") or S.hacks.size(): return ["x", p.x, p.z]
	if S.sacP > 0 and peut: return ["charger", so[0], so[2]]
	if S.portes.get("arriere", false): return ["porte:arriere", P.porte[0], P.porte[2] + 0.85, P.porte[0], P.porte[2] - 1]
	return ["partir", so[0], so[2]]

## une carrière entière : on enchaîne les casses et on dépense tout, pour mesurer la progression
func _carriere() -> void:
	for g in int(A.n):
		Campagne.C = Campagne.neuve(); Campagne.fin_prologue(true); var C: Dictionary = Campagne.C; var T := 0.0; var mars := Node3D.new(); add_child(mars); Carte.lieu = ""; seed((g + int(A.graine)) * 7 + 1); var ici := ""; var vus := {}; var rate_ := {}
		for tour in 90:
			for f in Campagne.FAM: Campagne.vendre(f)
			for k in ["doigts", "ombre", "voix", "bagout", "force", "sang"]: while Campagne.apprendre(k): pass
			# le lieu : le plus riche ouvert à ce rang, sauf après un échec ; de temps en temps on revient compléter les défis
			var L := Campagne.LIEUX.keys().filter(func(k): return not Campagne.LIEUX[k].get("bientot", false) and k != "banque" and Campagne.LIEUX[k].rang <= Campagne.rang() and Campagne.LIEUX[k].prep * 2.0 <= C.argent and rate_.get(k, 0) <= tour)
			if L.is_empty(): L = ["laverie"]
			L.sort_custom(func(a, b): return Campagne.LIEUX[a].seuils > Campagne.LIEUX[b].seuils)
			var neuf := L.filter(func(k): return not C.faits.has(k)); C.cible = neuf[-1] if neuf else L[mini(tour % 3, L.size() - 1)]
			# l'équipe : la meilleure qu'on puisse payer sans y laisser plus du dixième du butin attendu
			for m in Campagne.METIERS:
				C.equipe[m] = ""
				for id in Campagne.GENS: var G: Dictionary = Campagne.GENS[id]; if G.m == m and Campagne.dispo(id) and not C.prison.has(id) and G.avance < minf(C.argent * 0.12, Campagne.LIEUX[C.cible].seuils * 0.08): C.equipe[m] = id
			var gar: float = Campagne.avance() + (0.0 if C.casses < 3 else 200.0)
			for a in Campagne.ARSENAL: if not a in C.armes and Campagne.ARSENAL[a][0] < (C.argent - gar) * 0.3: Campagne.acheter(a)
			while true:   # la moins chère d'abord
				var b := ""; var bp := 1e12
				for k in C.niv: var q: float = Campagne.prix(k); if q > 0 and q < bp and k != "ecrins" or q > 0 and k == "ecrins" and Campagne.pieces() > 0 and q < bp: bp = q; b = k
				if b == "" or C.argent - bp < gar: break
				Campagne.ameliorer(b)
			C.plan.petit = {"arr": "derriere", "man": "discret", "sor": "chauffeur" if C.equipe.conducteur else "voiture"}
			if Campagne.manque() != "": print("   ! ", C.cible, " : ", Campagne.manque()); C.cible = "laverie"; for m in C.equipe: C.equipe[m] = ""
			if C.equipe.conducteur == "": C.plan.petit.sor = "voiture"
			if C.cible != ici: ici = C.cible; mars.queue_free(); mars = Node3D.new(); add_child(mars); Carte.charger(ici); Carte.construire_murs(mars); await get_tree().physics_frame; await get_tree().physics_frame
			Campagne.partir(); var o := Campagne.options(); o.graine = g * 1000 + tour; var r := jouer(o); T += S.t + 90; var B := Campagne.encaisser(r)
			if not r.ok: rate_[ici] = tour + 3
			var pr := "" if vus.has(ici) else "  NOUVEAU LIEU"; vus[ici] = 1
			print("%2d  %-11s %-7s %9s  coffre %-11s rang %d  %s niv %s  arme %s %3d min%s" % [tour + 1, ici, S.fin.f, Campagne.gros(B.brut), Campagne.gros(C.argent), Campagne.rang(), "*".repeat(r.etoiles).rpad(3), "".join(C.niv.values().map(func(x): return str(x))), "+".join(C.armes.slice(-1)), T / 60, pr])
			if Campagne.rang() >= 9 and C.argent > 1e6: break
		mars.queue_free()
