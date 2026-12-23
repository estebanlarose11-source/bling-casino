extends Node
## Tous les réglages et les textes du jeu
const CREW := [
	{"id": "marteau","n": "Marteau","job": "percer","role": "Perceur","arme": "spas12","mod": "h","moral": 72},
	{"id": "enclume","n": "Enclume","job": "percer","role": "Perceur","arme": "ak74","mod": "h","moral": 68},
	{"id": "velours","n": "Velours","job": "otages","role": "Otages","arme": "xd","mod": "f","moral": 76},
	{"id": "ferraille","n": "Ferraille","job": "otages","role": "Otages","arme": "ak74","mod": "h","moral": 66},
	{"id": "tenor","n": "Le Ténor","job": "negocier","role": "Négociateur","arme": "xd","mod": "h","moral": 74},
	{"id": "pixel","n": "Pixel","job": "hack","role": "Hackeuse","arme": "scorpion","mod": "f","moral": 70},
	{"id": "machiniste","n": "Le Machiniste","job": "logistique","role": "Logistique","arme": "xd","mod": "h","moral": 70},
	{"id": "balcon","n": "Le Balcon","job": "guet","role": "Guetteur","arme": "m4a1","mod": "f","moral": 71}]
const JOBS := {
	"percer": {"n": "Percer","d": "Installe, répare et refroidit 2 perceuses"},
	"otages": {"n": "Garder les otages","d": "Calme, soigne et attache"},
	"negocier": {"n": "Négocier","d": "Tient la ligne avec la police"},
	"hack": {"n": "Hacker","d": "Caméras, pièges à encre, alertes"},
	"logistique": {"n": "Transporter","d": "Chariot : 6 sacs par voyage"},
	"guet": {"n": "Faire le guet","d": "Voit venir les assauts, protège le hall"},
	"barricader": {"n": "Barricader","d": "6 accès, 20 s chacun"},
	"tunnel": {"n": "Ouvrir le tunnel","d": "Une perceuse sur le mur, 3 min"},
	"repos": {"n": "Se reposer","d": "Fait baisser la fatigue"}}
const SPEC := {
	"marteau": ["percer","tunnel"],
	"enclume": ["percer","tunnel"],
	"velours": ["otages"],
	"ferraille": ["otages","barricader"],
	"tenor": ["negocier"],
	"pixel": ["hack"],
	"machiniste": ["logistique","barricader"],
	"balcon": ["guet","barricader"]}
const KIND := {
	"s": {"n": "Coffre standard","t": 60,"sacs": 1,"v": 1},
	"r": {"n": "Coffre renforcé","t": 120,"sacs": 2,"v": 1},
	"o": {"n": "Coffre d’or","t": 240,"sacs": 4,"v": 2}}
const MODES := {
	"doux": {"n": "Doux","v": 0.7,"h": 0.2,"p": 0},
	"normal": {"n": "Normal","v": 1,"h": 0.5,"p": 0},
	"force": {"n": "Forcé","v": 1.5,"h": 1.5,"p": 1}}
const EXITS := {
	"tunnel": {"n": "Tunnel technique","cap": 88,"d": "Mur percé. Calme, mais long à charger.","x": 8,"y": -5,"z": 56,"rate": 3.2},
	"fourgons": {"n": "Fourgons blindés","cap": 50,"d": "50 sacs, il faut 2 équipiers valides. Poursuite.","x": 12.2,"y": -5,"z": -12.6,"rate": 0},
	"otages": {"n": "Sortir parmi les otages","cap": 12,"d": "12 sacs. Confiance 60 et 8 otages.","x": 0,"y": 0,"z": 17.5,"rate": 3},
	"helico": {"n": "Hélicoptère négocié","cap": 25,"d": "25 sacs. 2 promesses tenues, Pression sous 60.","x": 19,"y": 4.6,"z": 17,"rate": 5}}
const DIFF := {
	"facile": {"n": "Répétition","dmg": 0.55,"press": 0.75,"aim": 0.75},
	"normal": {"n": "Première","dmg": 0.7,"press": 1,"aim": 1},
	"dur": {"n": "Gala","dmg": 1.25,"press": 1.2,"aim": 1.2}}
