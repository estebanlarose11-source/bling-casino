class_name Monde extends Node3D
## Affiche l'état du braquage : personnages, perceuses, coffres, sacs, police, effets.
const CIV := ["Business_Male_01", "Business_Female_01", "Male_Adult_02", "Female_Adult_02", "Business_Male_05", "Business_Female_03", "Male_Adult_08", "Female_Adult_05", "Business_Male_07", "Female_Adult_15", "Male_Adult_14", "Medical_Male_02", "Business_Female_01", "Security_Male_01", "Security_Female_01"]
const DW := {"s": 1.16, "r": 1.84, "o": 1.44}
const DD := {"s": 0.5, "r": 0.5, "o": 0.575}
var decor: Node3D
var s: Braquage
var S: Dictionary
var P := {}
var foule := 0
var temps := 0.0
var lum := 1.0
var lum_max := 1.0
var expo := 1.0
var ouv := PackedFloat32Array()
var portes := {}
var piles: Array
var lingots: Array
var quai_b: Array
var quai_o: Array
var libres: Array
var ombres: MultiMeshInstance3D
var pivot: Node3D
var volet: Node3D
var mur_tunnel: Node3D
var ecm: Node3D
var rails: Node3D
var rideau: Node3D
var fourgons: Array = []
var barr := {}
var perc: Array = []
var chariots := {}
var rue: Node3D
var helico: Node3D
var gyros: Array = []
var eclair: OmniLight3D
var etinc: OmniLight3D
var feu: Pool
var fumee: Pool
var traits_: Array = []
var it := 0
var impacts: MultiMesh
var ii := 0
var tc := 0.0
var secousse := 0.0

class Pool:
	var mm := MultiMesh.new(); var n: int; var L: Array = []; var i := 0; var noeud := MultiMeshInstance3D.new()
	func _init(nb: int, additif: bool) -> void:
		n = nb; mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; var q := QuadMesh.new(); q.size = Vector2.ONE; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.vertex_color_use_as_albedo = true; m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; m.billboard_keep_scale = true; m.albedo_texture = Monde.point(); m.proximity_fade_enabled = not additif; m.proximity_fade_distance = 0.4
		if additif: m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		q.material = m; mm.mesh = q; mm.instance_count = n; mm.visible_instance_count = 0; noeud.multimesh = mm; noeud.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; noeud.custom_aabb = AABB(Vector3(-100, -20, -100), Vector3(200, 60, 200)); noeud.layers = 2
	func add(p: Vector3, v: Vector3, vie: float, t: float, c: Color, g := 0.0, gr := 0.0) -> void:
		if L.size() < n: L.append([p, v, vie, vie, t, c, g, gr])
		else: i = (i + 1) % n; L[i] = [p, v, vie, vie, t, c, g, gr]
	func pas(dt: float) -> void:
		var k := 0
		for j in range(L.size() - 1, -1, -1):
			var e: Array = L[j]; e[2] -= dt
			if e[2] <= 0: L[j] = L[-1]; L.pop_back()
		for e in L:
			e[1].y -= e[6] * dt; e[0] += e[1] * dt; var u: float = e[2] / e[3]; var c: Color = e[5]; c.a *= u; mm.set_instance_transform(k, Transform3D(Basis.from_scale(Vector3.ONE * (e[4] + e[7] * (1 - u))), e[0])); mm.set_instance_color(k, c); k += 1
		mm.visible_instance_count = k

static var _pt: Texture2D
static func point() -> Texture2D:
	if not _pt: var g := Gradient.new(); g.set_color(0, Color.WHITE); g.set_color(1, Color(1, 1, 1, 0)); g.add_point(0.3, Color(1, 1, 1, 0.6)); var t := GradientTexture2D.new(); t.gradient = g; t.fill = GradientTexture2D.FILL_RADIAL; t.fill_from = Vector2(0.5, 0.5); t.fill_to = Vector2(1, 0.5); _pt = t
	return _pt

