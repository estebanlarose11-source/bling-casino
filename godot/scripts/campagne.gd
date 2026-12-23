extends Node
## La campagne : l'argent, ce qu'on a volé, la planque et ses améliorations, l'équipe, le plan choisi, les lieux déjà braqués.
## C = tout l'état (nombres, textes, listes) ; il est enregistré tel quel dans user://campagne.dat.
const F := "user://campagne.dat"
signal change

# ───── ce qui se vole : nom, famille, prix de base du receleur, place dans le sac
const OBJ := {
	"bague": {"n": "Bague", "f": "bagues", "v": 320, "p": 0.25}, "bague_saphir": {"n": "Bague saphir", "f": "bagues", "v": 900, "p": 0.25}, "bague_emeraude": {"n": "Bague émeraude", "f": "bagues", "v": 1100, "p": 0.25},
	"collier": {"n": "Collier de perles", "f": "colliers", "v": 1600, "p": 0.5}, "collier_rubis": {"n": "Collier de rubis", "f": "colliers", "v": 4200, "p": 0.5},
	"montre": {"n": "Montre acier", "f": "montres", "v": 1200, "p": 0.25}, "montre_or": {"n": "Montre en or", "f": "montres", "v": 3600, "p": 0.25},
	"diamants": {"n": "Diamants bruts", "f": "diamants", "v": 7500, "p": 0.25}, "lingot": {"n": "Lingot d’or", "f": "lingots", "v": 38000, "p": 2.0},
	"produit": {"n": "Carton d’épicerie", "f": "divers", "v": 38, "p": 1.5}, "bouteille": {"n": "Vin fin", "f": "divers", "v": 24, "p": 0.5}, "champagne": {"n": "Champagne", "f": "divers", "v": 45, "p": 0.5},
	"cartouche": {"n": "Cartouche de cigarettes", "f": "divers", "v": 55, "p": 0.5}, "cartouche_b": {"n": "Cartouche de cigarettes", "f": "divers", "v": 55, "p": 0.5},
	"terminal": {"n": "Terminal de paiement", "f": "divers", "v": 90, "p": 0.5}, "enregistreur": {"n": "Enregistreur vidéo", "f": "divers", "v": 140, "p": 1.0}, "toile": {"n": "Tableau de maître", "f": "divers", "v": 16000, "p": 5.0}}
const FAM := {"bagues": "Bagues", "colliers": "Colliers", "montres": "Montres", "diamants": "Diamants", "lingots": "Lingots d’or", "divers": "Marchandises"}