const ARMES := {
	"xd": {"n": "Springfield XD 9 mm","mag": 16,"res": 64,"dmg": 34,"rpm": 380,"auto": 0,"spr": 0.012,"rec": 0.016,"rel": 1.5,"pel": 1,"bruit": 1,"peur": 1.0},
	"m4a1": {"n": "Colt M4A1","mag": 30,"res": 180,"dmg": 30,"rpm": 750,"auto": 1,"spr": 0.013,"rec": 0.01,"rel": 2.6,"pel": 1,"bruit": 2,"peur": 1.35},
	"ak74": {"n": "AK-74M","mag": 30,"res": 180,"dmg": 36,"rpm": 620,"auto": 1,"spr": 0.017,"rec": 0.014,"rel": 2.6,"pel": 1,"bruit": 2,"peur": 1.35},
	"spas12": {"n": "Franchi SPAS-12","mag": 8,"res": 40,"dmg": 17,"rpm": 130,"auto": 0,"spr": 0.05,"rec": 0.045,"rel": 3.6,"pel": 8,"bruit": 3,"peur": 1.5},
	"scorpion": {"n": "CZ Scorpion Evo 3","mag": 30,"res": 180,"dmg": 24,"rpm": 1050,"auto": 1,"spr": 0.016,"rec": 0.007,"rel": 2.4,"pel": 1,"bruit": 1,"peur": 1.2},
	"p38": {"n": "Walther P38","mag": 8,"res": 24,"dmg": 26,"rpm": 260,"auto": 0,"spr": 0.017,"rec": 0.021,"rel": 1.9,"pel": 1,"bruit": 1,"peur": 0.85},
	"kdw": {"n": "MPA 30 SST","mag": 30,"res": 120,"dmg": 20,"rpm": 480,"auto": 0,"spr": 0.024,"rec": 0.013,"rel": 2.3,"pel": 1,"bruit": 1,"peur": 1.1},
	"saiga": {"n": "Saiga-9 silencieuse","mag": 30,"res": 150,"dmg": 27,"rpm": 420,"auto": 0,"spr": 0.012,"rec": 0.009,"rel": 2.4,"pel": 1,"bruit": 0,"peur": 1.2},
	"deagle": {"n": "Desert Eagle .50","mag": 7,"res": 35,"dmg": 82,"rpm": 170,"auto": 0,"spr": 0.013,"rec": 0.05,"rel": 1.9,"pel": 1,"bruit": 2,"peur": 1.35},
	"sniper": {"n": "Carabine à lunette .308","mag": 5,"res": 25,"dmg": 175,"rpm": 45,"auto": 0,"spr": 0.002,"rec": 0.06,"rel": 3.2,"pel": 1,"bruit": 3,"peur": 1.45}}
## les chiffres des armes que tu portes (accessoires et sang-froid compris), remplis au début de chaque coup
static var mienne := {}
static func arme(id: String) -> Dictionary: return mienne.get(id, ARMES[id])
const DLG := {
	"ronde": {"who": "Un vigile","txt": "Vous n’êtes pas sur ma liste de maintenance. Vous faites quoi ici ?","o": [["Le convaincre","60 % de réussite","rondeBluff"],["L’isoler discrètement","Un équipier occupé 15 s","rondeIsoler"],["Le frapper","Peur +15","rondeFrapper"]],"t": 20,"def": 0},
	"portique": {"who": "Le Machiniste","txt": "Le portique vient de sonner sur la caisse à outils. On grille un brouilleur ou on laisse des pièces ?","o": [["Utiliser le brouilleur","1 charge en moins","portEcm"],["Abandonner les pièces","4 pièces de rechange en moins","portPieces"]],"t": 20,"def": 1},
	"malaise": {"who": "Velours","txt": "Le vieux vigile fait un malaise. C’est le cœur. Qu’est-ce qu’on fait ?","o": [["Le soigner","Confiance +15, Velours occupée 60 s","malSoin"],["Le libérer","Pression −10, un otage en moins","malLibre"],["L’ignorer","40 % de risque de décès","malRien"]],"t": 25,"def": 2},
	"direct": {"who": "Pixel","txt": "Quelqu’un filme en direct depuis le hall. Douze mille personnes nous regardent.","o": [["Fouiller tout le monde","Confiance −10, direct coupé","dirFouille"],["Parler au public","Pression −5, le siège arrive 1 min plus tôt","dirPublic"]],"t": 25,"def": 0},
	"courant": {"who": "Pixel","txt": "Ils ont coupé le courant du quartier. Les perceuses vont lâcher.","o": [["Groupe électrogène","Bruyant : Pression +5","curGroupe"],["Tenir sur batterie","2 perceuses seulement pendant 3 min","curBatt"]],"t": 20,"def": 0},
	"encre": {"who": "Enclume","txt": "Ce coffre est piégé à l’encre. Si on l’ouvre comme ça, les billets sont fichus.","o": [["Envoyer Pixel","40 s de désamorçage","encPixel"],["Ouvrir quand même","Ses sacs perdent la moitié de leur valeur","encOuvre"]],"t": 20,"def": 1},
	"or": {"who": "Enclume","txt": "On perce des tirelires alors que l’or est là, derrière la grille. Laisse-moi y aller.","o": [["D’accord, va à l’or","Moral +8, coffres d’or en priorité","orOui"],["On suit le plan","Moral −12, Enclume peut désobéir","orNon"]],"t": 20,"def": 1},
	"ultimatum": {"who": "Commissaire Varga","txt": "Cinq otages dehors dans trois minutes. Après, je ne retiens plus personne.","o": [["Accepter","5 otages libérés, Pression −20","ultOui"],["Négocier à trois","50 % de réussite","ultNego"],["Refuser","Pression +15","ultNon"]],"t": 30,"def": 2},
	"medecin": {"who": "Velours","txt": "Le médecin qu’ils nous ont envoyé… ses chaussures. Ce sont des rangers de police.","o": [["Le démasquer","Un accès sauvé, Peur +5","medDem"],["Le laisser faire","Risque : un accès ouvert à la prochaine vague","medRien"]],"t": 20,"def": 1},
	"eau": {"who": "Le Machiniste","txt": "Le tunnel prend l’eau. On ne passera pas avec tout ça.","o": [["Pomper","2 min sans charger","eauPompe"],["Alléger","30 % des sacs abandonnés","eauLaisse"]],"t": 20,"def": 0},
	"coince": {"who": "Radio","txt": "Je suis derrière la grille du poste de sécurité ! Ne partez pas sans moi !","o": [["On va le chercher","90 s, tout le monde attend","coinSauve"],["On part","Moral −40, il peut parler","coinPart"]],"t": 20,"def": 0},
	"fin": {"who": "Commissaire Varga","txt": "C’est terminé. Mes hommes entrent dans trente secondes. Dites-leur de poser les armes.","o": [["Se rendre","Arrestation de toute la Troupe","finRend"],["Refuser","Assaut général","finRefus"]],"t": 30,"def": 1},
	"tel": {"who": "Commissaire Varga","txt": "","o": [],"t": 40,"def": -1}}
