class_name MondeLieu extends Monde
## Affiche un petit lieu ou la planque : butin sur les rayons, vitrines, coffres qui s'ouvrent, caisse, caméras, portes, voitures ;
## et dans la planque, tout ce qu'on a acheté : coffres remplis, écrans de Pixel, armes au mur, voiture.
var Bu := {}            # objet -> série
var ver := -1
var Li: Array = []       # liasses du coffre-fort
var lots: MultiMesh
var lotd: Array = []    # [n° du lot, transformation]
var verres: Array = []
var portesC: Array = [] # [charnière, n°]
var tiroirs: Array = []
var ledc: Array = []
var gates := {}
var pol: Array = []
var auto_: Node3D
var amen: Node3D
var ouv2 := {}
var planche: Array = []
var _niv := ""
var portraits := {}

func _mat(c: Color, ru := 0.5, me := 0.0, em := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new(); m.albedo_color = c; m.roughness = ru; m.metallic = me; if em > 0: m.emission_enabled = true; m.emission = c; m.emission_energy_multiplier = em
	return m
func _cube(t: Vector3, p: Vector3, m: Material, par: Node = null, couche := 2) -> MeshInstance3D:
	var i := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = t; b.material = m; i.mesh = b; i.position = p; i.layers = couche; (par if par else self).add_child(i); return i
func nom(k: String) -> String: return "l_" + k if decor.objets.has("l_" + k) else k
func _batir() -> void:
	var d: Dictionary = Carte.d
	if Carte.lieu == "planque": amen = Node3D.new(); add_child(amen); amenager(); return
	# rayons
	var n := 0
	for l in d.lots: n += l["items"].size()
	if n:
		lots = MultiMesh.new(); lots.transform_format = MultiMesh.TRANSFORM_3D; lots.use_custom_data = true; var b := BoxMesh.new(); b.size = Vector3.ONE; var m := ShaderMaterial.new(); m.shader = load("res://shaders/produits.gdshader"); m.set_shader_parameter("planche", load("res://assets/tex/%s.webp" % Carte.d.get("deco", {}).get("planche", "produits"))); b.material = m; lots.mesh = b; lots.instance_count = n
		var i := 0
		for k in d.lots.size():
			var l: Dictionary = d.lots[k]
			for q in l["items"]: var t := Transform3D(Basis(Vector3.UP, l.r) * Basis.from_scale(Vector3(q[3], q[4], minf(0.16, q[3] * 0.85))), Vector3(q[0], q[1] + q[4] / 2, q[2])); lotd.append([k, t]); lots.set_instance_transform(i, t); lots.set_instance_custom_data(i, Color(q[5], 0, 0, 0)); i += 1
		var mi := MultiMeshInstance3D.new(); mi.multimesh = lots; mi.layers = 2; add_child(mi)
	# vitrines : verre au-dessus du velours
	var ve := StandardMaterial3D.new(); ve.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; ve.albedo_color = Color(0.72, 0.84, 0.88, 0.13); ve.roughness = 0.03; ve.metallic_specular = 0.9; ve.cull_mode = BaseMaterial3D.CULL_DISABLED; var la := _mat(Color(0.75, 0.55, 0.25), 0.25, 1.0)
	for v in d.vitrines:
		var g := Node3D.new(); g.transform = T(v.x, v.y, v.z, v.r); add_child(g); var h: float = v.h; var x: float = v.l / 2; var z: float = v.p / 2; var gl := Node3D.new(); g.add_child(gl)
		for q in [[Vector3(v.l, 0.008, v.p), Vector3(0, h, 0)], [Vector3(v.l, h, 0.008), Vector3(0, h / 2, z)], [Vector3(v.l, h, 0.008), Vector3(0, h / 2, -z)], [Vector3(0.008, h, v.p), Vector3(x, h / 2, 0)], [Vector3(0.008, h, v.p), Vector3(-x, h / 2, 0)]]: _cube(q[0], q[1], ve, gl).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for a in [-1, 1]:
			for b in [-1, 1]: _cube(Vector3(0.016, h, 0.016), Vector3(a * x, h / 2, b * z), la, g)
			_cube(Vector3(v.l, 0.014, 0.014), Vector3(0, h, a * z), la, g); _cube(Vector3(0.014, 0.014, v.p), Vector3(a * x, h, 0), la, g)
		var eclats := Node3D.new(); eclats.visible = false; g.add_child(eclats)
		for i in 26: var e := _cube(Vector3(randf_range(0.03, 0.12), 0.006, randf_range(0.02, 0.09)), Vector3(randf_range(-x, x), 0.012 if i % 2 else -float(v.y) + 0.01, randf_range(-z, z) if i % 2 else z + randf_range(0.05, 0.45)), ve, eclats); e.rotation = Vector3(randf_range(-0.2, 0.2), randf() * TAU, 0); e.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		verres.append([gl, eclats])
	for i in d.surs.size(): var q: Dictionary = d.surs[i]; _coffre(int(q.k), T(q.x, q.y, q.z, q.r), i)
	for q in d.caisses: var o := pose("l_caisse_enr", q.x, q.y + 0.10, q.z, q.r); tiroirs.append(pose("l_tiroir", 0, -0.10, 0, 0, o))
	for q in d.cams:
		var o := pose("camera", q.x, q.y, q.z, q.r); o.rotation.x = 0.0; var l := MeshInstance3D.new(); var sp := SphereMesh.new(); sp.radius = 0.02; sp.height = 0.04; sp.material = _mat(Color(1, 0.1, 0.05), 0.5, 0, 6.0); l.mesh = sp; l.position = Vector3(sin(q.r) * 0.30 + q.x, q.y + 0.09, cos(q.r) * 0.30 + q.z); l.layers = 2; add_child(l); ledc.append(l)
	for k in d.gates:
		var g: Dictionary = d.gates[k]; var ch := Node3D.new(); var lx: float = g.x1 - g.x0; var lz: float = g.z1 - g.z0; var h: float = g.y1; var enx := lx > lz; ch.position = Vector3(g.x0 if enx else (g.x0 + g.x1) / 2, 0, (g.z0 + g.z1) / 2 if enx else g.z0); add_child(ch); gates[k] = ch; var w := maxf(lx, lz)
		if k == "chambre":
			var a := _mat(Color(0.42, 0.44, 0.48), 0.32, 0.9)
			for i in 10: _cube(Vector3(0.028, h, 0.028), Vector3(0, h / 2, 0.04 + (w - 0.08) * i / 9.0), a, ch)
			for y in [0.04, 0.8, 1.05, h - 0.04]: _cube(Vector3(0.045, 0.05, w), Vector3(0, y, w / 2), a, ch)
			_cube(Vector3(0.11, 0.24, 0.16), Vector3(0, 0.93, w - 0.12), _mat(Color(0.2, 0.21, 0.23), 0.4, 0.8), ch)
			var ecr := _cube(Vector3(0.012, 0.09, 0.09), Vector3(-0.06, 0.96, w - 0.12), _mat(Color(0.2, 0.9, 0.5), 0.4, 0, 1.6), ch); ecr.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		else:
			var a := _mat(Color(0.17, 0.21, 0.20), 0.5, 0.4); _cube(Vector3(w, h, 0.055), Vector3(w / 2, h / 2, 0), a, ch)
			for y in [0.55, 1.5]: _cube(Vector3(w - 0.26, 0.7, 0.07), Vector3(w / 2, y, 0), _mat(Color(0.21, 0.26, 0.25), 0.45, 0.4), ch)
			_cube(Vector3(0.16, 0.025, 0.16), Vector3(w - 0.12, 1.02, 0), _mat(Color(0.7, 0.68, 0.6), 0.25, 1.0), ch)
	# voitures de police : elles arrivent en glissant depuis le bout de la rue
	for q in [["police", "police1", 1.35, -26.0], ["police", "police2", -1.9, 26.0]]: var w := _voiture(q[0]); w.visible = false; var p: Array = d.points[q[1]]; pol.append([w, Vector3(p[0], 0, d.get("deco", {}).get("zpol", 8.6)), q[2], q[3]])
	for q in [Color(1, 0.08, 0.04), Color(0.06, 0.2, 1)]: var l := OmniLight3D.new(); l.light_color = q; l.omni_range = 26; l.omni_attenuation = 0.8; l.position = Vector3(0, 2.4, 7); l.light_volumetric_fog_energy = 2.0; l.visible = false; add_child(l); gyros.append(l)
func _voiture(k: String) -> Node3D:   # recentrée, roues au sol
	var o: Node3D = decor.objet(k); var bb := AABB(); var un := true
	for m: MeshInstance3D in o.get_children(): var a := m.transform * m.mesh.get_aabb(); bb = a if un else bb.merge(a); un = false
	var w := Node3D.new(); o.position = -Vector3(bb.get_center().x, bb.position.y, bb.get_center().z); w.add_child(o); w.set_meta("t", bb.size); add_child(w); return w
func _coffre(k: int, t: Transform3D, i: int, par: Node = null) -> void:
	var o: Node3D = decor.objet("l_coffre%d" % k); o.transform = t; (par if par else self).add_child(o); var c := Node3D.new(); var D: Array = Casse.DIM[k]; c.position = Vector3(-D[0] / 2, 0, D[2] / 2 + 0.05); o.add_child(c); c.add_child(decor.objet("l_coffre%d_porte" % k)); portesC.append([c, i])
func _facade(_m: Callable) -> void: pass
func voiture_de(o: Dictionary) -> String: return ["berline", "pickup", "coupe"][int(o.niv.garage)]

func brancher(b: Braquage) -> void:
	super.brancher(b); ver = -1
	if not b is Casse: return
	if auto_: auto_.queue_free(); auto_ = null
	if b.opt.sor != "pied":
		auto_ = _voiture(voiture_de(b.opt)); var t: Vector3 = auto_.get_meta("t"); var p: Array = b.sortie(); auto_.position = Vector3(p[0], 0, p[2] - 1.75); auto_.rotation.y = 0.0 if t.x > t.z else PI / 2
		if b.opt.sor == "chauffeur": for s_ in [-0.6, 0.6]: var l := SpotLight3D.new(); l.light_color = Color(1, 0.9, 0.7); l.light_energy = 5; l.spot_range = 12; l.spot_angle = 28; l.position = Vector3(p[0] + 2.2, 0.7, p[2] - 1.75 + s_); l.rotation = Vector3(-0.08, -PI / 2, 0); l.light_volumetric_fog_energy = 2.0; auto_.get_parent().add_child(l); planche.append(l)
func _evt(n: String, d: Variant) -> void:
	super._evt(n, d)
	match n:
		"boom":
			secousse = 1.6; eclair.position = Vector3(d.x, d.y + 0.8, d.z); eclair.light_energy = 60.0
			for i in 60: bouffee(Vector3(d.x, d.y + 0.6, d.z), 1, 2.4, 0.9, 0.5)
			for i in 50: feu.add(Vector3(d.x, d.y + 0.7, d.z), Vector3(randf_range(-4, 4), randf_range(0.5, 5), randf_range(-4, 4)), randf_range(0.4, 0.9), randf_range(0.02, 0.05), Color(4, 2.2, 0.8, 0.9), 8)
		"verre_l":
			var v: Dictionary = Carte.d.vitrines[int(d)]; secousse = 0.5
			for i in 40: feu.add(Vector3(v.x + randf_range(-0.5, 0.5), v.y + 0.25, v.z + randf_range(-0.8, 0.8)), Vector3(randf_range(-1.6, 1.6), randf_range(0.6, 2.6), randf_range(-1.6, 1.6)), randf_range(0.4, 0.9), randf_range(0.01, 0.03), Color(1.1, 1.5, 1.7, 0.8), 8)

func _toile(q: Dictionary) -> Node3D:   # tableau volable : la toile dans son cadre doré
	var g := Node3D.new(); g.transform = T(q.x, q.y, q.z, q.r); add_child(g); var m := StandardMaterial3D.new(); m.albedo_texture = load("res://assets/tex/tableaux.webp"); var i := int(q.i); m.uv1_scale = Vector3(0.242, 0.492, 1); m.uv1_offset = Vector3(i % 4 / 4.0 + 0.004, i / 4 / 2.0 + 0.004, 0); m.roughness = 0.5; var p := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(1.0, 1.6); qm.material = m; p.mesh = qm; p.position.z = 0.03; p.layers = 2; g.add_child(p); var c := _mat(Color(0.72, 0.52, 0.22), 0.3, 1.0)
	for a in [-1, 1]: _cube(Vector3(1.18, 0.09, 0.07), Vector3(0, a * 0.845, 0.03), c, g); _cube(Vector3(0.09, 1.78, 0.07), Vector3(a * 0.545, 0, 0.03), c, g)
	return g
func _butin(dt: float) -> void:
	if S.get("lieu", "") == "planque": _planque(dt); return
	if not s is Casse: return
	if ver != S.ver:
		ver = S.ver; var n := {}
		for q in S.but: if q.k != "toile": n[q.k] = n.get(q.k, 0) + 1
		for k in n: if not Bu.has(k) or Bu[k][0][0].instance_count < n[k]: if not decor.objets.has(nom(k)): decor._modeles([nom(k)])
		for k in n: if not Bu.has(k) or Bu[k][0][0].instance_count < n[k]: if Bu.has(k): nombre(Bu[k], 0)
		for k in n: if not Bu.has(k) or Bu[k][0][0].instance_count < n[k]: Bu[k] = serie(nom(k), n[k] + (12 if S.surs.size() else 0))
		var j := {}
		for i in S.but.size():
			var q: Dictionary = S.but[i]
			if q.k == "toile": if not ouv2.has(i): ouv2[i] = _toile(q)
			if q.k == "toile": ouv2[i].visible = not q.p; continue
			if q.p: continue
			met(Bu[q.k], j.get(q.k, 0), T(q.x, q.y, q.z, q.r + PI if q.s < 0 and q.vit < 0 and q.k != "terminal" and Carte.lieu == "epicerie" else q.r)); j[q.k] = j.get(q.k, 0) + 1
		for k in Bu: nombre(Bu[k], j.get(k, 0))
		if lots: for i in lotd.size(): lots.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ZERO), Vector3.ZERO) if S.lots[lotd[i][0]] else lotd[i][1])
		for i in verres.size(): verres[i][0].visible = S.vit[i] == 0; verres[i][1].visible = S.vit[i] == 1
	for q in portesC: var c: Node3D = q[0]; c.rotation.y = move_toward(c.rotation.y, -1.95 if S.surs[q[1]].s == 2 else 0.0, dt * 2.0)
	for t in tiroirs: t.position.z = move_toward(t.position.z, 0.24 if S.caisse else 0.0, dt * 1.4)
	for k in gates: gates[k].rotation.y = move_toward(gates[k].rotation.y, 0.0 if S.portes[k] else (1.6 if k == "arriere" else -1.6), dt * 2.4)
	for i in ledc.size(): ledc[i].visible = S.cams[i] == 1 and (S.camT <= 0 or fmod(temps, 0.7) < 0.35); (ledc[i].mesh as SphereMesh).material.emission = Color(1, 0.1, 0.05) if S.camT <= 0 else Color(0.15, 0.6, 1)
