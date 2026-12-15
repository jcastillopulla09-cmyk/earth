#!/usr/bin/env python3
"""Montaje final: video (cortes + etalonaje + reescalado) y mezcla de audio.

Lee un JSON de edición (edl.json) con:
  video: [{"src": "v1.mp4", "in": 0.75, "out": 5.9, "speed": 1.0, "zoom": [1.0, 1.08],
           "xfade": 0.0, "xfade_type": "fade", "vignette_top": false, "fade_from_black": 0}]
  voice: [{"src": "n1.wav", "at": 0.15, "gain_db": 0}]
  music: {"src": "music.mp3", "at": 0, "gain_db": -6, "duck": true}
  sfx:   [{"src": "boom.mp3", "at": 0.0, "in": 0, "dur": 4, "gain_db": -4, "fade_out": 0.5}]
  duration: 60.0
Genera: video sin texto (limpio, con audio) y la pista de narración aislada.
Uso: montaje.py edl.json carpeta_salida
"""
import hashlib
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

W, H, FPS = 1080, 1920, 30
SR = 48000


def run(cmd):
    print("+", " ".join(cmd[:6]), "...", flush=True)
    subprocess.run(cmd, check=True)


def grade_chain(seg):
    """Reescalado + etalonaje común a todos los planos para mantener la continuidad."""
    z0, z1 = seg.get("zoom", [1.0, 1.0])
    dur = (seg["out"] - seg["in"]) / seg.get("speed", 1.0)
    f = []
    sp = seg.get("speed", 1.0)
    f.append(f"setpts=(PTS-STARTPTS)/{sp}")
    # Interpolación de movimiento compensada (24 -> 30 fps reales, también en cámaras lentas)
    # a resolución nativa, antes del reescalado, para no inventar detalle.
    if seg.get("interp", True):
        f.append(f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1")
    else:
        f.append(f"fps={FPS}")
    zoom = abs(z1 - z0) > 1e-4 or abs(z0 - 1.0) > 1e-4
    if zoom:
        # Supermuestreo 2x para que el empuje de cámara digital no pierda nitidez.
        f.append("scale=2160:3840:flags=lanczos")
    if zoom:
        # Zoom progresivo centrado: escala variable por fotograma y recorte al tamaño final.
        f.append(
            f"zoompan=z='{z0}+({z1}-{z0})*on/{max(int(dur * FPS) - 1, 1)}':"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}")
    else:
        f.append(f"scale={W}:{H}:flags=lanczos")
    # Etalonaje: negros profundos, contraste ligeramente cinematográfico, saturación contenida.
    f.append("eq=contrast=1.06:brightness=-0.012:saturation=1.04:gamma=0.98")
    f.append("colorbalance=bs=0.025:bm=0.01:rh=0.015:rm=0.01")
    f.append("unsharp=5:5:0.40:5:5:0.0")
    if seg.get("vignette_top"):
        # Degradado suave que oscurece el 22 % superior (oculta artefactos en el borde).
        f.append("format=yuv444p,geq=lum='lum(X,Y)*(0.25+0.75*min(1,pow(Y/(H*0.22),1.6)))':"
                 "cb='128+(cb(X,Y)-128)*(0.25+0.75*min(1,Y/(H*0.22)))':"
                 "cr='128+(cr(X,Y)-128)*(0.25+0.75*min(1,Y/(H*0.22)))'")
    f.append("vignette=angle=PI/5:mode=forward")
    # Grano de película sutil y temporal.
    # (grano muy ligero: evita bandas en degradados sin malgastar bitrate en la compresión final)
    f.append("noise=c0s=3:c0f=t+u")
    if seg.get("fade_from_black"):
        f.append(f"fade=t=in:st=0:d={seg['fade_from_black']}")
    if seg.get("fade_to_black"):
        f.append(f"fade=t=out:st={dur - seg['fade_to_black']:.3f}:d={seg['fade_to_black']}")
    f.append("format=yuv420p")
    return ",".join(f), dur


def build_video(edl, out_dir):
    parts, jobs = [], []
    for k, seg in enumerate(edl["video"]):
        chain, dur = grade_chain(seg)
        cmd_args = ["-ss", str(seg["in"]), "-to", str(seg["out"]), "-i", seg["src"], "-an",
                    "-vf", chain, "-c:v", "libx264", "-preset", "medium", "-crf", "12",
                    "-pix_fmt", "yuv420p"]
        # Caché: un plano solo se vuelve a renderizar si cambian sus parámetros.
        key = hashlib.sha1(json.dumps(cmd_args).encode()).hexdigest()[:10]
        p = os.path.join(out_dir, f"seg{k:02d}_{key}.mp4")
        if not os.path.exists(p):
            jobs.append(["ffmpeg", "-v", "error", "-y", *cmd_args, p + ".tmp.mp4"])
            jobs.append(["mv", p + ".tmp.mp4", p])
        parts.append((p, dur, seg.get("xfade", 0.0), seg.get("xfade_type", "fade")))
    # Los planos son independientes: se renderizan en paralelo (minterpolate usa un solo núcleo).
    pairs = [jobs[i:i + 2] for i in range(0, len(jobs), 2)]
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as ex:
        list(ex.map(lambda pr: [run(c) for c in pr], pairs))
    # Une con cortes secos o fundidos (xfade) encadenados.
    inputs, filt = [], []
    for i, (p, _, _, _) in enumerate(parts):
        inputs += ["-i", p]
        filt.append(f"[{i}:v]settb=1/{FPS * 1000},fps={FPS},setsar=1[n{i}]")
    cur = "[n0]"
    t = parts[0][1]
    for i in range(1, len(parts)):
        p, dur, xf, xt = parts[i]
        nxt = f"[n{i}]"
        lab = f"[x{i}]"
        if xf <= 0:
            # Corte seco: un único fotograma de transición (imperceptible) para mantener
            # toda la cadena en xfade con una sola base de tiempo.
            xf, xt = 1.0 / FPS, "fade"
        off = t - xf
        filt.append(f"{cur}{nxt}xfade=transition={xt}:duration={xf:.4f}:offset={off:.4f}{lab}")
        t = t + dur - xf
        cur = lab
    total = edl["duration"]
    filt.append(f"{cur}trim=0:{total},setpts=PTS-STARTPTS,format=yuv420p[vout]")
    out = os.path.join(out_dir, "video_mudo.mp4")
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt),
         "-map", "[vout]", "-r", str(FPS), "-c:v", "libx264", "-preset", "slow", "-crf", "15",
         "-pix_fmt", "yuv420p", out])
    print(f"timeline de video: {t:.2f}s (recortado a {total}s)")
    return out


