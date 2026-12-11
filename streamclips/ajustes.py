"""Guardar lo que la persona elige en el asistente: config.toml (preferencias) y .env (claves).

Las claves nunca vuelven al navegador: el asistente solo sabe si cada una está puesta o no.
"""
import os
import tomllib
from pathlib import Path

from . import config


def _valor(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(_valor(x) for x in v) + "]"
    s = str(v).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{s}"'


def dumps(datos):
    """TOML sencillo: secciones con valores (texto, números, sí/no y listas)."""
    lineas = ["# Tu configuración (la escribe el asistente; también la puedes editar a mano).",
              "# Lo que no esté aquí sale de streamclips/datos/defaults.toml. Las claves van en .env, nunca aquí.", ""]
    for seccion, valores in datos.items():
        if not isinstance(valores, dict):
            continue
        lineas.append(f"[{seccion}]")
        for k, v in valores.items():
            lineas.append(f"{k} = {_valor(v)}")
        lineas.append("")
    return "\n".join(lineas)


def ruta_config():
    return config.raiz() / "config.toml"


def leer_mio():
    """Solo lo que la persona puso en config.toml (sin los valores por defecto)."""
    f = ruta_config()
    if not f.exists():
        return {}
    with open(f, "rb") as h:
        return tomllib.load(h)


def poner(seccion, **valores):
    datos = leer_mio()
    datos.setdefault(seccion, {}).update(valores)
    ruta_config().write_text(dumps(datos), encoding="utf-8")


def ruta_env():
    return config.raiz() / ".env"


def poner_env(**claves):
    """Escribe o cambia claves en .env (y en este proceso). Un valor vacío no borra lo que había."""
    f = ruta_env()
    lineas = f.read_text(encoding="utf-8").splitlines() if f.exists() else []
    for k, v in claves.items():
        v = (v or "").strip()
        if not v:
            continue
        nueva = f"{k}={v}"
        for i, l in enumerate(lineas):
            if l.split("=", 1)[0].strip() == k:
                lineas[i] = nueva
                break
        else:
            lineas.append(nueva)
        os.environ[k] = v
    f.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    try:
        os.chmod(f, 0o600)  # solo tú lo puedes leer (en Windows no hace nada)
    except OSError:
        pass


def hay_env(k):
    config.cargar_env()
    return bool(os.environ.get(k))


def secreto(nombre):
    return config.secretos_dir() / nombre


def guardar_secreto(nombre, contenido):
    f = secreto(nombre)
    f.write_text(contenido, encoding="utf-8")
    try:
        os.chmod(f, 0o600)
    except OSError:
        pass
    return f
