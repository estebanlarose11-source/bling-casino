class_name Tenues extends RefCounted
## La garde-robe : tenues et masques. À chaque casse, toute l'équipe change de tête.
## Une tenue = des modèles [homme…] et [femme…] ; « modèle|couleur » prend une combinaison repeinte (assets/persos/var).
const DEBUT := ["combi", "rue", "costume"]
const MDEBUT := ["papier", "cagoules"]
const TENUES := {
	"rue": {"n": "En civil", "prix": 0, "d": "Capuches, jeans et vestes. Rien à signaler.", "h": ["Male_Adult_18", "Male_Adult_04", "Male_Adult_13", "Male_Adult_10", "Male_Adult_17"], "f": ["Female_Adult_13", "Female_Adult_09", "Female_Adult_04"]},
	"combi": {"n": "Combinaisons bleu nuit", "prix": 0, "d": "La tenue de la Troupe, celle du premier soir.", "h": ["Construction_Male_02"], "f": ["Construction_Female_01"]},
	"costume": {"n": "Costume et cravate", "prix": 0, "d": "On braque, mais on reste chic.", "h": ["Business_Male_01", "Business_Male_03", "Business_Male_05", "Business_Male_02"], "f": ["Business_Female_01", "Business_Female_04"]},
	"rouges": {"n": "Combinaisons rouges", "prix": 900, "d": "Impossible de les rater. C’est un peu le but.", "h": ["Construction_Male_02|rouge"], "f": ["Construction_Female_01|rouge"]},
	"chantier": {"n": "Équipe de chantier", "prix": 1500, "d": "Avec un gilet fluo, personne ne pose de questions.", "h": ["Construction_Male_07", "Construction_Male_08", "Construction_Male_04"], "f": ["Construction_Female_01|orange"]},
	"noirs": {"n": "Tout en noir", "prix": 2500, "d": "Le classique des cambrioleurs. Il amincit.", "h": ["Construction_Male_02|noir"], "f": ["Construction_Female_01|noir"]},
	"livreurs": {"n": "Livreurs", "prix": 4000, "d": "« Un colis pour vous. Enfin, pour nous. »", "h": ["Delivery_Male_01", "Construction_Male_02|gris"], "f": ["Construction_Female_01|gris"]},
	"blouses": {"n": "Bloc opératoire", "prix": 7500, "d": "L’opération du coffre s’est très bien passée.", "h": ["Medical_Male_04", "Medical_Male_05"], "f": ["Medical_Female_01"]},
	"arbitres": {"n": "Arbitres", "prix": 12000, "d": "Carton rouge pour le bijoutier.", "h": ["Sports_Male_02", "Sports_Male_03"], "f": ["Sports_Female_02"]},
	"secours": {"n": "Ambulanciers", "prix": 20000, "d": "Ils arrivent toujours avant la police.", "h": ["Medical_Male_02", "Medical_Male_03"], "f": ["Medical_Female_03", "Medical_Female_02"]},
	"pompiers": {"n": "Pompiers", "prix": 38000, "d": "Il n’y a pas le feu. Enfin, pas encore.", "h": ["Fire_Male_01", "Fire_Male_03", "Fire_Male_02"], "f": ["Fire_Female_01", "Fire_Female_02"]},
	"vigiles": {"n": "Agents de sécurité", "prix": 60000, "d": "Qui surveille les surveillants ?", "h": ["Security_Male_01"], "f": ["Security_Female_01"]},
	"pilotes": {"n": "Équipage de ligne", "prix": 110000, "d": "Embarquement immédiat, départ sans retour.", "h": ["Pilot_Male_01"], "f": ["Pilot_Female_01"]},
	"commando": {"n": "Commando", "prix": 240000, "d": "Treillis complet. La police réfléchit à deux fois.", "h": ["Military_Male_01", "Military_Male_03"], "f": ["Military_Female_01"]}}
## familles de masques ; « + » : le masque se porte avec la capuche
const MASQUES := {
	"papier": {"n": "Sacs en papier", "prix": 0, "d": "Quatre sacs de courses et un feutre. Il faut bien commencer.", "m": ["papier1", "papier2", "papier3", "papier4"]},
	"cagoules": {"n": "Cagoules", "prix": 0, "d": "Tricotées main, certaines avec un pompon.", "m": ["cagoule1", "cagoule3", "cagoule2", "cagoule4", "cagoule5"]},
	"porcelaine": {"n": "Porcelaine", "prix": 1200, "d": "Les masques de théâtre de la Troupe : blanc, noir, rouge et or.", "m": ["+masque", "+porc3", "+masque2", "+porc4", "+porc5"]},
	"zoo": {"n": "Le zoo", "prix": 2200, "d": "Lapin, cochon, loup, ours, panda et renard.", "m": ["lapin", "cochon", "loup", "panda", "ours", "renard"]},
	"clowns": {"n": "Le cirque", "prix": 5000, "d": "Personne ne rit.", "m": ["clown1", "clown4", "clown2", "clown3"]},
	"noel": {"n": "Noël", "prix": 9000, "d": "Cette année, il vient reprendre les cadeaux.", "m": ["perenoel", "renne", "lutin", "neige"]},
	"catch": {"n": "Les catcheurs", "prix": 18000, "d": "Venus tout droit du ring.", "m": ["lutteur1", "lutteur2", "lutteur3", "lutteur4"]},
	"cauchemar": {"n": "Cauchemars", "prix": 45000, "d": "Crâne, citrouille, diable et fantôme.", "m": ["crane", "citrouille", "diable", "fantome"]},
	"metal": {"n": "Métal", "prix": 95000, "d": "Hockey, soudeur, masque à gaz et casque de moto.", "m": ["hockey", "gaz", "soudeur", "moto"]}}

## la tenue du prochain casse : celle qu'on a choisie, ou une surprise, jamais la même que la dernière fois
static func tirer(C: Dictionary) -> Dictionary:
	var r := {}
	for q in [["tenue", "tenues", 0], ["masque", "masques", 1]]:
		var k: String = C[q[0]]; var L: Array = C[q[1]]
		if k == "" or not k in L: var L2 := L.filter(func(x): return x != C.der[q[2]]); k = (L2 if L2.size() else L).pick_random()
		r[q[0]] = k; C.der[q[2]] = k
	r.g = randi() % 60; return r
## la première fois, à la banque, et quand rien n'est choisi
static func defaut(g := 0) -> Dictionary: return {"tenue": "combi", "masque": "porcelaine", "g": g}
## ce que porte la personne n° i : [modèle, couleur, masque]
static func habit(l: Dictionary, i: int, femme: bool) -> Array:
	var T: Dictionary = TENUES[l.tenue]; var L: Array = T.f if femme else T.h; var M: Array = MASQUES[l.masque].m; var g := int(l.get("g", 0)); var q: String = L[(i + g) % L.size()]
	return [q.get_slice("|", 0), q.get_slice("|", 1) if "|" in q else "", M[(i + g) % M.size()]]
static var _tex := {}
static func teindre(p: Node, mod: String, coul: String) -> void:
	if coul == "": return
	var f := "res://assets/persos/var/%s_%s.webp" % [mod, coul]; if not _tex.has(f): _tex[f] = load(f)
	for m: MeshInstance3D in p.find_children("*", "MeshInstance3D", true, false): if m.skin != null: for k in m.mesh.get_surface_count(): var a: Material = m.get_active_material(k); if a is BaseMaterial3D: a = a.duplicate(); a.albedo_texture = _tex[f]; m.set_surface_override_material(k, a)