func serie(n: String, nb: int) -> Array:
	var r := []
	for q in decor.objets[n]:
		var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.mesh = q[0]; m.instance_count = nb; m.visible_instance_count = 0; var i := MultiMeshInstance3D.new(); i.multimesh = m; i.layers = 2; add_child(i); r.append([m, q[1]])
	return r
static func met(a: Array, i: int, t: Transform3D) -> void: for q in a: q[0].set_instance_transform(i, t * q[1])
static func nombre(a: Array, n: int) -> void: for q in a: q[0].visible_instance_count = n
static func T(x: float, y: float, z: float, r := 0.0, e := 1.0) -> Transform3D: return Transform3D(Basis(Vector3.UP, r).scaled(Vector3.ONE * e), Vector3(x, y, z))
func pose(n: String, x: float, y: float, z: float, r := 0.0, p: Node = null) -> Node3D:
	var o: Node3D = decor.objet(n); o.transform = T(x, y, z, r); (p if p else self).add_child(o); return o

func _init(d: Node3D) -> void: decor = d
func _ready() -> void:
	eclair = OmniLight3D.new(); eclair.light_color = Color(1, 0.78, 0.5); eclair.omni_range = 14; eclair.light_energy = 0; add_child(eclair)
	etinc = OmniLight3D.new(); etinc.light_color = Color(1, 0.62, 0.3); etinc.omni_range = 9; etinc.light_energy = 0; add_child(etinc)
	feu = Pool.new(500, true); add_child(feu.noeud); fumee = Pool.new(160, false); add_child(fumee.noeud)
	var tm := StandardMaterial3D.new(); tm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; tm.albedo_color = Color(6, 4, 1.8, 0.8); tm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; tm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	for i in 24: var m := MeshInstance3D.new(); var q := BoxMesh.new(); q.size = Vector3(0.012, 0.012, 1); q.material = tm; m.mesh = q; m.visible = false; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(m); traits_.append([m, 0.0])
	ombres = _plaques(110, Vector2(1.15, 1.15), Color(0, 0, 0, 0.8), true); impacts = _plaques(120, Vector2(0.075, 0.075), Color(0.03, 0.028, 0.025, 0.95), false).multimesh
	_batir()
