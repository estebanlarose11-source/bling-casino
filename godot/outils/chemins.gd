extends Node
## Vérifie que personne ne traverse un sol : 4000 trajets au hasard, avec des changements d'avis en route. -- --chemins
func _ready() -> void:
	await get_tree().physics_frame
	for k in Carte.portes: Carte.porte(k, false)
	seed(5); var pts := []; var vide := 0; var chute := 0; var n := 0
	for nom in ["sous", "rdc", "etage"]:
		var L = Carte.niveaux[nom]; var c := 0
		while c < 60:
			var q := Vector2i(randi() % int(L.w), randi() % int(L.h))
			if L.g.is_point_solid(q): continue
			var v := Vector3(L.x0 + (q.x + 0.5) * Carte.PAS, L.y, L.z0 + (q.y + 0.5) * Carte.PAS)
			if v.z > 21 and nom == "rdc" or Carte.sol(v.x, v.z, v.y) < v.y - 0.1: continue
			pts.append(v); c += 1
	var bons := pts.filter(func(v): return not Carte.chemin(Vector3(0, 0, 14), v).is_empty()); print("points ", pts.size(), " joignables ", bons.size())
	var p: Vector3 = Vector3(0, 0, 14)
	for t in 4000:
		var b: Vector3 = bons.pick_random(); var w := Carte.chemin(p, b); n += 1
		if w.is_empty(): vide += 1; if vide < 4: print("vide ", p, b)
		var l := randf_range(5, 60); var i := 1
		while i < w.size() and l > 0:
			var d := w[i] - Vector2(p.x, p.z); var m := minf(d.length(), 0.25); l -= m
			if d.length() < 0.02: i += 1; continue
			p.x += d.normalized().x * m; p.z += d.normalized().y * m
			var g := Carte.sol(p.x, p.z, p.y, 0.8)
			if absf(g - p.y) > 0.6:
				chute += 1; if chute < 6: print("chute ", p, " sol ", g, " vers ", b)
				if g < -50: p = Vector3(0, 0, 14); break
			p.y = g
	print("CHEMINS ", n, " trajets, ", vide, " sans chemin, ", chute, " chutes"); get_tree().quit()
