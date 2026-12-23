# Dernier Acte : consignes du projet

Jeu de braquage en 3D (Godot 4.8, GDScript), **sans rapport avec le casino SpinBet** : ne jamais mélanger les deux projets.
Répondre au propriétaire en français simple et court, tutoiement, sans mots techniques, avec des **captures du jeu**.

## Ce que le propriétaire veut (sa direction, à garder en tête)

- **La boucle** : voler → stocker → revendre → améliorer la planque → braquer plus gros. « Un peu comme un clicker, mais en allant
  braquer en FPS ou à la troisième personne » : la *progression* d'un clicker, jamais de clics répétés.
- **La planque** : une pièce où l'on marche avant chaque braquage. Tableau du plan (3 décisions × 3 choix : comment on arrive, comment on
  procède, comment on repart), tableau de l'équipe (perceurs, conducteurs, tireurs : plus chers = meilleurs, ils prennent une part du butin),
  l'informaticienne **Pixel qui pirate tout à distance depuis la planque**, améliorable.
- **On peut voler de tout, et tout se revend** : coffre-fort à argent (capacité à agrandir), coffre à bijoux à part (lingots, montres, diamants),
  téléphone « appeler le bijoutier ». L'argent sert à **tout améliorer dans la planque**.
- **Un lieu déjà braqué se refait plus tard** en prenant les coffres annexes que seul un meilleur décodeur ouvre.
- **À long terme** : une grande carte où *tout* se braque, du plus simple (petits commerces, seul : la caisse, le coffre derrière, on file)
  au plus dur (bijouteries, banques, avec une vraie équipe). Les lieux « Bientôt » de `Campagne.LIEUX` sont les prochains.
- Armes réelles seulement. Vraie qualité visuelle. Configuration minimum GTX 960 / 1050 Ti, 8 Go, disque dur ; maximum RTX 3060.

### Nouvelle direction (décembre 2026) : un jeu « vraiment très évolutif »

- **Au moins une bonne dizaine de petits commerces** à braquer au début (tabac, épicerie, station-service…), chacun avec son décor, son butin.
- **Les tenues et les masques changent à chaque braquage** : combinaisons, costume-cravate, survêtement, ouvriers… masques drôles (animaux,
  clowns) ou sérieux (cagoule, porcelaine). « Plein de styles différents ». On en achète d'autres dans la planque.
- **Les armes s'achètent** : on commence avec une arme médiocre, les bonnes coûtent cher et s'améliorent.
- **Le tout premier braquage d'une carrière = la grande banque**, guidée, pour apprendre le jeu. Ensuite seulement on arrive à la planque, presque
  sans rien, et il faut **s'améliorer pour devenir un braqueur compétent**. La banque, refaite pour de bon, est le grand but.
- **Tout s'améliore, à fond** : équipes plus fortes, perceuses plus rapides, coffres, sacs, voiture, planque, le joueur lui-même.

**Fait** : douze petits lieux + bijouterie, `tenues.gd` (14 tenues, 9 familles de masques), dix armes, rangs et talents, prologue
(`jeu.gd` : `GUIDE`, `apres_prologue`), penderie et page Réputation dans la planque.

## Où est quoi (`godot/`)

- `scripts/tenues.gd` : tenues et masques. Nouveau masque : `tools/art/masques.py` ; nouveau personnage : `tools/art/persos.py` ; combinaison
  repeinte : `tools/art/variantes.py`. Une arme venue du jeu de zombies passe d'abord par `KHR_mesh_quantization` → nombres normaux
  (`tools/dequantifier.mjs`), sinon Godot la refuse. Après un `--import`, `python3 tools/imports.py` puis `--import` (textures compressées).
- Petits commerces : `tools/art/lieu_commerce.py` (une fonction par lieu, `REG` des dimensions en tête).

- `scripts/campagne.gd` (autoload `Campagne`) : argent, stock, améliorations (`AM`), équipe (`GENS`), lieux (`LIEUX`), plan (`PLAN`), sauvegarde.
- `scripts/braquage.gd` : la banque en cinq actes ; `casse.gd` : règles des petits lieux ; `repaire.gd` : la planque. Aucun affichage dedans.
- `scripts/monde.gd` / `monde_lieu.gd` : ce qui se voit ; `decor.gd`, `carte.gd` : décor, lumières, murs, chemins ; `bureau.gd` : menus de la planque.
- Un lieu = `data/<lieu>.json` + `assets/decor/<lieu>*`, fabriqués par `tools/art/lieu_<lieu>.py`.
  Refaire : `python3 -W ignore tools/art/lieux.py <lieu> 2048 32`, `sh tools/lieu.sh <lieu>`, puis `godot --headless --path godot --import`.
- **Nouveau lieu** : son `lieu_<nom>.py`, une entrée dans `Campagne.LIEUX` (sans `bientot`) et dans `Casse.REG`.

## Vérifier (après toute modification)

- `sh godot/outils/verif.sh` : syntaxe ; `python3 tools/sinon.py` : `else` mal rattachés.
- `godot --headless --path godot -- --braqueur=epicerie --n=9` (tous les lieux ; `--niv=1 --equipe=1` ; `carriere --graine=0`) : un robot joue les casses.
- `godot --headless --path godot -- --robot=bon --n=2 [--camp=quai,force,fourgons,4,2]` : la banque ; `--parcours` : toute la boucle au clavier ; `--essai` : menus ; `--chemins` : déplacements.
- `sh godot/outils/godot.sh 960x540 -- --scenes=planque,plan,tabac_rue,laverie_equipe --sortie=/tmp/cap` : captures (2 à la fois au plus, 4 Go chacune).
- Nouvelles répliques : `python3 tools/art/voix.py` puis `--import`. Voix autorisées : siwis, upmc, gilles (pas `tom` : licence AGPL).
- Nouvel objet 3D : licence vérifiée, puis `python3 tools/credits.py`.
