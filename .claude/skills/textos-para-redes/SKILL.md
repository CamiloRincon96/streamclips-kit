---
name: textos-para-redes
description: Escribe y corrige los textos de un clip para cada red - el título de YouTube, la caja de arriba del video, el gancho de los primeros 2 s, el primer comentario, el caption de TikTok, la línea de Instagram/Facebook y los hashtags - para que suenen a persona, prometan algo y hagan comentar, sin mentir. Úsala con "escríbele el título", "mejora el caption", "qué hashtags", "el primer comentario", "suena a IA".
---

# Textos para redes

Antes de escribir: mira el clip entero (o lee `palabras.json` del tramo). Solo lo que de verdad pasa.

## Las piezas (en `clip.json`)

| Campo | Qué es | Reglas |
|---|---|---|
| `caja` | el título dentro del video, arriba | 3-8 palabras, ≤40 letras, empieza por el streamer, solo la premisa (nunca cómo termina), *una* palabra entre asteriscos = lo que está en juego |
| `gancho` | texto grande de los primeros 2 s | 2-7 palabras: la frase más bestia, el número que duele o una pregunta de dos lados |
| `titulo` | título de YouTube / TikTok | 30-55 letras, se entiende sin ver el video, distinto de la caja |
| `comentario` | primer comentario del canal | toma partido con un detalle concreto, 8-120 letras |
| (descripción) | la arma `publicar.py` | título + crédito + 3-5 hashtags |

## Que suene a persona

- Minúscula, como se escribe en el celular. Como mucho UNA palabra en MAYÚSCULAS, y solo si es la clave.
- Sin dos puntos, sin emoji en el título, sin ¿ ¡ de más.
- **Prohibido lo que suena a máquina:** «y pasó esto», «no vas a creer», «lo pagó caro», «se le fue de las manos», «el karma», «then this happens», «you won't believe», «big mistake».
- Cada título empieza distinto; que no se note una plantilla.
- «tiene razón» / «is right» como mucho uno de cada cinco: toma partido con lo concreto, no con la muletilla.

## Que prometa (y cumpla)

Quien lo lee tiene que querer ver algo o enterarse de algo. Ganchos que funcionan, con lo que de verdad pasó:
- el choque entre lo que dice y lo que pasa: «[streamer] jura que X, pero…» (sin contar el final);
- el número que duele: «90 horas borradas en un segundo»;
- la pelea con nombre: «X contra su chat por …»;
- el superlativo que el video sostiene: «el peor aterrizaje que se ha visto»;
- la palabra que pica: nunca, nadie, el único, de verdad, a propósito.

Si el título promete y el video no cumple, la gente se va en el segundo 3. Nunca se inventa ni se afirma algo falso de una persona real.

## El primer comentario

Opina como alguien con criterio: un detalle del video y una postura que el otro bando no se aguanta responder. Nunca «¿qué opinan?», «comenta», «dale like». Sin emoji ni coqueteo.

## Por red

| Red | Texto | Hashtags |
|---|---|---|
| YouTube Shorts | título + descripción con crédito | 3-5, sin #fyp #viral #parati |
| TikTok | el título como caption, corto | 3-4 del nicho |
| Instagram / Facebook | UNA línea natural, ≤90 letras, sin hashtags ni enlaces | ninguno o 1-2 |

Los hashtags fijos van en `config.toml → [subir] hashtags`; no repitas la misma lista en todos.