def build_audio(edl, out_dir):
    total = edl["duration"]
    # 1) Narración aislada.
    inputs, filt, labs = [], [], []
    for k, v in enumerate(edl["voice"]):
        inputs += ["-i", v["src"]]
        ms = int(v["at"] * 1000)
        filt.append(f"[{k}:a]aresample={SR},aformat=channel_layouts=mono,"
                    f"volume={v.get('gain_db', 0)}dB,adelay={ms}|{ms}[v{k}]")
        labs.append(f"[v{k}]")
    filt.append("".join(labs) + f"amix=inputs={len(labs)}:normalize=0,"
                f"highpass=f=70,equalizer=f=180:t=q:w=1.2:g=1.5,equalizer=f=3200:t=q:w=1.5:g=1.5,"
                f"acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,"
                f"apad,atrim=0:{total},aformat=channel_layouts=stereo[vo]")
    vo = os.path.join(out_dir, "narracion.wav")
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt),
         "-map", "[vo]", "-ar", str(SR), "-c:a", "pcm_s24le", vo])

    # 2) Música + efectos, con ducking por la narración, y master.
    inputs = ["-i", vo]
    filt = []
    m = edl["music"]
    inputs += ["-i", m["src"]]
    mfilt = [f"aresample={SR}", "aformat=channel_layouts=stereo", f"volume={m.get('gain_db', 0)}dB"]
    for auto in m.get("automation", []):
        # Automatización de volumen por tramos: {"s":..,"e":..,"gain_db":..}
        mfilt.append(f"volume=enable='between(t,{auto['s']},{auto['e']})':volume={auto['gain_db']}dB")
    if m.get("fade_out"):
        # La música se detiene antes de la última frase (fundido corto y silencio).
        fo = m["fade_out"]
        mfilt.append(f"afade=t=out:st={fo['st']}:d={fo['d']}")
    # Pasa-altos suave: sin subgraves inaudibles que roben margen en altavoces de móvil.
    mfilt.append("highpass=f=28")
    mfilt.append(f"apad,atrim=0:{total}")
    filt.append(f"[1:a]{','.join(mfilt)}[mus]")
    filt.append("[0:a]asplit=2[vomix][vokey]")
    filt.append("[mus][vokey]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=450:"
                "makeup=1:knee=4[musd]")
    labs = ["[vomix]", "[musd]"]
    for k, s in enumerate(edl.get("sfx", [])):
        idx = 2 + k
        inputs += ["-i", s["src"]]
        ms = int(s["at"] * 1000)
        chain = [f"aresample={SR}", "aformat=channel_layouts=stereo"]
        if "in" in s or "dur" in s:
            a0 = s.get("in", 0)
            chain.append(f"atrim={a0}:{a0 + s.get('dur', 999)},asetpts=PTS-STARTPTS")
        if s.get("rate"):
            chain.append(f"asetrate={int(SR * s['rate'])},aresample={SR}")
        if s.get("lowpass"):
            chain.append(f"lowpass=f={s['lowpass']}")
        if s.get("fade_in"):
            chain.append(f"afade=t=in:d={s['fade_in']}")
        if s.get("fade_out") and s.get("dur"):
            chain.append(f"afade=t=out:st={max(s['dur'] - s['fade_out'], 0)}:d={s['fade_out']}")
        chain.append(f"volume={s.get('gain_db', 0)}dB")
        chain.append(f"adelay={ms}|{ms}")
        filt.append(f"[{idx}:a]{','.join(chain)}[s{k}]")
        labs.append(f"[s{k}]")
    filt.append("".join(labs) + f"amix=inputs={len(labs)}:normalize=0,atrim=0:{total},"
                "afade=t=in:d=0.005[premix]")
    pre = os.path.join(out_dir, "premezcla.wav")
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt),
         "-map", "[premix]", "-ar", str(SR), "-c:a", "pcm_s24le", pre])

    # 3) Loudnorm en dos pasadas: -14 LUFS integrados, true peak -1 dBTP.
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", pre, "-af",
                           "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    js = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:"
          f"offset={js['target_offset']}:linear=true")
    mix = os.path.join(out_dir, "mezcla_final.wav")
    run(["ffmpeg", "-v", "error", "-y", "-i", pre, "-af",
         f"{ln},alimiter=limit=0.84:level=false:attack=1:release=60,aresample={SR}",
         "-ar", str(SR), "-c:a", "pcm_s24le", mix])
    return vo, mix


def main():
    edl = json.load(open(sys.argv[1], encoding="utf-8"))
    out_dir = sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    what = sys.argv[3] if len(sys.argv) > 3 else "all"
    if what in ("all", "video"):
        build_video(edl, out_dir)
    if what in ("all", "audio"):
        build_audio(edl, out_dir)


if __name__ == "__main__":
    main()
