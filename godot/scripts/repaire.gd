class_name Repaire extends Braquage
## La planque : on s'y promène, on prépare, on vend, on améliore. Personne ne tire ici.
func _nouveau(o: Dictionary) -> void:
	super._nouveau(o); S.lieu = "planque"; S.portes = {}; S.ot = []; S.drills = []; S.crew = []; S.pieces = 0
	var d: Array = Carte.d.points[o.get("ou", "depart")]; S.pl.x = float(d[0]); S.pl.y = 0.0; S.pl.z = float(d[2]); S.pl.yaw = float(d[3]); equipe()
## ceux qu'on a engagés traînent dans la planque ; Pixel est toujours à son poste
func equipe() -> void:
	S.crew = []; _pose_("pixel", "Pixel", "Female_Adult_02", [-7.55, 0, -2.75, -PI / 2], "table"); var P: Dictionary = Carte.d.points; var i := 0
	for m in ["perceur", "conducteur", "tireur", "guetteur"]:
		var id: String = Campagne.C.equipe[m]; if id == "": continue
		var q: Array = P[{"perceur": "v2", "conducteur": "v4", "tireur": "v3", "guetteur": "v5"}[m]]; _pose_(id, Campagne.GENS[id].n, Campagne.GENS[id].mod, q, ["idle", "phone", "idle"][i % 3]); i += 1
func _pose_(id: String, n: String, mod: String, q: Array, an: String) -> void:
	S.crew.append({"id": id, "n": n, "mod": mod, "mod2": mod, "arme": "", "job": "", "x": float(q[0]), "y": 0.0, "z": float(q[2]), "yaw": float(q[3]), "yaw0": float(q[3]), "hp": 100.0, "moral": 70.0, "fat": 0.0, "st": "ok", "an": an, "mv": 0.0, "cart": null, "port": 0, "hit": 0.0})
func t_(dt: float) -> void: S.t += dt
func eff(_c) -> float: return 1.0
func masquable() -> bool: return false
func masquer(_f: bool) -> void: pass
func appeler() -> bool: return false
func crier() -> int: return 0
func bruit() -> void: pass
func pas(dt: float) -> void:
	S.t += dt
	for c in S.crew: if c.id != "pixel": var pres := ecart(c, pl) < 2.6; c.yaw = lerp_angle(c.yaw, atan2(pl.x - c.x, pl.z - c.z) if pres else c.yaw0, minf(1, dt * 4))
func actions() -> Array:
	_r = []; var P: Dictionary = Carte.d.points; var C: Dictionary = Campagne.C
	_a("plan", P.plan, "Préparer le braquage", 0.12, 2.2); _a("equipe", P.equipe, "Choisir l’équipe", 0.12, 1.9); _a("pixel", P.pixel, "Parler à Pixel", 0.12, 2.0)
	_a("telephone", P.telephone, "Appeler le bijoutier" if Campagne.pieces() else "Téléphoner", 0.12, 1.6); _a("argent", P.argent, "Coffre-fort   %s" % Campagne.gros(C.argent), 0.12, 1.4); _a("bijoux", P.bijoux, "Coffre à bijoux   %d / %d" % [Campagne.pieces(), int(Campagne.val("ecrins"))], 0.12, 1.4)
	_a("etabli", P.etabli, "Outils et sacs", 0.12, 2.0); _a("armes", P.armes, "Arsenal", 0.12, 2.1); _a("penderie", P.penderie, "Tenues, masques et talents" if C.points else "Tenues et masques", 0.12, 1.6); _a("voiture", P.voiture, "La voiture", 0.12, 2.2)
	var m := Campagne.manque(); _a("sortie", P.sortie, "Partir : " + Campagne.LIEUX[C.cible].n if m == "" else m, 0.9 if m == "" else 0.3, 2.3)
	_r.sort_custom(func(a, b): return a.d < b.d); return _r
func faire(id: String) -> void: E("bureau", id)
func objectifs() -> Array:
	var C: Dictionary = Campagne.C; var r := []; var a := func(t: String, o, sec := false): r.append({"t": t, "ok": bool(o), "sec": sec})
	if C.casses == 0 and C.rates == 0:
		a.call("Regarder le plan au mur et choisir comment entrer", C.vu.has("plan")); a.call("Saluer Pixel, à ses écrans", C.vu.has("pixel"), true); a.call("Partir par le garage", false); return r
	var m := Campagne.manque(); var pi := Campagne.pieces(); var di := Campagne.marchandises()
	if pi: a.call("Appeler le bijoutier : %d pièce%s à vendre" % [pi, "s" if pi > 1 else ""], false)
	if di: a.call("Vendre les marchandises au téléphone", false, true)
	if C.points: a.call("Placer %d point%s de talent (tableau du plan ou penderie)" % [C.points, "s" if C.points > 1 else ""], false)
	var b := conseil(); if b != "": a.call("Améliorer : " + b, false, pi > 0)
	a.call("Partir : " + Campagne.LIEUX[C.cible].n if m == "" else m, false); return r
static func conseil() -> String:   # l'amélioration la moins chère qu'on peut s'offrir
	var b := ""; var p := 1e12
	for k in Campagne.AM: var q: float = Campagne.prix(k); if q > 0 and q <= Campagne.C.argent and q < p: p = q; b = "%s (%s)" % [Campagne.AM[k].n.to_lower(), Campagne.eur(q)]
	return b
func reperes() -> Array:
	var P: Dictionary = Carte.d.points; var r := []
	for q in [["plan", "Le plan", [-1.7, 0, -5.6], 2.75], ["equipe", "L’équipe", [2.75, 0, -5.6], 2.75], ["pixel", "Pixel", [-8.4, 0, -3.0], 2.0], ["telephone", "Téléphone", [-0.42, 0, 5.6], 1.3], ["argent", "Argent", [1.68, 0, 5.4], 2.0], ["bijoux", "Bijoux", [3.72, 0, 5.4], 2.0], ["etabli", "Établi", [12.4, 0, -1.4], 1.6], ["armes", "Arsenal", [10.7, 0, -5.7], 2.4], ["penderie", "Penderie", [-4.2, 0, 5.4], 1.5], ["voiture", "Voiture", [9.6, 0, -0.6], 1.7], ["sortie", "Sortir", P.sortie, 2.2]]:
		r.append([q[2], q[1], "or" if q[0] in ["plan", "sortie"] else "clair", q[3]])
	return r
