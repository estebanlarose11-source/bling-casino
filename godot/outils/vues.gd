extends Node
## Captures : godot --path . -- --vues=hall,coffre,titre,jeu:discret --sortie=dossier
const V := {"hall": [[-10.5, 2.2, 18.0], [3, 1.6, 4], 68], "hall2": [[8.2, 1.65, 5.5], [-6, 2.4, 20], 72], "coffre": [[-6, -3.3, 1.2], [-20, -3.9, 1.0], 70], "coffre2": [[-9.5, -3.5, 0.2], [-13, -4.0, 4], 66], "anti": [[8.5, -3.3, 8.6], [-4, -3.5, 4.6], 70], "quai": [[23, -2.6, -6], [10, -4.0, -17], 70], "galerie": [[-12.5, 6.3, -2.6], [4, 1.5, 14], 72], "directeur": [[12, 6.2, -6], [19, 5.4, -16], 68], "rue": [[7.5, 1.7, 36.0], [-6, 2.2, 22], 72], "facade": [[-15, 2.0, 43], [2, 4.4, 18], 62], "secu": [[15.2, 1.7, 18.6], [21, 1.0, 11], 72], "tunnel": [[8.6, -3.4, 14], [7.8, -3.8, 40], 70], "fontaine": [[3.4, 1.7, 13.4], [-0.4, 1.7, 8.6], 60]}
var jeu: Jeu
var c := Camera3D.new()
var dos := "/tmp/cap"
func _init(j: Jeu) -> void: jeu = j; process_mode = Node.PROCESS_MODE_ALWAYS
func _ready() -> void:
	var vues := "hall"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--vues="): vues = a.substr(7)
		if a.begins_with("--sortie="): dos = a.substr(9)
	DirAccess.make_dir_recursive_absolute(dos); add_child(c); c.near = 0.05; c.far = 250; await get_tree().process_frame
	for v in vues.split(","):
		var t0 := Time.get_ticks_msec(); var n := 12 if v != "fin" else 16
		if V.has(v): scene("siege" if v in ["facade", "rue"] else "otages"); var q: Array = V[v]; c.make_current(); c.fov = q[2]; c.look_at_from_position(Vector3(q[0][0], q[0][1], q[0][2]), Vector3(q[1][0], q[1][1], q[1][2])); jeu.menus.fermer(); jeu.hud.affiche = false; jeu.hud.queue_redraw()
		elif v == "titre": jeu.titre()
		elif v in ["masque", "arme"]: jeu.titre(); jeu.menus.fermer(); await get_tree().process_frame; c.make_current(); c.fov = 28 if v == "masque" else 42; c.look_at_from_position(Vector3(2.2, 1.6, 13.0) if v == "masque" else Vector3(2.4, 1.5, 12.6), Vector3(1.5, 1.5 if v == "masque" else 1.1, 16))
		elif v in ["prepare", "credits"]: jeu.titre(); jeu.menus.call(v)
		elif v in ["reglages", "commandes"]: jeu.titre(); jeu.menus.call(v, jeu.menus.titre)
		else: scene(v)
		for i in n: await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dos, v]); print("CAPTURE ", v, " ", Time.get_ticks_msec() - t0, " ms  objets ", Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME), " dessins ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), " triangles ", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), " vidéo ", int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576), " Mo (images ", int(Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576), ") mémoire ", int(OS.get_static_memory_usage() / 1048576), " Mo")
	get_tree().quit()
## met la partie dans un état donné
func scene(n: String) -> void:
	jeu.partie(); var s := jeu.s; var S := s.S; var p: Dictionary = S.pl; var va := func(x: float, y: float, z: float, l: float, pi := 0.0): jeu.j.position = Vector3(x, y, z); jeu.j.y = y; p.x = x; p.y = y; p.z = z; jeu.j.lacet = l; jeu.j.pitch = pi; jeu.j.haut = 1.64
	jeu.hud.carton.t = 0
	if n == "discret": va.call(6.0, 0.0, 14.5, 2.4); _avance(4); return
	if n == "acte1": jeu.hud.carton = {"n": 1, "t": 3.0}; return
	S.poste = true; S.lignes = true; s.masquer(false)
	for o in S.ot:
		if o.t == "v": o.att = true
		var pl: Vector2 = s.places[int(o.id)]; o.st = "sol"; o.x = pl.x; o.y = 0.0; o.z = pl.y; o.an = "kneel"
	for q in [["velours", -8.6, 0, 7, 1.2], ["ferraille", 8.8, 0, 9, -1.6], ["tenor", 1.4, 0, 12.4, 3.0], ["pixel", 20, 0, 14, 0], ["balcon", -4, 0, 17.6, 0.2]]: var k := s.crew(q[0]); k.x = float(q[1]); k.y = float(q[2]); k.z = float(q[3]); k.yaw = q[4]
	if n == "otages": va.call(-2.0, 0.0, 15.6, PI - 0.1, -0.05); _avance(2); return
	S.occulte = true; S.porte = 1.0; s.ouvrir_porte("coffre"); S.act = 3; S.eau = true; jeu.monde.pivot.set_meta("o", 1.0)
	for i in 60: if i < 26: S.cof[i].s = 2; S.cof[i].reste = 1 if i % 3 else 0; S.ouverts += 1; jeu.monde.ouv[i] = 1.0
	for i in 22: S.quai.append(1.0)
	for q in [["marteau", -9, -5, 1], ["enclume", -14, -5, 2], ["machiniste", 6, -5, -6]]: var k := s.crew(q[0]); k.x = float(q[1]); k.y = float(q[2]); k.z = float(q[3])
	if n == "percee": var f: Dictionary = Carte.coffres[30]; va.call(f.fx + sin(f.r) * 1.2, -5.0, f.fz + cos(f.r) * 1.2 + 0.5, f.r + PI - 0.4, -0.15); _avance(26); return
	s.siege(); S.t = S.vT - 1; S.sonne = 1e9
	if n == "siege": va.call(-1, 0.0, 13.5, 0.1); _avance(3); return
	if n == "assaut": S.occulte = false; va.call(-3.5, 0.0, 6.0, 0.12); _avance(11); jeu._arme(0); jeu.j.pret = 0; jeu.tirT = 0; jeu._feu(); return
	if n == "dialogue": va.call(2.2, 0.0, 14, PI + 0.4); S.negT = 0; s.appeler(); return
	if n == "plan": va.call(-6, -5.0, 2, 1.2); _avance(1); jeu.plan(true); return
	if n == "pause": jeu.pause(true); return
	if n == "fin": S.ch = []; for i in 104: S.ch.append(1.0)
	if n == "fin": S.ouverts = 60; s.bilan(); jeu.finT = 9
func _avance(x: float) -> void:
	var u := 0.0
	while u < x: if jeu.S.dlg != null: jeu.s.choisir(0)
	else: jeu.s.pas(0.05); jeu.monde.pas(0.05, jeu.j.cam, {}); u += 0.05
	jeu.hud.infos = jeu.hud.infos.slice(-2); jeu.hud.carton.t = 0
