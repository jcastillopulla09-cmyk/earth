#!/bin/bash
# Renderiza tramos de 30 cuadros que falten entre los cuadros $1 y $2. Uso: tramos.sh a b [paso]
cd "$(dirname "$0")/.."; for ((i=$1;i<$2;i+=30)); do f=$(printf "cache/v2_%04d.mp4" $i); [ -s "$f" ] || python3 scripts/comp.py tramo $i $((i+30<$2?i+30:$2)); done; echo "FIN tramos $1 $2 $(date -u +%H:%M)"
