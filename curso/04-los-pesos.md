# 04 · Los pesos

## De dónde salen

Se tomaron **69 Shorts ya publicados** (de dos canales de clips de streamers, en español y en inglés), cada uno con sus vistas reales. De cada uno se armó una ficha con el título, el texto de arriba, el gancho y el guion, **sin las vistas**, en orden al azar. Varios calificadores (IA, por separado) los puntuaron con la rúbrica de este proyecto, y 20 se calificaron dos veces para ver si las notas eran estables.

Luego se miró qué nota separaba los que **despegaron** (1,5 veces la mediana de su canal o más, 8 de 69) del resto. AUC = probabilidad de que uno que despegó tenga más nota que uno que no (0,5 = azar, 1 = perfecto):

| Nota | AUC | Qué dice |
|---|---|---|
| nota «viral» genérica (la de antes) | 0,46 | no servía: peor que una moneda |
| pico (grita, explota) | 0,56 | casi nada por sí sola |
| se entiende | 0,58 | poco |
| arranque | 0,62 | poco para las vistas; es la que más ayuda al % visto |
| recortes del público | 0,68 | algo |
| promesa del título | 0,74 | bastante |
| juicio | 0,77 | bastante |
| **comentable** | **0,80** | la que más |
| predicción a ciegas | 0,84 | la IA, mirando todo junto, acierta bastante |

Dos calificadores distintos coincidieron mucho (0,77-0,96), así que las notas no son ruido.

**Lo más importante:** la mitad de los que despegaron **no** tenían un gran pico. El streamer no gritaba: decía algo y el video lo desmentía, o culpaba a otro de lo que fue culpa suya, y la gente se peleaba en los comentarios. Una regla de «descartar si no hay pico» habría tirado 3 de los 8. Por eso un momento solo es «suave» si le faltan **las tres**: pico, juicio y discusión.

## Por qué no dejar que una fórmula aprenda los pesos

Se probó: con 69 videos, una regresión que aprende sola los pesos **acertó menos** en videos que no había visto que estos pesos sencillos. Con pocos datos, lo sencillo gana. Por eso están redondeados y se revisan con más datos.

## Cuidado

- Son 69 videos de un nicho (clips de streamers de videojuegos). En tu nicho puede ser distinto.
- Las fichas eran texto. La IA de este proyecto también lee solo texto (la transcripción).
- **La prueba de verdad son tus videos**: [09 · El panel y la calibración](09-panel-y-calibrar.md).

## Cómo cambiarlos

En `config.toml`:

```toml
[pesos]
juicio = 25
comentable = 25
promesa = 20
se_entiende = 15
pico = 10
arranque = 5
```

No tienen que sumar 100: se normalizan. Puedes agregar una nota nueva solo si también la agregas en `streamclips/pesos.py → NOTAS` (así la IA sabe qué calificar).
