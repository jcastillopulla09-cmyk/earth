#!/bin/bash
# Cola de renders de la parte 2. Cada trabajo omite los cuadros ya hechos, asi que se puede relanzar. Uso: p2_cola.sh nombre trabajo[:paso:resto]...
# Los trabajos pesados en memoria (Luna y Florida) se turnan con un candado para no agotar la RAM.
cd "$(dirname "$0")/.."; export OPENCV_LOG_LEVEL=ERROR; L=out/p2_$1.log; shift
for j in "$@"; do IFS=: read -r n a b <<<"$j"; c=cat; case $n in luna[0-3]|florida|laguna|inicio) c="pesado";; esac
 x() { python3 scripts/p2_r3d.py "$n" ${a:-1} ${b:-0} 2>&1 | grep --line-buffered -E "^EL|^FIN|^[A-Za-z]+Error:|^Traceback" >> "$L"; }
 if [ $c = pesado ]; then ( flock 9; x ) 9>cache/pesado.lock; else x; fi; done; echo "COLA LISTA $(date -u +%H:%M)" >> "$L"
