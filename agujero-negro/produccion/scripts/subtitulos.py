#!/usr/bin/env python3
"""Genera subtítulos ASS (estilizados, para quemar) y SRT a partir de palabras con tiempos.

Entrada: JSON con {"words": [{"w": "Si", "s": 0.12, "e": 0.30}, ...],
                   "titles": [{"text": "PODRÍAS NO SENTIR NADA", "s": 2.0, "e": 4.8}, ...],
                   "labels": [{"text": "Desde el exterior", "s": 20.0, "e": 29.0}, ...],
                   "breaks": [indices de palabra donde forzar corte de bloque]}
Uso: subtitulos.py entrada.json salida.ass salida.srt
"""
import json
import re
import sys
import unicodedata

W, H = 1080, 1920
GOLD = "&H004AD5FF&"   # #FFD54A en BGR de ASS
WHITE = "&H00FFFFFF&"

# Expresiones con énfasis (se comparan sin tildes y en minúsculas).
KEY_PHRASES = [
    "agujero negro", "no lo sabemos", "gravedad", "luz", "tiempo", "horizonte",
    "escapar", "espaguetizacion", "espagueti", "punto de no retorno",
]


def norm(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-zñ0-9 ]", "", t)


def mark_keywords(words):
    """Devuelve un conjunto de índices de palabras clave."""
    keys = set()
    toks = [norm(w["w"]) for w in words]
    for phrase in KEY_PHRASES:
        p = phrase.split()
        for i in range(len(toks) - len(p) + 1):
            if toks[i:i + len(p)] == p:
                keys.update(range(i, i + len(p)))
    return keys


FUNCTION_WORDS = {"a", "al", "con", "de", "del", "el", "en", "es", "la", "las", "lo", "los",
                  "mas", "ni", "no", "para", "que", "se", "sin", "su", "te", "tu", "tus", "un",
                  "una", "y", "como", "cada", "tan"}


def blocks(words, breaks, max_words=5, max_chars=26, keys=frozenset()):
    """Agrupa palabras en bloques de 3-6 palabras, cortando en pausas y puntuación.

    Nunca separa una expresión clave (p. ej. "agujero negro") ni deja un bloque terminado
    en una palabra átona ("un", "de", "que"...), salvo que el bloque ya sea demasiado largo.
    """
    phrase_of = {}
    toks = [norm(w["w"]) for w in words]
    for phrase in KEY_PHRASES:
        p = phrase.split()
        if len(p) < 2:
            continue
        for i in range(len(toks) - len(p) + 1):
            if toks[i:i + len(p)] == p:
                for k in range(i + 1, i + len(p)):
                    phrase_of[k] = True
    out, cur = [], []
    for i, w in enumerate(words):
        if cur:
            gap = w["s"] - words[i - 1]["e"]
            prev = words[i - 1]["w"]
            text_len = len(" ".join(x["w"] for x in cur + [w]))
            hard = i in breaks or gap > 0.35 or (re.search(r"[.?!…,]$", prev) and len(cur) >= 2)
            soft = len(cur) >= max_words or text_len > max_chars
            glued = phrase_of.get(i) or norm(prev) in FUNCTION_WORDS
            if hard or (soft and (not glued or len(cur) >= max_words + 1
                                  or text_len > max_chars + 12)):
                out.append(cur)
                cur = []
        cur.append(dict(w, i=i))
    if cur:
        out.append(cur)
    # Una palabra átona al final de un bloque pasa al inicio del siguiente.
    for k in range(len(out) - 1):
        if len(out[k]) > 2 and norm(out[k][-1]["w"]) in FUNCTION_WORDS:
            out[k + 1].insert(0, out[k].pop())
        elif len(out[k]) == 1 and norm(out[k][0]["w"]) in FUNCTION_WORDS:
            out[k + 1].insert(0, out[k].pop())
    out = [b for b in out if b]
    # Evita bloques de una sola palabra pegándolos al anterior cuando hay sitio.
    merged = []
    for b in out:
        if merged and len(b) == 1 and len(merged[-1]) < 6 and b[0]["s"] - merged[-1][-1]["e"] < 0.35:
            merged[-1].extend(b)
        else:
            merged.append(b)
    return merged


