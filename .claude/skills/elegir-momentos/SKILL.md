---
name: elegir-momentos
description: Elige qué momentos de un directo valen un clip y los califica con los pesos de streamclips (juicio, comentable, promesa, se entiende, pico, arranque), a ciegas y sin inflar. También revisa si los pesos aciertan con las vistas reales (calibrar). Úsala con "¿qué momento corto?", "califica estos momentos", "¿por qué eligió este?", "¿mis pesos sirven?", "calibra".
---

# Elegir y calificar momentos

## Lo que dicen los datos (69 Shorts calificados a ciegas contra sus vistas)

| Nota | Separaba lo que despegó (AUC) | Peso |
|---|---|---|
| comentable: hay dos bandos de verdad | 0,80 | 25 |
| juicio: se le puede juzgar (se contradice, culpa a otro, jura algo que el video desmiente, hace algo cruel o funable) | 0,77 | 25 |
| promesa: el título promete algo concreto que el video cumple | 0,74 | 20 |
| se entiende en 3 s sin conocer al streamer | 0,58 | 15 |
| pico: grita, explota, se ríe a gritos | 0,56 | 10 |
| arranque: del 0 al 12 pasa algo | 0,62 | 5 |

La nota «viral» a ojo no predecía nada (0,46). El pico solo tampoco: muchos que despegaron eran tranquilos pero juzgables.

## Cómo calificar

1. `streamclips momentos <carpeta>` busca candidatos (volumen, risas, palabras fuertes) y los manda a la IA con la rúbrica (`streamclips/ia.py`).
2. Si calificas tú: lee `candidatos.json` (el texto de cada tramo) y pon 0-10 a cada nota **con su porqué en una línea**. Primero las notas, después el título: si miras el título primero, inflas la promesa.
3. **Suave** = pico, juicio y comentable los tres por debajo de 6 → no se corta, aunque tenga buen texto.
4. Un 10 es raro. Contar, enseñar o comentar con calma no es pico aunque el tema sea polémico.
5. Lo que la gente recortó de OTRO minuto no cuenta para este tramo.
6. Si el streamer imita o exagera en broma, se califica (y se titula) como broma, no como si lo hubiera hecho de verdad.

## ¿Aciertan los pesos con TUS videos?

`streamclips metricas` y luego `streamclips calibrar`: correlación de cada nota con las vistas y una propuesta de pesos. Con menos de 30 videos con vistas, no cambies nada: es ruido. Los pesos se cambian en `config.toml → [pesos]` (o en el panel, Configurar → paso 4). Cambia uno o dos a la vez y vuelve a medir en dos semanas.