const RECO := [
	"Reconnaissance. Petite équipe. On regarde, on teste.",
	"On y retourne. Doucement, je ne veux pas de héros.",
	"Deuxième passage. Repérez les otages, et ressortez.",
	"Ils fatiguent. On maintient la pression, sans casse.",
	"Une équipe, deux minutes. Et vous me ramenez tout le monde."]
const VARGA := [
	"Ici la commissaire Varga. Je veux que tout le monde rentre chez soi ce soir. Vous aussi.",
	"Vous gagnez du temps. Moi aussi. La question, c’est de savoir qui en a le plus.",
	"J’ai quarante hommes et un préfet qui hurle dans mon autre oreille. Donnez-moi quelque chose.",
	"Vos perceuses s’entendent depuis la rue. Vous n’êtes pas venus pour des otages.",
	"Dernière fois que je décroche en étant polie."]
const FINS := {
	"jackpot": {"n": "Jackpot","s": "Rideau.","e": "Neuf inconnus dans neuf villes reçoivent la même carte postale. Au dos, un seul mot : « Bis ? ». La commissaire Varga garde la sienne dans un tiroir."},
	"sali": {"n": "Jackpot sali","s": "Le compte y est. Pas tout le monde.","e": "L’argent est là, tout l’argent. Personne n’ouvre le champagne. Quelqu’un, quelque part, a commencé à compter les morts à la place des millions."},
	"compromis": {"n": "Compromis","s": "Libres, mais pas riches comme prévu.","e": "La Troupe se sépare sur un parking, sans se serrer la main. Chacun refait le calcul de ce qui est resté là-bas, dans la salle des coffres."},
	"potdevin": {"n": "Pot-de-vin","s": "Un barrage s’est ouvert. Ça avait un prix.","e": "Le capitaine du barrage nord a pris sa retraite trois semaines plus tard. Une très belle retraite, avec vue sur la mer."},
	"desnotres": {"n": "Un des nôtres","s": "La Troupe est passée. Presque toute.","e": "On ne dit pas son nom. On garde une part de côté, au cas où. On change de ville dès que le téléphone sonne."},
	"echec": {"n": "Échec total","s": "Les masques tombent.","e": "Salle d’interrogatoire, néon qui grésille. Varga pose neuf masques sur la table et attend. Le premier qui parle dort chez lui. Quelqu’un va parler."},
	"carnage": {"n": "Carnage","s": "Personne n’est sorti.","e": "Le hall est silencieux. Des billets brûlent encore près de la fontaine. Varga ramasse un masque fêlé, le retourne, et ne reconnaît pas le visage qu’elle y voit : le sien."}}
const ACTES := [{},{"n": "Intrusion","s": "Entrer sans se faire remarquer"},{"n": "Sécurisation","s": "Prendre le contrôle du bâtiment"},{"n": "Percée","s": "60 coffres, 104 millions"},{"n": "Siège","s": "Gagner du temps"},{"n": "Exfiltration","s": "Sortir. Avec quoi, avec qui ?"}]
const BARR := {"hall": [0,0,18.7,0],"nordA": [-8,0,-19.2,0],"nordB": [19,0,-19.2,0],"etageA": [-22.6,4.6,-18.6,0],"etageB": [22.5,4.6,-18.4,0],"quai": [12,-5,-20.8,0]}
const POINTS := {"badge": [18,4.6,-12.9],"poste": [20.6,0,13.5],"elec": [-21.9,0,-16],"volet": [7.2,-5,-20.9],"eau": [-18.7,0,-16.4],"rails": [6,-5,-2],"occulte": [3.6,0,18.6],"tunnelMur": [8,-5,9],"porteC": [-2.7,-5,5],"tel": [0,0,11.6],"videos": [20.6,0,16]}
