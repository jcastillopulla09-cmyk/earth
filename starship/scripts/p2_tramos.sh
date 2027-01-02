#!/bin/bash
# Compone en orden los tramos anotados en cache/tramos.txt (uno por linea); se pueden anotar mas mientras corre. Termina al leer "fin".
cd "$(dirname "$0")/.."; touch cache/tramos.txt
while :; do h=0
 for i in $(cat cache/tramos.txt); do [ "$i" = fin ] && { [ $h = 0 ] && { echo "TRAMOS LISTOS $(date -u +%H:%M)"; exit; }; continue; }
  f=$(printf "cache/p2v_%04d.mp4" "$i"); [ -s "$f" ] && continue; h=1; python3 scripts/p2_comp.py tramo "$i" $((i+30)) || sleep 20; [ -s "$f" ] && echo "OK $i $(date -u +%H:%M:%S)"; break; done
 [ $h = 0 ] && sleep 8; done
