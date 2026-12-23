class_name Perso extends Node3D
## Un personnage Rocketbox avec les animations de data/anims.json
static var biblio: AnimationLibrary
var sq: Skeleton3D
var ap: AnimationPlayer

static func charger() -> void:
	if biblio: return
	biblio = AnimationLibrary.new(); var J: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/anims.json"))
	for n in J:
		var c: Dictionary = J[n]; var a := Animation.new(); a.length = c.dur; a.loop_mode = Animation.LOOP_LINEAR
		var q := Marshalls.base64_to_raw(c.q); var N := int(c.n)
		for b in c.bones.size():
			var t := a.add_track(Animation.TYPE_ROTATION_3D); a.track_set_path(t, NodePath("S:" + str(c.bones[b])))
			for i in N:
				var o: int = (b * N + i) * 8
				a.rotation_track_insert_key(t, c.dur * i / (N - 1), Quaternion(q.decode_s16(o), q.decode_s16(o + 2), q.decode_s16(o + 4), q.decode_s16(o + 6)).normalized())
		var p := a.add_track(Animation.TYPE_POSITION_3D); a.track_set_path(p, NodePath("."))
		for i in N: a.position_track_insert_key(p, c.dur * i / (N - 1), Vector3(0, c.p[i * 3 + 1], 0))
		biblio.add_animation(n, a)

func _init(modele: String) -> void:
	charger()
	var s: Node3D = load("res://assets/persos/%s.glb" % modele).instantiate(); add_child(s)
	sq = s.find_children("*", "Skeleton3D", true, false)[0]; sq.name = "S"
	for mi: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false): mi.layers = 2
	ap = AnimationPlayer.new(); add_child(ap); ap.root_node = ap.get_path_to(sq.get_parent()) if false else NodePath("../" + str(get_path_to(sq.get_parent())))
	ap.add_animation_library("", biblio); ap.playback_default_blend_time = 0.22

func jouer(n: String, v := 1.0) -> void:
	if ap.current_animation != n: ap.play(n)
	ap.speed_scale = v

# ───── tenue du braquage : arme en main, masque, poses (cinématique inverse)
const MAINS := {"m4a1": [Vector3(-0.10, 1.40, 0.22), Vector3(0, -0.075, -0.03), Vector3(0, -0.015, 0.30)], "ak74": [Vector3(-0.10, 1.40, 0.22), Vector3(0, -0.07, -0.05), Vector3(0, 0, 0.27)], "spas12": [Vector3(-0.10, 1.40, 0.24), Vector3(0, -0.06, -0.12), Vector3(0, -0.01, 0.22)], "scorpion": [Vector3(-0.10, 1.40, 0.24), Vector3(0, -0.05, -0.05), Vector3(0, -0.01, 0.22)], "xd": [Vector3(-0.03, 1.45, 0.46), Vector3(0, -0.045, -0.035), Vector3(0.02, -0.055, -0.02)],
	"p38": [Vector3(-0.03, 1.45, 0.46), Vector3(0, -0.025, -0.06), Vector3(0.02, -0.035, -0.045)], "deagle": [Vector3(-0.03, 1.45, 0.46), Vector3(0, -0.035, -0.07), Vector3(0.02, -0.045, -0.055)], "kdw": [Vector3(-0.09, 1.38, 0.34), Vector3(0, 0.02, -0.09), Vector3(0, 0.05, 0.09)], "saiga": [Vector3(-0.10, 1.40, 0.24), Vector3(0, -0.015, -0.12), Vector3(0, 0.0, 0.10)], "sniper": [Vector3(-0.10, 1.38, 0.26), Vector3(0, 0.03, -0.11), Vector3(0, 0.02, 0.18)]}
var femme := false
var variante := 0
var arme: Node3D
var gk := ""
var masque: Node3D
var bouclier: Node3D
var os := {}
var chute := 0.0
var fige := 0
var etat := ""
var cadence := 1.0
var pas_t := 0.0
var _z := -1.0

func equiper(decor: Node, k := "", m := "") -> Perso:
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; cadence = randf_range(0.92, 1.08)
	for n in ["Head", "Pelvis"]: os[n] = sq.find_bone("Bip01 " + n)
	for c in ["L", "R"]:
		for n in ["UpperArm", "Forearm", "Hand", "Thigh", "Calf", "Foot"]: os[c + n] = sq.find_bone("Bip01 %s %s" % [c, n])
	ap.play("idle_neutral_01"); ap.advance(0)
	if k: armer(decor, k)
	if m:
		var b := BoneAttachment3D.new(); sq.add_child(b); b.bone_name = "Bip01 Head"
		masque = Node3D.new(); b.add_child(masque); masque.add_child(decor.objet(m.trim_prefix("+"))); if m[0] == "+": masque.add_child(decor.objet("capuche"))
		var t := Transform3D.IDENTITY; var n: Node = sq
		while n != self: t = (n as Node3D).transform * t; n = n.get_parent()
		var g := t * sq.get_bone_global_pose(os.Head); masque.transform = g.affine_inverse() * Transform3D(Basis.IDENTITY, g.origin + (Vector3(0, 0.078, 0.062) if femme else Vector3(0, 0.085, 0.062))); masque.transform = Transform3D(Basis.from_scale(Vector3.ONE * 100.0)) * masque.transform; masque.visible = false
	return self

func armer(decor: Node, k: String) -> void:
	if gk == k: return
	if arme: arme.queue_free()
	gk = k; arme = Node3D.new(); add_child(arme); arme.add_child(decor.objet("arme_" + k)); arme.visible = false

