#!/usr/bin/env python3
"""Ajusta el ritmo de una toma de narración.

- Recorta el silencio inicial y final.
- Limita cada pausa interna a un máximo (las pausas de la lista `keep` se fijan a su valor).
- Aplica time-stretch con Rubber Band (motor R3, tono preservado).

Uso: narracion.py entrada.mp3 salida.wav --tempo 1.2 --max-pause 0.30 [--keep 1:0.55,3:0.45]
`--keep i:s` fija la i-ésima pausa interna (desde 0) a s segundos (antes del stretch).
"""
import argparse
import subprocess
import tempfile

import numpy as np

SR = 48000


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", path, "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def save(path, x):
    subprocess.run(["ffmpeg", "-v", "quiet", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1",
                    "-i", "-", "-c:a", "pcm_s24le", path], input=x.astype(np.float32).tobytes(),
                   check=True)


def segments(x, thr_db=-42.0, min_sil=0.18, hop=0.01):
    """Devuelve intervalos de voz [(s, e)] en segundos."""
    h = int(SR * hop)
    n = len(x) // h
    rms = np.sqrt(np.mean(x[:n * h].reshape(n, h) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms)
    voiced = db > thr_db
    segs, start, last = [], None, None
    for i, v in enumerate(voiced):
        t = i * hop
        if v:
            if start is None:
                start = t
            elif last is not None and t - last > min_sil:
                segs.append((start, last + hop))
                start = t
            last = t
    if start is not None:
        segs.append((start, last + hop))
    return segs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp")
    ap.add_argument("out")
    ap.add_argument("--tempo", type=float, default=1.0)
    ap.add_argument("--max-pause", type=float, default=0.30)
    ap.add_argument("--keep", default="")
    a = ap.parse_args()
    keep = {}
    if a.keep:
        for kv in a.keep.split(","):
            i, s = kv.split(":")
            keep[int(i)] = float(s)

    x = load(a.inp)
    segs = segments(x)
    pad = 0.04  # margen para no cortar consonantes
    out = []
    for k, (s, e) in enumerate(segs):
        s0 = max(0, int((s - pad) * SR))
        e0 = min(len(x), int((e + pad) * SR))
        chunk = x[s0:e0].copy()
        f = min(len(chunk), int(0.012 * SR))
        chunk[:f] *= np.linspace(0, 1, f)
        chunk[-f:] *= np.linspace(1, 0, f)
        out.append(chunk)
        if k < len(segs) - 1:
            gap = segs[k + 1][0] - e - 2 * pad
            gap = keep.get(k, min(max(gap, 0.0), a.max_pause))
            out.append(np.zeros(int(max(gap, 0.0) * SR), np.float32))
    y = np.concatenate(out)
    with tempfile.TemporaryDirectory() as td:
        save(f"{td}/a.wav", y)
        if abs(a.tempo - 1.0) > 1e-3:
            subprocess.run(["rubberband", "-q", "--fine", "-T", str(a.tempo), "--formant",
                            f"{td}/a.wav", f"{td}/b.wav"], check=True)
        else:
            subprocess.run(["cp", f"{td}/a.wav", f"{td}/b.wav"], check=True)
        subprocess.run(["ffmpeg", "-v", "quiet", "-y", "-i", f"{td}/b.wav", "-ar", str(SR),
                        "-c:a", "pcm_s24le", a.out], check=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "csv=p=0", a.out], capture_output=True, text=True).stdout)
    print(f"{a.out}: {len(segs)} tramos de voz, pausas internas={len(segs) - 1}, duración={dur:.2f}s")


if __name__ == "__main__":
    main()