# ───── la planque : chaque poste et ses niveaux [prix, valeur, ce que ça change]
const AM := {
	"coffre": {"n": "Coffre-fort", "d": "La moitié de ce qui dépasse sa capacité disparaît : des billets sous un matelas, ça ne reste pas.", "lv": [[0, 20000, "20 000 €"], [6000, 100000, "100 000 €"], [55000, 500000, "500 000 €"], [320000, 3000000, "3 millions"], [2000000, 25000000, "25 millions"], [12000000, 120000000, "120 millions"]]},
	"ecrins": {"n": "Coffre à bijoux", "d": "Bijoux, montres, diamants et lingots attendent ici le coup de fil au bijoutier.", "lv": [[0, 12, "12 pièces"], [5000, 40, "40 pièces"], [45000, 90, "90 pièces"], [280000, 180, "180 pièces"], [1500000, 400, "400 pièces"]]},
	"cameras": {"n": "Ordinateurs", "d": "Pixel met les caméras en boucle depuis la planque.", "lv": [[0, 35, "Caméras coupées 35 s"], [2500, 65, "Caméras coupées 65 s"], [16000, 110, "Caméras coupées 1 min 50"], [95000, 170, "Caméras coupées 2 min 50"], [550000, 260, "Caméras coupées 4 min 20"], [3200000, 420, "Caméras coupées 7 min"]]},
	"antenne": {"n": "Antenne et brouilleur", "d": "Quand quelqu’un donne l’alerte, Pixel retient l’appel à la police.", "lv": [[0, 15, "Alerte retardée 15 s"], [3000, 35, "Alerte retardée 35 s"], [18000, 60, "Alerte retardée 1 min"], [110000, 95, "Alerte retardée 1 min 35"], [600000, 140, "Alerte retardée 2 min 20"], [3500000, 210, "Alerte retardée 3 min 30"]]},
	"decodeur": {"n": "Décodeur", "d": "Pixel ouvre à distance les serrures et les coffres que la perceuse ne peut pas toucher.", "lv": [[0, 0, "Aucun code"], [4000, 1, "Caisses et serrures électriques"], [28000, 2, "Coffres électroniques"], [160000, 3, "Coffres annexes, même dans les lieux déjà braqués"], [900000, 4, "Deux fois plus vite, et des coffres de la banque"], [5000000, 5, "Trois fois plus vite"]]},
	"outils": {"n": "Établi", "d": "Perceuse, pied-de-biche, coupe-verre.", "lv": [[0, 1.0, "Perceuse de bricolage"], [3500, 1.35, "Foret au carbure : +35 %"], [24000, 1.8, "Coupe-verre silencieux, perceuse +80 %"], [140000, 2.5, "Perceuse industrielle : 2,5 fois plus vite"], [950000, 3.4, "Lance thermique : 3,4 fois plus vite"]]},
	"sac": {"n": "Sac", "d": "Plus de place, plus de butin à chaque voyage.", "lv": [[0, 12, "Sac de sport : 12 kg"], [1500, 18, "Grand sac : 18 kg"], [11000, 26, "Sac renforcé : 26 kg"], [75000, 36, "Sac de déménageur : 36 kg"], [420000, 50, "Sac de l’armée : 50 kg"]]},
	"gilet": {"n": "Protection", "d": "Ce que tu portes sous le bleu de travail.", "lv": [[0, 25, "Blouson épais"], [4000, 60, "Gilet léger"], [38000, 100, "Gilet lourd"]]},
	"garage": {"n": "Voiture", "d": "Le coffre de la voiture et ses chances de semer la police.", "lv": [[0, 0, "Berline d’occasion"], [14000, 1, "Pick-up : +1 sac, plus robuste"], [160000, 2, "Coupé sport : +2 sacs, presque insemable"]]},
	"contacts": {"n": "Carnet d’adresses", "d": "De meilleurs acheteurs pour tout ce que tu voles.", "lv": [[0, 0.0, "Prix de base"], [9000, 0.10, "Reventes +10 %"], [120000, 0.20, "Reventes +20 %"], [850000, 0.32, "Reventes +32 %"]]}}
const ARSENAL := {"xd": 0, "scorpion": 7500, "spas12": 20000, "m4a1": 60000, "ak74": 85000}

# ───── l'équipe : part du butin, avance à payer à chaque casse, qualité
const GENS := {
	"ferraille": {"n": "Ferraille", "m": "perceur", "part": 6, "avance": 200, "q": 0.8, "mod": "Construction_Male_02", "arme": "xd", "d": "Lent, mais il ne coûte presque rien."},
	"enclume": {"n": "Enclume", "m": "perceur", "part": 11, "avance": 2500, "q": 1.3, "mod": "Construction_Male_02", "arme": "scorpion", "d": "Vingt ans de serrures. Sa perceuse tombe rarement en panne."},
	"marteau": {"n": "Marteau", "m": "perceur", "part": 18, "avance": 20000, "q": 2.0, "mod": "Construction_Male_02", "arme": "spas12", "d": "Le meilleur. Deux fois plus vite, jamais de panne."},
	"bitume": {"n": "Bitume", "m": "conducteur", "part": 5, "avance": 200, "q": 0.8, "mod": "Male_Adult_08", "arme": "xd", "d": "Ancien livreur. 3 sacs dans la voiture."},
	"machiniste": {"n": "Le Machiniste", "m": "conducteur", "part": 10, "avance": 2500, "q": 1.3, "mod": "Male_Adult_02", "arme": "xd", "d": "Connaît chaque ruelle de Valmère. 4 sacs."},
	"mistral": {"n": "Mistral", "m": "conducteur", "part": 17, "avance": 20000, "q": 2.0, "mod": "Female_Adult_05", "arme": "xd", "d": "Pilote de rallye. Personne ne l’a jamais rattrapée. 6 sacs."},
	"meche": {"n": "Mèche", "m": "tireur", "part": 5, "avance": 200, "q": 0.75, "mod": "Construction_Female_01", "arme": "xd", "d": "Débutante. Elle fait surtout peur aux clients."},
	"rempart": {"n": "Rempart", "m": "tireur", "part": 10, "avance": 2500, "q": 1.15, "mod": "Construction_Male_02", "arme": "ak74", "d": "Ancien garde du corps. Il encaisse et il couvre."},
	"balcon": {"n": "Le Balcon", "m": "tireur", "part": 17, "avance": 20000, "q": 1.7, "mod": "Construction_Female_01", "arme": "m4a1", "d": "Tireuse d’élite. Elle vise les jambes et ne rate pas."}}
