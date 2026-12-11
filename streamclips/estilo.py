"""«Me gusta cómo edita este»: mide el estilo de un video, un reel, un TikTok, un perfil o un canal de referencia.

    streamclips estilo https://www.tiktok.com/@alguien            # sus últimos videos (8 por defecto)
    streamclips estilo https://www.youtube.com/shorts/XXXX          # uno solo
    streamclips estilo mi-referencia.mp4 --aplicar                 # y lo pasa a tu config.toml

Lo que se mide (con ffmpeg y Whisper, gratis y en tu computador):
- duración, formato (vertical u horizontal) y cada cuánto cambia la imagen (cortes cada 10 s, primer corte);
- qué tan rápido hablan (palabras por segundo) y qué tan rápido arranca la voz;
- volumen (LUFS) y si hay silencios;
- el título, la descripción y los hashtags, y las vistas, likes y comentarios si la red los da.
Y deja una hoja de contacto (12 cuadros) para MIRAR lo que los números no ven: dónde va el texto, el tipo de
subtítulos, cuánto sale la cara. La skill `estilo-de-referencia` (en .claude/skills) la lee y completa ESTILO.md.

Solo se baja para medir, en baja calidad, y queda en `estilos/<nombre>/`. No se reutiliza el video de nadie:
se copia la forma (ritmo, duración, textos), nunca el contenido.
"""
import json
import re
import statistics
import subprocess
from pathlib import Path

from . import config, fuentes, herramientas

UTF8 = fuentes.UTF8


def _ytdlp(args):
    r = subprocess.run([*fuentes.YTDLP, "--no-warnings", *args], capture_output=True, **UTF8)
    if r.returncode != 0:
        raise RuntimeError((r.stderr or "yt-dlp no pudo leer el enlace").strip().splitlines()[-1])
    return r.stdout


def enlaces(url, cuantos):
    """Un video → [él]. Un perfil, canal o lista → sus últimos `cuantos` (Shorts primero en YouTube)."""
    if re.search(r"youtube\.com/(@[^/]+|channel/[^/]+|c/[^/]+)/?$", url):
        url = url.rstrip("/") + "/shorts"
    salida = _ytdlp(["--flat-playlist", "--playlist-end", str(cuantos), "-J", url])
    datos = json.loads(salida)
    if datos.get("_type") in ("playlist", "multi_video"):
        items = [e for e in datos.get("entries") or [] if e]
        return [e.get("url") or e.get("webpage_url") or e.get("id") for e in items][:cuantos]
    return [datos.get("webpage_url") or url]


def bajar(url, carpeta):
    """Baja un video de referencia en baja calidad (solo para medirlo) → (ruta, metadatos)."""
    carpeta.mkdir(parents=True, exist_ok=True)
    meta = json.loads(_ytdlp(["-J", url]))
    destino = carpeta / f"{meta.get('id', 'video')}.mp4"
    if not destino.exists():
        _ytdlp(["-f", "bv*[height<=720]+ba/b[height<=720]/b", "--merge-output-format", "mp4",
                "-o", str(destino), url])
    return destino, meta


