extends Node
## Vérifie les commandes comme un vrai joueur (clavier, souris, menus) : sh outils/godot.sh 480x270 -- --essai --qualite=0
var jeu: Jeu
var ok := 0; var mal := 0
func _init(j: Jeu) -> void: jeu = j; process_mode = Node.PROCESS_MODE_ALWAYS
func verif(n: String, v: bool, x: Variant = "") -> void:
	if v: ok += 1
	else: mal += 1
	print("ok   " if v else "MAL  ", n, "  ", x)
func touche(k: int, bas: bool) -> void: var e := InputEventKey.new(); e.physical_keycode = k; e.keycode = k; e.pressed = bas; Input.parse_input_event(e)
func souris(b: int, bas: bool) -> void: var e := InputEventMouseButton.new(); e.button_index = b; e.pressed = bas; e.position = Vector2(240, 135); Input.parse_input_event(e)
func img(n: int) -> void: for i in n: await get_tree().process_frame
func attendre(x: float) -> void: await get_tree().create_timer(x).timeout
func tape(k: int, x := 0.0) -> void:
	touche(k, true); await img(2)
	if x > 0: await attendre(x)
	touche(k, false); await img(2)
func bouton(t: String) -> bool:
	for b: Button in jeu.menus.find_children("*", "Button", true, false):
		if b.text.begins_with(t) and not b.disabled: b.pressed.emit(); await img(2); return true
	verif("bouton « %s »" % t, false); return false
func va(x: float, y: float, z: float, vers: Vector3) -> void:
	var j := jeu.j; j.position = Vector3(x, y, z); j.y = y; jeu.S.pl.x = x; jeu.S.pl.y = y; jeu.S.pl.z = z; var d := vers - Vector3(x, y + 1.62, z); j.lacet = atan2(d.x, d.z); j.pitch = atan2(d.y, Vector2(d.x, d.z).length()); await img(6)
