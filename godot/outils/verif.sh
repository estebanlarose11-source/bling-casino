#!/bin/sh
# vérifie la syntaxe de tous les scripts, en parallèle
cd "$(dirname "$0")/.."; ls scripts/*.gd outils/*.gd | xargs -P4 -I{} sh -c 'timeout 25 ${GODOT:-/tmp/godot/godot} --headless --path . --check-only -s {} 2>&1 | grep -A1 "SCRIPT ERROR: Parse" | grep -v "^--"' | paste - - | sort -u; echo "vérification finie"
