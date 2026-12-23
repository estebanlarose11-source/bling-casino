class_name Joueur extends CharacterBody3D
## Toi : déplacements, caméra, armes en vue subjective.
const VM := {
	"xd": {"k": 1.0, "eye": [0.08, 0.205, 0.035], "fov": 58, "rear": [-0.045, 0.147, 0.335], "front": [-0.045, 0.148, 0.50], "back": 0.36, "muzzle": [-0.045, 0.118, 0.52], "c": {"idle": "FPS_Pistol_Idle", "walk": "FPS_Pistol_Walk", "run": "FPS_Pistol_Run", "fire": "FPS_Pistol_Fire", "reload": "FPS_Pistol_Reload_easy", "empty": "FPS_Pistol_Reload_full"}},
	"scorpion": {"k": 1.0, "eye": [0.03, 1.63, 0.05], "fov": 58, "rear": [-0.036, 1.582, 0.256], "front": [-0.036, 1.588, 0.506], "back": 0.28, "muzzle": [-0.03, 1.537, 0.64], "c": {"idle": "Idle", "walk": "Walk", "run": "Run", "fire": "Fire", "reload": "Reload", "empty": "Reload_Empty", "draw": "Equip"}},
	"spas12": {"k": 0.4, "eye": [-0.06, 3.74, 0.30], "fov": 50, "rear": [-0.252, 3.606, 0.85], "front": [-0.232, 3.539, 1.953], "back": 0.95, "muzzle": [-0.215, 3.43, 2.15], "c": {"idle": "Comando_Idle", "walk": "Comando_Walk", "run": "Comando_Run", "fire": ["Comando_Fire", 0, 1], "reload": "Comando_ReloadSeq", "empty": "Comando_ReloadSeq", "draw": "Comando_Equip"}},
	"m4a1": {"k": 1.0, "eye": [0.07, 1.58, -0.22], "fov": 58, "rear": [-0.05, 1.513, 0.05], "front": [-0.05, 1.522, 0.43], "back": 0.22, "muzzle": [-0.05, 1.475, 0.63], "c": {"idle": ["Fire", 0, 0.02], "fire": ["Fire", 7.5, 8.33], "reload": "Reload", "empty": ["Reload_Empty", 3.45, 7.5], "draw": ["Draw", 8.75, 10]}},
	"ak74": {"k": 0.342, "eye": [0.17, 0.52, -0.55], "fov": 58, "rear": [-0.045, 0.468, 0.66], "front": [-0.045, 0.49, 1.72], "back": 0.85, "muzzle": [-0.045, 0.32, 1.98], "c": {"idle": "_Idle", "walk": "_Walk", "run": "_Run", "fire": "_Shot", "reload": "_Reload", "empty": "_Reload_full", "draw": "_Draw"}},
	"p38": {"de": "xd", "k": 1.0, "eye": [0.08, 0.205, 0.035], "fov": 58, "rear": [-0.045, 0.143, 0.335], "front": [-0.045, 0.143, 0.52], "back": 0.36, "muzzle": [-0.045, 0.126, 0.54], "c": {"idle": "FPS_Pistol_Idle", "walk": "FPS_Pistol_Walk", "run": "FPS_Pistol_Run", "fire": "FPS_Pistol_Fire", "reload": "FPS_Pistol_Reload_easy", "empty": "FPS_Pistol_Reload_full"}},
	"deagle": {"k": 1.0, "eye": [0.045, 1.645, 0.02], "fov": 50, "rear": [-0.035, 1.562, 0.33], "front": [-0.035, 1.564, 0.535], "back": 0.3, "muzzle": [-0.035, 1.53, 0.55], "c": {"idle": "Idle", "walk": "Walk", "run": "Run", "fire": "Fire", "reload": "Reload", "empty": "Reload_Empty", "draw": "Equip"}},
	"kdw": {"k": 0.342, "eye": [0.16, 0.62, -0.1], "fov": 48, "rear": [-0.08, 0.42, 0.36], "front": [-0.08, 0.421, 0.84], "back": 0.45, "muzzle": [-0.08, 0.315, 1.22], "c": {"idle": "_Idle", "walk": "_Walk", "run": "_Run", "fire": "_Shot", "reload": "_Reload_fast", "empty": "_Reload_full", "draw": "_Draw"}},
	"saiga": {"k": 0.342, "eye": [0.12, 0.62, -0.25], "fov": 48, "rear": [-0.14, 0.502, 0.70], "front": [-0.14, 0.505, 1.17], "back": 0.55, "muzzle": [-0.14, 0.385, 1.67], "c": {"idle": "_Idle", "walk": "_Walk", "run": "_Run", "fire": "_Fire", "reload": "_Reload_Fast", "empty": "_Reload_Full"}},
	"sniper": {"k": 1.0, "eye": [0.05, 0.30, -0.1], "fov": 58, "rear": [-0.05, 0.257, 0.07], "front": [-0.05, 0.257, 0.25], "back": 0.08, "muzzle": [-0.05, 0.19, 0.69], "lunette": 1, "c": {"idle": "_Idle", "walk": "_Walk", "run": "_Run", "fire": "Shot_nosight", "reload": "_Reload", "empty": "_Reload_Full", "draw": "_Draw"}}}
