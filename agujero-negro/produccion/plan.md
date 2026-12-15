# EVENTO CERO — EP01: ¿QUÉ VERÍAS SI CAYERAS EN UN AGUJERO NEGRO? — Plan de producción

## Herramientas y modelos (Higgsfield)

| Tarea | Modelo / herramienta | Pago |
|---|---|---|
| Imágenes maestras y fondo de miniatura | Nano Banana Pro, 2K, 9:16 | Generaciones ilimitadas de prueba |
| Planos de video | Seedance 2.5 `omni_reference` (image-to-video, fotograma inicial/final y referencias), 720p, 9:16, audio nativo desactivado | Ilimitado de prueba |
| Narración | Text to Speech V2, motor ElevenLabs, voz preset *Brooks* | Ilimitado de prueba |
| Música original | ElevenLabs Music v2.5, 62 s, instrumental | 9,02 créditos (autorizados) |
| Efectos de sonido | Catálogo de efectos de Higgsfield (Epidemic Sound) | Incluido |
| Transcripción por palabra | faster-whisper "small" en el sandbox de Higgsfield | — |
| Montaje, interpolación, etalonaje, mezcla, subtítulos, exportación | FFmpeg (libx264, libass, minterpolate), Rubber Band, Python | — |

### Lo que no se pudo usar y por qué

- **Seedance a 1080p o 4K nativo:** las generaciones ilimitadas solo cubren 720p, y un plano
  de 8 s a 1080p cuesta 128 créditos (el saldo era de 10).
- **Reescalado con IA de Higgsfield (Topaz / ByteDance) e interpolación de fotogramas con IA:**
  sin cobertura ilimitada ni estimación de coste previa; no caben en el saldo restante.
  En su lugar: interpolación compensada por movimiento de FFmpeg (`minterpolate`, modo
  `mci`/`aobmc`) a 30 fps a resolución nativa, y reescalado Lanczos a 1080×1920.
- **Voz original diseñada por descripción:** Higgsfield no la ofrece; `create_voice` clona una
  voz a partir de una grabación de una persona, lo que no procede. Se eligió una voz preset.
- **GPT Image 2.6 en calidad alta 2K:** no cubierto por el ilimitado.
- La cuenta procesa como máximo 1 video y 2 trabajos en total a la vez, así que los recursos
  se generaron en serie.

## Selección de voz

Se probaron voces graves con la frase del gancho y se verificaron con Whisper (idioma y F0):
Caspian (84 Hz, es 0,991), Brooks (91 Hz, es 0,991), Alistair (es 0,868, acento).
Caspian resultó demasiado lenta para 60 s (necesitaba un 39 % de aceleración).
Elegida: **Brooks**, ritmo natural sin aceleración (~148 palabras/min).
Todas las líneas se verificaron con Whisper: transcripción idéntica al guion.

## Identidad del agujero negro

La imagen maestra `M1` fija sombra, anillo de fotones, disco lensado por encima y por debajo
de la sombra y brillo Doppler en un lado. Todos los planos la usan como referencia o como
fotograma inicial/final. El plano final (V8) termina en el fotograma 0,75 s de V1, con el que
empieza el video: bucle sin salto visible.

## Planos

| Plano | Escena | Entrada | Movimiento | Notas de revisión |
|---|---|---|---|---|
| V1 | 01 Gancho | start = M1 | Dolly rápido hacia el agujero negro | Se usa desde 0,75 s (antes el agujero era diminuto) |
| V2 | 02 Inmensidad | start = M2 (sonda + agujero) | Órbita lenta alejándose, paralaje | Viñeta superior para ocultar estelas |
| V3 | 03 Lente gravitacional | start = M1, end = M3 (de canto) | Cambio de inclinación hacia vista de canto | Arcos superior e inferior visibles |
| V4 | 04 Tiempo (observador lejano) | ref. M1 + M2 | Teleobjetivo, la sonda se aleja y enrojece | Corregida dominante roja global fotograma a fotograma |
| V5 | 05 Horizonte | ref. M1 | Caída en primera persona; la sombra llena el cuadro | Sin pared ni portal |
| V6 | 06 Sin escapatoria | ref. M1 | La luz exterior se contrae en un anillo cada vez más pequeño | Se usa desde 2,4 s, cámara lenta interpolada |
| V7b | 07 Espaguetización | ref. sonda | La sonda se estira en la dirección de caída y se fragmenta | Segundo intento; el primero se rompía en vez de estirarse |
| V8 | 08 Misterio | end = fotograma de V1 | Oscuridad, estrellas, retroceso hasta el agujero negro | Cierra el bucle |

## Narración y línea de tiempo (s)

| Línea | Inicio | Duración |
|---|---|---|
| 1 | 0,06 | 5,66 |
| 2 | 5,96 | 6,32 |
| 3 | 12,50 | 6,46 |
| 4 | 19,18 | 8,84 |
| 5 | 28,26 | 9,70 (pausa de 0,42 s antes de "nada especial") |
| 6 | 38,20 | 6,86 |
| 7 | 45,30 | 7,77 |
| 8 | 53,32 | 6,01 (pausa de 0,70 s antes de "no lo sabemos") |

La música generada se reestructuró (0–45,6 s + sección intensa 28,4–40 s con fundido
cruzado) para que el clímax caiga en la espaguetización y se apague antes de
"La verdad es que todavía…".

## Exportación

`scripts/exportar.py`: H.264 High, 1080×1920, 30 fps CFR, VBR dos pasadas 6000 kbps de media
y 8000 kbps de máximo, Rec.709 SDR, yuv420p, AAC 192 kbps 48 kHz estéreo, Fast Start;
comprueba el tamaño real y vuelve a codificar desde el máster si supera 50.000.000 bytes.
Mezcla: −14 LUFS integrados, pico verdadero ≤ −1 dBTP.

## Rigor científico

- Escenario: agujero negro de 4 millones de masas solares sin rotación (caída idealizada).
- El horizonte se representa como frontera causal invisible: sin pared, sin portal.
- La escena 04 se etiqueta "Perspectiva del observador distante": corrimiento al rojo
  gravitacional y dilatación temporal aparente.
- Las escenas 06 y 07 se etiquetan "Visualización teórica".
- La espaguetización se muestra con una sonda no tripulada, sin daño corporal.
- No se muestra la singularidad: "todavía no lo sabemos".
- La sonda es una idealización: una nave real no sobreviviría a la radiación de un disco de
  acreción luminoso (se indica en la descripción).
