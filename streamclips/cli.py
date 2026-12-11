"""streamclips: el comando. `streamclips ayuda` o `streamclips <comando> -h`."""
import argparse
import json
import shutil
import sys
import time
from pathlib import Path

from . import config, fuentes, herramientas

EJEMPLOS = Path(__file__).resolve().parent.parent  # en una instalación desde el repo, aquí están los ejemplos


def _cfg(a):
    cfg = config.cargar(a.config)
    if getattr(a, "plataforma", None):
        cfg["proyecto"]["plataforma"] = a.plataforma
    return cfg


def _plataforma(cfg):
    p = config.plataformas()
    plat = dict(p.get(cfg["proyecto"]["plataforma"], p["tiktok"]))
    dur = (cfg.get("estilo") or {}).get("duracion")
    if dur and len(dur) == 2:  # un estilo de referencia aplicado manda sobre la sugerencia de la red
        plat["duracion_sugerida"] = dur
    return plat


def _carpeta(origen, a, cfg):
    """De un enlace, un archivo o una carpeta ya creada → la carpeta del directo con fuente.mp4."""
    ruta = Path(origen)
    if ruta.is_dir() and (ruta / "fuente.mp4").exists():
        return ruta
    if ruta.is_file():
        return fuentes.usar_archivo(ruta)
    if fuentes.en_vivo(origen):
        return fuentes.grabar(origen, minutos=a.minutos)
    return fuentes.bajar(origen, desde=a.desde, hasta=a.hasta)


def cmd_iniciar(a):
    aqui = Path.cwd()
    for ej, final in (("config.ejemplo.toml", "config.toml"), (".env.ejemplo", ".env")):
        origen = EJEMPLOS / ej
        if not (aqui / final).exists() and origen.exists():
            shutil.copy(origen, aqui / final)
            print(f"Creé {final} (edítalo a tu gusto).")
    (aqui / ".secretos").mkdir(exist_ok=True)
    herramientas.doctor()


def cmd_plataformas(a):
    for k, p in config.plataformas().items():
        d0, d1 = p["duracion_sugerida"]
        print(f"{k:10} {p['nombre']:16} sugerido {d0}-{d1} s (máx. {p['duracion_max']} s)\n           {p['nota']}")


def cmd_bajar(a):
    cfg = _cfg(a)
    c = _carpeta(a.origen, a, cfg)
    print("Listo:", c)


def cmd_grabar(a):
    print("Listo:", fuentes.grabar(a.url, minutos=a.minutos))


def cmd_momentos(a):
    from . import ia, momentos
    cfg = _cfg(a)
    plat = _plataforma(cfg)
    c = _carpeta(a.origen, a, cfg)
    largo = sum(plat["duracion_sugerida"]) / 2 + 15  # un poco más largo: la IA lo recorta
    cand = momentos.buscar(c, cfg, largo)
    print(f"{len(cand)} momentos candidatos en {c / 'candidatos.json'}")
    if a.sin_ia:
        # sin IA: los momentos van ordenados por la señal (gritos, risas, ritmo) y sin título; se pueden cortar igual
        notas = sorted(({**m, "fuerza": None, "suave": False} for m in cand), key=lambda m: -m["senal"])
        (c / "notas.json").write_text(json.dumps(notas, ensure_ascii=False, indent=1), encoding="utf-8")
        return c, notas
    notas = ia.calificar(c, cand, cfg, plat)
    for m in notas:
        print(f"  {m['id']} fuerza {m['fuerza']:>5}{'  (suave)' if m['suave'] else ''}  "
              f"{m['desde']:.0f}-{m['hasta']:.0f} s  {(m.get('titulo') or '').replace('*', '')}")
    return c, notas


def cmd_cortar(a):
    from . import oido, render
    cfg = _cfg(a)
    c = Path(a.carpeta)
    notas = json.loads((c / "notas.json").read_text(encoding="utf-8"))
    elegidos = [m for m in notas if (not a.ids or m["id"] in a.ids)]
    if not a.ids:
        elegidos = [m for m in elegidos if not m.get("suave")][:a.cuantos or cfg["puertas"]["clips_por_directo"]]
    palabras = oido.transcribir(c, cfg)
    hechos = []
    for m in elegidos:
        hechos.append(render.montar(c, m, palabras, cfg))
        print("Clip:", hechos[-1] / "clip.mp4")
    return hechos