func _batir() -> void:
	ouv.resize(60)
	for k in ["s", "r", "o"]: portes[k] = serie("porte_" + k, 60)
	piles = serie("pile", 88); lingots = serie("lingot", 64); quai_b = serie("sac", 90); quai_o = serie("sac_or", 20); libres = serie("sac", 40)
	pivot = Node3D.new(); pivot.position = Vector3(-3.8, -3.28, 3.25); add_child(pivot); pose("porte_ronde", 0, 0, 1.75, PI / 2, pivot)
	volet = pose("volet", 12, -5, -22)
	mur_tunnel = Node3D.new(); mur_tunnel.position = Vector3(8, -3.3, 10); add_child(mur_tunnel); var b := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(4, 3.4, 0.4); var mt := StandardMaterial3D.new(); mt.albedo_texture = load("res://assets/tex/brique.webp"); mt.normal_enabled = true; mt.normal_texture = load("res://assets/tex/brique_n.webp"); mt.uv1_triplanar = true; mt.uv1_scale = Vector3.ONE * 0.5; mt.roughness = 0.95; bm.material = mt; b.mesh = bm; b.layers = 2; mur_tunnel.add_child(b)
	for v in Carte.d.vans: fourgons.append(pose("fourgon", v.x if v is Dictionary else v[0], -5, v.z if v is Dictionary else v[1], PI))
	pose("radio", 0.9, 1.12, -0.1, 0.4); pose("groupe", 1, -5, -19); ecm = pose("ecm", -21.9, 1, -17.2)
	rails = Node3D.new(); add_child(rails)
	for x in [5.6, 6.4]: var m := MeshInstance3D.new(); var q := BoxMesh.new(); q.size = Vector3(0.06, 0.05, 9); var a := StandardMaterial3D.new(); a.albedo_color = Color(0.6, 0.63, 0.66); a.metallic = 1; a.roughness = 0.4; q.material = a; m.mesh = q; m.position = Vector3(x, -4.97, -1); m.layers = 2; rails.add_child(m)
	# grand rideau des vitrines
	rideau = MeshInstance3D.new(); var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var N := 900; var H := 9
	for i in N + 1:
		for y in H + 1:
			var u := float(i) / N; var v := float(y) / H; var a := u * 300 + sin(u * 41) * 1.6 + sin(v * 3 + u * 60) * 0.25; var k := 0.075 + 0.045 * (1 - v)
			st.set_uv(Vector2(u, v)); st.set_normal(Vector3(cos(a) * k * 300 / 26.0, 0, -1).normalized()); st.add_vertex(Vector3(-13 + 26 * u, 5.7 * v, 17.85 + k * sin(a)))
	for i in N:
		for y in H: var q := i * (H + 1) + y; for z in [q, q + 1, q + H + 1, q + H + 1, q + 1, q + H + 2]: st.add_index(z)
	rideau.mesh = st.commit(); var rm := StandardMaterial3D.new(); rm.albedo_color = Color(0.40, 0.035, 0.05); rm.roughness = 0.78; rm.metallic_specular = 0.25; rm.rim_enabled = true; rm.rim = 0.55; rm.rim_tint = 0.9; rm.cull_mode = BaseMaterial3D.CULL_DISABLED; rideau.material_override = rm; rideau.layers = 2; rideau.visible = false; add_child(rideau)
	# la rue : police, ambulance, barrières, hélicoptère
	rue = Node3D.new(); add_child(rue); rue.visible = false
	for q in [["police", -7, 33, 0.5], ["police", 5, 32, -0.6], ["police", 14, 36, 2.6], ["suv", -16, 35, 1.2], ["ambulance", -24, 43, 0.2], ["police", 0, 47, 1.7]]:
		var o: Node3D = decor.objet(q[0]); var bb := AABB(); var un := true
		for m: MeshInstance3D in o.get_children(): var a := m.transform * m.mesh.get_aabb(); bb = a if un else bb.merge(a); un = false
		var w := Node3D.new(); o.position = -Vector3(bb.get_center().x, bb.position.y, bb.get_center().z); w.add_child(o); w.transform = T(q[1], 0, q[2], q[3]); rue.add_child(w)
	for i in range(-4, 5): pose("barriere", i * 2.6, 0, 28.5, 0, rue)
	helico = Node3D.new(); helico.transform = T(19, 9.5, 27, -1.2); add_child(helico); pose("helico", 0, 0, 0, 0, helico); pose("rotor", 0, 1.5, 0, 0, helico).name = "Rotor"; helico.visible = false
	for q in [[Color(1, 0.08, 0.04), -8.0], [Color(0.06, 0.2, 1), 8.0]]: var l := OmniLight3D.new(); l.light_color = q[0]; l.omni_range = 42; l.omni_attenuation = 0.9; l.position = Vector3(q[1], 3, 24); l.light_volumetric_fog_energy = 2.5; l.visible = false; add_child(l); gyros.append(l)
	# statue de bronze de la fontaine
	var st2 := Perso.new("Business_Female_02"); add_child(st2); st2.equiper(decor); st2.transform = T(0, 1.42, 9, 0, 1.12); st2.jouer("gestic_talk_angry_01"); st2.ap.seek(2.2, true); st2.bras("R", Vector3(-0.30, 2.05, 0.12), Vector3(-1, 0, -0.2)); st2.bras("L", Vector3(0.16, 1.05, 0.30), Vector3(1, -0.6, -0.3)); var br := StandardMaterial3D.new(); br.albedo_color = Color(0.55, 0.36, 0.16); br.metallic = 1; br.roughness = 0.34
	for m: MeshInstance3D in st2.find_children("*", "MeshInstance3D", true, false): m.material_override = br