func _rue(dt: float, _c: Vector3) -> void:
	for i in pol.size():
		var q: Array = pol[i]; var w: Node3D = q[0]; if S.siege and not w.visible: w.visible = true; w.position = q[1] + Vector3(q[3], 0, 0); w.rotation.y = q[2]
		if w.visible: w.position = w.position.lerp(q[1], 1 - exp(-dt * 1.7))
	for i in gyros.size(): var l: OmniLight3D = gyros[i]; l.visible = S.siege; l.position = Vector3((-9 if i == 0 else 8), 2.4, 8); l.light_energy = maxf(0, sin(temps * 6 + i * PI)) * 6.0

# le râtelier : une place par arme, dans l'ordre de Campagne.ARSENAL
const RATEL := [[9.25, 1.12], [9.65, 1.12], [10.2, 1.12], [10.95, 1.14], [9.25, 1.46], [11.7, 1.14], [10.0, 1.52], [11.1, 1.50], [10.0, 1.90], [11.35, 1.92]]
# ───── la planque : tout ce qu'on voit dépend des améliorations
func amenager() -> void:
	var sig := str(Campagne.C.niv) + str(Campagne.C.armes) + str(Campagne.C.masques); if sig == _niv: return
	_niv = sig; for c in amen.get_children(): c.queue_free()
	portesC.clear(); var N: Dictionary = Campagne.C.niv; var A := amen
	for q in Carte.d.surs:
		if q.k == "argent":
			var k: int = [1, 1, 2, 2, 3, 3, 3][int(N.coffre)]
			_coffre(k, T(q.x, q.y + (0.55 if k == 1 else 0.0), q.z, q.r), 0, A)
			if k == 1: _cube(Vector3(0.7, 0.55, 0.6), Vector3(q.x, q.y + 0.275, q.z), _mat(Color(0.23, 0.15, 0.10), 0.6), A)
		else: var k: int = [1, 2, 2, 3, 3][int(N.ecrins)]; pose("l_ecrins%d" % k, q.x, q.y, q.z, q.r, A); var l := OmniLight3D.new(); l.light_color = Color(1, 0.88, 0.7); l.light_energy = 1.4; l.omni_range = 1.8; l.position = Vector3(q.x, q.y + [0.7, 1.28, 1.88][k - 1], q.z - 0.35); l.light_cull_mask = 2; A.add_child(l)
	# Pixel : de plus en plus d'écrans et de baies
	var ec := func(x: float, y: float, z: float, r: float, w: float, i: int): var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_texture = load("res://assets/tex/ecrans_pixel.webp"); m.albedo_color = Color(1.5, 1.5, 1.6); m.uv1_scale = Vector3(0.5, 0.5, 1); m.uv1_offset = Vector3(0.5 * (i % 2), 0.5 * (i / 2 % 2), 0); var g := Node3D.new(); g.transform = T(x, y, z, r); A.add_child(g); var h := w * 0.5625; _cube(Vector3(w + 0.03, h + 0.03, 0.03), Vector3(0, 0, -0.018), _mat(Color(0.03, 0.03, 0.035), 0.4), g); var p := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(w, h); qm.material = m; p.mesh = qm; p.layers = 2; g.add_child(p); return g
	var nc := int(N.cameras); var pied := _mat(Color(0.05, 0.05, 0.06), 0.4)
	for i in 1 + mini(3, nc): var z: float = -2.75 + [0.0, -0.78, 0.78, -1.5][i]; ec.call(-8.62, 1.12, z, PI / 2 + [0.0, -0.16, 0.16, -0.3][i], 0.68, i); _cube(Vector3(0.05, 0.2, 0.05), Vector3(-8.66, 0.86, z), pied, A); _cube(Vector3(0.2, 0.015, 0.28), Vector3(-8.64, 0.78, z), pied, A)
	if nc >= 3: for i in (3 if nc < 5 else 6): ec.call(-8.93, 1.80 + 0.62 * (i / 3), -4.15 + (i % 3) * 1.12, PI / 2, 1.02, i + 1)
	pose("pc" if false else "portable", -8.35, 0.77, -2.75, PI / 2, A)
	for i in mini(3, int(N.decodeur)): var b := pose("baie", -8.45 + i * 0.75, 0, -5.62 + 0.0, 0, A); b.position.y = 1.0; b.scale = Vector3.ONE * 0.9
	for i in mini(4, int(N.antenne)): var o := pose("radio", -7.7 + i * 0.32, 0.77, -4.95, 0.2 - i * 0.1, A); o.scale = Vector3.ONE * 0.8
	if N.antenne: _cube(Vector3(0.012, 0.9, 0.012), Vector3(-7.75, 1.4, -5.0), _mat(Color(0.6, 0.6, 0.62), 0.3, 1), A)
	# arsenal au mur
	var i := 0
	for a in Campagne.ARSENAL:
		if not a in Campagne.C.armes: i += 1; continue
		var o: Node3D = decor.objet("arme_" + a); o.transform = Transform3D(Basis(Vector3.UP, PI / 2), Vector3(RATEL[i][0], RATEL[i][1], -5.86)); A.add_child(o); i += 1
	if N.gilet: for z in int(N.gilet): _gilet(Vector3(9.3 + z * 0.5, 2.58, -5.84), _mat([Color(0.10, 0.13, 0.2), Color(0.16, 0.18, 0.12), Color(0.09, 0.10, 0.11), Color(0.045, 0.045, 0.05)][z], 0.9), A)
	# la penderie : tous les masques de l'équipe, exposés devant le vieux rideau
	var bois := _mat(Color(0.17, 0.10, 0.06), 0.5); var nm := 0
	for y: float in [1.18, 1.62]: _cube(Vector3(3.3, 0.035, 0.24), Vector3(-3.75, y, 5.66), bois, A)
	for x: float in [-5.36, -2.14]: _cube(Vector3(0.05, 1.66, 0.24), Vector3(x, 0.83, 5.66), bois, A)
	for f in Tenues.MASQUES: if f in Campagne.C.masques: for z in 2: var o: Node3D = decor.objet(Tenues.MASQUES[f].m[z].trim_prefix("+")); o.transform = T(-5.12 + 0.34 * (nm % 9), 1.34 + 0.44 * (nm / 9), 5.63, PI); A.add_child(o); nm += 1
	# établi : perceuses et sacs
	pose("perceuse", 11.9, 0, 0.75, -PI / 2, A); if N.outils >= 3: pose("caisse", 11.9, 0, -3.2, 0.3, A)
	if N.perceuses >= 1: pose("perceuse", 11.9, 0, 1.7, -PI / 2 + 0.2, A)
	for z in 1 + int(N.sac): pose("sac", 12.55 - (z % 2) * 0.1, 0.02 + (z / 3) * 0.3, 0.5 + (z % 3) * 0.5 - 3.8, PI / 2 + z * 0.3, A)
	# la voiture
	var w := _voiture(["berline", "pickup", "coupe"][int(N.garage)]); w.reparent(A); var t: Vector3 = w.get_meta("t"); w.position = Vector3(9.6, 0, -1.3 if t.x > t.z else -1.0); w.rotation.y = PI / 2 if t.x > t.z else 0.0
	Bu.clear(); ver = -1
