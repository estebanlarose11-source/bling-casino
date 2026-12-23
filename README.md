# Dernier Acte

De l'épicerie du coin aux 104 millions de la banque.

Jeu de braquage en 3D (Godot 4.8), en première ou troisième personne (touche V). On prépare chaque coup dans la planque, on vole, on revend, on améliore, on braque plus gros : l'épicerie seul, la bijouterie avec un équipier, puis la Banque Centrale de Valmère avec toute la Troupe. Une fiction : la ville et les personnages n'existent pas.

## Jouer

Lancer `DernierActe.exe` (Windows 64 bits, rien à installer). La qualité est choisie toute seule selon la carte graphique, et se change dans Réglages.

| | Minimum | Conseillé |
|---|---|---|
| Carte graphique | GTX 960 / GTX 1050 Ti | RTX 3060 |
| Processeur | Ryzen 3 | Ryzen 5 |
| Mémoire | 8 Go | 16 Go |

| Touche (AZERTY) | |
|---|---|
| Z Q S D, Maj, C | se déplacer, courir, s'accroupir |
| Souris | regarder ; clic gauche tirer, clic droit viser |
| E (tenir) | agir : percer, attacher, prendre, soigner, ouvrir un poste de la planque |
| H (tenir) | mettre les masques et lancer le braquage |
| F, G, R | crier, lancer un sac, recharger |
| 1 2 3 | armes |
| Tab | plan (dans la banque : ordres à la Troupe) |
| T | Pixel met les caméras en boucle ; dans la banque, téléphone |
| V, Échap, F11 | 3e personne, pause, plein écran |

Une manette marche aussi.

## Travailler sur le jeu

- `godot/` : le projet Godot 4.8. `scripts/braquage.gd` = les règles, `donnees.gd` = les réglages et les textes, `jeu.gd` = commandes, `monde.gd` = ce qu'on voit, `sons.gd`, `hud.gd`, `menus.gd`.
- `tools/art/` : décor, objets, masques, matières, sons et voix, fabriqués par des scripts (Blender en Python, numpy). `tools/lumiere/` : le calcul de la lumière.
- Vérifier : `sh godot/outils/verif.sh` (syntaxe), `sh godot/outils/godot.sh 480x270 -- --essai --qualite=0` (commandes), `godot --headless --path godot -- --robot=bon --n=4` (parties entières jouées par un robot ; `brute`, `otages`, `paresseux`, `--diff=facile|dur`, `--court`).
- `godot --headless --path godot -- --parcours` : un faux joueur fait toute la boucle, du titre à la banque.
- `-- --chemins` : 4 000 trajets au hasard, personne ne doit traverser un sol.
- Captures : `sh godot/outils/godot.sh 1280x720 -- --vues=titre,assaut --qualite=2 --sortie=/tmp/cap`.
- Exporter : `godot --headless --path godot --export-release Windows` → `dist/DernierActe.exe`.

Crédits et licences des modèles : [CREDITS.md](CREDITS.md). Conception : [GDD.md](GDD.md).
