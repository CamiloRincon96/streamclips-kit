"""Lo que el panel pone a correr por detrás (hacer clips, vigilar directos) sin que la persona abra otra terminal.

Cada trabajo es el mismo comando de siempre (`streamclips auto …`, `streamclips vigilar …`) corriendo aparte, con su
registro en .streamclips/registros/<trabajo>.log, para que el panel lo muestre y se pueda parar.
"""
import datetime as dt
import subprocess
import sys

from . import config

_VIVOS = {}


def carpeta():
    d = config.raiz() / ".streamclips" / "registros"
    d.mkdir(parents=True, exist_ok=True)
    return d


def empezar(nombre, args):
    """Arranca `streamclips <args>` aparte. Si ya corre uno con ese nombre, no arranca otro."""
    if corriendo(nombre):
        return {"ok": False, "error": f"«{nombre}» ya está corriendo"}
    log = carpeta() / f"{nombre}.log"
    f = open(log, "a", encoding="utf-8")
    f.write(f"\n=== {dt.datetime.now():%Y-%m-%d %H:%M} · streamclips {' '.join(args)}\n")
    f.flush()
    extra = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if sys.platform == "win32" else {}
    p = subprocess.Popen([sys.executable, "-u", "-m", "streamclips", *args], cwd=str(config.raiz()), stdout=f,
                         stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env={**__import__("os").environ,
                                                                                  "PYTHONIOENCODING": "utf-8"}, **extra)
    _VIVOS[nombre] = p
    return {"ok": True}


def corriendo(nombre):
    p = _VIVOS.get(nombre)
    return bool(p and p.poll() is None)


def parar(nombre):
    p = _VIVOS.get(nombre)
    if p and p.poll() is None:
        p.terminate()
        try:
            p.wait(10)
        except subprocess.TimeoutExpired:
            p.kill()
    return {"ok": True}


def estado():
    salida = {}
    for f in sorted(carpeta().glob("*.log")):
        nombre = f.stem
        lineas = f.read_text(encoding="utf-8", errors="replace").splitlines()
        salida[nombre] = {"corriendo": corriendo(nombre), "ultimas": lineas[-25:]}
    return salida


def parar_todo():
    for n in list(_VIVOS):
        parar(n)
