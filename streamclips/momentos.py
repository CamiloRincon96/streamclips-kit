"""Buscar los momentos candidatos de un directo, sin IA: donde sube el volumen (gritos, risas), donde se dicen las
palabras fuertes y donde se habla rápido. Luego la IA (ia.py) los califica con los pesos y escribe el título.

candidatos.json: [{"id", "desde", "hasta", "senal", "texto"}]
"""
import json
from pathlib import Path

from . import oido


def puntaje_por_segundo(volumen, palabras, fuertes):
    """Cuánto «pasa» en cada segundo: volumen por encima de lo normal + palabras fuertes + ritmo al hablar."""
    n = len(volumen)
    if not n:
        return []
    orden = sorted(volumen)
    normal = orden[len(orden) // 2]
    alto = orden[int(len(orden) * 0.95)] if n > 20 else max(orden)
    p = [max(0.0, (v - normal) / max(1.0, alto - normal)) for v in volumen]
    ritmo = [0] * n
    for w in palabras:
        s = int(w["s"])
        if s < n:
            ritmo[s] += 1
            texto = w["w"].lower().strip(".,!?¡¿\"'")
            if any(texto == f or (" " not in f and texto.startswith(f)) for f in fuertes):
                p[s] += 0.8
    for i in range(n):
        p[i] += min(ritmo[i], 5) * 0.06
    # las frases de varias palabras
    for f in (f for f in fuertes if " " in f):
        partes = f.split()
        for i in range(len(palabras) - len(partes) + 1):
            if all(palabras[i + j]["w"].lower().strip(".,!?¡¿") == partes[j] for j in range(len(partes))):
                s = int(palabras[i]["s"])
                if s < n:
                    p[s] += 1.0
    return p


def suavizar(p, radio=3):
    salida = []
    for i in range(len(p)):
        a, b = max(0, i - radio), min(len(p), i + radio + 1)
        salida.append(sum(p[a:b]) / (b - a))
    return salida


def elegir_picos(p, cuantos, separacion):
    """Los segundos más fuertes, separados entre sí."""
    elegidos = []
    for i in sorted(range(len(p)), key=lambda i: -p[i]):
        if all(abs(i - j) >= separacion for j in elegidos):
            elegidos.append(i)
        if len(elegidos) >= cuantos:
            break
    return sorted(elegidos)


def buscar(carpeta, cfg, duracion_objetivo=None):
    carpeta = Path(carpeta)
    m = cfg["momentos"]
    palabras = oido.transcribir(carpeta, cfg)
    volumen = oido.volumen_por_segundo(carpeta)
    p = suavizar(puntaje_por_segundo(volumen, palabras, [f.lower() for f in m["palabras_fuertes"]]))
    largo = duracion_objetivo or m["ventana_s"]
    candidatos = []
    for k, pico in enumerate(elegir_picos(p, m["candidatos"], m["separacion_s"]), 1):
        # el pico cae a dos tercios del momento: primero se ve cómo se llega, luego la reacción
        desde = max(0, int(pico - largo * 0.66))
        hasta = min(len(p), desde + int(largo))
        candidatos.append({"id": f"m{k:02d}", "desde": desde, "hasta": hasta, "pico": pico,
                           "senal": round(p[pico], 2), "texto": oido.texto_entre(palabras, desde, hasta)})
    (carpeta / "candidatos.json").write_text(json.dumps(candidatos, ensure_ascii=False, indent=1), encoding="utf-8")
    return candidatos