## un gilet pare-balles accroché au mur : plastron, bretelles, poches, sangles
func _gilet(p: Vector3, m: Material, A: Node3D) -> void:
	var noir := _mat(Color(0.03, 0.03, 0.03), 0.8)
	_cube(Vector3(0.30, 0.30, 0.09), p + Vector3(0, -0.04, 0), m, A); _cube(Vector3(0.23, 0.12, 0.08), p + Vector3(0, 0.16, 0), m, A); _cube(Vector3(0.36, 0.14, 0.07), p + Vector3(0, -0.12, -0.01), m, A)
	for x: float in [-0.085, 0.085]: var b := _cube(Vector3(0.055, 0.20, 0.03), p + Vector3(x, 0.27, -0.01), m, A); b.rotation.z = -x * 1.2; _cube(Vector3(0.04, 0.03, 0.035), p + Vector3(x, 0.215, 0.02), noir, A)
	for x: float in [-0.10, 0.0, 0.10]: _cube(Vector3(0.085, 0.13, 0.035), p + Vector3(x, -0.10, 0.06), m, A); _cube(Vector3(0.05, 0.02, 0.04), p + Vector3(x, -0.045, 0.062), noir, A)
	for y: float in [0.04, 0.09]: _cube(Vector3(0.28, 0.012, 0.012), p + Vector3(0, y, 0.048), noir, A)
