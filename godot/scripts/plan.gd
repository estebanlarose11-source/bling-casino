class_name Plan extends Control
## Le plan de la banque, vu de dessus, étage par étage.
var s: Braquage
var lv := 1
var t := 0.0
func _process(dt: float) -> void: t += dt; queue_redraw()
func _draw() -> void:
	if not s: return
	Hud.polices(); var S := s.S; var w := size.x; var h := size.y; var bb := [-26.0, -22.0, 26.0, 24.0] if lv else [-34.0, -24.0, 28.0, 24.0]; var e := minf(w / (bb[2] - bb[0]), h / (bb[3] - bb[1])) * 0.98; var o := Vector2(w / 2 - (bb[0] + bb[2]) / 2 * e, h / 2 - (bb[1] + bb[3]) / 2 * e); var Y: float = [-5.0, 0.0, 4.6][lv]
	var pt := func(x: float, z: float) -> Vector2: return o + Vector2(x, z) * e
	var ici := func(y: float) -> bool: return (0 if y < -2 else (2 if y > 3 else 1)) == lv
	for z in Carte.zones: if absf(z.y - Y) < 0.5 and z.l != "rue": draw_rect(Rect2(pt.call(z.x0, z.z0), Vector2(z.x1 - z.x0, z.z1 - z.z0) * e), Color(Hud.IVOIRE, 0.07))
	for b in Carte.d.boxes:
		if b.y1 < Y + 0.8 or b.y0 > Y + 1.6 or b.z0 > 24: continue
		var c := Color(0.51, 0.7, 0.82, 0.55) if b.t == "verre" else (Color(Hud.IVOIRE, 0.75) if b.t in ["mur", "colonne"] else Color(Hud.OR, 0.32)); draw_rect(Rect2(pt.call(b.x0, b.z0), Vector2(maxf(1.6, (b.x1 - b.x0) * e), maxf(1.6, (b.z1 - b.z0) * e))), c)
	if lv == 0: for i in 60: var c: Dictionary = Carte.coffres[i]; var q: Dictionary = S.cof[i]; var cc := (Color("f2cf74") if q.reste else Color(Hud.IVOIRE, 0.16)) if q.s == 2 else (Hud.ROUGE if q.s else (Hud.OR if c.k == "o" else Color(Hud.IVOIRE, 0.5))); draw_rect(Rect2(pt.call(c.x, c.z) - Vector2(5, 5), Vector2(10, 10)), cc)
	for z in Carte.zones:
		if absf(z.y - Y) < 0.5 and z.l != "rue" and z.z0 < 20:
			var l := Hud.T3.get_string_size(z.n, 0, -1, 17).x; var lz: float = (z.x1 - z.x0) * e
			if l < lz - 8: draw_string(Hud.T3, pt.call((z.x0 + z.x1) / 2, minf(z.z1, 24)) - Vector2(l / 2, 8), z.n, 0, -1, 17, Color(Hud.IVOIRE, 0.62))
	for k in Donnees.BARR: var q: Array = Donnees.BARR[k]; if ici.call(q[1]): draw_rect(Rect2(pt.call(q[0], q[2]) - Vector2(11, 3), Vector2(22, 6)), Hud.OR if S.barr.get(k, 0.0) > 0 else Hud.ROUGE)
	for a in S.ot: if not a.st in ["parti", "mort"] and ici.call(a.y): draw_circle(pt.call(a.x, a.z), 4, Hud.ROUGE if a.t == "v" and not a.att else (Color("f0a35a") if a.st in ["fuite", "panique", "sol2"] else Color(Hud.IVOIRE, 0.8)))
	for q in S.pol: if q.st == "va" and ici.call(q.y): draw_circle(pt.call(q.x, q.z), 6, Color("4f8dff"))
	for d in S.drills: if ici.call(d.y): draw_rect(Rect2(pt.call(d.x, d.z) - Vector2(7, 7), Vector2(14, 14)), Hud.ROUGE if d.st in ["panne", "casse"] else Color("ffb03a"), false, 2.5)
	for c in S.crew: if c.st in ["ok", "down"] and ici.call(c.y): _nom(pt.call(c.x, c.z), c.n, Color("7fd1b9") if c.st == "ok" else Hud.ROUGE, 7)
	if ici.call(S.pl.y): var p: Vector2 = pt.call(S.pl.x, S.pl.z); var f := Vector2(sin(S.pl.yaw), cos(S.pl.yaw)); draw_colored_polygon([p + f * 17, p + f.orthogonal() * 9 - f * 7, p - f.orthogonal() * 9 - f * 7], Color.WHITE); _nom(p, "Toi", Color.WHITE, 0)
func _nom(p: Vector2, n: String, c: Color, r: float) -> void:
	if r > 0: draw_circle(p, r, c)
	var l := Hud.T2.get_string_size(n, 0, -1, 18).x; draw_string_outline(Hud.T2, p - Vector2(l / 2, 14), n, 0, -1, 18, 6, Color(0.02, 0.03, 0.06, 0.9)); draw_string(Hud.T2, p - Vector2(l / 2, 14), n, 0, -1, 18, Hud.IVOIRE)
