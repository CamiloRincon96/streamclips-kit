# 12 · Copiar un estilo que te gusta, y la música

## «Me gusta cómo edita este»

Pega un perfil, un canal, un TikTok, un reel o un Short:

```bash
streamclips estilo https://www.tiktok.com/@alguien            # sus últimos 8 videos
streamclips estilo https://www.youtube.com/@canal --cuantos 15  # sus Shorts
streamclips estilo https://www.instagram.com/reel/XXXX          # uno solo
streamclips estilo referencia.mp4 --aplicar                    # y pásalo a tu config.toml
```

O en el panel: **Hacer clips → ¿Te gusta cómo edita alguien?**

Queda en `estilos/<nombre>/`:

| Archivo | Qué tiene |
|---|---|
| `ESTILO.md` | la «firma»: duración típica y rango, cambios de imagen cada 10 s, cuánto dura un plano, cuándo llega el primer corte, palabras por segundo, cuándo empieza a hablar, volumen, cómo titula (minúscula, largo, emoji), sus hashtags y el video que más le pegó |
| `estilo.json` | lo mismo, en datos, video por video |
| `hoja-N.jpg` | 12 cuadros de cada video, para **mirar** lo que los números no ven: dónde va el título, cómo son los subtítulos, cuánto sale la cara |

Con `--aplicar` pasa a tu `config.toml` lo que el kit sabe hacer: el rango de duración, las palabras por línea del subtítulo, los hashtags y unas notas de estilo que la IA usa al escribir los títulos. Los colores y el diseño se cambian a mano en `[video]` mirando las hojas. Muchos cortes dentro de un clip, zooms o stickers todavía no los hace el kit: eso va en un editor sobre el `clip.mp4`.

Si usas Claude Code, la skill **`estilo-de-referencia`** hace todo esto y además mira las hojas por ti y completa el informe.

**Se copia la forma, nunca el contenido.** Los videos se bajan en baja calidad solo para medirlos; no se recortan ni se publican.

## La música

```bash
streamclips musica                 # la lista, por ánimo
streamclips musica bajar           # baja todas (unos 60 MB) a musica/
streamclips musica bajar tension   # o solo las de un ánimo
```

Y en `config.toml`:

```toml
[video]
musica = "auto"          # una por el ánimo de cada momento (la IA lo anota)
# musica = "animo:epico" # siempre de ese ánimo
# musica = "mi-cancion.mp3"
volumen_musica = 0.12
```

| De dónde | Licencia | En el repo |
|---|---|---|
| Kevin MacLeod (incompetech.com), 14 pistas elegidas | CC BY 4.0: se usa en todas las redes, también monetizado, **con crédito** | solo el catálogo; el mp3 se baja del sitio del autor |
| Biblioteca de audio de YouTube | gratis con tu cuenta, sin crédito en YouTube | solo los nombres que nos gustaron (`streamclips musica` los lista). **No se pueden compartir los archivos**: cada quien las baja en YouTube Studio → Biblioteca de audio |
| Openverse | solo CC0, comprobando la licencia en la página de origen | — |

El crédito de las CC BY se agrega solo a la descripción al publicar (`clip.json → musica`). Nunca uses la música que suena en el directo ni canciones comerciales: YouTube y Meta las reclaman.
