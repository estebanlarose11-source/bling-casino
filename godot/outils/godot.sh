#!/bin/sh
# Godot sans carte graphique (rendu Vulkan calculé par le processeur) : sh outils/godot.sh [largeurxhauteur] <options>
R=$1; shift
export VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json
exec xvfb-run -a -s "-screen 0 1920x1080x24" ${GODOT:-/tmp/godot/godot} --path "$(dirname "$0")/.." --audio-driver Dummy --rendering-driver vulkan --windowed --resolution "$R" "$@"
