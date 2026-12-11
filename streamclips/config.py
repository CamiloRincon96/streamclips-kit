"""La configuración: los valores por defecto (streamclips/datos/defaults.toml) con lo que pongas en config.toml encima,
y las claves en .env (nunca en config.toml ni en git)."""
import os
import tomllib
from pathlib import Path

PAQUETE = Path(__file__).resolve().parent
DATOS = PAQUETE / "datos"


def raiz():
    """La carpeta de trabajo: donde está config.toml (o la carpeta actual)."""
    aqui = Path.cwd()
    for p in [aqui, *aqui.parents]:
        if (p / "config.toml").exists():
            return p
    return aqui


def _mezclar(base, encima):
    salida = dict(base)
    for k, v in (encima or {}).items():
        salida[k] = _mezclar(salida[k], v) if isinstance(v, dict) and isinstance(salida.get(k), dict) else v
    return salida


def cargar(ruta=None):
    """dict con toda la configuración."""
    with open(DATOS / "defaults.toml", "rb") as f:
        cfg = tomllib.load(f)
    ruta = Path(ruta) if ruta else raiz() / "config.toml"
    if ruta.exists():
        with open(ruta, "rb") as f:
            cfg = _mezclar(cfg, tomllib.load(f))
    cargar_env()
    return cfg


def plataformas():
    with open(DATOS / "plataformas.toml", "rb") as f:
        return tomllib.load(f)


def cargar_env(ruta=None):
    """Lee .env (CLAVE=valor) a os.environ sin pisar lo que ya esté puesto."""
    ruta = Path(ruta) if ruta else raiz() / ".env"
    if not ruta.exists():
        return
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        k, v = linea.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def secretos_dir():
    """Donde se guardan los permisos (tokens OAuth): fuera de git, en .secretos/ de la carpeta de trabajo."""
    d = raiz() / ".secretos"
    d.mkdir(exist_ok=True)
    return d