func _plaques(n: int, t: Vector2, c: Color, sol: bool) -> MultiMeshInstance3D:
	var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; var p := QuadMesh.new(); p.size = t
	if sol: p.orientation = 1 as PlaneMesh.Orientation
	var a := StandardMaterial3D.new(); a.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; a.albedo_color = c; a.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; a.albedo_texture = point(); a.render_priority = -1; p.material = a; m.mesh = p; m.instance_count = n; m.visible_instance_count = 0; var i := MultiMeshInstance3D.new(); i.multimesh = m; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; i.custom_aabb = AABB(Vector3(-60, -10, -60), Vector3(120, 30, 130)); add_child(i); return i

func brancher(b: Braquage) -> void:
	s = b; S = b.S
	for k in P: P[k].queue_free()
	P.clear(); b.evt.connect(_evt)
	for k in barr: barr[k].queue_free()
	barr.clear()

func renouer() -> void:   # refaire les personnages
	for k in P: P[k].queue_free()
	P.clear()
func _evt(n: String, d: Variant) -> void:
	match n:
		"tir": tir(d)
		"porte": secousse = 1.0; for i in 24: bouffee(Vector3(-4, -3.3, 5), 1, 1.6, 0.5, 0.35)

func habille(i: int, femme: bool, k: String, v := 0) -> Perso:   # quelqu'un de l'équipe, dans la tenue du jour
	var h := Tenues.habit(S.opt.get("look", Tenues.defaut()), i, femme); var p := perso(h[0], k, h[2], v); Tenues.teindre(p, h[0], h[1]); return p
func perso(mod: String, k := "", m := "", v := 0) -> Perso:
	var p := Perso.new(mod); p.femme = "Female" in mod; p.variante = v % 3; add_child(p); p.equiper(decor, k, m); return p