const METIERS := {"perceur": ["Perceur", "Perce les coffres pendant que tu t’occupes du reste"], "conducteur": ["Conducteur", "T’attend moteur tournant et sème la police"], "tireur": ["Tireur", "Tient les gens et te couvre contre la police"]}

# ───── les lieux
const LIEUX := {
	"epicerie": {"n": "Épicerie des Halles", "et": 1, "but": "2 000 à 15 000 €", "prep": 0, "equipe": 0, "x": 0.33, "y": 0.60, "d": "Un comptoir, une caisse, un petit coffre dans la réserve. Tu peux y aller seul.", "seuils": 4000},
	"bijouterie": {"n": "Aurèle & Fils, joailliers", "et": 3, "but": "80 000 € à 1,4 million", "prep": 5000, "equipe": 1, "x": 0.56, "y": 0.36, "d": "Huit vitrines, un vigile armé, une chambre forte. Il faut au moins un équipier.", "seuils": 150000},
	"banque": {"n": "Banque Centrale de Valmère", "et": 5, "but": "jusqu’à 104 millions", "prep": 250000, "equipe": 3, "x": 0.72, "y": 0.56, "d": "Le grand braquage, en cinq actes. Toute la Troupe, tes trois spécialistes en tête.", "seuils": 40000000},
	"tabac": {"n": "Tabac du Port", "et": 1, "x": 0.18, "y": 0.78, "bientot": true}, "station": {"n": "Station-service Est", "et": 2, "x": 0.90, "y": 0.47, "bientot": true}, "galerie": {"n": "Galerie Montclar", "et": 3, "x": 0.44, "y": 0.20, "bientot": true}, "joaillier": {"n": "Horlogerie Vauban", "et": 3, "x": 0.64, "y": 0.78, "bientot": true}, "casino": {"n": "Le Casino du Lac", "et": 4, "x": 0.12, "y": 0.34, "bientot": true}, "musee": {"n": "Musée des Beaux-Arts", "et": 5, "x": 0.82, "y": 0.84, "bientot": true}}
## les trois décisions, trois choix chacune
const PLAN := {
	"petit": {
		"arr": {"client": ["En client", "Par la grande porte, visage découvert. Tu repères tout avant de mettre le masque."], "derriere": ["Par la ruelle", "Tu crochètes la porte de derrière. Personne ne te voit entrer, le coffre est juste à côté."], "force": ["En force", "Masqué dès la rue. Tout le monde a peur, mais l’alerte part plus vite."]},
		"man": {"discret": ["Discret", "Pixel coupe les caméras et l’alerte est retenue plus longtemps. Il ne faut pas tirer."], "menace": ["Menaçant", "Le patron obéit : il ouvre la caisse et donne le code presque à coup sûr."], "eclair": ["Éclair", "Tout va 40 % plus vite. La police aussi."]},
		"sor": {"pied": ["À pied", "Par les ruelles, avec un seul sac. Dur à suivre."], "voiture": ["Ta voiture", "Garée derrière : 2 sacs. C’est toi qui conduis."], "chauffeur": ["Le conducteur", "Moteur tournant : beaucoup plus de sacs. Il faut l’avoir engagé."]}},
	"banque": {
		"arr": {"client": ["En clients", "Par le hall, comme tout le monde. Le plus de temps pour repérer."], "techniciens": ["En techniciens", "Le brouilleur est déjà posé et les vigiles vous croient de la maintenance."], "quai": ["Par le quai", "La quatrième perceuse est déjà dedans, et les rails du chariot aussi."]},
		"man": {"discret": ["En finesse", "Confiance +20 : les otages restent calmes."], "culot": ["Au culot", "La police met 2 minutes de plus à comprendre."], "force": ["En force", "Perceuses 20 % plus rapides, mais Pression +15."]},
		"sor": {"tunnel": ["Le tunnel", "Le mur est déjà creusé à moitié."], "fourgons": ["Les fourgons", "Le quai est prêt : l’eau et les rails sont posés."], "helico": ["L’hélicoptère", "Payé d’avance : il attend votre signal."]}}}