var pl: Dictionary
var cam := Camera3D.new()
var lacet := PI
var pitch := 0.0
var vise := false
var tiers := false
var arme := "xd"
var sorties: Array = ["m4a1", "spas12", "xd"]
var mun := {}
var recharge := 0.0
var pret := 0.0
var kick := 0.0
var ads := 0.0
var bob := 0.0
var sway := Vector2.ZERO
var bouge := Vector2.ZERO
var W := {}
var cur: Dictionary = {}
var y := 0.0
var haut := 1.62
var bloc := 0.0
var court_ := false
var forme := 0   # condition physique (talent)
var fov := 78.0
var vy := 0.0
var pas_ := 0.0
signal pied(court: bool)

func _init(p: Dictionary) -> void: pl = p
func _ready() -> void:
	collision_layer = 0; collision_mask = 3; var c := CollisionShape3D.new(); var s := CylinderShape3D.new(); s.radius = 0.32; s.height = 1.2; c.shape = s; c.position.y = 1.05; add_child(c)
	motion_mode = CharacterBody3D.MOTION_MODE_FLOATING; add_child(cam); cam.top_level = true; cam.near = 0.04; cam.far = 260; cam.make_current(); position = Vector3(pl.x, pl.y, pl.z); y = pl.y; lacet = pl.yaw; fov = Reglages.v.fov
	for a in Donnees.ARMES: mun[a] = [int(Donnees.arme(a).mag), int(Donnees.arme(a).res)]
	for a in sorties: charger(a)
	prendre(sorties[-1])

## le P38 prend la place du pistolet dans les mains : mêmes gestes, autre arme, accrochée au même os
func _p38(g: Node3D) -> Node3D:
	for m: Node3D in g.find_children("Object_9?", "MeshInstance3D", true, false): m.visible = false
	var sk: Skeleton3D = g.find_children("*", "Skeleton3D", true, false)[0]; var b := BoneAttachment3D.new(); sk.add_child(b); b.bone_name = "PBody_058"; var c: Node3D = load("res://assets/armes/p38_corps.glb").instantiate(); b.add_child(c); return c