def cmd_auto(a):
    """Todo de una: bajar o grabar → oír → momentos → calificar → cortar los mejores → (publicar)."""
    c, _ = cmd_momentos(a)
    a.carpeta, a.ids = str(c), None
    hechos = cmd_cortar(a)
    if a.publicar:
        from . import publicar
        cfg = _cfg(a)
        for h in hechos:
            for red in a.publicar:
                print(red, "→", publicar.publicar(h, red, cfg))
    print(f"\nListo: {len(hechos)} clips. Míralos con `streamclips panel`.")


def cmd_vigilar(a):
    """Mira cada N minutos si alguno de los directos está en vivo; si sí, graba y saca clips solo."""
    print(f"Vigilando {len(a.urls)} directos cada {a.cada} min (Ctrl+C para parar).")
    while True:
        for url in a.urls:
            try:
                if fuentes.en_vivo(url):
                    print(time.strftime("%H:%M"), "en vivo:", url)
                    a.origen = url
                    cmd_auto(a)
            except Exception as e:  # uno que falla no para a los demás
                print(time.strftime("%H:%M"), url, "→", str(e)[:200])
        time.sleep(a.cada * 60)


def cmd_encuadre(a):
    """Saca un cuadro del video con una cuadrícula para que veas dónde está la cámara del streamer."""
    from PIL import Image, ImageDraw
    salida = Path(a.video).with_name("encuadre.jpg")
    herramientas.correr(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(a.segundo), "-i", a.video,
                         "-frames:v", "1", str(salida)])
    img = Image.open(salida).convert("RGB")
    d = ImageDraw.Draw(img)
    for i in range(1, 10):
        x, y = img.width * i / 10, img.height * i / 10
        d.line([(x, 0), (x, img.height)], fill=(255, 60, 120), width=2)
        d.line([(0, y), (img.width, y)], fill=(255, 60, 120), width=2)
        d.text((x + 4, 4), f"{i / 10:.1f}", fill=(255, 255, 0))
        d.text((4, y + 4), f"{i / 10:.1f}", fill=(255, 255, 0))
    img.save(salida)
    print(f"Mira {salida}: si la cámara va de x=0.0 a 0.3 y de y=0.0 a 0.4, en config.toml pon\n"
          "  [video]\n  camara = [0.0, 0.0, 0.3, 0.4]   # x, y, ancho, alto")


def cmd_conectar(a):
    if a.red == "youtube":
        from .subir import youtube
        youtube.conectar()
    elif a.red == "tiktok":
        from .subir import tiktok
        tiktok.conectar()
    else:
        from .subir import meta
        meta.conectar()


def cmd_publicar(a):
    from . import publicar
    print(publicar.publicar(Path(a.clip), a.red, _cfg(a)))


def cmd_metricas(a):
    from . import catalogo
    catalogo.leer_metricas(_cfg(a))


def cmd_calibrar(a):
    from . import calibrar
    print(calibrar.informe(_cfg(a), a.red)[0])


def cmd_estilo(a):
    from . import estilo
    carpeta, firma, sug = estilo.analizar(a.referencia, a.cuantos, not a.sin_oir, _cfg(a))
    print(f"\nListo: {carpeta / 'ESTILO.md'}")
    for k in ("duracion", "duracion_rango", "cortes_por_10s", "palabras_por_s", "lufs"):
        if firma.get(k) is not None:
            print(f"  {k:16} {firma[k]}")
    if a.aplicar:
        estilo.aplicar(sug)
        print("Apliqué a config.toml:", ", ".join(f"[{s}]" for s in sug))
    else:
        print("Para pasarlo a tu config.toml: agrega --aplicar")


def cmd_musica(a):
    from . import musica
    if a.accion == "bajar":
        hechas = musica.bajar(a.animo)
        print(f"{len(hechas)} pistas en {musica.carpeta()} (créditos en CREDITOS.md).")
        print('Para usarlas: en config.toml, [video] musica = "auto"')
    else:
        musica.listar()


def cmd_panel(a):
    from .panel import servidor
    servidor.abrir(_cfg(a), not a.sin_navegador, a.config)