func _ready() -> void:
	get_viewport().disable_3d = true; await img(5); DirAccess.remove_absolute(Jeu.F) if FileAccess.file_exists(Jeu.F) else null
	verif("écran titre", jeu.etat == "titre"); await bouton("Réglages"); await bouton("Enregistrer"); await bouton("Commandes"); await bouton("Retour"); await bouton("Crédits"); await bouton("Retour"); await bouton("Préparer"); await bouton("Courte"); await bouton("Complète"); await bouton("AK-74M"); await bouton("Colt M4A1"); await bouton("Entrer")
	verif("la partie commence", jeu.etat == "jeu" and jeu.S.act == 1); var S := jeu.S; var j := jeu.j; await img(5)
	verif("souris capturée", Input.mouse_mode == Input.MOUSE_MODE_CAPTURED)
	await va(-10, 0, 16, Vector3(-10, 1.6, 8)); var z0: float = S.pl.z; await tape(KEY_W, 0.8); var d1: float = z0 - S.pl.z; verif("avancer (Z)", d1 > 0.8, d1)
	touche(KEY_SHIFT, true); z0 = S.pl.z; await tape(KEY_W, 0.8); touche(KEY_SHIFT, false); verif("courir", z0 - S.pl.z > d1 * 1.15, z0 - S.pl.z); await img(8)
	var x0: float = S.pl.x; await tape(KEY_D, 0.6); verif("pas de côté (D) vers la droite", S.pl.x > x0 + 0.4, S.pl.x - x0)
	var l0 := j.lacet; var m := InputEventMouseMotion.new(); m.relative = Vector2(100, 0); m.position = Vector2(240, 135); Input.parse_input_event(m); await img(2); verif("tourner la tête", absf(j.lacet - l0) > 0.05, j.lacet - l0)
	await tape(KEY_C); verif("s’accroupir", S.pl.crouch); await tape(KEY_C); await tape(KEY_V); await img(4); verif("vue à la 3e personne", j.tiers); await tape(KEY_V)
	var P := Donnees.POINTS; var p: Array = P.poste; await va(p[0] + 0.6, p[1], p[2] + 0.6, Vector3(p[0], p[1] + 1, p[2])); await attendre(0.3); verif("action proposée au poste", jeu.act != null, jeu.act)
	touche(KEY_E, true); await attendre((jeu.act.dur if jeu.act else 1.0) + 0.6); touche(KEY_E, false); await img(3); verif("poste de sécurité pris", S.poste or S.dlg != null, S.dlg)
	if S.dlg != null: await tape(KEY_1); await img(3)
	await va(0, 0, 13, Vector3(0, 1.4, 8)); await tape(KEY_H, 1.3); verif("mettre les masques (H)", S.masque and S.act >= 2, S.act); await attendre(1.0)
	verif("arme sortie", S.pl.arme and j.arme == "m4a1", j.arme); var n0: int = j.mun[j.arme][0]; j.pitch = 0.9; souris(MOUSE_BUTTON_LEFT, true); await attendre(0.5); souris(MOUSE_BUTTON_LEFT, false); await img(3); verif("tirer en rafale", n0 - j.mun[j.arme][0] >= 3, n0 - j.mun[j.arme][0])
	await tape(KEY_R); verif("recharger", j.recharge > 0); await attendre(Donnees.ARMES[j.arme].rel + 0.3); verif("chargeur plein", j.mun[j.arme][0] == n0, j.mun[j.arme])
	await tape(KEY_2); verif("deuxième arme", j.arme == "spas12", j.arme); await attendre(0.7); var n1: int = j.mun[j.arme][0]; souris(MOUSE_BUTTON_LEFT, true); await img(3); souris(MOUSE_BUTTON_LEFT, false); await img(2); verif("fusil à pompe", n1 - j.mun[j.arme][0] == 1); await tape(KEY_3); verif("pistolet", j.arme == "xd"); await tape(KEY_1); await attendre(0.6)
	souris(MOUSE_BUTTON_RIGHT, true); await attendre(0.4); verif("viser", j.vise and j.ads > 0.5, j.ads); souris(MOUSE_BUTTON_RIGHT, false)
	if S.dlg != null: await tape(KEY_1)
	await attendre(0.3); await tape(KEY_F); verif("crier (F)", jeu.criT > 0)
	await tape(KEY_TAB); verif("ouvrir le plan", jeu.etat == "plan"); await bouton("Rez-de-chaussée"); await bouton("Forcé"); verif("régime des perceuses", S.mode == "force" or S.mode == "forcé" or S.mode != "normal", S.mode)
	var ob: Array = jeu.menus.find_children("*", "OptionButton", true, false); verif("ordres à la Troupe", ob.size() == 8, ob.size()); if ob.size(): var a: String = S.crew[2].job; ob[2].item_selected.emit(0); await img(2); verif("ordre donné", S.crew[2].job != a or ob[2].selected == 0, [a, S.crew[2].job])
	await tape(KEY_TAB); verif("fermer le plan", jeu.etat == "jeu")
	await tape(KEY_ESCAPE); verif("pause", jeu.etat == "pause" and get_tree().paused); verif("partie enregistrée", FileAccess.file_exists(Jeu.F)); var t1: float = S.t; await bouton("Reprendre"); verif("reprise", jeu.etat == "jeu" and not get_tree().paused); await attendre(0.5); verif("le temps avance", S.t > t1)
	await tape(KEY_ESCAPE); await bouton("Revenir au titre"); verif("retour au titre", jeu.etat == "titre"); await bouton("Reprendre   "); S = jeu.S; j = jeu.j; await img(4); verif("partie reprise depuis le fichier", jeu.etat == "jeu" and S.act >= 2 and S.masque and absf(S.t - t1) < 5, [S.act, S.t, t1])
	if S.dlg != null: await tape(KEY_1)
	S.pl.sac = 1; S.pl["sacK"] = "s"; await img(3); var ns: int = S.sol.size() if S.has("sol") else -1; await tape(KEY_G); verif("lancer un sac (G)", S.pl.sac == 0, ns); await attendre(0.8)
	jeu.s.finir("jackpot", "essai"); await attendre(3.6); verif("écran de fin", jeu.etat == "fin" and jeu.menus.ou != "", jeu.menus.ou); verif("sauvegarde effacée à la fin", not FileAccess.file_exists(Jeu.F)); await bouton("Refaire"); await bouton("Retour"); verif("retour au titre après la fin", jeu.etat == "titre", jeu.etat)
	print("ESSAI ", ok, " bons, ", mal, " mauvais"); get_tree().quit()
