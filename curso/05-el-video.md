# 05 · El video

## Diseños

| `diseno` | Para qué | Cómo se ve |
|---|---|---|
| `completo` | TikTok LIVE (ya vertical), IRL, charlas | recorta el centro a 9:16 |
| `pila` | juegos con la cámara del streamer en una esquina | la cámara arriba, el juego abajo |
| `juego` | cuando lo importante es la pantalla | el juego recortado a 9:16 |
| `auto` | por defecto | `pila` si diste la cámara y el video es horizontal; si no, `completo` |

### Dónde está la cámara

```bash
streamclips encuadre clips/<carpeta>/fuente.mp4 --segundo 120
```

Te deja `encuadre.jpg` con una cuadrícula de 0,1 en 0,1. Si la cámara va de x=0,0 a 0,3 y de y=0,6 a 1,0:

```toml
[video]
camara = [0.0, 0.6, 0.3, 0.4]   # x, y, ancho, alto
```

## Los textos

- **Caja de arriba** (el «título fijo»): todo el clip, en una caja, con la *palabra clave* en color. Va en el 10 % de arriba, fuera de los botones de la app.
- **Gancho**: los 2 primeros segundos, grande, al centro.
- **Subtítulos**: 3 palabras por línea (`palabras_por_linea`), la que se dice en color (`color_activa`), en el tercio de abajo pero por encima de la zona que tapa la app.

Los textos se dibujan con Pillow y la fuente libre Montserrat (incluida, licencia OFL), así funcionan con cualquier ffmpeg.

## Sonido

El audio del directo se normaliza a −14 LUFS (lo que usan TikTok y YouTube). Para música de fondo, pon una canción **con licencia libre** (YouTube Audio Library, CC0, Pixabay…) en `video.musica`, bajita (`volumen_musica = 0.12`). La música del streamer o de la radio del juego puede traer reclamos de derechos.

## Duración

La IA recorta dentro de lo sugerido para la plataforma. Para forzar otra, edita la plataforma en `streamclips/datos/plataformas.toml` (`duracion_sugerida = [20, 40]`).
