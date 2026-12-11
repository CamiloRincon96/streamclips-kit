# 03 · Cómo elige los momentos

Dos pasos: primero se buscan candidatos **sin IA** (rápido, gratis) y luego la IA califica solo esos.

## 1. Candidatos (sin IA)

Por cada segundo del directo se suma:
- **volumen** por encima de lo normal (gritos, risas, golpes);
- **palabras fuertes** (`config.toml → [momentos] palabras_fuertes`: «no puede ser», «jajaja», «no way»…);
- **ritmo** (muchas palabras seguidas = está pasando algo).

Se toman los `candidatos` segundos más fuertes, separados al menos `separacion_s`, y cada candidato empieza un poco antes del pico (para que se vea cómo se llega) y termina después.

Ajusta las palabras fuertes al idioma y a la jerga de tu streamer: es lo que más mejora los candidatos.

## 2. La calificación (con IA)

La IA recibe lo que se dice en cada candidato y devuelve, para cada uno:
- las notas de 0 a 10 (pico, juicio, comentable, promesa, se entiende, arranque, predicción);
- el **título**, la **caja** de arriba (con una *palabra clave*), el **gancho** de los 2 primeros segundos y un **primer comentario** que toma partido;
- el **recorte** exacto, para que empiece en la tensión y termine justo después de la reacción.

Con los pesos sale la **fuerza** (0-100). Si pico, juicio y comentable están los tres por debajo de `fuerza_min`, el momento es **suave** y no se corta.

## Cómo ayudarle

- Si el streamer habla otro idioma, pon `idioma` bien en `config.toml`.
- Si la IA no ve lo que pasa en pantalla (solo lee la transcripción), revisa tú los 2-3 primeros en el panel antes de publicar.
- `streamclips momentos <carpeta> --sin-ia` te deja solo los candidatos para elegir a mano.
