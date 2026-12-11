---
name: revisar-clip
description: Revisa un clip montado como lo haría un editor antes de publicarlo - formato, duración, volumen, que nada tape una cara, zona segura de cada red, subtítulos fieles, el final, el título contra lo que de verdad pasa - y lo corrige. Úsala con "revísalo", "¿quedó bien?", "¿lo publico?", antes de cualquier publicación.
---

# Revisar un clip

Nunca digas «quedó perfecto» sin haber mirado los cuadros.

## 1 · Lo que se mide

```bash
ffprobe -v error -show_entries stream=width,height,r_frame_rate,codec_name -show_entries format=duration clip.mp4
ffmpeg -i clip.mp4 -af ebur128 -f null - 2>&1 | grep -E "I:|Peak"
```
- 1080×1920, 30 fps, H.264 + AAC.
- Duración dentro de lo que pide la red (`streamclips plataformas`) o del estilo aplicado.
- Volumen cerca de -14 LUFS, pico por debajo de -1 dB.

## 2 · Lo que se mira

Una hoja de cuadros (1 por segundo) y cuadros densos en el arranque y el final:
```bash
ffmpeg -i clip.mp4 -vf "fps=1,scale=270:-2,tile=6x10" -frames:v 1 hoja.jpg
```
Y se comprueba:
- **Ninguna cara tapada** por el título, los subtítulos ni nada.
- **Zona segura:** nada importante en el 20 % de abajo ni en el 15 % de la derecha (botones de la red), ni pegado arriba.
- **Subtítulos fieles:** todo lo que dice el streamer, cada vez que lo dice; groserías fieles o tapadas con #, nunca suavizadas.
- **El arranque:** en el segundo 0-2 ya pasa algo (nada de saludo ni explicación lenta).
- **El final:** acaba justo después de la reacción, no a media frase ni en un «pero», «y», «que», «but», «so».
- **El título y la caja** dicen lo que pasa y no cuentan el final (skill `textos-para-redes`).
- **Nada del streamer que no debería verse:** su chat, alertas, contadores, datos personales en pantalla.

## 3 · Corregir

- Tramo: edita `desde` / `hasta` del momento en `notas.json` y `streamclips cortar <carpeta> m01`.
- Textos: `clip.json` → `caja`, `gancho`, `titulo`, `comentario`; vuelve a cortar.
- Encuadre: `streamclips encuadre <fuente.mp4>` y `config.toml → [video] camara`.
- Vuelve a mirar la hoja después de cada cambio.

## 4 · Decirle a la persona (pocas líneas)

Qué clip es, qué pasa en una frase, qué corregiste, y lo que no pudiste arreglar.
