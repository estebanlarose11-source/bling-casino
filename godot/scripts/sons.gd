class_name Sons extends Node
## Bruits placés dans l'espace, boucles, voix et musique qui suit la tension.
const D := "res://assets/"
const N3 := 20
const N2 := 10
const PORTEE := {"tir": 90.0, "porte": 120.0, "boum": 120.0, "barr": 50.0, "verre": 60.0, "pas": 16.0, "impact": 25.0, "coffre": 45.0, "panne": 45.0, "sac": 28.0}
const NIV := {"tir": 0.0, "pas": -14.0, "impact": -12.0, "clic": -12.0, "radio": -14.0, "ok": -8.0, "non": -8.0, "meca": -8.0, "vide": -8.0, "douille": -14.0, "sac": -5.0, "zip": -10.0, "touche": -8.0, "billets": -8.0, "caisse": -6.0, "serrure": -4.0, "sonnerie": -10.0}
const MUS := {0: "titre", 1: "infiltration", 2: "infiltration", 3: "percee", 4: "siege", 5: "final"}
var cache := {}
var p3: Array[AudioStreamPlayer3D] = []
var p2: Array[AudioStreamPlayer] = []
var i3 := 0
var i2 := 0
var L := {}
var M: Array[AudioStreamPlayer] = []
var mi := 0
var mus := ""
var voix := AudioStreamPlayer.new()
var cri := AudioStreamPlayer3D.new()
var parle := 0.0
var baisse := 0.0
var s: Braquage
var S: Dictionary
var cam: Camera3D
var dernier := {}
var tension := 0.0
var petit := false
var chez := false

func _init() -> void: process_mode = Node.PROCESS_MODE_ALWAYS
func _ready() -> void:
	for n in ["Musique", "Sons", "Voix"]:
		if AudioServer.get_bus_index(n) < 0: AudioServer.add_bus(); AudioServer.set_bus_name(AudioServer.bus_count - 1, n); AudioServer.set_bus_send(AudioServer.bus_count - 1, "Master")
	if AudioServer.get_bus_effect_count(0) == 0: var l := AudioEffectHardLimiter.new(); l.ceiling_db = -0.5; AudioServer.add_bus_effect(0, l)
	for i in N3: var p := AudioStreamPlayer3D.new(); _regle(p); add_child(p); p3.append(p)
	for i in N2: var p := AudioStreamPlayer.new(); p.bus = "Sons"; add_child(p); p2.append(p)
	for i in 2: var p := AudioStreamPlayer.new(); p.bus = "Musique"; p.volume_db = -60; add_child(p); M.append(p)
	voix.bus = "Voix"; add_child(voix); _regle(cri); cri.bus = "Voix"; add_child(cri); regler(); Reglages.change.connect(regler)
func _regle(p: AudioStreamPlayer3D) -> void: p.bus = "Sons"; p.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE; p.unit_size = 7; p.max_distance = 40; p.panning_strength = 0.8; p.attenuation_filter_cutoff_hz = 9000; p.attenuation_filter_db = -14
func regler() -> void:
	for q in [["Musique", Reglages.v.musique * 0.75], ["Sons", Reglages.v.sons], ["Voix", minf(1, Reglages.v.sons * 1.15)]]: AudioServer.set_bus_volume_db(AudioServer.get_bus_index(q[0]), linear_to_db(maxf(0.0001, q[1])))
func flux(n: String, dos := "sons") -> AudioStream:
	var k := dos + "/" + n
	if not cache.has(k): var f := D + k + ".ogg"; cache[k] = load(f) if ResourceLoader.exists(f) else null
	return cache[k]
func _nom(n: String) -> String: # une variante au hasard
	for t in [4, 3, 2]:
		if ResourceLoader.exists(D + "sons/%s_%d.ogg" % [n, t]): return "%s_%d" % [n, 1 + randi() % t]
	return n
func jouer(n: String, p = null, v := 0.0, ton := 0.06) -> void:
	if not dernier.has(n): dernier[n] = -99
	var t := Time.get_ticks_msec(); if t - dernier[n] < 24: return
	dernier[n] = t; var f := flux(_nom(n)); if not f: return
	var c := n.get_slice("_", 0); var db: float = NIV.get(c, -4.0) + v; var h := randf_range(1 - ton, 1 + ton)
	if p == null: i2 = (i2 + 1) % N2; var a := p2[i2]; a.stream = f; a.volume_db = db; a.pitch_scale = h; a.play(); return
	var q: Vector3 = p if p is Vector3 else Vector3(p.x, p.y + 1.0, p.z); var m: float = PORTEE.get(c, 35.0); if cam and cam.global_position.distance_to(q) > m: return
	i3 = (i3 + 1) % N3; var b := p3[i3]; b.stream = f; b.volume_db = db + 4; b.pitch_scale = h; b.max_distance = m; b.unit_size = 14.0 if m > 60 else 7.0; b.global_position = q; b.play()
