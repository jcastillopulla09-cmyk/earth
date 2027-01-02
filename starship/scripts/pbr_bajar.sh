#!/bin/bash
# Descarga a cache/pbr los juegos PBR (Poly Haven y ambientCG, ambos CC0) y los ordena como col/rug/alt.
cd "$(dirname "$0")/.."; D=$PWD/cache/pbr; T=$(mktemp -d)
ph(){ mkdir -p $D/$1; for p in diff:col rough:rug disp:alt; do curl -sf -m 90 "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/$2/${2}_${p%:*}_2k.jpg" -o $D/$1/${p#*:}.jpg || echo "FALLO $2 $p"; done; }
acg(){ mkdir -p $D/$1 $T/$2; curl -sfL -m 90 "https://ambientcg.com/get?file=${2}_2K-JPG.zip" -o $T/$2/z.zip && (cd $T/$2; unzip -qo z.zip; for p in Color:col Roughness:rug Displacement:alt; do cp ${2}_2K-JPG_${p%:*}.jpg $D/$1/${p#*:}.jpg; done) || echo "FALLO $2"; }
ph regolito moon_dusted_05 & ph macro moon_macro_01 & ph roca rock_boulder_dry & ph chapa blue_metal_plate & ph piso hangar_concrete_floor &
acg cepillado Metal009 & acg manchas Metal012 & acg mate Metal038 & acg tela Fabric030 & wait; rm -rf "$T"; ls $D | tr '\n' ' '
