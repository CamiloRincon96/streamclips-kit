---
name: estilo-de-referencia
description: Cuando alguien manda un perfil, un canal, un TikTok, un reel o un Short y dice "me gusta este tipo de edición" o "quiero que se vea así". Mide el estilo con `streamclips estilo` (duración, ritmo de cortes, velocidad del habla, volumen, títulos, hashtags, lo que más pegó), MIRA las hojas de cuadros para lo visual, escribe qué se puede copiar y qué no, y lo pasa a config.toml. Úsala con "me gusta cómo edita…", "hazlo como este", "analiza este canal", "copia este estilo", un enlace de TikTok/Instagram/YouTube.
argument-hint: "<enlace de perfil, canal o video>"
---

# Estilo de referencia

Se copia **la forma** (ritmo, duración, cómo van los textos, cómo arranca y cierra), **nunca el contenido**: no se reutiliza ni se recorta el video de otro.

## 1 · Medir

```bash
streamclips estilo <enlace>                # perfil o canal: sus últimos 8 videos
streamclips estilo <enlace> --cuantos 15   # más videos = firma más fiable
streamclips estilo <video>                 # uno solo (enlace o archivo)
```

Queda en `estilos/<nombre>/`: `estilo.json` (los números), `ESTILO.md` (el informe) y `hoja-N.jpg` (12 cuadros de cada video).

Funciona con lo que yt-dlp pueda leer: YouTube (canal → sus Shorts), TikTok (perfil o video), Instagram (reel público; los perfiles suelen pedir sesión), Twitch/Kick (clips y VODs). Si pide iniciar sesión: que la persona baje 2-3 videos y pase los archivos.

## 2 · Mirar (los números no ven esto)

Abre cada `hoja-N.jpg` con Read y completa en `ESTILO.md` la sección «Para mirar»:
- dónde va el título (arriba, en caja, en el medio) y sus colores;
- subtítulos: palabra por palabra o frase, tamaño, mayúsculas, color de la palabra activa, dónde van;
- cuánto sale la cara y cuánto el juego/escena; pantalla partida o completa;
- zoom, sacudidas, emoji, stickers, barras de progreso, marcadores;
- cómo arranca (primeros 2 s) y cómo termina (loop, cartel, corte).

Para el primer segundo y los cortes, saca cuadros densos: `ffmpeg -ss <t> -i estilos/<n>/videos/<id>.mp4 -frames:v 1 cuadro.jpg`.

## 3 · Decir qué se puede llevar

En 5-8 líneas para la persona, separando:
- **Se aplica solo** (`--aplicar`): rango de duración (`[estilo] duracion`), palabras por línea de subtítulo, hashtags, y las notas de estilo que la IA usa al escribir títulos (`[estilo] notas`).
- **Se cambia a mano en `config.toml → [video]`**: colores (`color_titulo`, `fondo_titulo`, `color_activa`), `diseno` (pila / completo), `palabras_por_linea`, música.
- **Lo que el kit todavía no hace** (dilo claro, no lo prometas): muchos cortes dentro de un clip, zooms, stickers, emoji animados. Esos se hacen en un editor (CapCut, Premiere, DaVinci) sobre el `clip.mp4`.

## 4 · Aplicar y comprobar

`streamclips estilo <enlace> --aplicar`, luego `streamclips cortar <carpeta> m01` y comparar la hoja del clip nuevo con la de la referencia. Los números de la firma son medianas: con 1 solo video, tómalos como pista.

## Cuidado

- Los cortes se cuentan por cambio de escena; los saltos dentro del mismo plano (jump cuts) pueden contarse de menos.
- Las vistas que da yt-dlp son públicas y del momento; «el que más pegó» es una pista, no una ley.
- No se bajan videos privados ni se esquiva un inicio de sesión.