const ORDRE := {"petit": {"arr": "Comment on arrive", "man": "Comment on procède", "sor": "Comment on repart"}, "banque": {"arr": "Comment on arrive", "man": "Comment on procède", "sor": "Comment on repart"}}

var C: Dictionary
var essai := false   # essais automatiques : rien n'est enregistré
func _ready() -> void: C = neuve(); charger()
func neuve() -> Dictionary:
	return {"v": 1, "argent": 300, "stock": {}, "niv": {"coffre": 0, "ecrins": 0, "cameras": 0, "antenne": 0, "decodeur": 0, "outils": 0, "sac": 0, "gilet": 0, "garage": 0, "contacts": 0}, "armes": ["xd"], "prises": [],
		"cible": "epicerie", "plan": {"petit": {"arr": "client", "man": "menace", "sor": "pied"}, "banque": {"arr": "client", "man": "discret", "sor": "tunnel"}}, "equipe": {"perceur": "", "conducteur": "", "tireur": ""}, "prison": {}, "faits": {}, "vigi": {}, "etoiles": {}, "records": {},
		"cours": {"bagues": 1.0, "colliers": 1.0, "montres": 1.0, "diamants": 1.0, "lingots": 1.0, "divers": 1.0}, "nego": false, "jour": 1, "gagne": 0.0, "casses": 0, "rates": 0, "vu": {}}
func charger() -> void:
	if not FileAccess.file_exists(F): return
	var f := FileAccess.open(F, FileAccess.READ); var d = f.get_var() if f else null
	if d is Dictionary and d.get("v", 0) == 1:
		var n := neuve()
		for k in d: n[k] = d[k]
		for k in neuve().niv: if not n.niv.has(k): n.niv[k] = 0
		C = n
func garder() -> void:
	change.emit()
	if essai: return
	var f := FileAccess.open(F, FileAccess.WRITE); if f: f.store_var(C)
func commencee() -> bool: return C.casses > 0 or C.rates > 0 or C.vu.size() > 0
func recommencer() -> void: C = neuve(); garder()

# ───── petits outils
static func eur(x: float) -> String:
	var n := int(absf(roundf(x))); var s := str(n); var r := ""
	for i in s.length():
		if i > 0 and (s.length() - i) % 3 == 0: r += " "
		r += s[i]
	return ("−" if x < 0 and n else "") + r + " €"
static func gros(x: float) -> String:   # montant court : 12 500 €, 1,25 M€
	return "%s M€" % str(snappedf(x / 1e6, 0.01)).trim_suffix(".0").replace(".", ",") if absf(x) >= 1e6 else eur(x)
func niv(k: String) -> int: return int(C.niv[k])
func val(k: String) -> float: return float(AM[k].lv[niv(k)][1])
func prix(k: String) -> float: return float(AM[k].lv[niv(k) + 1][0]) if niv(k) + 1 < AM[k].lv.size() else -1.0
func ameliorer(k: String) -> bool:
	var p := prix(k)
	if p < 0 or C.argent < p: return false
	C.argent -= p; C.niv[k] += 1; garder(); return true
func acheter(a: String) -> bool:
	if a in C.armes or C.argent < ARSENAL[a]: return false
	C.argent -= ARSENAL[a]; C.armes.append(a); prendre(a); garder(); return true