func boucle(n: String, v: float, p = null, dt := 0.016) -> void:
	if not L.has(n):
		if v < 0.004: return
		var f = flux("b_" + n); if not f: return
		f = f.duplicate(); f.loop = true; var a: Node = AudioStreamPlayer.new() if p == null else AudioStreamPlayer3D.new(); if p != null: _regle(a)
		a.bus = "Sons"; a.stream = f; a.volume_db = -60; add_child(a); a.play(randf() * 0.4 * f.get_length()); L[n] = [a, 0.0]
	var e: Array = L[n]; e[1] = lerpf(e[1], v, 1 - exp(-dt * 6)); e[0].volume_db = linear_to_db(maxf(0.0005, e[1])); e[0].stream_paused = e[1] < 0.003 and v < 0.003
	if p != null: e[0].global_position = p
static func cle(w: String, x: String) -> String: return (w + "|" + x).md5_text().substr(0, 12)
func dire(w: String, x: String, p = null) -> float:
	var f := flux(cle(w, x), "voix"); if not f: return 0.0
	if p != null:
		if cri.playing: return 0.0
		cri.stream = f; cri.max_distance = 45; cri.global_position = p if p is Vector3 else Vector3(p.x, p.y + 1.6, p.z); cri.volume_db = -2; cri.play(); return f.get_length()
	voix.stream = f; voix.play(); parle = f.get_length(); return parle
func crier(w: String, x: Array, p = null) -> void: dire(w, x[randi() % x.size()], p)
func musique(n: String) -> void:
	if n == mus: return
	mus = n; mi = 1 - mi; if n == "": return
	var f = flux(n, "musique"); if not f: return
	f.loop = n != "rideau"; M[mi].stream = f; M[mi].volume_db = -40; M[mi].play()

func brancher(b: Braquage, c: Camera3D) -> void: s = b; S = b.S; cam = c; petit = b is Casse; chez = b is Repaire; b.evt.connect(_evt)
func debrancher() -> void:
	s = null
	for n in L: L[n][0].stop(); L[n][0].queue_free()
	L.clear(); voix.stop()
const V := {"police": ["Police ! Lâchez vos armes !", "Contact ! Contact dans le hall !", "On avance ! Couvrez-moi !"], "civil": ["Ne tirez pas, je vous en supplie !", "Oh mon dieu…", "Laissez-nous partir !"], "moi": ["À terre ! Tout le monde à terre !", "Personne ne bouge !", "Les mains en l’air, maintenant !", "Assis ! Et on reste calme !", "Personne ne joue les héros !"]}
func _evt(n: String, d: Variant) -> void:
	match n:
		"dit": if dire(d.who, d.txt) > 0 or d.who == "Radio": jouer("radio")
		"dlg": if d != null: jouer("radio"); dire(d.who, d.txt)
		"info": jouer("non" if d.cl == "bad" else ("ok" if d.cl == "ok" else "radio"), null, -4)
		"tir": jouer("tir_" + d.q, Vector3(d.a.x, d.a.y + 1.4, d.a.z), -5 if d.q != "sniper" else 2)
		"acte": jouer("sting"); baisse = 1.0
		"porte": jouer("porte", Vector3(-4, -3.3, 3), 4)
		"boom": jouer("boum", Vector3(d.x, 1, d.z), 4); jouer("verre", Vector3(d.x, 1, d.z), -6)
		"fumigene": jouer("eau", Vector3(d.x, 0.4, d.z), 2); jouer("clic", null, -2)
		"tunnel": jouer("boum", Vector3(8, -4, 10))
		"caisse": jouer("caisse", d)
		"porte_l": var g: Dictionary = Carte.d.gates[d]; jouer("serrure", Vector3((g.x0 + g.x1) / 2, 1.1, (g.z0 + g.z1) / 2), 3)
		"coffre_l": var q: Dictionary = Carte.d.surs[d]; jouer("coffre", Vector3(q.x, q.y + 0.7, q.z), 2)
		"verre_l": var q: Dictionary = Carte.d.vitrines[d]; jouer("verre", Vector3(q.x, 1.0, q.z), 2)
		"prend": jouer("billets" if d == "liasse" else ("sac" if d in ["produit", "toile", "terminal", "enregistreur"] else "clic"), null, -2); if randf() < 0.35: jouer("zip", null, -8)
		"alarme": if petit: jouer("panne", null, -2)
		"coffre": var c: Dictionary = Carte.coffres[d]; jouer("coffre", Vector3(c.x, c.y + 1, c.z), 2)
		"panne": jouer("panne", d, 2)
		"repare", "pose", "ecm": jouer("meca", d)
		"eau": jouer("eau", d)
		"sac": jouer("zip"); jouer("billets")
		"vide": jouer("billets")
		"jet": jouer("sac", d)
		"barr", "barrKo", "quai": var q: Array = Donnees.BARR.get(d if d is String else "quai", Donnees.BARR.quai); jouer("boum" if n == "quai" else "barr", Vector3(q[0], q[1] + 1, q[2]))
		"assaut": jouer("sting", null, 2); crier("police", V.police, Vector3(0, 2, 6 if petit else 24))
		"policier": if randf() < 0.3: dire("police", "Homme à terre ! Homme à terre !", d)
		"aie": jouer("aie")
		"masque": jouer("zip"); get_tree().create_timer(5.5).timeout.connect(func(): if s: crier("civil", V.civil, Vector3(0, 1.5, -4) if petit else Vector3(1, 1.5, 9)))
		"courant": jouer("panne" if d < 1 else "clic")
		"siege": jouer("sting")
		"fait": jouer("clic")
		"ordre", "rappel", "sortie": jouer("radio")

