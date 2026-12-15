#!/usr/bin/env python3
"""Exportación final para Instagram Reels (archivo < 50.000.000 bytes).

H.264 High Profile, 1080x1920, 30 fps constantes, VBR en dos pasadas
(6000 kbps de media, 8000 kbps de máximo), Rec.709 SDR, yuv420p, AAC estéreo
192 kbps a 48 kHz, Fast Start. Si el archivo supera el límite, vuelve a
codificar desde el máster bajando el bitrate.

Uso: exportar.py master_video.mp4 mezcla.wav subtitulos.ass|- salida.mp4
"""
import json
import os
import subprocess
import sys

LIMITE = 50_000_000
OBJETIVO = (45_000_000, 48_000_000)


def run(cmd, cwd=None):
    print("+", " ".join(cmd[:8]), "...", flush=True)
    subprocess.run(cmd, check=True, cwd=cwd)


def encode(video, audio, ass, out, vkbps, workdir):
    vf = []
    if ass != "-":
        vf.append(f"ass={ass}")
    vf += ["scale=1080:1920:flags=lanczos:out_color_matrix=bt709:out_range=tv",
           "fps=30", "format=yuv420p"]
    vf = ",".join(vf)
    # Máximo de 8000 kbps con búfer VBV de 1 s: ningún segundo del archivo lo supera.
    maxr = max(vkbps + 2000, int(vkbps * 1.33))
    x264 = ("aq-mode=3:aq-strength=0.85:deblock=-1,-1:psy-rd=1.0,0.10:"
            "rc-lookahead=60:ref=5:bframes=4:b-adapt=2:me=umh:subme=9:merange=24:"
            "keyint=60:min-keyint=30:scenecut=40")
    common = ["-vf", vf, "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.2",
              "-preset", "slower", "-tune", "film", "-x264-params", x264,
              "-b:v", f"{vkbps}k", "-maxrate", f"{maxr}k", "-bufsize", f"{maxr}k",
              "-r", "30", "-fps_mode", "cfr", "-pix_fmt", "yuv420p",
              "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
              "-color_range", "tv"]
    log = os.path.join(workdir, "x264_2pass_" + os.path.splitext(os.path.basename(out))[0])
    run(["ffmpeg", "-v", "error", "-y", "-i", video, *common, "-pass", "1",
         "-passlogfile", log, "-an", "-f", "mp4", os.devnull])
    run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", audio, "-map", "0:v:0", "-map", "1:a:0",
         *common, "-pass", "2", "-passlogfile", log,
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
         "-movflags", "+faststart", "-shortest", out])
    return os.path.getsize(out)


def main():
    video, audio, ass, out = sys.argv[1:5]
    workdir = os.path.dirname(os.path.abspath(out))
    vkbps = 6000
    for _ in range(4):
        size = encode(video, audio, ass, out, vkbps, workdir)
        print(f"video {vkbps} kbps -> {size:,} bytes")
        if size < LIMITE:
            break
        # Reajuste proporcional con margen hacia el centro del objetivo.
        vkbps = int(vkbps * (sum(OBJETIVO) / 2) / size)
    else:
        sys.exit("No se pudo cumplir el límite de tamaño")
    info = subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", out],
                          capture_output=True, text=True).stdout
    js = json.loads(info)
    print(json.dumps({"bytes": size, "format": js["format"].get("format_name"),
                      "duration": js["format"].get("duration"),
                      "bit_rate": js["format"].get("bit_rate"),
                      "streams": [{k: s.get(k) for k in ("codec_name", "profile", "width", "height",
                                                         "r_frame_rate", "avg_frame_rate", "bit_rate",
                                                         "pix_fmt", "color_space", "color_primaries",
                                                         "color_transfer", "sample_rate", "channels")}
                                  for s in js["streams"]]}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
