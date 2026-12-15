#!/usr/bin/env python3
"""Tiempos por palabra de la narración final, con el texto exacto del guion.

1. Whisper (faster-whisper "small", en el sandbox de Higgsfield) transcribe cada toma
   original y da los tiempos de cada palabra.
2. Esos tiempos se trasladan a la toma editada repitiendo la misma segmentación de
   narracion.py (recorte de silencios y pausas acortadas) y se sitúan en la línea de tiempo.
   Una palabra que Whisper extiende sobre una pausa se asigna al tramo de voz siguiente.
3. El texto se alinea con el guion literal, para conservar tildes, mayúsculas y signos.

Uso: alinear.py whisper_raw.json guion.json carpeta_tomas salida.json
"""
import difflib
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import narracion  # noqa: E402

PAD = 0.04


def norm(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = t.replace("4", "cuatro")
    return re.sub(r"[^a-zñ0-9]", "", t)


def chunk_map(mp3, max_pause, keep):
    """Reproduce la edición de narracion.py: [(ini_orig, fin_orig, ini_editado)]."""
    x = narracion.load(mp3)
    segs = narracion.segments(x)
    out, t = [], 0.0
    for k, (s, e) in enumerate(segs):
        a, b = max(0.0, s - PAD), e + PAD
        out.append((a, b, t))
        t += b - a
        if k < len(segs) - 1:
            gap = segs[k + 1][0] - e - 2 * PAD
            gap = keep.get(k, min(max(gap, 0.0), max_pause))
            t += max(gap, 0.0)
    return out


def remap(words, chunks):
    def where(t):
        for i, (a, b, _) in enumerate(chunks):
            if t < a:
                return i - 0.5  # dentro de la pausa anterior al tramo i
            if t <= b:
                return i
        return len(chunks) - 0.5

    def at(i, t):
        a, b, o = chunks[i]
        return o + min(max(t, a), b) - a

    res = []
    for w, s, e in words:
        ci, ce = where(s + 0.02), where(e - 0.02)
        if ci != ce:
            # La palabra cruza una pausa: Whisper la estiró sobre el silencio. Se queda en
            # el tramo donde tiene más voz (antes o después de la pausa).
            first = int(ci + 0.5)
            nxt = min(first + 1, len(chunks) - 1) if ci == int(ci) else first
            before = max(0.0, min(e, chunks[int(ci)][1]) - s) if ci == int(ci) else 0.0
            after = max(0.0, e - chunks[nxt][0])
            if after > 0.8 * before:
                ci, s = nxt, chunks[nxt][0] + PAD
            else:
                ce, e = int(ci), chunks[int(ci)][1] - PAD
        ci = int(ci + 0.5) if ci != int(ci) else int(ci)
        ce = int(ce) if ce == int(ce) else int(ce - 0.5)
        ce = max(ce, ci)
        res.append([w, at(ci, s), at(ce, e)])
    # Cada palabra termina, como mínimo, donde termina su tramo si la siguiente está en otro.
    return res


def align(script_words, wh):
    a = [norm(w) for w in script_words]
    b = [norm(w[0]) for w in wh]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    times = [None] * len(a)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                times[i1 + k] = (wh[j1 + k][1], wh[j1 + k][2])
        elif tag == "replace" and j2 > j1:
            s, e = wh[j1][1], wh[j2 - 1][2]
            n = i2 - i1
            for k in range(n):
                times[i1 + k] = (s + (e - s) * k / n, s + (e - s) * (k + 1) / n)
    for i, t in enumerate(times):
        if t is None:
            prev = next((times[j][1] for j in range(i - 1, -1, -1) if times[j]), 0.0)
            nxt = next((times[j][0] for j in range(i + 1, len(times)) if times[j]), prev + 0.3)
            times[i] = (prev, max(prev + 0.05, nxt))
    return times


def main():
    wh_all = json.load(open(sys.argv[1], encoding="utf-8"))
    guion = json.load(open(sys.argv[2], encoding="utf-8"))
    tomas = sys.argv[3]
    out = []
    for line in guion["lines"]:
        keep = {int(k): v for k, v in line.get("keep", {}).items()}
        chunks = chunk_map(os.path.join(tomas, line["id"] + ".mp3"), line["max_pause"], keep)
        wh = remap(wh_all[line["id"]], chunks)
        words = line["text"].split()
        for w, (s, e) in zip(words, align(words, wh)):
            out.append({"w": w, "s": round(line["at"] + s, 3),
                        "e": round(line["at"] + max(e, s + 0.12), 3)})
    json.dump({"words": out}, open(sys.argv[4], "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"{len(out)} palabras alineadas")


if __name__ == "__main__":
    main()
