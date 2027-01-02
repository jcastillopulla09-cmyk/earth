#!/bin/bash
# Cola de renders de la parte 2. Cada trabajo omite los cuadros ya hechos, asi que se puede relanzar. Uso: p2_cola.sh nombre trabajo[:paso:resto]...
cd "$(dirname "$0")/.."; export OPENCV_LOG_LEVEL=ERROR; L=out/p2_$1.log; shift
for j in "$@"; do IFS=: read -r n a b <<<"$j"; python3 scripts/p2_r3d.py "$n" ${a:-1} ${b:-0} 2>&1 | grep --line-buffered -E "^EL|^FIN|^[A-Za-z]+Error:|^Traceback" >> "$L"; done; echo "COLA LISTA $(date -u +%H:%M)" >> "$L"
