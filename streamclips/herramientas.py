"""Las herramientas que hacen falta (ffmpeg, yt-dlp, Whisper…) y cómo instalarlas en Mac y en Windows."""
import importlib.util
import platform
import shutil
import subprocess
import sys

SISTEMA = platform.system()  # "Darwin" | "Windows" | "Linux"

# (nombre, cómo se comprueba, obligatoria, cómo se instala en Mac, en Windows, en Linux, para qué sirve)
HERRAMIENTAS = [
    ("ffmpeg", "bin:ffmpeg", True, "brew install ffmpeg", "winget install Gyan.FFmpeg", "sudo apt install ffmpeg",
     "cortar, montar y exportar el video"),
    ("ffprobe", "bin:ffprobe", True, "(viene con ffmpeg)", "(viene con ffmpeg)", "(viene con ffmpeg)",
     "leer la duración y el tamaño del video"),
    ("yt-dlp", "py:yt_dlp", True, "pip install yt-dlp", "pip install yt-dlp", "pip install yt-dlp",
     "bajar directos y VODs (Twitch, Kick, YouTube, TikTok LIVE)"),
    ("faster-whisper", "imp:ctranslate2", True, "pip install faster-whisper",
     "pip install faster-whisper  ·  si ya está y falla: winget install Microsoft.VCRedist.2015+.x64",
     "pip install faster-whisper", "oír lo que se dice (gratis, en tu computador)"),
    ("pillow", "py:PIL", True, "pip install pillow", "pip install pillow", "pip install pillow",
     "dibujar el título y los subtítulos (funciona con cualquier ffmpeg)"),
    ("claude", "bin:claude", False, "npm install -g @anthropic-ai/claude-code", "npm install -g @anthropic-ai/claude-code",
     "npm install -g @anthropic-ai/claude-code", "calificar momentos y escribir títulos con tu suscripción de Claude"),
    ("anthropic", "py:anthropic", False, "pip install anthropic", "pip install anthropic", "pip install anthropic",
     "calificar con la API de Anthropic (si no usas Claude Code)"),
    ("google-api", "py:googleapiclient", False, 'pip install "streamclips-kit[youtube]"',
     'pip install "streamclips-kit[youtube]"', 'pip install "streamclips-kit[youtube]"', "subir a YouTube y leer métricas"),
]


def hay(como):
    tipo, nombre = como.split(":", 1)
    if tipo == "bin":
        return shutil.which(nombre) is not None
    if tipo == "imp":  # importarlo de verdad: en Windows puede estar instalado y faltarle una DLL de Visual C++
        try:
            importlib.import_module(nombre)
            return True
        except (ImportError, OSError):
            return False
    return importlib.util.find_spec(nombre) is not None


def instalar_cmd(h):
    return {"Darwin": h[3], "Windows": h[4]}.get(SISTEMA, h[5])


def revisar():
    """[(nombre, ok, obligatoria, cómo instalar, para qué)]"""
    return [(h[0], hay(h[1]), h[2], instalar_cmd(h), h[6]) for h in HERRAMIENTAS]


def avisos_sistema():
    """Lo que no impide arrancar pero suele dar problemas (sobre todo en Windows)."""
    import platform as pl
    from . import config
    avisos = []
    raiz = str(config.raiz())
    if sys.version_info >= (3, 14):
        avisos.append("Python 3.14 es muy nuevo: si Whisper no se instala, usa 3.12 (el instalador lo elige solo).")
    if SISTEMA == "Windows":
        if pl.machine().upper() not in ("AMD64", "X86_64"):
            avisos.append("Este Python no es de 64 bits para Intel/AMD: Whisper no tiene versión para él. "
                          "Instala Python 3.12 x64 (el instalador lo hace).")
        if "onedrive" in raiz.lower():
            avisos.append("El proyecto está dentro de OneDrive: la sincronización bloquea archivos mientras se "
                          "montan los videos. Muévelo a una carpeta fuera, p. ej. C:\\streamclips.")
        if len(raiz) > 90:
            avisos.append("La ruta del proyecto es muy larga; Windows tiene un límite de 260 letras por ruta. "
                          "Mejor algo corto como C:\\streamclips.")
    libre = shutil.disk_usage(raiz).free / 1e9
    if libre < 10:
        avisos.append(f"Quedan {libre:.0f} GB libres: un directo de 1 h ocupa 1-3 GB y Whisper unos 0,5 GB.")
    return avisos


def doctor():
    print(f"Sistema: {SISTEMA} · Python {sys.version.split()[0]}")
    faltan = 0
    for nombre, ok, obligatoria, cmd, para in revisar():
        marca = "✅" if ok else ("❌" if obligatoria else "➖")
        print(f"  {marca} {nombre:15} {para}" + ("" if ok else f"\n       instalar: {cmd}"))
        faltan += (not ok and obligatoria)
    for aviso in avisos_sistema():
        print("  ⚠️ ", aviso)
    if sys.version_info < (3, 11):
        print("  ❌ Hace falta Python 3.11 o más nuevo.")
        faltan += 1
    print("\nTodo listo para empezar." if not faltan else f"\nFaltan {faltan} herramientas obligatorias (arriba).")
    return faltan == 0


def correr(cmd, **kw):
    """subprocess.run con errores legibles. cmd es una lista (nunca shell=True: funciona igual en Mac y Windows)."""
    try:
        return subprocess.run(cmd, check=True, **kw)
    except FileNotFoundError:
        sys.exit(f"No encuentro «{cmd[0]}». Corre `streamclips doctor` para ver cómo instalarlo.")


def duracion(video):
    r = correr(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
               capture_output=True, text=True, encoding="utf-8", errors="replace")
    return float(r.stdout.strip() or 0)


def tamano(video):
    r = correr(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                "-of", "csv=p=0:s=x", str(video)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    w, h = r.stdout.strip().split("x")[:2]
    return int(w), int(h)
