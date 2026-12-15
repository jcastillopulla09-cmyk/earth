# EVENTO CERO — Episodio 01: textos para publicar

> Nota de rigor: la caída es una simulación idealizada hacia un agujero negro de cuatro
> millones de masas solares sin rotación (de la masa de Sagitario A\*, el del centro de la
> Vía Láctea). Una nave real no sobreviviría a la radiación de un disco de acreción
> luminoso, y el interior se muestra como visualización teórica, no como observación.

---

## Instagram Reels (plataforma principal)

**Archivo:** `EVENTO_CERO_EP01_Agujero_Negro.mp4`
**Portada:** `miniatura_EVENTO_CERO_EP01.jpg` ("YA NO PUEDES VOLVER")

**Descripción:**

Podrías cruzar el punto de no retorno… y no sentir nada. 🕳️

Desde fuera te verían ir cada vez más lento, volverte más rojo y desvanecerte.
Para ti, el tiempo seguiría pasando con normalidad… hasta que la gravedad empezara a estirarte.

🔭 Lente gravitacional: ves parte del disco que está DETRÁS del agujero negro.
⏳ Dilatación temporal: el ritmo del tiempo depende de quién observa.
🚪 Horizonte de sucesos: una frontera invisible, no una pared.
🍝 Espaguetización: las fuerzas de marea estiran todo lo que cae.

¿Y en el centro? La verdad es que todavía no lo sabemos.

👉 ¿Te atreverías a entrar? Responde SÍ o NO.

EVENTO CERO · Física extrema en 60 segundos. Episodio 01.
Simulación cinematográfica idealizada basada en la relatividad general.

**Cinco hashtags:**
#agujeronegro #astronomia #astrofisica #relatividad #divulgacioncientifica

**Comentario recomendado para fijar:**

Dato real: en un agujero negro de 4 millones de masas solares, la diferencia de gravedad
entre tus pies y tu cabeza al cruzar el horizonte es de apenas una diezmilésima de la
gravedad terrestre. Por eso podrías cruzarlo sin sentir nada. En uno de pocas masas solares, te
espaguetizarías mucho antes de llegar. ¿En cuál preferirías caer? 👇

---

## Versión alternativa del gancho inicial (prueba A/B)

Archivo: `EVENTO_CERO_EP01_Agujero_Negro_gancho_B.mp4`, idéntico al principal salvo los
primeros 3 segundos:

| | Primeros 3 s | Texto destacado |
|---|---|---|
| A (principal) | Avance rápido hacia el agujero negro, que llena el encuadre | PODRÍAS NO SENTIR NADA |
| B (alternativa) | Caída en primera persona: la sombra se traga el encuadre | ESTO ES LO ÚLTIMO QUE VERÍAS |

La narración es la misma en ambas. Publicar una y, si la retención a los 3 s es baja,
probar la otra en una semana distinta (Instagram no permite cambiar el video de un Reel ya
publicado).

**Primera línea alternativa de la descripción:**
Esto es lo último que verías antes de cruzar el horizonte de sucesos. 🕳️

---

## Otras plataformas (si se reutiliza)

**TikTok:** misma descripción; hashtags #agujeronegro #espacio #astronomia #ciencia #fisica.
**YouTube Shorts:** título "¿Qué verías si cayeras en un agujero negro? 🕳️ #shorts".

No se ha publicado nada automáticamente.

---

## Configuración de voz para futuros episodios

Para que la voz sea la identidad sonora del canal, repetir exactamente:

| Parámetro | Valor |
|---|---|
| Herramienta | Higgsfield · Text to Speech V2 (`text2speech_v2`) |
| Motor | `elevenlabs` |
| Tipo de voz | `preset` |
| Voz | **Brooks** — `voice_id` `c2acff45-84b2-4974-892d-89fa2d4e5598` |
| Texto | Una frase o escena por petición; puntos suspensivos ("...") para pausas dramáticas |
| Posproducción | `produccion/scripts/narracion.py`: pausas internas ≤ 0,30–0,45 s, sin cambio de tempo |
| Cadena de mezcla | pasa-altos 70 Hz, +1,5 dB a 180 Hz, +1,5 dB a 3,2 kHz, compresor 3:1 |
| Ritmo resultante | ~148 palabras por minuto |

Brooks es una voz de catálogo sintética (F0 medio ~91 Hz), no un clon de ninguna persona
real. Higgsfield no ofrece diseño de voz por descripción: la creación de voz propia
(`create_voice`) exige grabar o subir audio de una persona, así que no se usó.
