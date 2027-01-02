#!/bin/bash
# Anota en cache/tramos.txt cada tramo cuando terminan los renders de los que depende.
cd "$(dirname "$0")/.."; T=cache/tramos.txt
s8() { grep -q "FIN s8" out/p2_orbita.log; }; s9() { grep -q "FIN luna9" out/p2_orbita.log; }; s7() { grep -q "FIN s7a" out/p2_orbita2.log; }
l2() { grep -q "COLA LISTA" out/p2_lunaB.log; }; l3() { grep -q "FIN luna3" out/p2_lunaC.log; }; l0() { grep -q "FIN luna0" out/p2_lunaD.log; }
pon() { for i in "$@"; do grep -qx "$i" $T || echo "$i" >> $T; done; }
while :; do n=0
 s8 && { pon 690 720 750 780 810; n=$((n+1)); }; s9 && { pon 870 900; n=$((n+1)); }; s7 && { pon 570 600 630; n=$((n+1)); }; s7 && s8 && pon 660; s8 && s9 && pon 840
 l0 && { pon 960 990 1020; n=$((n+1)); }; s9 && l0 && pon 930; l0 && l2 && pon 1050; l2 && { pon 1080 1110 1140 1170 1200 1230 1260; n=$((n+1)); }; l2 && l3 && pon 1290; l3 && { pon 1320 1350 1380 1410 1440 1470; n=$((n+1)); }
 [ $n = 6 ] && { sleep 2; echo fin >> $T; exit; }; sleep 10; done