func charger(id: String) -> void:
	if W.has(id): return
	var C: Dictionary = VM[id]; var g: Node3D = load("res://assets/armes/%s.glb" % C.get("de", id)).instantiate(); var corps: Node3D = null; if id == "p38": corps = _p38(g)
	var h := Node3D.new(); h.add_child(g); cam.add_child(h); h.visible = false
	for m: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		m.layers = 4; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.extra_cull_margin = 4
		if "cosphere" in m.name: m.visible = false
		for k in m.mesh.get_surface_count():
			var a = m.mesh.surface_get_material(k)
			if not a is BaseMaterial3D: continue
			a = a.duplicate(); a.use_z_clip_scale = true; a.z_clip_scale = 0.25; a.use_fov_override = true; a.fov_override = C.fov; m.set_surface_override_material(k, a)
			if id == "deagle" and m.name in ["Object_1082", "Object_1083", "Object_1084"]: a.albedo_color = Color(1.6, 1.6, 1.65); a.metallic = 0.7
	var ap: AnimationPlayer = g.find_children("*", "AnimationPlayer", true, false)[0]; var L := ap.get_animation_list(); var A := {}
	for k in C.c:
		var d = C.c[k]; var n: String = d[0] if d is Array else d; var tr := ""
		for a in L: if a == n: tr = a
		if not tr: for a in L: if a.ends_with(n): tr = a; break
		if not tr: for a in L: if n in a: tr = a; break
		if not tr: push_warning("animation %s %s absente : %s" % [id, n, L]); continue
		A[k] = [tr, float(d[1]) if d is Array else 0.0, float(d[2]) if d is Array else ap.get_animation(tr).length]
		ap.get_animation(tr).loop_mode = Animation.LOOP_LINEAR if k in ["walk", "run"] or (k == "idle" and not d is Array) else Animation.LOOP_NONE
	if corps:   # posé là où se trouvait l'autre, au repos
		ap.play(A.idle[0]); ap.seek(0, true); var sk: Skeleton3D = g.find_children("*", "Skeleton3D", true, false)[0]; var t := Transform3D.IDENTITY; var p: Node = sk
		while p != g: t = (p as Node3D).transform * t; p = p.get_parent()
		corps.transform = (t * sk.get_bone_global_pose(sk.find_bone("PBody_058"))).affine_inverse() * Transform3D(Basis(Vector3.UP, PI), Vector3(-0.045, 0.056, 0.396))
	var v := func(q: Array) -> Vector3: return Vector3(q[0], q[1], q[2])
	var qh := Quaternion(Vector3.RIGHT, deg_to_rad(-3)) * Quaternion(Vector3.UP, PI); var r: Vector3 = v.call(C.rear); var f: Vector3 = v.call(C.front); var dd := (f - r).normalized(); var qy := Quaternion(Vector3.UP, PI); var qa := Quaternion(qy * dd, Vector3.FORWARD) * qy; var ea: Vector3 = r - dd * float(C.back)
	W[id] = {"id": id, "h": h, "ap": ap, "A": A, "qh": qh, "qa": qa, "ph": qh * v.call(C.eye) * -float(C.k), "pa": qa * ea * -float(C.k), "k": C.k, "bout": v.call(C.muzzle), "nom": ""}

func jouer(n: String, fondu := 0.12, duree := 0.0) -> void:
	if cur.is_empty(): return
	if not cur.A.has(n): n = "idle"
	var a: Array = cur.A[n]; var v: float = (a[2] - a[1]) / duree if duree > 0 else 1.0; if cur.nom == n and n in ["idle", "walk", "run"]: return
	cur.nom = n; cur.ap.stop(true); cur.ap.play_section(a[0], a[1], a[2], fondu, v)

func prendre(id: String) -> void:
	if recharge > 0: recharge = 0.0
	charger(id); if not cur.is_empty(): cur.h.visible = false
	arme = id; cur = W[id]; cur.nom = ""; jouer("idle", 0); if cur.A.has("draw"): jouer("draw", 0, 0.7)
	pret = 0.55

func dehors() -> bool: return pl.arme

func lunette() -> bool: return arme == "sniper" and vise and not tiers and ads > 0.75
func regarder(rel: Vector2) -> void:
	var k: float = 0.0021 * Reglages.v.souris * (0.6 if vise else 1.0) * (0.4 if lunette() else 1.0); lacet = wrapf(lacet - rel.x * k, -PI, PI); pitch = clampf(pitch - rel.y * k, -1.45, 1.45); sway -= rel * 0.0006

func bouger(dt: float, lent: float) -> void:
	var v := Vector2.ZERO; var court := false
	if pl.down <= 0 and bloc <= 0: v = bouge.limit_length(1); court = court_ and v.y > 0.3 and not vise and pl.sac <= 0 and not pl.crouch
	var vm := (1.9 if pl.crouch else (2.2 if vise else (5.4 if court else 3.4))) * (0.72 + 0.05 * forme if pl.sac > 0 else 1.0) * (1.0 + 0.05 * forme); var f := Vector3(sin(lacet), 0, cos(lacet)); var r := Vector3(-f.z, 0, f.x); var d := (f * v.y + r * v.x) * vm
	velocity = velocity.lerp(d, 1 - exp(-dt * (11 if v else 14))); velocity.y = 0
	if lent < 1: velocity *= lent
	position.y = y; move_and_slide(); if lent < 1: velocity /= lent
	var s := Carte.sol(position.x, position.z, y, 0.55)
	if s < -90: s = y
	if s < y - 0.6: vy += 9.8 * dt; y = maxf(s, y - vy * dt)
	else: vy = 0; y += (s - y) * minf(1, dt * 16)
	position.y = y; pl.mv = Vector2(velocity.x, velocity.z).length(); pl.x = position.x; pl.y = s if absf(s - y) < 0.4 else y; pl.z = position.z; pl.yaw = lacet
	pas_ += pl.mv * dt; if pas_ > (2.1 if court else 1.45): pas_ = 0; pied.emit(court)

