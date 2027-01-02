#!/bin/bash
# Une los tramos de la parte 2 y codifica en dos pasadas (< 50 MB). Uso: p2_final.sh salida.mp4 [kbps]
set -e; cd "$(dirname "$0")/.."; O=${1:-entregas/starship_parte2.mp4}; K=${2:-7400}k
ls cache/p2v_[0-9][0-9][0-9][0-9].mp4 | sort | sed "s|^|file '$PWD/|;s|$|'|" > cache/p2_lista.txt; [ "$(wc -l < cache/p2_lista.txt)" = 50 ] || { echo "faltan tramos: $(wc -l < cache/p2_lista.txt)/50"; exit 1; }
X="keyint=60:min-keyint=1:scenecut=40:aq-mode=3:aq-strength=0.9:psy-rd=0.9,0.1:deblock=-1,-1"
C="-r 30 -c:v libx264 -preset slow -profile:v high -level 4.2 -pix_fmt yuv420p -b:v $K -maxrate 14000k -bufsize 14000k -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"
ffmpeg -v error -y -f concat -safe 0 -i cache/p2_lista.txt $C -x264-params "$X" -pass 1 -passlogfile cache/p2_pase -an -f null /dev/null
ffmpeg -v error -y -f concat -safe 0 -i cache/p2_lista.txt -i audio/p2/mezcla.wav $C -x264-params "$X" -pass 2 -passlogfile cache/p2_pase -c:a aac -b:a 192k -ar 48000 -t 50 -movflags +faststart "$O"
ls -la "$O"; ffprobe -v error -count_frames -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_frames,duration -of csv "$O"