func pas(dt: float, cam: Camera3D, moi: Dictionary) -> void:
	temps += dt; var c := cam.global_position; var av := -cam.global_basis.z; var base := 0 if c.y < -1.6 else (2 if c.y > 3.9 else 1); var nb := [0]; var vus := {}; var loin: float = Reglages.q().loin
	var montre := func(k: String, e: Dictionary, cree: Callable) -> Perso:
		vus[k] = 1; var dx: float = e.x - c.x; var dz: float = e.z - c.z; var d := Vector2(dx, dz).length(); var n := 0 if e.y < -1.6 else (2 if e.y > 3.9 else 1)
		var vis: bool = (n == base or (d < 26 and absf(e.y - c.y) < 7 and (absf(e.x) > 13 or n + base == 3))) and (d < 3 or dx * av.x + dz * av.z > -0.5) and not (n == base and n == 0 and d > 20 and (e.x < -4) != (c.x < -4))
		if not P.has(k):
			if not vis: return null
			P[k] = cree.call()
		var p: Perso = P[k]; p.visible = vis
		if vis:
			p.pas_t += dt; p.fige = maxi(p.fige, 0); var h := hash(k)
			if d < 14 or (Engine.get_process_frames() + h) % (2 if d < 28 else 3) == 0: p.vivre(e, p.pas_t, d > loin); p.pas_t = 0
			if nb[0] < 110: ombres.multimesh.set_instance_transform(nb[0], T(e.x, e.y + 0.014, e.z, 0, 1.5 if e.an == "lie" else 1.0)); nb[0] += 1
		return p
	var i := -1
	for q in S.crew:
		i += 1
		if q.st in ["capture", "distance"]: if P.has(q.id): P[q.id].visible = false
		if q.st in ["capture", "distance"]: continue
		q.masque = S.masque; var e: Dictionary = q
		if not (S.masque and q.st == "ok"): e = q.duplicate(); e.arme = ""
		var n := i; var o: Perso = montre.call(q.id, e, func(): return perso(q.mod2, q.arme, "", n) if Carte.lieu == "planque" else habille(n, q.mod == "f", q.arme, n))
		if q.cart != null and not chariots.has(q.id):
			var k: Node3D = decor.objet("chariot"); add_child(k); var sacs := []
			for z in 6: sacs.append(pose("sac", 0.18 if z % 2 else -0.18, 0.3 + (z >> 1) * 0.22, 0.1 if z % 2 else -0.1, 0, k))
			k.set_meta("sacs", sacs); chariots[q.id] = k
		if chariots.has(q.id):
			var k: Node3D = chariots[q.id]; k.visible = q.cart != null and o != null and o.visible
			if k.visible: var y := o.rotation.y; k.transform = T(q.x + sin(y) * 1.1, q.y, q.z + cos(y) * 1.1, y); for z in 6: k.get_meta("sacs")[z].visible = z < q.cart.s.size()
	for o in S.ot:
		var k := "o%d" % o.id
		if o.st == "parti":
			if P.has(k): P[k].queue_free(); P.erase(k)
			continue
		o.arme = "xd" if o.t == "v" and o.st == "arme" else ""
		montre.call(k, o, func(): return perso(o.mod2 if o.get("mod2", "") else CIV[{"medecin": 11, "directeur": 0, "fille": 9}.get(o.key, o.mod)], "xd" if o.t == "v" else "", "", o.id))
	for q in S.pol:
		q.arme = "" if q.st == "hors" else q.get("k", "m4a1"); var p: Perso = montre.call("p%d" % q.id, q, func(): return perso("Police_Female_01" if q.t == "lourd" else ("Police_Male_02" if q.id % 3 else "Police_Male_07"), q.get("k", "m4a1"), "", q.id))
		if p and q.t == "lourd":
			if not p.bouclier: p.bouclier = pose("bouclier", 0.1, 0.62, 0.5, 0, p)
			p.bouclier.visible = q.st != "hors"
	_facade(montre)
	if not moi.is_empty(): var p: Perso = montre.call("moi", moi, func(): return habille(8, false, moi.k)); if p: p.visible = true; p.armer(decor, moi.k)
	for k in P.keys(): if not vus.has(k): if k[0] == "p" and k != "pixel": P[k].queue_free(); P.erase(k)
	elif k == "moi": P[k].visible = false
	ombres.multimesh.visible_instance_count = nb[0]
	for f in S.get("fum", []): if randf() < dt * 16: bouffee(Vector3(f.x + randf_range(-1, 1), f.y + randf_range(0.3, 1.5), f.z + randf_range(-1, 1)), 1, 2.6, 0.62, 0.34)
	_perceuses(dt, c); _butin(dt); _rue(dt, c)
	for q in traits_: if q[1] > 0: q[1] -= dt; q[0].visible = q[1] > 0
	eclair.light_energy *= exp(-dt * 34); feu.pas(dt); fumee.pas(dt); secousse = maxf(0, secousse - dt * 1.6)
	var zl: String = Carte.zone(c).l; var ex: float = {"hall": 0.86, "rue": 1.0, "coffre": 1.6, "tunnel": 1.3, "magasin": 0.92, "bijou": 0.95, "ruelle": 1.5, "reserve": 1.65, "planque": 1.35, "garage": 1.2}.get(zl, 1.3); decor.env.tonemap_exposure += (ex * expo - decor.env.tonemap_exposure) * minf(1, dt * 1.6)
	var L := lum_max if S.courant >= 1 else 0.32 * lum_max; lum += (L - lum) * minf(1, dt * 6); RenderingServer.global_shader_parameter_set("courant", lum * randf_range(0.9, 1.0) if S.courant < 1 else lum)

func _facade(montre: Callable) -> void:
	if S.siege: for q in [["v0", 1.2, 30.4, "Business_Female_02", "talk"], ["v1", -4, 31, "Police_Male_07", "aim"], ["v2", 8.5, 31, "Police_Male_02", "aim"], ["v3", -9.8, 34, "Police_Male_02", "aim"]]: montre.call(q[0], {"x": q[1], "y": 0.0, "z": q[2], "yaw": PI, "an": q[4], "arme": "m4a1" if q[4] == "aim" else "", "mv": 0.0}, func(): return perso(q[3], "m4a1" if q[4] == "aim" else ""))
