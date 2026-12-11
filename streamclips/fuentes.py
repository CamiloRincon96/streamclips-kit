"""De dónde sale el material: un VOD o un directo en vivo de TikTok LIVE, Twitch, Kick o YouTube (lo que yt-dlp sepa leer).

Cada directo vive en su carpeta: <proyecto.carpeta>/<fecha>-<nombre>/ con fuente.mp4 y fuente.json (de dónde salió).
"""
import datetime as dt
import json
import re
import os
import subprocess
import sys
from pathlib import Path

from . import config
from .herramientas import correr

YTDLP = [sys.executable, "-m", "yt_dlp"]
UTF8 = {"text": True, "encoding": "utf-8", "errors": "replace",
        "env": {**os.environ, "PYTHONIOENCODING": "utf-8"}}  # Windows lee en cp1252 si no se le dice


def nombre_de(url):
    """Un nombre corto y sin caracteres raros para la carpeta: «tiktok-usuario», «twitch-123456»…"""
    u = re.sub(r"^https?://(www\.|m\.)?", "", url.strip().rstrip("/"))
    partes = [p for p in re.split(r"[/?=&@]+", u) if p and p not in ("live", "videos", "watch", "v", "video")]
    sitio = partes[0].split(".")[0] if partes else "directo"
    resto = "-".join(partes[1:3]) or "x"
    return re.sub(r"[^a-z0-9-]+", "", f"{sitio}-{resto}".lower())[:40] or "directo"


def carpeta_nueva(url, cfg=None):
    cfg = cfg or config.cargar()
    base = config.raiz() / cfg["proyecto"]["carpeta"]
    c = base / f"{dt.datetime.now():%Y-%m-%d-%H%M}-{nombre_de(url)}"
    c.mkdir(parents=True, exist_ok=True)
    return c


def info(url):
    """Lo que yt-dlp sabe del enlace (título, si está en vivo, duración…) sin bajar nada."""
    r = subprocess.run([*YTDLP, "--dump-single-json", "--skip-download", "--no-warnings", url],
                       capture_output=True, **UTF8)
    if r.returncode != 0:
        raise RuntimeError((r.stderr or "yt-dlp no pudo leer el enlace").strip().splitlines()[-1])
    return json.loads(r.stdout)


def en_vivo(url):
    try:
        i = info(url)
    except RuntimeError:
        return False
    return bool(i.get("is_live")) or i.get("live_status") == "is_live"


def _guardar_info(carpeta, url, extra):
    (Path(carpeta) / "fuente.json").write_text(json.dumps({"url": url, "cuando": dt.datetime.now().isoformat(
        timespec="seconds"), **extra}, ensure_ascii=False, indent=1), encoding="utf-8")


def bajar(url, carpeta=None, desde=None, hasta=None, calidad=1080):
    """Baja un VOD (o un tramo: desde/hasta en segundos) a fuente.mp4."""
    carpeta = Path(carpeta) if carpeta else carpeta_nueva(url)
    cmd = [*YTDLP, "-f", f"bv*[height<={calidad}]+ba/b[height<={calidad}]/b", "--merge-output-format", "mp4",
           "-o", str(carpeta / "fuente.%(ext)s"), "--no-part", url]
    if desde is not None or hasta is not None:
        cmd[3:3] = ["--download-sections", f"*{desde or 0}-{hasta if hasta is not None else 'inf'}"]
    correr(cmd)
    _guardar_info(carpeta, url, {"tipo": "vod", "desde": desde, "hasta": hasta})
    return carpeta


def grabar(url, carpeta=None, minutos=30):
    """Graba un directo EN VIVO durante `minutos` (TikTok LIVE: https://www.tiktok.com/@usuario/live)."""
    carpeta = Path(carpeta) if carpeta else carpeta_nueva(url)
    r = subprocess.run([*YTDLP, "-g", "-f", "best", url], capture_output=True, **UTF8)
    enlaces = [l for l in r.stdout.splitlines() if l.startswith("http")]
    if not enlaces:
        raise RuntimeError("No encuentro el directo: ¿está en vivo? " + (r.stderr.strip().splitlines() or [""])[-1])
    print(f"Grabando {minutos} min en {carpeta}/fuente.mp4 … (Ctrl+C para parar antes)")
    try:
        correr(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", enlaces[0], "-t", str(int(minutos * 60)),
                "-c", "copy", "-bsf:a", "aac_adtstoasc", str(carpeta / "fuente.mp4")])
    except KeyboardInterrupt:
        print("Parado: lo grabado hasta aquí queda guardado.")
    _guardar_info(carpeta, url, {"tipo": "en_vivo", "minutos": minutos})
    return carpeta


def usar_archivo(ruta, carpeta=None):
    """Usa un video que ya tienes (por ejemplo, un directo que descargaste de TikTok Studio)."""
    ruta = Path(ruta)
    carpeta = Path(carpeta) if carpeta else carpeta_nueva(ruta.stem)
    destino = carpeta / "fuente.mp4"
    if ruta.suffix.lower() == ".mp4":
        import shutil
        shutil.copy2(ruta, destino)
    else:
        correr(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(ruta), "-c:v", "libx264", "-c:a", "aac",
                str(destino)])
    _guardar_info(carpeta, str(ruta.name), {"tipo": "archivo"})
    return carpeta
