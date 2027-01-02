#!/bin/bash
# p2q.sh trabajo escala [max_s]: prueba rapida en cache/p2q
cd /home/user/earth/starship; timeout ${3:-300} python3 scripts/p2_r3d.py $1 1 0 --quick=$2 --force > out/p2q_$1.log 2>&1; grep -E "^EL|^FIN|^[A-Za-z]*Error" out/p2q_$1.log | tail -8