def cortes(video):
    """Segundos donde cambia la imagen (detección de escena de ffmpeg)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-vf",
                        "scale=320:-2,select='gt(scene,0.32)',showinfo", "-an", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return [round(float(m), 2) for m in re.findall(r"pts_time:([\d.]+)", r.stderr)]


def volumen(video):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-vn", "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    return float(m[-1]) if m else None


def tamano(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0:s=x", str(video)], capture_output=True, text=True, encoding="utf-8")
    try:
        w, h = r.stdout.strip().split("x")[:2]
        return int(w), int(h)
    except ValueError:
        return None, None


def habla(video, cfg):
    """(palabras por segundo, segundo en que empieza a hablar) con Whisper; None si no hay Whisper."""
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return None, None
    wav = video.with_suffix(".wav")
    herramientas.correr(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(video), "-t", "90",
                         "-ac", "1", "-ar", "16000", str(wav)])
    from .oido import leer_wav
    try:
        modelo = WhisperModel("tiny", device="cpu", compute_type="int8")
        segs, _ = modelo.transcribe(leer_wav(wav), word_timestamps=True, vad_filter=True)
        palabras = [w for s in segs for w in (s.words or [])]
    finally:
        wav.unlink(missing_ok=True)
    if not palabras:
        return 0.0, None
    habla_s = sum(w.end - w.start for w in palabras) or 1
    return round(len(palabras) / max(palabras[-1].end - palabras[0].start, habla_s), 2), round(palabras[0].start, 2)


def hoja(video, salida, n=12):
    """Una imagen con n cuadros repartidos en el video, para mirar el estilo visual."""
    from PIL import Image
    dur = herramientas.duracion(video)
    cuadros = []
    for i in range(n):
        t = dur * (i + 0.5) / n
        f = salida.with_name(f"_c{i}.jpg")
        herramientas.correr(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t:.2f}", "-i", str(video),
                             "-frames:v", "1", "-vf", "scale=270:-2", str(f)])
        if f.exists():
            cuadros.append(Image.open(f).convert("RGB"))
            f.unlink()
    if not cuadros:
        return None
    w, h = cuadros[0].size
    cols = 6 if h < w else 6
    filas = (len(cuadros) + cols - 1) // cols
    img = Image.new("RGB", (cols * w, filas * h), (20, 20, 20))
    for i, c in enumerate(cuadros):
        img.paste(c.resize((w, h)), ((i % cols) * w, (i // cols) * h))
    img.save(salida, quality=85)
    return salida


def medir(video, meta, cfg, oir=True):
    dur = herramientas.duracion(video)
    cs = cortes(video)
    w, h = tamano(video)
    pps, voz = habla(video, cfg) if oir else (None, None)
    tags = re.findall(r"#(\w+)", (meta.get("description") or "") + " " + (meta.get("title") or ""))
    return {
        "url": meta.get("webpage_url"), "titulo": meta.get("title"), "descripcion": (meta.get("description") or "")[:500],
        "hashtags": tags[:15], "subido": meta.get("upload_date"),
        "vistas": meta.get("view_count"), "likes": meta.get("like_count"), "comentarios": meta.get("comment_count"),
        "duracion": round(dur, 1), "vertical": bool(w and h and h > w), "ancho": w, "alto": h,
        "cortes": len(cs), "cortes_por_10s": round(len(cs) / dur * 10, 1) if dur else None,
        "primer_corte": cs[0] if cs else None, "plano_medio_s": round(dur / (len(cs) + 1), 1) if dur else None,
        "palabras_por_s": pps, "empieza_a_hablar": voz, "lufs": volumen(video),
    }


def _mediana(filas, k):
    vals = [f[k] for f in filas if isinstance(f.get(k), (int, float))]
    return round(statistics.median(vals), 2) if vals else None


def resumen(filas):
    """La «firma» del estilo: medianas de todo lo medido."""
    duraciones = sorted(f["duracion"] for f in filas)
    r = {k: _mediana(filas, k) for k in ("duracion", "cortes_por_10s", "primer_corte", "plano_medio_s",
                                         "palabras_por_s", "empieza_a_hablar", "lufs")}
    r["duracion_rango"] = [round(duraciones[0]), round(duraciones[-1])] if duraciones else None
    r["vertical"] = sum(f["vertical"] for f in filas) >= len(filas) / 2
    titulos = [f["titulo"] or "" for f in filas]
    r["titulos_en_minuscula"] = sum(t == t.lower() for t in titulos) >= len(titulos) / 2 if titulos else None
    r["titulo_largo_medio"] = round(statistics.mean(len(t) for t in titulos)) if titulos else None
    r["emoji_en_titulos"] = any(re.search(r"[\U0001F300-\U0001FAFF]", t) for t in titulos)
    todos = [t.lower() for f in filas for t in f["hashtags"]]
    r["hashtags_frecuentes"] = [t for t, _ in sorted({t: todos.count(t) for t in todos}.items(), key=lambda x: -x[1])][:8]
    con_vistas = [f for f in filas if f.get("vistas")]
    if con_vistas:
        mejor = max(con_vistas, key=lambda f: f["vistas"])
        r["el_que_mas_pego"] = {"titulo": mejor["titulo"], "vistas": mejor["vistas"], "duracion": mejor["duracion"],
                                "url": mejor["url"]}
    return r


def sugerencias(r):
    """Qué cambiar en config.toml para parecerse (solo lo que el kit sabe hacer)."""
    s = {}
    if r.get("duracion_rango"):
        a, b = r["duracion_rango"]
        med = r.get("duracion") or (a + b) / 2
        s["estilo"] = {"duracion": [max(8, round(min(a, med * 0.8))), round(max(b, med * 1.15))]}
    if r.get("palabras_por_s"):
        # más rápido hablan, menos palabras por línea para que se alcance a leer
        s.setdefault("video", {})["palabras_por_linea"] = 2 if r["palabras_por_s"] >= 3.2 else 3 if r["palabras_por_s"] >= 2.2 else 4
    if r.get("hashtags_frecuentes"):
        s.setdefault("subir", {})["hashtags"] = r["hashtags_frecuentes"][:4]
    notas = []
    if r.get("cortes_por_10s") is not None:
        notas.append(f"La referencia cambia de imagen {r['cortes_por_10s']} veces cada 10 s (un plano dura ~{r['plano_medio_s']} s)"
                     + ("; el primer cambio llega en el segundo " + str(r["primer_corte"]) if r.get("primer_corte") else "") + ".")
    if r.get("empieza_a_hablar") is not None:
        notas.append(f"La voz arranca en el segundo {r['empieza_a_hablar']}: el momento elegido debe empezar con alguien hablando"
                     if r["empieza_a_hablar"] < 1.5 else f"La voz arranca tarde ({r['empieza_a_hablar']} s): abre con la imagen.")
    if r.get("titulos_en_minuscula") is not None:
        notas.append("Sus títulos van en minúscula, como escritos a mano." if r["titulos_en_minuscula"]
                     else "Sus títulos van con mayúsculas normales.")
    if r.get("titulo_largo_medio"):
        notas.append(f"Títulos de unas {r['titulo_largo_medio']} letras{', con emoji' if r.get('emoji_en_titulos') else ', sin emoji'}.")
    if notas:
        s.setdefault("estilo", {})["notas"] = " ".join(notas)
    return s


def informe(nombre, filas, r, s, hojas):
    t = [f"# Estilo de referencia: {nombre}", "",
         "Medido por `streamclips estilo`. Lo que dicen los números; lo visual se mira en las hojas de contacto.", "",
         "## La firma", "", "| | |", "|---|---|"]
    etiquetas = {"duracion": "Duración típica (s)", "duracion_rango": "Rango de duración (s)", "cortes_por_10s":
                 "Cambios de imagen cada 10 s", "plano_medio_s": "Un plano dura (s)", "primer_corte": "Primer cambio (s)",
                 "palabras_por_s": "Palabras por segundo", "empieza_a_hablar": "Empieza a hablar en (s)",
                 "lufs": "Volumen (LUFS; las redes normalizan a ~-14)", "vertical": "Vertical",
                 "titulos_en_minuscula": "Títulos en minúscula", "titulo_largo_medio": "Largo del título (letras)",
                 "emoji_en_titulos": "Emoji en títulos", "hashtags_frecuentes": "Hashtags que más usa"}
    for k, e in etiquetas.items():
        if r.get(k) is not None:
            t.append(f"| {e} | {r[k] if not isinstance(r[k], list) else ', '.join(map(str, r[k]))} |")
    if r.get("el_que_mas_pego"):
        m = r["el_que_mas_pego"]
        t += ["", f"**El que más pegó:** «{m['titulo']}» · {m['vistas']:,} vistas · {m['duracion']} s · {m['url']}"]
    t += ["", "## Lo que se puede aplicar (`streamclips estilo … --aplicar`)", "", "```toml"]
    from .ajustes import dumps
    t += [dumps(s).split("\n", 3)[-1].strip(), "```", "", "## Videos medidos", "",
          "| Título | s | cortes/10 s | palabras/s | vistas |", "|---|---|---|---|---|"]
    for f in filas:
        t.append(f"| {(f['titulo'] or '')[:60]} | {f['duracion']} | {f['cortes_por_10s']} | {f['palabras_por_s']} | {f['vistas'] or ''} |")
    t += ["", "## Para mirar (lo completa la persona o Claude con la skill `estilo-de-referencia`)", ""]
    t += [f"![]({h.name})" for h in hojas]
    t += ["", "- Dónde va el título y de qué color:", "- Subtítulos (palabra por palabra, frase, tamaño, color de la palabra activa):",
          "- Cuánto sale la cara del streamer y cuánto el juego:", "- Zoom, sacudidas, emoji, stickers:",
          "- Música (sí/no, qué tipo) y efectos:", "- Cómo arranca (primeros 2 s) y cómo termina:", ""]
    return "\n".join(t)


def analizar(origen, cuantos=8, oir=True, cfg=None):
    """→ carpeta con estilo.json, ESTILO.md y las hojas de contacto."""
    cfg = cfg or config.cargar()
    base = config.raiz() / "estilos"
    local = Path(origen)
    if local.is_file():
        nombre = fuentes.nombre_de(local.stem)
        carpeta = base / nombre
        carpeta.mkdir(parents=True, exist_ok=True)
        videos = [(local, {"title": local.stem, "webpage_url": str(local)})]
    else:
        nombre = fuentes.nombre_de(origen)
        carpeta = base / nombre
        lista = enlaces(origen, cuantos)
        print(f"Midiendo {len(lista)} video(s) de {origen} …")
        videos = []
        for u in lista:
            try:
                videos.append(bajar(u, carpeta / "videos"))
            except RuntimeError as e:
                print("  no se pudo bajar", u, "→", str(e)[:150])
    if not videos:
        raise SystemExit("No se pudo bajar ningún video de esa referencia (¿es privado o pide iniciar sesión?).")
    filas, hojas = [], []
    for i, (v, meta) in enumerate(videos, 1):
        print(f"  [{i}/{len(videos)}] {(meta.get('title') or v.name)[:70]}")
        filas.append(medir(v, meta, cfg, oir))
        if i <= 4:
            h = hoja(v, carpeta / f"hoja-{i}.jpg")
            if h:
                hojas.append(h)
    r = resumen(filas)
    s = sugerencias(r)
    (carpeta / "estilo.json").write_text(json.dumps({"firma": r, "sugerencias": s, "videos": filas}, ensure_ascii=False,
                                                    indent=1), encoding="utf-8")
    (carpeta / "ESTILO.md").write_text(informe(nombre, filas, r, s, hojas), encoding="utf-8")
    return carpeta, r, s


def aplicar(sugerencias_):
    from . import ajustes
    for seccion, valores in sugerencias_.items():
        ajustes.poner(seccion, **valores)
