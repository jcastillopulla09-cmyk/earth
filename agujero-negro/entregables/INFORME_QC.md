# EVENTO CERO — EP01 · Informe de control de calidad

Valores medidos con ffprobe / ffmpeg sobre los archivos entregados (no son valores nominales).

## Archivos

| Archivo | Bytes | Duración | Video | Audio |
|---|---|---|---|---|
| `EVENTO_CERO_EP01_Agujero_Negro.mp4` (principal, con subtítulos) | 46.023.984 | 60,000 s | H.264 High, 1080×1920, 30/1 fps, 1800 fotogramas, 5933 kbps de media | AAC LC 48 kHz estéreo, 194 kbps |
| `EVENTO_CERO_EP01_Agujero_Negro_sin_subtitulos.mp4` (limpia) | 45.844.430 | 60,000 s | ídem, 5909 kbps de media | ídem |
| `EVENTO_CERO_EP01_Agujero_Negro_gancho_B.mp4` (variante del gancho) | 46.047.951 | 60,000 s | ídem, 5936 kbps de media | ídem |

Los tres pesan menos de 50.000.000 bytes y caen en el objetivo de 45–48 MB.

## Codificación

- VBR en dos pasadas, objetivo 6000 kbps, `vbv_maxrate=8000`, `vbv_bufsize=8000` (confirmado
  en la cabecera SEI de x264), preset `slower`, `tune=film`, `aq-mode=3` (protege negros y
  degradados), GOP de 2 s.
- El límite de 8000 kbps se aplica, como es estándar, mediante el búfer VBV. Por eso una
  ventana deslizante de 1 s puede llegar a ~13 Mbps en los planos con más detalle (disco de
  acreción), sin superar el modelo de búfer.
- Rec.709 SDR (primarias, transferencia y matriz BT.709, rango limitado), yuv420p.
- Fast Start: el átomo `moov` está al principio del archivo.
- Decodificación completa sin errores (0 mensajes de error de ffmpeg).

## Audio

- Sonoridad integrada: −14,0 LUFS. Pico verdadero: −1,5 dBTP (límite −1 dBTP).
- Una única pista de narración (8 tomas, sin solapamientos); audio nativo de los modelos
  de video desactivado en todas las generaciones.
- Narración verificada con Whisper: la transcripción coincide con el guion en las 8 líneas.

## Subtítulos

- 36 bloques, sincronizados por palabra con los tiempos de Whisper sobre la narración final.
- El texto sale del guion literal: tildes, mayúsculas y signos (¿?, …) revisados.
- Montserrat ExtraBold 70 px, blanco, palabras clave en #FFD54A, contorno y sombra,
  máximo 2 líneas, centro al 69 % de la altura, entrada de 100 ms, escala 100→106 % en las
  palabras clave.

## Revisión visual

- Revisados todos los planos con hojas de contacto antes del montaje: se descartó y regeneró
  la vista de canto con el disco vertical (M3), la imagen de escala con el agujero negro
  duplicado (M2) y el primer intento de espaguetización (la sonda se rompía en vez de
  estirarse). V4 tenía una dominante roja global que se corrigió fotograma a fotograma.
- El máster final se revisó cada 2 s: sin pantallas negras prolongadas, texto dentro de los
  márgenes seguros de Reels, títulos sin solaparse con los subtítulos.
- Bucle: el último fotograma de V8 coincide con el primero del video.

## Lo que no se pudo verificar ni hacer

- No puedo escuchar el audio: la mezcla se comprobó con medidas (sonoridad, picos,
  envolvente por tramos, transcripción), no de oído.
- Generación a 720p (límite de las generaciones ilimitadas): el 1080p final sale de un
  reescalado Lanczos, no de 1080p/4K nativo.
- Interpolación a 30 fps con FFmpeg (compensada por movimiento), no con IA.
