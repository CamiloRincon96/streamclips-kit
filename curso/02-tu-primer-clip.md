# 02 · Tu primer clip

## Desde un TikTok LIVE

Mientras el directo está en vivo:

```bash
streamclips auto https://www.tiktok.com/@usuario/live --minutos 20
```

Graba 20 minutos (Ctrl+C lo para antes y se queda con lo grabado), oye todo con Whisper, busca los momentos, los califica y monta los 3 mejores.

¿Ya terminó el LIVE? Si es **tuyo**, baja la repetición desde TikTok Studio y pásale el archivo:

```bash
streamclips auto ~/Descargas/mi-live.mp4
```

## Desde un VOD (Twitch, Kick, YouTube)

```bash
streamclips auto https://www.twitch.tv/videos/123456789
streamclips auto https://www.twitch.tv/videos/123456789 --desde 3600 --hasta 5400   # solo de la hora 1 a la 1:30
```

En directos de varias horas, baja solo un tramo: Whisper tarda más o menos lo que dura el audio (menos con el modelo `base`).

## Qué queda

```
clips/2026-12-11-2030-tiktok-usuario/
  fuente.mp4          el directo (o el tramo)
  palabras.json       lo que se dijo, palabra por palabra
  candidatos.json     los momentos que encontró
  notas.json          las notas de la IA, ordenadas por fuerza
  clips/m03/clip.mp4  ← tu clip
  clips/m03/clip.json título, caja, gancho, comentario, notas
  clips/m03/portada.jpg
```

## Por pasos (si quieres controlar cada uno)

```bash
streamclips momentos <enlace>                  # baja, oye, busca y califica
streamclips cortar clips/<carpeta> m03 m05     # monta los que tú elijas
streamclips publicar clips/<carpeta>/clips/m03 tiktok
```

## Para qué plataforma

```bash
streamclips plataformas
streamclips auto <enlace> --plataforma youtube
```

La plataforma cambia la duración que se le pide a la IA. Si quieres otra, edita `streamclips/datos/plataformas.toml` o pídele otra duración en `config.toml` (ver [05 · El video](05-el-video.md)).