func image(dt: float, secousse: float) -> void:
	var cible := 0.35 if pl.down > 0 else (1.12 if pl.crouch else 1.64); haut += (cible - haut) * minf(1, dt * 10); recharge = maxf(0, recharge - dt); pret = maxf(0, pret - dt)
	kick *= exp(-dt * 9); ads += ((1.0 if vise and not tiers else 0.0) - ads) * minf(1, dt * 13); var e := ads * ads * (3 - 2 * ads); bob += dt * pl.mv * 2.1; sway *= exp(-dt * 8); sway = sway.clamp(Vector2(-0.035, -0.035), Vector2(0.035, 0.035))
	var b := Basis(Vector3.UP, lacet + PI) * Basis(Vector3.RIGHT, pitch + kick * 0.012); if pl.down > 0: b = b * Basis(Vector3.BACK, 0.5)
	if secousse > 0: b = b * Basis(Vector3.RIGHT, randf_range(-1, 1) * secousse * 0.012) * Basis(Vector3.BACK, randf_range(-1, 1) * secousse * 0.01)
	var o := Vector3(position.x, y + haut + sin(bob * 2) * 0.012 * minf(1, pl.mv / 3), position.z)
	if tiers:
		var a := o + b * Vector3(0.55, 0.12, 0); var rec := 1.35 if vise else 2.3; var q := PhysicsRayQueryParameters3D.create(o, a + b * Vector3(0, 0, rec), 3); var m := get_world_3d().direct_space_state.intersect_ray(q); o = a + b * Vector3(0, 0, rec) if m.is_empty() else o.lerp(m.position, 0.88)
	cam.global_transform = Transform3D(b, o); var vf: float = (17.0 if arme == "sniper" and not tiers else 52.0) if vise else fov + (6.0 if pl.mv > 4.4 else 0.0); cam.fov += (vf - cam.fov) * minf(1, dt * 11)
	if cur.is_empty(): return
	cur.h.visible = not tiers and not lunette() and pl.down <= 0 and dehors() and pl.sac <= 0; if not cur.h.visible: return
	if recharge <= 0 and pret <= 0 and not (cur.nom == "fire" and cur.ap.is_playing()): jouer("run" if pl.mv > 4.4 else ("walk" if pl.mv > 0.6 and not vise and cur.A.has("walk") else "idle"))
	var amp: float = pl.mv * 0.0016 * (1 - ads * 0.85); var q: Quaternion = cur.qh.slerp(cur.qa, e); var rq := Basis.from_euler(Vector3(kick * 0.05 * (1 - e * 0.6) + sway.y - bloc * 0.5, sway.x, sway.x * 1.5)); var p: Vector3 = cur.ph.lerp(cur.pa, e); p += Vector3(sin(bob) * amp + sway.x * 0.4, -absf(cos(bob)) * amp * 1.2 + sway.y * 0.3 - bloc * 0.12, kick * 0.035)
	cur.h.transform = Transform3D((rq * Basis(q)).scaled_local(Vector3.ONE * cur.k), p)

func bout() -> Vector3:
	return cam.global_transform * Vector3(0.35, -0.2, -1.2) if tiers or cur.is_empty() else cam.global_transform * (cur.h.transform * cur.bout)

func recharger() -> bool:
	var a: Dictionary = Donnees.arme(arme); var m: Array = mun[arme]
	if recharge > 0 or m[0] >= a.mag or m[1] <= 0 or not dehors(): return false
	recharge = a.rel; jouer("reload" if m[0] else "empty", 0.08, a.rel); return true
func finir_recharge() -> void:
	var a: Dictionary = Donnees.arme(arme); var m: Array = mun[arme]; var n: int = mini(a.mag - m[0], m[1]); m[0] += n; m[1] -= n