def ts_ass(t):
    t = max(0.0, t)
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def ts_srt(t):
    ms = int(round(max(0.0, t) * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def wrap_two_lines(texts):
    """Parte un bloque en dos líneas equilibradas si es largo."""
    full = " ".join(texts)
    if len(full) <= 18 or len(texts) < 3:
        return [texts]
    best, cut = 1e9, 1
    for k in range(1, len(texts)):
        a = len(" ".join(texts[:k]))
        b = len(" ".join(texts[k:]))
        if abs(a - b) < best:
            best, cut = abs(a - b), k
    return [texts[:cut], texts[cut:]]


def main():
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    words = data["words"]
    titles = data.get("titles", [])
    labels = data.get("labels", [])
    breaks = set(data.get("breaks", []))
    keys = mark_keywords(words)
    bl = blocks(words, breaks, keys=keys)

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Montserrat ExtraBold,70,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,3.5,3,5,120,150,0,1
Style: Title,Montserrat ExtraBold,84,&H004AD5FF,&H004AD5FF,&H00000000,&H96000000,0,0,0,0,100,100,2,0,1,5,4,5,110,150,0,1
Style: Label,Montserrat SemiBold,44,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,3,0,1,2,2,7,70,70,0,1
Style: Final,Montserrat ExtraBold,90,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,5,4,5,110,110,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    srt = []
    # Centro de los subtítulos: 69 % de la altura (zona segura de TikTok/Reels/Shorts).
    sub_x, sub_y = 525, int(H * 0.69)
    title_y = int(H * 0.235)

    def title_at(t):
        for ti in titles:
            if ti["s"] <= t < ti["e"]:
                return ti
        return None

    for n, b in enumerate(bl):
        start = b[0]["s"]
        nxt = bl[n + 1][0]["s"] if n + 1 < len(bl) else b[-1]["e"] + 0.6
        end = min(b[-1]["e"] + 0.45, nxt - 0.02)
        lines = wrap_two_lines([w["w"] for w in b])
        # Texto con resaltado dinámico: cada palabra clave dorada; la palabra que suena
        # crece del 100 % al 106 % mientras se pronuncia.
        idx = 0
        rendered = []
        for line in lines:
            parts = []
            for _ in line:
                w = b[idx]
                idx += 1
                t0 = int((w["s"] - start) * 1000)
                t1 = int((w["e"] - start) * 1000)
                color = GOLD if w["i"] in keys else WHITE
                if w["i"] in keys:
                    tag = (f"{{\\1c{color}\\fscx100\\fscy100\\t({t0},{t0 + 120},\\fscx106\\fscy106)"
                           f"\\t({max(t1, t0 + 130)},{max(t1, t0 + 130) + 160},\\fscx100\\fscy100)}}")
                else:
                    tag = f"{{\\1c{color}}}"
                parts.append(tag + w["w"])
            rendered.append(" ".join(parts))
        text = "\\N".join(rendered)
        # Entrada suave de 100 ms (fundido + leve subida de escala del bloque).
        anim = f"{{\\an5\\pos({sub_x},{sub_y})\\fad(100,60)\\fscx96\\fscy96\\t(0,100,\\fscx100\\fscy100)}}"
        # Si un título destacado coincide, se baja un poco el subtítulo para no chocar.
        ev.append(f"Dialogue: 1,{ts_ass(start)},{ts_ass(end)},Sub,,0,0,0,,{anim}{text}")
        plain = "\n".join(" ".join(x) for x in lines)
        srt.append((start, end, plain))

    for ti in titles:
        style = ti.get("style", "Title")
        y = ti.get("y", title_y)
        dur = int((ti["e"] - ti["s"]) * 1000)
        anim = (f"{{\\an5\\pos(525,{y})\\fad(140,220)\\fscx92\\fscy92"
                f"\\t(0,180,\\fscx100\\fscy100)\\t({max(dur - 400, 200)},{dur},\\fscx104\\fscy104)}}")
        ev.append(f"Dialogue: 2,{ts_ass(ti['s'])},{ts_ass(ti['e'])},{style},,0,0,0,,{anim}{ti['text']}")

    for lb in labels:
        pos = lb.get("pos", (70, 300))
        anim = f"{{\\an7\\pos({pos[0]},{pos[1]})\\fad(250,250)}}"
        ev.append(f"Dialogue: 3,{ts_ass(lb['s'])},{ts_ass(lb['e'])},Label,,0,0,0,,{anim}{lb['text']}")

    with open(sys.argv[2], "w", encoding="utf-8") as f:
        f.write(header + "\n".join(ev) + "\n")
    with open(sys.argv[3], "w", encoding="utf-8") as f:
        for k, (s, e, t) in enumerate(srt, 1):
            f.write(f"{k}\n{ts_srt(s)} --> {ts_srt(e)}\n{t}\n\n")
    print(f"{len(bl)} bloques de subtítulos, {len(titles)} títulos, {len(labels)} etiquetas")


if __name__ == "__main__":
    main()
