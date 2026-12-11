"""Montar el clip vertical con ffmpeg y Pillow (sin programas de edición): el encuadre, el título fijo arriba en una caja, el
gancho de los 2 primeros segundos y los subtítulos palabra por palabra con la que se dice resaltada.

Diseños:
  completo → recorta el centro del directo a 9:16 (charlas, IRL, TikTok LIVE que ya es vertical)
  pila     → la cámara del streamer arriba y el juego abajo (necesita video.camara en config.toml)
  juego    → el juego a pantalla completa (recorte al centro)
"""
import json
import re
from pathlib import Path

from .herramientas import correr, tamano


FUENTE = Path(__file__).resolve().parent / "datos" / "fuentes" / "Montserrat-Bold.ttf"


def rgb(hexa, alfa=255):
    h = hexa.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alfa)


def tokens(texto, color, clave):
    """«Ana roba un *caza*» → [(palabra, color)] con la palabra entre asteriscos en el color de la clave."""
    salida, dentro = [], False
    for parte in re.split(r"(\*)", (texto or "").replace("\n", " ")):
        if parte == "*":
            dentro = not dentro
            continue
        for w in parte.split():
            salida.append((w, clave if dentro else color))
    return salida


def _lineas(toks, fuente, ancho_max):
    lineas, actual, ancho = [], [], 0.0
    esp = fuente.getlength(" ")
    for w, c in toks:
        l = fuente.getlength(w)
        if actual and ancho + esp + l > ancho_max:
            lineas.append(actual)
            actual, ancho = [], 0.0
        actual.append((w, c, l))
        ancho += (esp if len(actual) > 1 else 0) + l
    if actual:
        lineas.append(actual)
    return lineas, esp


def dibujar(img, toks, tam, centro_y, ancho_max, borde=0, caja=None, margen=26):
    """Escribe el texto centrado en centro_y (varias líneas si no cabe). caja=(r,g,b,a) le pone un fondo redondeado."""
    from PIL import ImageDraw, ImageFont
    if not toks:
        return
    f = ImageFont.truetype(str(FUENTE), tam)
    lineas, esp = _lineas(toks, f, ancho_max)
    alto_l = int(tam * 1.18)
    total = alto_l * len(lineas)
    y = int(centro_y - total / 2)
    d = ImageDraw.Draw(img)
    W = img.width
    if caja:
        ancho = max(sum(x[2] for x in ln) + esp * (len(ln) - 1) for ln in lineas)
        d.rounded_rectangle([W / 2 - ancho / 2 - margen, y - margen * 0.7, W / 2 + ancho / 2 + margen,
                             y + total + margen * 0.5], radius=22, fill=caja)
    for ln in lineas:
        ancho = sum(x[2] for x in ln) + esp * (len(ln) - 1)
        x = W / 2 - ancho / 2
        for w, c, l in ln:
            d.text((x, y), w, font=f, fill=c, stroke_width=borde, stroke_fill=(0, 0, 0, 255))
            x += l + esp
        y += alto_l


def trozos(palabras, por_linea):
    """Agrupa las palabras en frases cortas, cortando en las pausas."""
    grupo, salida = [], []
    for w in palabras:
        if grupo and (len(grupo) >= por_linea or w["s"] - grupo[-1]["e"] > 0.6):
            salida.append(grupo)
            grupo = []
        grupo.append(w)
    if grupo:
        salida.append(grupo)
    return salida


def estados(palabras, caja, gancho, dur, por_linea):
    """La línea de tiempo de lo que hay escrito: [(desde, hasta, {"caja", "gancho", "subs": [(palabra, activa)]})]."""
    fin_gancho = min(2.2, dur) if gancho else 0.0
    marcas = {0.0, dur, fin_gancho}
    subs = []
    for g in trozos(palabras, por_linea):
        a, b = max(g[0]["s"], fin_gancho), min(g[-1]["e"] + 0.15, dur)
        for i, w in enumerate(g):
            wa = max(w["s"], a)
            wb = min(g[i + 1]["s"], b) if i + 1 < len(g) else b
            if wb > wa:
                subs.append((round(wa, 2), round(wb, 2), [(x["w"], x is w) for x in g]))
                marcas.update((round(wa, 2), round(wb, 2)))
    marcas = sorted(m for m in marcas if 0 <= m <= dur)
    salida = []
    for a, b in zip(marcas, marcas[1:]):
        if b - a < 0.01:
            continue
        medio = (a + b) / 2
        linea = next((s[2] for s in subs if s[0] <= medio < s[1]), None)
        salida.append((a, b, {"caja": caja, "gancho": gancho if medio < fin_gancho else None, "subs": linea}))
    return salida


def capa(estado, v, y_subs):
    from PIL import Image
    W, H = v["ancho"], v["alto"]
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    blanco, clave = (255, 255, 255, 255), rgb(v["color_activa"])
    if estado["caja"]:
        dibujar(img, tokens(estado["caja"], rgb(v["color_titulo"]), clave), 58, int(H * 0.12), W * 0.78,
                caja=rgb(v["fondo_titulo"], 225))
    if estado["gancho"]:
        dibujar(img, tokens(estado["gancho"].upper(), blanco, clave), 100, int(H * 0.45), W * 0.86, borde=8)
    if estado["subs"]:
        toks = [(re.sub(r"[*]", "", w).upper(), clave if activa else blanco) for w, activa in estado["subs"]]
        dibujar(img, toks, 76, y_subs, W * 0.80, borde=7)
    return img