func _perceuses(dt: float, c: Vector3) -> void:
	var pres := 1e9
	for i in S.drills.size():
		var d: Dictionary = S.drills[i]
		if i >= perc.size(): var g := pose("perceuse", 0, 0, 0); g.set_meta("f", pose("foret", 0, 0.92, 0.42, PI, g)); perc.append(g)
		var g: Node3D = perc[i]; var run: bool = d.st in ["run", "chaud"]; var r: float = d.r; g.visible = absf(d.y - c.y) < 6; var pr := s.avance(d) if run or d.st == "panne" else 0.0; var f: Node3D = g.get_meta("f"); f.position.z = 0.44 + pr * 0.10; var tr := T(d.x, d.y + (0.25 if d.port else 0.0), d.z, r)
		if d.st == "run":
			f.rotate_object_local(Vector3.BACK, dt * 40); tr.origin += Vector3(randf_range(-0.002, 0.002), randf_range(-0.002, 0.002), 0); var b := Vector3(d.x + sin(r) * 0.62, d.y + 0.92, d.z + cos(r) * 0.62); var e := b.distance_to(c)
			if e < 30 and g.visible:
				var n: float = {"force": 0.9, "normal": 0.5, "doux": 0.22}[d.mode] * Reglages.q().part
				for z in 3: if randf() < n * dt * 60: etincelles(b, 1, 2.2, -sin(r) * 1.3, -cos(r) * 1.3)
				if d.h > 70 and randf() < dt * 10: bouffee(b, 1, 0.35, 0.6, 0.25)
				if e < pres: pres = e; etinc.position = b - Vector3(sin(r), 0, cos(r)) * 0.25
		elif d.st == "chaud" or d.st == "panne": if g.visible and randf() < dt * 14: bouffee(Vector3(d.x, d.y + 1.0, d.z), 1, 0.4, 0.45, 0.4)
		g.transform = tr
	etinc.light_energy = randf_range(0.6, 1.5) if pres < 30 else 0.0

func _butin(dt: float) -> void:
	var n := {"s": 0, "r": 0, "o": 0}
	for i in 60:
		var f: Dictionary = Carte.coffres[i]; var o := 1.0 if S.cof[i].s == 2 else 0.0; ouv[i] = minf(1, ouv[i] + dt * 0.9) if o else 0.0; var a := (1 - pow(1 - ouv[i], 3)) * 1.95
		met(portes[f.k], n[f.k], T(f.x, f.y, f.z, f.r) * T(-DW[f.k] / 2, 0.17, DD[f.k] - 0.02) * T(0, 0, 0, -a)); n[f.k] += 1
	for k in n: nombre(portes[k], n[k])
	tc -= dt
	if tc <= 0:
		tc = 0.4; var p := 0; var g := 0
		for i in 60:
			var q: Dictionary = S.cof[i]; if q.s < 2: continue
			var f: Dictionary = Carte.coffres[i]; var b := T(f.x, f.y, f.z, f.r)
			for z in int(q.reste):
				if f.k == "o": for w in 4: if g < 64: met(lingots, g, b * T(-0.36 + w * 0.24, 0.52 + (z >> 1) * 0.65, 0.18 - (z % 2) * 0.16, 0.1, 1.1)); g += 1
				if f.k != "o" and p < 88: met(piles, p, b * T(0.42 if z else (0.0 if f.k == "s" else -0.42), 0.83, 0.05, 0, 1.05)); p += 1
		nombre(piles, p); nombre(lingots, g); var a := 0; var o := 0; var j := 0
		for q in S.quai + (S.ch if S.exit == "fourgons" else []):
			var m := T(9.4 + (j % 8) * 0.72, -5 + (j / 24) * 0.30, -12.9 + ((j % 24) / 8) * 0.55, ((j * 7) % 5 - 2) * 0.12); j += 1
			if q >= 1.9 and o < 20: met(quai_o, o, m); o += 1
			elif a < 90: met(quai_b, a, m); a += 1
		nombre(quai_b, a); nombre(quai_o, o); var l := 0
		for q in S.sacs: if l < 40: met(libres, l, T(q.x, q.y, q.z, q.id)); l += 1
		nombre(libres, l)
		for k in Donnees.BARR:
			var on: bool = S.barr.get(k, 0.0) > 0; if on and not barr.has(k): var q: Array = Donnees.BARR[k]; barr[k] = pose("barricade", q[0], q[1], q[2], q[3])
			if barr.has(k): barr[k].visible = on; barr[k].rotation.z = (1 - S.barr.get(k, 0.0) / 100.0) * 0.08
		volet.position.y = -5.0 if S.portes.quai else -1.4; mur_tunnel.visible = S.tunnel < 1; ecm.visible = S.fait.has("brouil"); rails.visible = S.rails; rideau.visible = S.occulte
	var v := 0.0 if S.portes.coffre else 1.0; pivot.set_meta("o", move_toward(pivot.get_meta("o", 0.0), v, dt * 0.22)); pivot.rotation.y = smoothstep(0, 1, pivot.get_meta("o")) * 1.75

