#!/usr/bin/env python3
"""ZMBLAND : assemble le jeu en UN seul fichier, zmbland/index.html (Three.js compris, rien à télécharger).

    python3 tools/zmbland/build.py

Sources : tools/zmbland/shell.html (page, style, menus), game.js (le jeu), three.min.js (Three.js r160).
Le fichier obtenu s'ouvre tel quel (double-clic) ou en ligne : www.spinbetcaz.com/zmbland/
"""
import pathlib

here = pathlib.Path(__file__).resolve().parent
root = here.parent.parent
shell = (here / 'shell.html').read_text(encoding='utf8')
three = (here / 'three.min.js').read_text(encoding='utf8')
game = (here / 'game.js').read_text(encoding='utf8')
# pas d'avertissement « three.min.js est déprécié » dans la console
three = three.replace("console.warn('Scripts \"build/three.js\" and \"build/three.min.js\" are deprecated with r150+, and will be removed with r160. Please use ES Modules or alternatives: https://threejs.org/docs/index.html#manual/en/introduction/Installation'),", 'void 0,', 1)
for code in (three, game):
    assert '</script' not in code.lower(), 'un </script> couperait la page'
assert shell.count('/*THREE*/') == 1 and shell.count('/*GAME*/') == 1
html = shell.replace('/*THREE*/', three, 1).replace('/*GAME*/', game, 1)
out = root / 'zmbland' / 'index.html'
out.parent.mkdir(exist_ok=True)
out.write_text(html, encoding='utf8')
print(f'{out.relative_to(root)} : {len(html) / 1024:.0f} Ko')
