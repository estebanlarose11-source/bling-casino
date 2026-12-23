extends Node
## Réglages et niveaux de qualité. Config du propriétaire : minimum GTX 960 / 1050 Ti, Ryzen 3, 8 Go, disque dur ; maximum RTX 3060.
signal change
const NOMS := ["Léger (GTX 960, 1050 Ti)", "Moyen (GTX 1060, 1650)", "Élevé (RTX 2060)", "Ultra (RTX 3060)"]
const Q := [  # échelle, ombres, taille ombre, ssao, ssr, brouillard, lampes directes (m), foule éloignée (m), particules
	{"ech": 0.77, "omb": 2048, "msaa": 0, "ssao": 0, "ssr": false, "fog": false, "ssil": false, "lampes": 14.0, "loin": 16.0, "part": 0.5, "images": 60},
	{"ech": 0.88, "omb": 2048, "msaa": 0, "ssao": 1, "ssr": false, "fog": true, "ssil": false, "lampes": 20.0, "loin": 24.0, "part": 0.75, "images": 0},
	{"ech": 1.0, "omb": 4096, "msaa": 0, "ssao": 2, "ssr": true, "fog": true, "ssil": false, "lampes": 26.0, "loin": 34.0, "part": 1.0, "images": 0},
	{"ech": 1.0, "omb": 4096, "msaa": 1, "ssao": 3, "ssr": true, "fog": true, "ssil": true, "lampes": 34.0, "loin": 60.0, "part": 1.0, "images": 0}]
var v := {"q": -1, "souris": 1.0, "musique": 0.6, "sons": 0.9, "fov": 78.0, "plein": true, "diff": "normal", "court": false, "arme1": "m4a1", "arme2": "spas12", "tiers": false}
const F := "user://reglages.cfg"

func _ready() -> void:
	var c := ConfigFile.new()
	if c.load(F) == OK:
		for k in v: v[k] = c.get_value("r", k, v[k])
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--qualite="): v.q = int(a.substr(10))
	if v.q < 0: v.q = auto()

func auto() -> int:
	var n := RenderingServer.get_video_adapter_name().to_upper(); var r := RegEx.create_from_string("(GTX|RTX|RX)\\s*(\\d{3,4})"); var m := r.search(n)
	if not m: return 0
	var k := int(m.get_string(2)); var g := m.get_string(1)
	if g == "RTX": return 3 if k >= 3060 and k % 100 >= 60 else 2
	if g == "GTX": return 1 if k >= 1650 or (k >= 1060 and k < 1600) or k in [970, 980] else 0
	return 2 if k >= 6600 or k in [5600, 5700] else (1 if k >= 580 and k < 1000 or k >= 5500 else 0)

func q() -> Dictionary: return Q[v.q]
func garder() -> void:
	var c := ConfigFile.new()
	for k in v: c.set_value("r", k, v[k])
	c.save(F); change.emit()

func appliquer(env: Environment, soleil: DirectionalLight3D, vp: Viewport) -> void:
	var p := q()
	vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2; vp.scaling_3d_scale = p.ech   # à 100 %, FSR2 sert seulement de lissage
	vp.msaa_3d = Viewport.MSAA_DISABLED; vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
	RenderingServer.directional_shadow_atlas_set_size(p.omb, true)
	RenderingServer.environment_set_ssao_quality(clampi(p.ssao, 0, 3), p.ssao < 3, 0.5, 2, 50, 300)
	env.ssao_enabled = p.ssao > 0; env.ssr_enabled = p.ssr; env.volumetric_fog_enabled = p.fog; env.ssil_enabled = p.ssil; env.ssil_intensity = 0.5
	soleil.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS if v.q > 1 else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	soleil.light_angular_distance = 0.6 if v.q > 1 and not soleil.has_meta("petit") else 0.0   # petits lieux : le flou passait à travers les murs
	Engine.max_fps = p.images
