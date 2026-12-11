"""Los pesos: cómo se juntan las notas de un momento en una sola «fuerza» de 0 a 100, y cuándo un momento es «suave".

Las notas (0-10), lo que significan y por qué pesan lo que pesan están en curso/04-los-pesos.md. En corto: se probaron
a ciegas 69 Shorts contra sus vistas reales y lo que mejor separó lo que despega fue que la gente lo vaya a discutir
(comentable) y que se le pueda juzgar al streamer (juicio); el pico solo (que grite o explote) casi no predijo nada.
"""
NOTAS = {
    "pico": "lo más fuerte que HACE o SUELTA el streamer y se le ve: explota, grita, se ríe a gritos, pelea, hace algo "
            "funable. Contar o comentar con calma = 0-3 aunque el tema sea polémico; acción del juego sin reacción = 3-5.",
    "juicio": "la gente puede juzgarlo: se contradice, se excusa, culpa a otro (al chat, al juego) de lo que fue culpa "
              "suya, miente y lo pillan, jura algo que el video desmiente, es cruel o arrogante y le sale mal.",
    "comentable": "hay dos bandos de verdad: la gente va a discutir quién tiene razón o a defenderlo o atacarlo.",
    "promesa": "el título promete algo concreto que dan ganas de ver o de saber, y el momento lo cumple.",
    "se_entiende": "alguien que no conoce al streamer ni el juego entiende en 3 s quién es, qué pasa y qué está en juego.",
    "arranque": "del segundo 0 al 12 pasa algo (acción, reacción fuerte), no una preparación hablada.",
    "prediccion": "tu apuesta: 0 = muy abajo del promedio del canal, 5 = en el promedio, 8 = el doble, 10 = el triple.",
}


def fuerza(notas, pesos):
    """0-100: el promedio pesado de las notas (0-10). Lo que falte cuenta 0."""
    total = sum(pesos.values()) or 1
    suma = 0.0
    for k, p in pesos.items():
        v = (notas or {}).get(k)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            suma += max(0.0, min(10.0, float(v))) * p
    return round(suma / total * 10, 1)


def es_suave(notas, minimo=6):
    """Momento suave: no hay pico, ni juicio, ni nada que discutir (las tres por debajo del mínimo). Así no se pierde
    el momento donde el streamer no explota pero se le puede juzgar (el que más despegó en la prueba era así)."""
    tres = [(notas or {}).get(k) for k in ("pico", "juicio", "comentable")]
    return all(isinstance(t, (int, float)) for t in tres) and all(t < minimo for t in tres)


def ordenar(momentos, pesos, minimo=6):
    """Los momentos con su fuerza, de más a menos; los suaves al final y marcados."""
    for m in momentos:
        m["fuerza"] = fuerza(m.get("notas"), pesos)
        m["suave"] = es_suave(m.get("notas"), minimo)
    return sorted(momentos, key=lambda m: (m["suave"], -m["fuerza"]))
