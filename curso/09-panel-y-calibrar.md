# 09 · El panel y la calibración

## El panel

```bash
streamclips panel
```

(o doble clic en `Abrir streamclips`). Se abre <http://127.0.0.1:8765> (solo en tu computador). **La ventana de la terminal tiene que quedar abierta** mientras lo uses: es el motor.

- **Configurar**: el asistente que conecta todo paso a paso, sin comandos.
- **Hacer clips**: pegas un enlace y ves el progreso en vivo.
- **Clips**: cada clip con su video, la fuerza, las notas, el título, lo publicado y sus vistas, y puedes:
- **Subir a TikTok / YouTube / Facebook / Instagram** con un botón;
- **Actualizar métricas** (lee las vistas de lo publicado);
- ver la **Calibración**.

## Las métricas

```bash
streamclips metricas
```

Pregunta a YouTube y a TikTok las vistas, los likes y los comentarios de lo que publicaste y los guarda en cada `clip.json`. En TikTok solo se ven los videos **públicos**.

## La calibración: ¿tus pesos aciertan?

```bash
streamclips calibrar
streamclips calibrar --red tiktok
```

Cruza las notas de cada clip con sus vistas reales:
- **rho**: si al subir la nota suben las vistas (−1 a 1; 0 = nada que ver);
- **AUC**: probabilidad de que un clip que despegó (1,5 veces tu mediana o más) tenga más nota que uno que no (0,5 = azar).

Con **30 clips o más** te propone pesos nuevos, proporcionales a lo que cada nota separa (entre 5 y 40). No cambia nada solo: si te convencen, los copias a `[pesos]` en `config.toml`.

**Cómo leerlo:** si una nota tiene AUC cerca de 0,5 con tus videos, no está sirviendo en tu nicho; bájale el peso. Si una tiene 0,75 o más, súbeselo. Revisa cada dos semanas.
