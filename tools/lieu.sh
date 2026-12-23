#!/bin/sh
# copie un lieu calculé dans le projet Godot : sh tools/lieu.sh planque
cd "$(dirname "$0")/.."; for l in "$@"; do cp assets/decor/$l.glb assets/decor/${l}_lum.webp assets/decor/${l}_dir.webp godot/assets/decor/; done
