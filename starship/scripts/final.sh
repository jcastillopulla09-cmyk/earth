#!/bin/bash
# Une tramos + audio y codifica en dos pasadas por debajo de 50 MB
set -e; cd "$(dirname "$0")/.."; S=${1:-entregas/starship_vuelo16_prueba.mp4}
ls cache/tramo_????.mp4 | sort | sed "s#^cache/#file '#;s#\$#'#" > cache/lista.txt
X="-c:v libx264 -preset medium -b:v 7000k -maxrate 11000k -bufsize 14000k -pix_fmt yuv420p -profile:v high -level 4.2 -g 60 -bf 2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -passlogfile cache/paso"
V="scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
ffmpeg -v error -y -f concat -i cache/lista.txt -vf "$V" $X -pass 1 -an -f mp4 /dev/null
ffmpeg -v error -y -f concat -i cache/lista.txt -i audio/mezcla.wav -vf "$V" $X -pass 2 -c:a aac -b:a 192k -ar 48000 -t 50 -movflags +faststart "$S"
ls -la "$S"