def main(argv=None):
    p = argparse.ArgumentParser(prog="streamclips", description="De un directo a clips verticales.")
    p.add_argument("--config", help="otro config.toml")
    s = p.add_subparsers(dest="cmd", required=True)

    def origen(sp):
        sp.add_argument("origen", help="enlace del directo/VOD, un archivo de video o una carpeta ya bajada")
        sp.add_argument("--desde", type=float, help="segundo desde donde bajar (VOD)")
        sp.add_argument("--hasta", type=float, help="segundo hasta donde bajar (VOD)")
        sp.add_argument("--minutos", type=float, default=30, help="si está en vivo, cuánto grabar (30)")
        sp.add_argument("--plataforma", help="tiktok | youtube | instagram | facebook")

    s.add_parser("doctor", help="qué herramientas hay y cómo instalar las que faltan").set_defaults(f=lambda a: herramientas.doctor())
    s.add_parser("iniciar", help="crea config.toml y .env en esta carpeta").set_defaults(f=cmd_iniciar)
    s.add_parser("plataformas", help="duraciones y consejos por red").set_defaults(f=cmd_plataformas)
    sp = s.add_parser("bajar", help="baja un VOD o graba un directo en vivo"); origen(sp); sp.set_defaults(f=cmd_bajar)
    sp = s.add_parser("grabar", help="graba un directo en vivo (TikTok LIVE, Twitch, Kick…)")
    sp.add_argument("url"); sp.add_argument("--minutos", type=float, default=30); sp.set_defaults(f=cmd_grabar)
    sp = s.add_parser("momentos", help="busca y califica los momentos de un directo"); origen(sp)
    sp.add_argument("--sin-ia", action="store_true", help="solo buscar, sin calificar"); sp.set_defaults(f=cmd_momentos)
    sp = s.add_parser("cortar", help="monta los clips de una carpeta ya calificada")
    sp.add_argument("carpeta"); sp.add_argument("ids", nargs="*", help="m01 m03… (por defecto, los mejores)")
    sp.add_argument("--cuantos", type=int); sp.add_argument("--plataforma"); sp.set_defaults(f=cmd_cortar)
    sp = s.add_parser("auto", help="todo de una: del enlace a los clips montados"); origen(sp)
    sp.add_argument("--cuantos", type=int); sp.add_argument("--sin-ia", action="store_true")
    sp.add_argument("--publicar", nargs="*", choices=["youtube", "tiktok", "facebook", "instagram"], help="y publicarlos")
    sp.set_defaults(f=cmd_auto)
    sp = s.add_parser("vigilar", help="espera a que salgan en vivo y saca clips solo")
    sp.add_argument("urls", nargs="+"); sp.add_argument("--cada", type=float, default=10)
    sp.add_argument("--minutos", type=float, default=30); sp.add_argument("--cuantos", type=int)
    sp.add_argument("--plataforma"); sp.add_argument("--sin-ia", action="store_true")
    sp.add_argument("--publicar", nargs="*", choices=["youtube", "tiktok", "facebook", "instagram"])
    sp.set_defaults(f=cmd_vigilar, desde=None, hasta=None)
    sp = s.add_parser("encuadre", help="un cuadro con cuadrícula para ubicar la cámara del streamer")
    sp.add_argument("video"); sp.add_argument("--segundo", type=float, default=30); sp.set_defaults(f=cmd_encuadre)
    sp = s.add_parser("conectar", help="da el permiso de publicar (una vez)")
    sp.add_argument("red", choices=["youtube", "tiktok", "meta"]); sp.set_defaults(f=cmd_conectar)
    sp = s.add_parser("publicar", help="publica un clip"); sp.add_argument("clip", help="carpeta del clip")
    sp.add_argument("red", choices=["youtube", "tiktok", "facebook", "instagram"]); sp.set_defaults(f=cmd_publicar)
    s.add_parser("metricas", help="lee las vistas de lo publicado").set_defaults(f=cmd_metricas)
    sp = s.add_parser("calibrar", help="¿tus pesos aciertan? notas contra vistas reales")
    sp.add_argument("--red", choices=["youtube", "tiktok", "facebook", "instagram"]); sp.set_defaults(f=cmd_calibrar)
    sp = s.add_parser("estilo", help="mide el estilo de un video, perfil o canal que te gusta")
    sp.add_argument("referencia", help="enlace de un video/reel/TikTok, de un perfil o canal, o un archivo")
    sp.add_argument("--cuantos", type=int, default=8, help="cuántos videos del perfil (8)")
    sp.add_argument("--sin-oir", action="store_true", help="no medir la voz (más rápido)")
    sp.add_argument("--aplicar", action="store_true", help="y pasa las sugerencias a config.toml")
    sp.set_defaults(f=cmd_estilo)
    sp = s.add_parser("musica", help="la música con licencia: listar o bajar")
    sp.add_argument("accion", nargs="?", choices=["listar", "bajar"], default="listar")
    sp.add_argument("animo", nargs="?", help="solo las de este ánimo"); sp.set_defaults(f=cmd_musica)
    sp = s.add_parser("panel", help="abre el panel local"); sp.add_argument("--sin-navegador", action="store_true")
    sp.set_defaults(f=cmd_panel)

    a = p.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # los emoji y tildes en la consola de Windows
    a.f(a)


if __name__ == "__main__":
    main()
