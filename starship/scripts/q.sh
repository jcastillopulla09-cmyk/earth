#!/bin/bash
# q.sh trabajo escala : prueba rapida en cache/e2q
cd /home/user/earth/starship; sed 's#cache/e2#cache/e2q#' scripts/r3d.py > scripts/_q_$1.py; timeout ${3:-600} python3 scripts/_q_$1.py $1 ${4:-1} 0 --quick=$2 --force > out/q_$1.log 2>&1; rm -f scripts/_q_$1.py; grep -E "^EL|^FIN|Error" out/q_$1.log | tail -${5:-6}
