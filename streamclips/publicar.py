"""Publicar un clip ya montado en una red, con su título, y anotarlo en su clip.json."""
import json
from pathlib import Path

from . import catalogo


def descripcion(d, cfg):
    tags = " ".join("#" + t.lstrip("#") for t in cfg["subir"].get("hashtags") or [])
    musica = (d.get("musica") or {}).get("credito")  # CC BY: el crédito es obligatorio
    return "\n\n".join(x for x in [(d.get("titulo") or "").replace("*", ""), d.get("credito") or cfg["subir"].get("credito") or "",
                                    musica, tags] if x)


def publicar(carpeta, red, cfg):
    carpeta = Path(carpeta)
    d = json.loads((carpeta / "clip.json").read_text(encoding="utf-8"))
    titulo = (d.get("titulo") or d.get("caja") or "clip").replace("*", "")
    video = carpeta / "clip.mp4"
    if red == "youtube":
        from .subir import youtube
        res = youtube.subir(video, titulo, descripcion(d, cfg), cfg["subir"]["privacidad_youtube"],
                            portada=carpeta / "portada.jpg", etiquetas=cfg["subir"].get("hashtags"))
        if d.get("comentario"):
            try:
                youtube.comentar(res["id"], d["comentario"])
            except Exception as e:
                print("El comentario no se pudo poner:", str(e)[:160])
    elif red == "tiktok":
        from .subir import tiktok
        tags = " ".join("#" + t.lstrip("#") for t in cfg["subir"].get("hashtags") or [])
        res = tiktok.subir(video, f"{titulo} {tags}".strip(), cfg["subir"]["modo_tiktok"])
    elif red == "facebook":
        from .subir import meta
        res = meta.subir_facebook(video, descripcion(d, cfg), titulo)
    elif red == "instagram":
        from .subir import meta
        res = meta.subir_instagram(video, descripcion(d, cfg))
    else:
        raise SystemExit(f"Red «{red}» desconocida: youtube, tiktok, facebook o instagram.")
    catalogo.anotar_publicado(carpeta, red, res)
    return res