func _process(dt: float) -> void:
	parle = maxf(0, parle - dt); baisse = maxf(0, baisse - dt * 0.4); var g := 1.0 - 0.45 * minf(1, parle * 3) - 0.3 * baisse
	for i in 2:
		var a := M[i]; var v := g if i == mi and mus != "" else 0.0; var x := lerpf(db_to_linear(a.volume_db), v, 1 - exp(-dt * (1.6 if v > 0 else 1.1))); a.volume_db = linear_to_db(maxf(0.001, x))
		if a.playing and x < 0.004 and i != mi: a.stop()
	if not s: return
	var p: Dictionary = S.pl; var sous: bool = p.y < -2; var moi := cam.global_position
	if get_tree().paused: return
	var pr = null; var dd := 1e9
	for d in S.drills: if d.st == "run": var q := Vector3(d.x, d.y + 0.9, d.z); var e := q.distance_to(moi); if e < dd: dd = e; pr = d
	boucle("perceuse", 0.0 if pr == null else {"force": 1.0, "normal": 0.7, "doux": 0.4}[pr.mode] * (1.0 if absf(pr.y - p.y) < 3 else 0.25), Vector3(pr.x, pr.y + 0.9, pr.z) if pr != null else Vector3.ZERO, dt)
	if chez: boucle("salle", 0.12, null, dt); boucle("tunnel", 0.10, null, dt); boucle("coeur", 0.0, null, dt); musique("planque"); return
	var sg: float = S.t - S.fait.get("sg", S.t); boucle("sirene", (0.05 if sous else 0.22) * (1.0 if sg < 40 else 0.25) if S.siege else 0.0, null, dt)
	boucle("alarme", (0.10 if sous else 0.22) if S.get("alarme", false) and not S.siege and not S.get("lignes", false) else 0.0, null, dt)
	if petit:
		boucle("salle", 0.14, null, dt); boucle("rue", 0.22 if p.z > -1 or p.z < Carte.d.points.arriere[2] else 0.07, null, dt); boucle("coeur", 0.9 if p.down > 0 else (0.5 if p.hp < 35 else 0.0), null, dt)
		if S.fin != null: musique("rideau")
		else: musique("infiltration" if not S.masque else ("assaut" if S.siege else ("percee" if S.tSiege < 1e8 or S.sonore else "infiltration")))
		return
	boucle("salle", 0.0 if sous else 0.16, null, dt); boucle("tunnel", 0.3 if sous else 0.0, null, dt); boucle("rue", 0.2 if p.z > 12 and not sous else 0.05, null, dt)
	boucle("foule", 0.0 if S.act > 4 else (0.55 if S.masque else 0.4), Vector3(0, 1.4, 9), dt); boucle("telephone", 0.7 if S.sonneOn > 0 and S.dlg == null else 0.0, Vector3(0, 1.2, 11.6), dt)
	boucle("helico", (0.08 if sous else 0.5) if S.helico and S.act == 5 else 0.0, null, dt); boucle("coeur", 0.9 if p.down > 0 else (0.5 if p.hp < 35 else 0.0), null, dt)
	if S.fin != null: musique("rideau")
	else: tension = 14.0 if S.vOn > 0 else maxf(0, tension - dt); musique("final" if S.act == 5 else ("assaut" if tension > 0 else MUS[int(S.act)]))