func prendre(a: String) -> void:   # deux armes longues au plus, le XD est toujours dans la poche
	if a in C.prises: C.prises.erase(a)
	elif a != "xd": C.prises.push_front(a); C.prises.resize(mini(2, C.prises.size()))
	garder()
static func bijou(k: String) -> bool: return OBJ[k].f != "divers"
func pieces() -> int:
	var n := 0
	for k in C.stock: if bijou(k): n += int(C.stock[k])
	return n
func cote(k: String) -> float: return OBJ[k].v * C.cours[OBJ[k].f] * (1.0 + val("contacts"))
func valeur(f := "") -> float:   # ce que rapporterait la vente d'une famille (ou de tout)
	var s := 0.0
	for k in C.stock: if f == "" or OBJ[k].f == f: s += C.stock[k] * cote(k)
	return s
func combien(f: String) -> int:
	var n := 0
	for k in C.stock: if OBJ[k].f == f: n += int(C.stock[k])
	return n
func place() -> float: return maxf(0, val("coffre") - C.argent)

## vendre une famille : l'argent entre dans le coffre, jamais plus que sa capacité (on garde le reste des pièces)
func vendre(f: String) -> Dictionary:
	var t := 0.0; var n := 0
	for k in C.stock.keys():
		if OBJ[k].f != f: continue
		var c := cote(k); var peut := mini(int(C.stock[k]), int(floorf((place() - t) / c)) if c > 0 else 0)
		if peut <= 0: continue
		t += peut * c; n += peut; C.stock[k] -= peut
		if C.stock[k] <= 0: C.stock.erase(k)
	t = roundf(t); C.argent += t; C.gagne += t; garder(); return {"n": n, "t": t, "reste": combien(f)}
func negocier(gens := true) -> bool:   # une seule tentative par coup de fil : +12 % ou −8 %
	if C.nego: return false
	C.nego = true; var ok := randf() < 0.55
	for f in C.cours: if (f != "divers") == gens: C.cours[f] = clampf(C.cours[f] * (1.12 if ok else 0.92), 0.6, 1.6)
	garder(); return ok

# ───── l'équipe
func membre(m: String) -> Dictionary: var id: String = C.equipe[m]; return GENS[id] if id else {}
func engages() -> Array: return C.equipe.values().filter(func(i): return i != "")
func engager(id: String) -> void:
	var m: String = GENS[id].m; C.equipe[m] = "" if C.equipe[m] == id else id
	if m == "conducteur" and C.equipe[m] == "" and C.plan.petit.sor == "chauffeur": C.plan.petit.sor = "voiture"
	garder()
func part() -> int:
	var n := 0
	for i in engages(): n += int(GENS[i].part)
	return mini(60, 30 + n / 2) if C.cible == "banque" else n   # à la banque, toute la Troupe a sa part
func avance() -> float:
	var n: float = LIEUX[C.cible].get("prep", 0)
	for i in engages(): n += GENS[i].avance
	return n
func caution(id: String) -> float: return GENS[id].avance * 3.0 + 800.0
func liberer(id: String) -> bool:
	if C.argent < caution(id): return false
	C.argent -= caution(id); C.prison.erase(id); garder(); return true

# ───── le plan
func genre(l := "") -> String: return "banque" if (l if l else C.cible) == "banque" else "petit"
func choix(k: String) -> String: return C.plan[genre()][k]
func choisir(k: String, v: String) -> bool:
	if k == "sor" and v == "chauffeur" and C.equipe.conducteur == "": return false
	C.plan[genre()][k] = v; garder(); return true
func vigi(l: String) -> int: return int(C.vigi.get(l, 0))
func manque() -> String:   # pourquoi on ne peut pas partir
	var l: Dictionary = LIEUX[C.cible]
	if l.get("bientot", false): return "Ce lieu n’est pas encore prêt"
	var n := engages().size()
	if n < l.equipe: return "Il faut engager %s" % ("au moins un équipier" if l.equipe == 1 else "un perceur, un conducteur et un tireur")
	if C.cible == "banque" and int(C.etoiles.get("bijouterie", 0)) < 1: return "Réussis d’abord la bijouterie"
	if C.argent < avance(): return "Il manque %s pour préparer le coup" % eur(avance() - C.argent)
	return ""
