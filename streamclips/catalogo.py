"""Todos tus clips en un lugar: lo que el panel muestra y lo que la calibración cruza con las vistas.

Cada clip guarda en su clip.json lo que se publicó (`publicado`: {"youtube": {"id", "url", "cuando"}, "tiktok": …}) y
las métricas que se leyeron (`metricas`: {"youtube": {"vistas", …, "cuando"}, …}).
"""
import datetime as dt
import json
from pathlib import Path

from . import config


def clips(cfg=None):
    """[(carpeta del clip, clip.json)] de todos los directos, lo más nuevo primero."""
    cfg = cfg or config.cargar()
    base = config.raiz() / cfg["proyecto"]["carpeta"]
    salida = []
    for f in sorted(base.glob("*/clips/*/clip.json"), reverse=True):
        try:
            salida.append((f.parent, json.loads(f.read_text(encoding="utf-8"))))
        except ValueError:
            continue
    return salida


def guardar(carpeta, datos):
    (Path(carpeta) / "clip.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")


def anotar_publicado(carpeta, red, resultado):
    f = Path(carpeta) / "clip.json"
    d = json.loads(f.read_text(encoding="utf-8"))
    d.setdefault("publicado", {})[red] = {**resultado, "cuando": dt.datetime.now().isoformat(timespec="seconds")}
    guardar(carpeta, d)


REDES = ("youtube", "tiktok", "facebook", "instagram")


def leer_metricas(cfg=None):
    """Pregunta a YouTube, TikTok, Facebook e Instagram las vistas de todo lo publicado y lo guarda en cada clip.json."""
    todo = clips(cfg)
    ahora = dt.datetime.now().isoformat(timespec="seconds")
    for red in REDES:
        ids = {d["publicado"][red].get("id") or d["publicado"][red].get("post_id"): (c, d) for c, d in todo
               if (d.get("publicado") or {}).get(red)}
        ids = {k: v for k, v in ids.items() if k}
        if not ids:
            continue
        try:
            if red == "youtube":
                from .subir import youtube as mod
            elif red == "tiktok":
                from .subir import tiktok as mod
            else:
                from .subir import meta
                mod = getattr(meta, red)
            met = mod.metricas(list(ids))
        except (SystemExit, Exception) as e:
            print(f"{red}: no se pudieron leer las métricas ({str(e)[:160]})")
            continue
        for i, m in met.items():
            c, d = ids[i]
            d.setdefault("metricas", {})[red] = {**m, "cuando": ahora}
            guardar(c, d)
        print(f"{red}: métricas de {len(met)} videos.")