def capas(salida, palabras, caja, gancho, dur, v, y_subs):
    """Dibuja una imagen por cada cambio de texto y la lista para ffmpeg (concat). → ruta de capas.txt"""
    carpeta = Path(salida) / "capas"
    carpeta.mkdir(exist_ok=True)
    for f in carpeta.glob("*.png"):
        f.unlink()
    hechas, lineas = {}, ["ffconcat version 1.0"]
    ultimo = None
    for a, b, e in estados(palabras, caja, gancho, dur, v["palabras_por_linea"]):
        clave = json.dumps(e, ensure_ascii=False, sort_keys=True)
        if clave not in hechas:
            nombre = f"capas/{len(hechas):04d}.png"
            capa(e, v, y_subs).save(Path(salida) / nombre)
            hechas[clave] = nombre
        lineas += [f"file '{hechas[clave]}'", f"duration {b - a:.3f}"]
        ultimo = hechas[clave]
    if ultimo:
        lineas.append(f"file '{ultimo}'")  # el concat de ffmpeg pide repetir el último
    (Path(salida) / "capas.txt").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return Path(salida) / "capas.txt"


def filtro_video(diseno, src_w, src_h, v):
    """El filtergraph de ffmpeg para el encuadre (de [0:v] a [base]) y la altura donde van los subtítulos."""
    W, H = v["ancho"], v["alto"]
    cubrir = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    if diseno == "pila" and len(v.get("camara") or []) == 4:
        cx, cy, cw, ch = v["camara"]
        cam_w, cam_h = int(src_w * cw), int(src_h * ch)
        alto_cam = min(int(H * 0.45), int(W * cam_h / max(1, cam_w)))
        alto_cam -= alto_cam % 2
        alto_juego = H - alto_cam
        g = (f"[0:v]split=2[a][b];"
             f"[a]crop={cam_w}:{cam_h}:{int(src_w * cx)}:{int(src_h * cy)},"
             f"scale={W}:{alto_cam}:force_original_aspect_ratio=increase,crop={W}:{alto_cam}[cam];"
             f"[b]scale={W}:{alto_juego}:force_original_aspect_ratio=increase,crop={W}:{alto_juego}[juego];"
             f"[cam][juego]vstack=inputs=2,setsar=1[base]")
        return g, alto_cam + 140
    return f"[0:v]{cubrir},setsar=1[base]", int(H * 0.66)


def montar(carpeta, momento, palabras, cfg, salida_dir=None):
    """Corta y monta un momento. → la carpeta del clip (clip.mp4, clip.json, portada.jpg)."""
    carpeta = Path(carpeta)
    v = cfg["video"]
    fuente = carpeta / "fuente.mp4"
    a, b = float(momento["desde"]), float(momento["hasta"])
    dur = round(b - a, 2)
    salida = Path(salida_dir) if salida_dir else carpeta / "clips" / momento["id"]
    salida.mkdir(parents=True, exist_ok=True)
    src_w, src_h = tamano(fuente)
    diseno = v["diseno"]
    if diseno == "auto":
        diseno = "pila" if len(v.get("camara") or []) == 4 and src_w > src_h else "completo"
    grafo, y_subs = filtro_video(diseno, src_w, src_h, v)
    mias = [{**w, "s": round(w["s"] - a, 2), "e": round(w["e"] - a, 2)} for w in palabras if a <= w["s"] < b]
    capas(salida, mias, momento.get("caja"), momento.get("gancho"), dur, v, y_subs)
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{a}", "-t", f"{dur}", "-i", str(fuente.resolve()),
           "-f", "concat", "-safe", "0", "-i", "capas.txt"]
    from . import musica as mus
    musica, pista = mus.elegir(v.get("musica"), momento.get("animo"), momento.get("id"))
    audio = "[0:a]loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
    if musica:
        cmd += ["-stream_loop", "-1", "-ss", f"{(pista or {}).get('inicio', 0)}", "-i", str(Path(musica).resolve())]
        audio = (f"[0:a]loudnorm=I=-14:TP=-1.5:LRA=11[voz];[2:a]volume={v['volumen_musica']},atrim=0:{dur}[mus];"
                 "[voz][mus]amix=inputs=2:duration=first:normalize=0[aout]")
    grafo += (f";[1:v]format=rgba,fps={v['fps']}[txt];[base]fps={v['fps']}[b2];"
              f"[b2][txt]overlay=0:0:format=auto:eof_action=repeat,format=yuv420p[vout];{audio}")
    cmd += ["-filter_complex", grafo, "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "medium",
            "-crf", str(v["crf"]), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
            "-map_metadata", "-1", "clip.mp4"]
    correr(cmd, cwd=str(salida))  # cwd: así capas.txt usa rutas relativas, igual en Mac y en Windows
    pico = max(0.0, min(dur - 0.1, float(momento.get("pico", a + dur * 0.66)) - a))
    correr(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{pico}", "-i", "clip.mp4", "-frames:v", "1",
            "-q:v", "3", "portada.jpg"], cwd=str(salida))
    datos = {k: momento.get(k) for k in ("id", "titulo", "caja", "gancho", "comentario", "notas", "fuerza", "por_que")}
    datos.update({"desde": a, "hasta": b, "duracion": dur, "diseno": diseno, "directo": carpeta.name})
    if pista:
        datos["musica"] = {"titulo": pista["titulo"], "artista": pista["artista"], "credito": mus.credito(pista)}
    (salida / "clip.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    return salida
