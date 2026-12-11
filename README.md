# streamclips-kit

**De un directo a clips verticales listos para TikTok, Shorts y Reels**: lo grabas o lo bajas, se oye con Whisper, se buscan los mejores momentos, una IA los califica con **pesos probados contra vistas reales**, se montan en 9:16 con título y subtítulos, se publican y los mides en tu propio panel.

Funciona en **Mac y Windows** (y Linux). Todo corre en tu computador; tus claves se quedan en tu computador.

```bash
streamclips auto https://www.tiktok.com/@alguien/live      # graba el LIVE y saca los clips
streamclips auto https://www.twitch.tv/videos/123456789    # o un VOD de Twitch, Kick, YouTube…
streamclips panel                                          # míralos, publícalos y mide
```

## Qué hace

| Paso | Comando | Con qué |
|---|---|---|
| 1. Bajar o grabar | `bajar`, `grabar`, `vigilar` | yt-dlp + ffmpeg (TikTok LIVE, Twitch, Kick, YouTube…) |
| 2. Oír | (automático) | faster-whisper, gratis y local |
| 3. Buscar momentos | `momentos` | gritos, risas, palabras fuertes, ritmo |
| 4. Calificar y titular | `momentos` | Claude Code, la API de Anthropic o «manual» (cualquier chat) |
| 5. Montar | `cortar` | ffmpeg + Pillow: 9:16, caja de título, gancho, subtítulos palabra a palabra |
| 6. Publicar | `publicar`, `--publicar` | API oficial de YouTube, TikTok y Meta (Facebook e Instagram) |
| 7. Medir | `metricas`, `calibrar`, `panel` | vistas reales contra tus notas |

`streamclips auto` hace del 1 al 5 de una (y el 6 con `--publicar youtube tiktok`).

## Empieza aquí

**Sin comandos (recomendado):**
1. Baja el proyecto (Code → Download ZIP) y descomprímelo.
2. Doble clic en **`Instalar (Mac).command`** o **`Instalar (Windows).bat`**.
3. Se abre el panel con un **asistente que te guía paso a paso**: herramientas, dónde quedan los clips, la IA, tu primer clip, y conectar TikTok, YouTube, Instagram y Facebook con botones.
4. Los demás días: doble clic en **`Abrir streamclips`**. Se abre una ventana que **tiene que quedar abierta** y el panel en `http://127.0.0.1:8765`.

La guía completa, con el mapa de dónde queda cada cosa: **[curso/GUIA-PASO-A-PASO.md](curso/GUIA-PASO-A-PASO.md)**.

**Con la terminal:** `bash scripts/instalar.sh` (Mac) o `powershell -ExecutionPolicy Bypass -File scripts\instalar.ps1` (Windows), luego `streamclips doctor`, `streamclips auto <enlace>` y `streamclips panel`. El curso: **[curso/00-empieza-aqui.md](curso/00-empieza-aqui.md)**.

## Skills para Claude Code

Si abres la carpeta con [Claude Code](https://claude.com/claude-code), trae 7 skills en `.claude/skills/` que guían cada paso como lo haría un editor:

| Skill | Para qué |
|---|---|
| `streamclips` | la puerta: qué paso toca, qué comando o pestaña, dónde queda cada cosa |
| `elegir-momentos` | calificar con los pesos, a ciegas y sin inflar; revisar si aciertan |
| `textos-para-redes` | título, caja, gancho, primer comentario, caption y hashtags por red, que suenen a persona |
| `estilo-de-referencia` | «me gusta cómo edita este»: mide un perfil, canal o reel y lo pasa a tu configuración |
| `revisar-clip` | la revisión de editor antes de publicar (caras, zona segura, subtítulos, final) |
| `sonido-y-musica` | qué música, de dónde con licencia, el crédito y la mezcla |
| `conectar-redes` | TikTok, YouTube y Meta de la mano, y qué hacer con cada error |

## Copiar un estilo y la música

- `streamclips estilo <perfil, canal o video>`: mide la duración, el ritmo de cortes, qué tan rápido hablan, cómo titulan y qué les pegó; `--aplicar` lo pasa a tu `config.toml`. También en el panel.
- `streamclips musica bajar`: pistas con licencia CC BY que se bajan del sitio de su autor; el crédito va solo en la descripción.

Detalle: [curso/12-estilo-y-musica.md](curso/12-estilo-y-musica.md).

## Los pesos

Cada momento recibe notas de 0 a 10 y se juntan en una **fuerza** de 0 a 100:

| Nota | Peso | Qué mide |
|---|---|---|
| juicio | 25 | se le puede juzgar al streamer: se contradice, culpa a otro, jura algo que el video desmiente |
| comentable | 25 | hay dos bandos: la gente va a discutir en los comentarios |
| promesa | 20 | el título promete algo concreto y el clip lo cumple |
| se_entiende | 15 | quien no conoce al streamer entiende en 3 s qué pasa |
| pico | 10 | el streamer explota, grita, se ríe a gritos |
| arranque | 5 | del segundo 0 al 12 pasa algo |

Salieron de **calificar a ciegas 69 Shorts publicados y cruzarlos con sus vistas reales**: lo que más separó los que despegaron fue que se discuta y que se le pueda juzgar al streamer; que grite o explote, casi nada. El detalle y cómo cambiarlos: [curso/04-los-pesos.md](curso/04-los-pesos.md). Con `streamclips calibrar` mides si aciertan **con tus propios videos**.

## Plataformas

`streamclips plataformas` da la duración y los consejos de cada red. Tú decides la duración en `config.toml`.

| Red | Sugerido | Publicar por API |
|---|---|---|
| TikTok | 15-45 s | sí: borrador en tu app, o directo con app auditada ([curso/06-tiktok.md](curso/06-tiktok.md)) |
| YouTube Shorts | 20-55 s | sí ([curso/07-youtube.md](curso/07-youtube.md)) |
| Instagram / Facebook Reels | 15-40 s | sí: Graph API de Meta con tu app ([curso/08-otras-redes.md](curso/08-otras-redes.md)) |

## Tus claves

- Van en **`.env`** (copia `.env.ejemplo`) y los permisos en **`.secretos/`**. Los dos están en `.gitignore`: nunca se suben.
- Cada quien crea **su propia** app de TikTok y **su propio** proyecto de Google. Este repo no trae ninguna clave.

## Úsalo bien

Saca clips de directos tuyos o de creadores que te dieron permiso (o de campañas de clips que lo permiten), da el crédito y respeta las reglas de cada plataforma. Más en [curso/11-reglas.md](curso/11-reglas.md).

---

**English (short):** streamclips-kit turns a livestream (TikTok LIVE, Twitch, Kick, YouTube) into vertical clips: records or downloads it, transcribes locally with Whisper, finds candidate moments, scores them with an LLM using weights validated blind against real view counts, renders 9:16 clips with a title box and word-by-word captions using ffmpeg + Pillow, publishes through the official YouTube and TikTok APIs, and shows everything in a local dashboard with a calibration report. Mac, Windows and Linux. Docs are in Spanish under `curso/`. MIT license.
