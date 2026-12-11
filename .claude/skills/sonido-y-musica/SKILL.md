---
name: sonido-y-musica
description: La música y el sonido de los clips - qué música poner según el momento, de dónde sacarla con licencia (catálogo de streamclips, Biblioteca de audio de YouTube, Openverse CC0), cómo dar el crédito y cómo mezclarla para que no tape la voz. Úsala con "ponle música", "qué canción", "la música tapa la voz", "música sin copyright", "me reclamaron una canción".
---

# Sonido y música

Claude no oye: el sonido se juzga con números (LUFS, picos) y, si importa, lo escucha la persona.

## De dónde sale la música (en este orden)

1. **El catálogo de streamclips** (`streamclips musica`): pistas CC BY 4.0 de Kevin MacLeod elegidas por ánimo, que se bajan del sitio del autor. `streamclips musica bajar [ánimo]` las deja en `musica/` con su `CREDITOS.md`; el crédito se agrega solo a la descripción.
2. **La Biblioteca de audio de YouTube** (YouTube Studio → Biblioteca de audio): gratis, la baja cada persona con su cuenta. Licencia «sin atribución» = sin crédito. **No se redistribuye** (no se sube a un repo ni se comparte el archivo). Fuera de YouTube, Meta puede silenciarla.
3. **Openverse, solo CC0**: `https://api.openverse.org/v1/audio/?q=<palabra>&license=cc0&category=music`. Openverse no garantiza la licencia: abre la página de origen y confírmala antes de usarla.
4. **Nunca:** la música del directo (la radio del juego, la playlist del streamer), canciones comerciales, sonidos de CapCut/TikTok, ni «sin copyright» de YouTube sin licencia escrita.

## Qué música para qué momento

| Momento | Música |
|---|---|
| pelea, polémica, tensión | trap o drill oscuro y espaciado, o ambient oscuro |
| caos, fail, persecución | algo con ritmo, sin melodía que pelee con la voz |
| humor seco, silencio incómodo | casi nada, o bossa / «wii-core» suave |
| triunfo, clutch | algo que sube; phonk suave |
| charla, anécdota | lo-fi seco |

Lo de 2014-2016 con pizzicato, flautas o coros suena viejo y pelea con la voz: úsalo solo si no hay otra.

## Mezcla

- La voz siempre encima: música a ~12 % (`config.toml → [video] volumen_musica = 0.12`); bájala si la voz es suave.
- Una canción por clip; que no cambie a media frase.
- El remate pega más con silencio que con volumen: si puedes, que la música se calle justo antes.
- Final a -14 LUFS (el montaje ya normaliza).

## Si llega un reclamo

Con CC BY: responde con la licencia y el enlace de la pista. Con la biblioteca de YouTube en Facebook/Instagram: si Meta la silencia, ese clip va sin música allá.
