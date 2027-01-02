#!/bin/bash
# Descarga plantas escaneadas de Poly Haven (CC0) a cache/plantas/<nombre>/ (archivo .blend y texturas 1k/2k)
cd "$(dirname "$0")/.."; for e in shrub_01:2k shrub_04:2k searsia_lucida:2k wild_rooibos_bush:2k grass_medium_01:1k island_tree_02:1k; do IFS=: read -r m r <<<"$e"; d=cache/plantas/$m; mkdir -p $d/textures; curl -s -m 30 https://api.polyhaven.com/files/$m -o $d/f.json
python3 -I - "$d" "$r" <<'P' | xargs -P 6 -L 1 sh -c 'case "$0" in textures/*|*.blend) [ -s "'$d'/$0" ] || { mkdir -p "$(dirname "'$d'/$0")"; curl -s -m 600 --retry 3 -o "'$d'/$0" "$1"; };; esac'
import json,sys,re
b=json.load(open(sys.argv[1]+'/f.json'))['blend'][sys.argv[2]]['blend']; ok=lambda u:re.fullmatch(r'https://dl\.polyhaven\.org/[\w./%-]+',u)
if ok(b['url']): print('m.blend',b['url'])
for k,v in b.get('include',{}).items():
    if re.fullmatch(r'textures/[\w.-]+',k) and ok(v['url']): print(k,v['url'])
P
echo "$m $(du -sm $d | cut -f1) MB"; done