var _sig2 := ""
func _planque(dt: float) -> void:
	amenager(); var C: Dictionary = Campagne.C; var ou: Array = S.get("ouvert", [])
	for q in portesC: q[0].rotation.y = lerpf(q[0].rotation.y, -2.0 if "argent" in ou else -0.95, 1 - exp(-dt * 4))
	var sg := "%s%s%d%s%s" % [_niv, C.stock, int(C.argent), C.equipe, str(C.plan) + C.cible]; if sg == _sig2: return
	_sig2 = sg
	for c in planche: if is_instance_valid(c): c.queue_free()
	planche.clear()
	# billets et lingots dans le coffre, selon ce qu'il contient
	var a: Dictionary = Carte.d.surs[0]; var k: int = [1, 1, 2, 2, 3, 3, 3][int(C.niv.coffre)]; var y0: float = a.y + (0.55 if k == 1 else 0.0); var D_: Array = Casse.DIM[k]; var Ta: Array = Casse.TAB[k]; var cols := int((D_[0] - 0.15) / 0.162); var rgs := mini(4, int((D_[2] - 0.16) / 0.074)); var hx := 3 if k == 1 else 6; var tot := Ta.size() * cols * rgs * hx
	if Li.is_empty(): Li = serie("liasse", 760)
	var nb := clampi(ceili(C.argent / Campagne.val("coffre") * tot), 1 if C.argent > 0 else 0, mini(tot, 760))
	for i in nb:   # étage par étage, couche par couche, en commençant par le bord qu'on voit
		var j := i % (cols * rgs * hx); var et := i / (cols * rgs * hx); var c := j / rgs % cols
		met(Li, i, T(a.x + (c + 0.5 - cols / 2.0) * 0.162, y0 + Ta[et] + 0.012 + (j / (cols * rgs)) * 0.0232, a.z + D_[2] / 2 - 0.13 - (j % rgs) * 0.074, sin(i * 12.9) * 0.05))
	nombre(Li, nb)
	# les bijoux sur leurs plateaux
	var b: Dictionary = Carte.d.surs[1]; var e: int = [1, 2, 2, 3, 3][int(C.niv.ecrins)]; var W: float = [0.52, 0.80, 1.18][e - 1]; var rg: int = [1, 3, 5][e - 1]; var pr := int(W / 0.105); var L2 := []
	for f in C.stock: if Campagne.bijou(f) and f != "lingot": for z in mini(int(C.stock[f]), 24): L2.append(f)
	for i in mini(L2.size(), pr * rg * 2):
		var r := i / (pr * 2); var c := i % pr; var pf := i / pr % 2; var o := pose("l_" + L2[i], b.x + ((c + 0.5) / pr - 0.5) * W, b.y + 0.42 + r * 0.30 + 0.05 + 0.012 * pf, b.z - 0.10 + pf * 0.16, PI, amen); planche.append(o)
	for i in mini(12, int(C.stock.get("lingot", 0))): planche.append(pose("lingot", b.x - 0.28 + (i % 3) * 0.28, b.y + 0.02 + (i / 3) * 0.07, b.z - 0.45, PI / 2, amen))
	for i in mini(10, ceili(Campagne.marchandises() / 5.0)): planche.append(pose("caisse", 6.2 + (i % 2) * 0.72, 0.0 + (i / 4) * 0.5, 2.0 + (i / 2 % 2) * 0.7, 0.2 * (i % 3), amen))
	_tableaux(C)