## articulation à deux os : amène c sur la cible (repère du personnage), coude vers pole
func ik(A: String, B: String, C: String, cible: Vector3, pole: Vector3) -> void:
	var t := (sq.global_transform.affine_inverse() * global_transform); var T := t * cible; var P := (t.basis * pole).normalized(); var a: int = os[A]; var b: int = os[B]; var c: int = os[C]
	var pa := sq.get_bone_global_pose(a).origin; var pb := sq.get_bone_global_pose(b).origin; var pc := sq.get_bone_global_pose(c).origin
	var l1 := pa.distance_to(pb); var l2 := pb.distance_to(pc); var d := T - pa; var L := clampf(d.length(), (l1 + l2) * 0.1, (l1 + l2) * 0.995); d = d.normalized()
	var x := (l1 * l1 - l2 * l2 + L * L) / (2 * L); var hh := sqrt(maxf(0, l1 * l1 - x * x)); P = (P - d * P.dot(d)).normalized(); var E := pa + d * x + P * hh; var G := pa + d * L
	_tourne(a, pb - pa, E - pa); pb = sq.get_bone_global_pose(b).origin; pc = sq.get_bone_global_pose(c).origin; _tourne(b, pc - pb, G - pb)
func _tourne(i: int, de: Vector3, a: Vector3) -> void:
	var q := Quaternion(de.normalized(), a.normalized()); var g := sq.get_bone_global_pose(i).basis.get_rotation_quaternion(); var p := sq.get_bone_global_pose(sq.get_bone_parent(i)).basis.get_rotation_quaternion()
	sq.set_bone_pose_rotation(i, (p.inverse() * q * g).normalized())
func bras(c: String, v: Vector3, pole: Vector3) -> void: ik(c + "UpperArm", c + "Forearm", c + "Hand", v, pole)

const CLIPS := {"work": "work_mid", "table": "work_table", "phone": "cell_phone_talk_01", "crouch": "crouch_idle", "panic": "idle_nervous_01", "talk": "gestic_talk_angry_01"}
func vivre(e: Dictionary, dt: float, loin: bool) -> void:
	var a: String = e.an if e.an else "idle"; var couche := a == "lie"; position = Vector3(e.x, e.y, e.z)
	rotation.y = lerp_angle(rotation.y, e.yaw, minf(1, dt * 9)) if fige else float(e.yaw)
	chute = clampf(chute + (dt * 2 if couche else -dt * 2.5), 0, 1); var f := smoothstep(0, 1, chute); var m: Node3D = get_child(0); m.rotation.x = -f * PI / 2; m.position.y = f * 0.16
	if arme: arme.visible = e.get("arme", "") != "" and a in ["aim", "aimwalk", "run", "walk", "idle"] and not couche
	if masque and masque.visible != e.get("masque", false):   # la tête du modèle est repliée sous la capuche
		masque.visible = e.get("masque", false); sq.set_bone_pose_scale(os.Head, Vector3.ONE * (0.01 if masque.visible else 1.0))
	if etat == a and fige > (40 if couche else 14) and a in ["kneel", "lie", "panic"] and not e.mv: return
	if etat != a: etat = a; fige = 0
	fige += 1; var mv: float = e.mv; var c := "idle_neutral_01"; var k := cadence
	if a == "run" or (mv > 2.8 and a != "push"): c = "run_neutral_01"; k = maxf(mv, 2.2) / 2.89
	elif mv > 0.2: c = "walk_fast_01" if mv > 1.7 else "walk_neutral_01"; k = mv / (1.5 if mv > 1.7 else 1.01)
	else: c = ["idle_neutral_01", "idle_neutral_03", "idle_look_around_01"][variante] if a == "idle" else CLIPS.get(a, "idle_neutral_01")
	if ap.current_animation != c:
		ap.play(c)
		if mv <= 0.2: ap.seek(randf() * ap.current_animation_length)
	ap.speed_scale = k; ap.advance(dt)
	if loin: return
	if a == "kneel":
		var bp: Node3D = sq.get_parent(); bp.position.y *= 0.47 / 0.96
		for s in [["L", 1.0], ["R", -1.0]]: ik(s[0] + "Thigh", s[0] + "Calf", s[0] + "Foot", Vector3(s[1] * 0.10, 0.10, -0.36), Vector3(s[1] * 0.1, -0.4, 1)); bras(s[0], Vector3(s[1] * 0.10, 1.17, -0.07), Vector3(s[1], 0.2, 0.15))
	elif a == "panic": bras("L", Vector3(0.27, 1.78, 0.16), Vector3(1, -0.4, 0)); bras("R", Vector3(-0.27, 1.78, 0.16), Vector3(-1, -0.4, 0))
	elif arme and arme.visible:
		var g: Array = MAINS[gk]; var bas := not a in ["aim", "aimwalk"]; var p: float = -0.62 if bas else e.get("pit", 0.0)
		arme.position = g[0] + (Vector3(-0.02, -0.25, 0.07) if bas else Vector3.ZERO); arme.basis = Basis(Vector3.RIGHT, 0.75 if bas else -p) * Basis(Vector3.UP, 0.45 if bas else 0.0)
		if a == "crouch": arme.position.y -= 0.4
		var r: Vector3 = arme.transform * g[1]; var l: Vector3 = arme.transform * g[2]
		bras("R", r + Vector3(-0.015, 0, -0.07), Vector3(-1, -0.9, -0.2)); bras("L", l + Vector3(0.02, -0.02, -0.07), Vector3(0.8, -1, 0))
	elif a == "push" or e.get("port", 0): bras("L", Vector3(0.24, 1.02, 0.42), Vector3(1, -0.6, -0.3)); bras("R", Vector3(-0.24, 1.02, 0.42), Vector3(-1, -0.6, -0.3))
