#!/bin/bash
# Une los tramos v2 y codifica en dos pasadas para quedar bajo 50 MB. Uso: final2.sh salida.mp4 [kbps]
set -e; cd "$(dirname "$0")/.."; O=${1:-entregas/starship_vuelo16.mp4}; K=${2:-7100}k
ls cache/v2_[0-9][0-9][0-9][0-9].mp4 | sort | sed "s|^|file '$PWD/|;s|$|'|" > cache/lista2.txt
X="keyint=60:min-keyint=1:scenecut=40:aq-mode=3:aq-strength=0.9:psy-rd=0.9,0.1:deblock=-1,-1"
C="-r 30 -c:v libx264 -preset slow -profile:v high -level 4.2 -pix_fmt yuv420p -b:v $K -maxrate 14000k -bufsize 14000k -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"
ffmpeg -v error -y -f concat -safe 0 -i cache/lista2.txt $C -x264-params "$X" -pass 1 -passlogfile cache/p2 -an -f null /dev/null
ffmpeg -v error -y -f concat -safe 0 -i cache/lista2.txt -i audio/mezcla.wav $C -x264-params "$X" -pass 2 -passlogfile cache/p2 -c:a aac -b:a 192k -ar 48000 -t 50 -movflags +faststart "$O"
ls -la "$O"; ffprobe -v error -count_frames -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_frames,duration -of csv "$O"