func _rue(dt: float, c: Vector3) -> void:
	rue.visible = S.siege and c.y > -1.6; var on: bool = S.siege; var ph := temps * 5; helico.visible = S.helico and S.act == 5
	if helico.visible: helico.get_node("Rotor").rotate_y(dt * 30); helico.position.y = 9.5 + sin(temps) * 0.3
	for i in 2: var l: OmniLight3D = gyros[i]; l.visible = on and c.y > -1.6; l.position = Vector3((-8 if i == 0 else 8) + (sin(ph) if i == 0 else cos(ph)) * 5, 3, 24); l.light_energy = (0.25 if S.occulte else 1.0) * maxf(0, sin(ph + i * PI)) * 7.0

# ───── effets
func etincelles(p: Vector3, n: int, v := 2.4, dx := 0.0, dz := 0.0) -> void:
	for i in n: feu.add(p, Vector3(randf_range(-v, v) * 0.6 + dx, randf_range(0.2, v), randf_range(-v, v) * 0.6 + dz), randf_range(0.2, 0.7), randf_range(0.012, 0.035), Color(6, randf_range(2, 3.6), 0.6), 7)
func bouffee(p: Vector3, n: int, t := 0.5, g := 0.55, a := 0.3) -> void:
	for i in n: fumee.add(p + Vector3(randf_range(-0.2, 0.2), randf_range(-0.1, 0.1), randf_range(-0.2, 0.2)), Vector3(randf_range(-0.4, 0.4), randf_range(0.1, 0.7), randf_range(-0.4, 0.4)), randf_range(0.8, 2), t * 0.4, Color(g, g, g, a), -0.1, t * 2)
func trace(a: Vector3, b: Vector3) -> void:
	it = (it + 1) % 24; var l := a.distance_to(b); if l < 0.5: return
	var m: MeshInstance3D = traits_[it][0]; m.look_at_from_position((a + b) / 2, b, Vector3.UP if absf((b - a).normalized().y) < 0.99 else Vector3.RIGHT); m.scale = Vector3(1, 1, l); m.visible = true; traits_[it][1] = 0.06
func eclat(p: Vector3, e := 6.0) -> void: eclair.position = p; eclair.light_energy = e; feu.add(p, Vector3.ZERO, 0.05, 0.42, Color(5, 3, 1.2))
func impact(p: Vector3, n: Vector3) -> void:
	if n.length_squared() < 0.5: return
	etincelles(p, 5, 1.6, n.x, n.z); bouffee(p + n * 0.05, 2, 0.2, 0.7, 0.25); var u := Vector3.UP if absf(n.y) < 0.9 else Vector3.RIGHT; impacts.set_instance_transform(ii % 120, Transform3D(Basis.looking_at(-n, u), p + n * 0.006)); ii += 1; impacts.visible_instance_count = mini(120, ii)
func tir(d: Dictionary) -> void:
	var a: Dictionary = d.a; var b: Dictionary = d.b; var p := Vector3(a.x, a.y, a.z)
	if a.has("yaw"): var f := Vector3(sin(a.yaw), 0, cos(a.yaw)); p += f * 0.75 + Vector3(-f.z * 0.1, 1.42, f.x * 0.1); eclat(p)
	trace(p, Vector3(b.x + randf_range(-0.5, 0.5), b.y + randf_range(0.6, 1.7), b.z + randf_range(-0.5, 0.5)))