func partir() -> void:
	C.argent -= avance(); garder()
## tout ce que le casse doit savoir de la planque
func options() -> Dictionary:
	var p: Dictionary = C.plan[genre()]
	return {"lieu": C.cible, "arr": p.arr, "man": p.man, "sor": p.sor, "equipe": C.equipe.duplicate(), "niv": C.niv.duplicate(), "vigi": vigi(C.cible), "fait": int(C.faits.get(C.cible, 0)), "diff": Reglages.v.diff, "court": false}

# ───── retour de braquage
## res = {lieu, ok, cash, objets:{k:n}, etoiles, pris:[ids], bruit, video, reste}
func encaisser(res: Dictionary) -> Dictionary:
	var B := {"lieu": res.lieu, "ok": res.ok, "why": res.get("why", ""), "brut": 0.0, "part": 0, "cash": 0.0, "objets": {}, "perdu": 0.0, "brade": 0.0, "caution": 0.0, "etoiles": int(res.get("etoiles", 0)), "nouv": 0, "bonus": 0.0, "pris": res.get("pris", []), "notes": res.get("notes", [])}
	var l: String = res.lieu; C.jour += 1; C.nego = false
	for f in C.cours: C.cours[f] = clampf(C.cours[f] + randf_range(-0.16, 0.16) + (1.0 - C.cours[f]) * 0.35, 0.72, 1.35)
	for id in C.prison.keys(): C.prison[id] -= 1; if C.prison[id] <= 0: C.prison.erase(id)
	for id in B.pris: C.prison[id] = 3; for m in C.equipe: if C.equipe[m] == id: C.equipe[m] = ""
	if C.equipe.conducteur == "" and C.plan.petit.sor == "chauffeur": C.plan.petit.sor = "voiture"
	for k in C.vigi: if k != l: C.vigi[k] = maxi(0, C.vigi[k] - 1)
	B.arrete = res.get("arrete", true)
	if not res.ok and not B.arrete: garder(); return B
	if not res.ok:
		B.caution = roundf(clampf(C.argent * 0.12, minf(C.argent, 150), 400000)); C.argent -= B.caution; C.rates += 1; C.vigi[l] = mini(4, vigi(l) + 1); garder(); return B
	var p := part() if not res.has("part") else int(res.part); B.part = p; var g := 1.0 - p / 100.0; B.brut = res.cash
	for k in res.objets: B.brut += res.objets[k] * cote(k)
	var cash := roundf(res.cash * g); B.cash = cash; var e := int(C.etoiles.get(l, 0))
	if B.etoiles > e: B.nouv = B.etoiles - e; C.etoiles[l] = B.etoiles; B.bonus = roundf(B.nouv * LIEUX[l].seuils * 0.15); cash += B.bonus
	var dedans := minf(cash, place()); var trop := cash - dedans; B.brade = trop - roundf(trop * 0.5); C.argent += cash - B.brade; C.gagne += cash - B.brade
	var libre := int(val("ecrins")) - pieces(); var L: Array = res.objets.keys(); L.sort_custom(func(a, b): return OBJ[a].v > OBJ[b].v); B.trop = 0
	for k in L:
		var n := int(res.objets[k]); var garde := n - int(floorf(n * p / 100.0 + randf())) if p else n
		if bijou(k):
			var peut := mini(garde, maxi(0, libre)); B.trop += garde - peut; B.perdu += (garde - peut) * cote(k); garde = peut; libre -= peut
		if garde > 0: C.stock[k] = int(C.stock.get(k, 0)) + garde; B.objets[k] = garde
	C.faits[l] = int(C.faits.get(l, 0)) + 1; C.casses += 1; C.records[l] = maxf(C.records.get(l, 0.0), B.brut); C.vigi[l] = mini(4, vigi(l) + (0 if res.get("propre", false) else (2 if res.get("bruit", false) else 1)))
	garder(); return B