func _papier(x: float, y: float, w: float, h: float, titre: String, txt: String, c: Color, rot := 0.0) -> void:
	var g := Node3D.new(); g.position = Vector3(x, y, -5.915); g.rotation.z = rot; amen.add_child(g); planche.append(g); var m := _mat(c, 0.9); m.emission_enabled = true; m.emission = c; m.emission_energy_multiplier = 0.10; _cube(Vector3(w, h, 0.004), Vector3.ZERO, m, g); _cube(Vector3(0.022, 0.022, 0.022), Vector3(0, h / 2 - 0.03, 0.01), _mat(Color(0.75, 0.08, 0.06), 0.3), g)
	for q in [[titre, h * 0.12, 54, Hud.T2], [txt, -h * 0.2, 36, Hud.T3]]: var l := Label3D.new(); l.text = q[0]; l.font = q[3]; l.font_size = q[2]; l.pixel_size = 0.0011; l.modulate = Color(0.08, 0.08, 0.13); l.outline_size = 0; l.width = w / 0.0011 * 0.92; l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.position = Vector3(0, q[1], 0.006); l.shaded = true; l.layers = 2; l.alpha_cut = Label3D.ALPHA_CUT_DISCARD; g.add_child(l)
func _tableaux(C: Dictionary) -> void:
	var p: Dictionary = C.plan[Campagne.genre()]; var Q: Dictionary = Campagne.PLAN[Campagne.genre()]; var i := 0
	for k in ["arr", "man", "sor"]: _papier(-1.7 - 0.62 + i * 0.62, 1.30, 0.52, 0.26, Q[k][p[k]][0], ["On arrive", "On procède", "On repart"][i], [Color(0.93, 0.88, 0.72), Color(0.78, 0.86, 0.92), Color(0.93, 0.78, 0.74)][i], [0.03, -0.02, 0.025][i]); i += 1
	i = 0
	for m in ["perceur", "conducteur", "tireur"]:
		var id: String = C.equipe[m]; _papier(2.75 - 0.68 + i * 0.68, 1.98, 0.52, 0.42, Campagne.GENS[id].n if id else "?", "%d %% du butin" % Campagne.GENS[id].part if id else "Personne", Color(0.93, 0.90, 0.82) if id else Color(0.55, 0.50, 0.42), [0.02, -0.03, 0.02][i]); i += 1
	var gu: String = C.equipe.get("guetteur", ""); _papier(2.75 - 0.68, 1.60, 0.44, 0.28, Campagne.GENS[gu].n if gu else "?", "Guetteur" if gu else "Pas de guetteur", Color(0.80, 0.88, 0.80) if gu else Color(0.55, 0.50, 0.42), -0.04)
