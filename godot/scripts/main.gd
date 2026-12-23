extends Node3D
var decor: Node3D
func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--robot="): Carte.construire_murs(self); add_child(load("res://outils/robot.gd").new()); return
	RenderingServer.global_shader_parameter_set("courant", 1.0)
	decor = load("res://scripts/decor.gd").new(); decor.name = "Decor"; add_child(decor)
	Carte.construire_murs(self)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--vues="): add_child(load("res://outils/vues.gd").new())
