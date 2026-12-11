"""¿Tus pesos aciertan? Cruza las notas de cada clip publicado con sus vistas reales.

- rho (Spearman): si al subir la nota suben las vistas (-1 a 1; 0 = nada que ver).
- AUC: probabilidad de que un clip que «despegó» (1,5 veces la mediana o más) tenga más nota que uno que no
  (0,5 = azar, 1 = acierta siempre).
Con 30 clips o más propone pesos nuevos proporcionales a lo que cada nota separa. No cambia nada solo: tú decides.
"""
import math

from . import catalogo, config
from . import pesos as P

DESPEGA = 1.5
MINIMO = 30


def rangos(v):
    orden = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(orden):
        j = i
        while j + 1 < len(orden) and v[orden[j + 1]] == v[orden[i]]:
            j += 1
        for k in range(i, j + 1):
            r[orden[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(a, b):
    if len(a) < 8:
        return None
    ra, rb = rangos(a), rangos(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    sa = math.sqrt(sum((x - ma) ** 2 for x in ra))
    sb = math.sqrt(sum((y - mb) ** 2 for y in rb))
    if not sa or not sb:
        return None
    return round(sum((x - ma) * (y - mb) for x, y in zip(ra, rb)) / (sa * sb), 2)


def auc(puntos, positivos):
    pos = [p for p, s in zip(puntos, positivos) if s]
    neg = [p for p, s in zip(puntos, positivos) if not s]
    if not pos or not neg:
        return None
    return round(sum((p > q) + 0.5 * (p == q) for p in pos for q in neg) / (len(pos) * len(neg)), 2)


def filas(cfg=None, red=None):
    """[{notas…, "fuerza", "vistas"}] de los clips con notas y vistas (de la red pedida o de la que más tenga)."""
    salida = []
    for _, d in catalogo.clips(cfg):
        met = d.get("metricas") or {}
        vistas = None
        for r, m in met.items():
            if (red is None or r == red) and isinstance(m.get("vistas"), (int, float)):
                vistas = max(vistas or 0, m["vistas"])
        if vistas is None or not d.get("notas"):
            continue
        salida.append({**{k: d["notas"].get(k) for k in P.NOTAS}, "fuerza": d.get("fuerza"), "vistas": vistas})
    return salida


def medir(fs):
    if not fs:
        return {}, 0
    v = sorted(f["vistas"] for f in fs)
    mediana = v[len(v) // 2]
    despega = [f["vistas"] >= DESPEGA * mediana for f in fs]
    y = [math.log10(f["vistas"] + 1) for f in fs]
    res = {}
    for k in [*P.NOTAS, "fuerza"]:
        idx = [i for i, f in enumerate(fs) if isinstance(f.get(k), (int, float))]
        res[k] = {"n": len(idx), "rho": spearman([fs[i][k] for i in idx], [y[i] for i in idx]),
                  "auc": auc([fs[i][k] for i in idx], [despega[i] for i in idx])}
    return res, sum(despega)


def proponer(res, pesos):
    bruto = {k: max(0.0, ((res.get(k) or {}).get("auc") or 0.5) - 0.5) for k in pesos}
    total = sum(bruto.values())
    if not total:
        return None
    return {k: int(min(40, max(5, round(100 * b / total)))) for k, b in bruto.items()}


def informe(cfg=None, red=None):
    cfg = cfg or config.cargar()
    fs = filas(cfg, red)
    res, despegan = medir(fs)
    lineas = [f"{len(fs)} clips con notas y vistas; despegan (≥ {DESPEGA}× la mediana): {despegan}.", "",
              f"{'nota':12} {'clips':>5} {'rho':>6} {'AUC':>6}"]
    for k, r in res.items():
        lineas.append(f"{k:12} {r['n']:>5} {str(r['rho']):>6} {str(r['auc']):>6}")
    lineas.append("")
    lineas.append("Pesos de hoy: " + ", ".join(f"{k} {v}" for k, v in cfg["pesos"].items()))
    if len(fs) >= MINIMO:
        prop = proponer(res, cfg["pesos"])
        lineas.append("Pesos que proponen tus datos: " + (", ".join(f"{k} {v}" for k, v in prop.items()) if prop
                                                          else "ninguna nota separa todavía: no cambies nada"))
        lineas.append("Si te convencen, cópialos a [pesos] en config.toml.")
    else:
        lineas.append(f"Para proponer pesos hacen falta {MINIMO} clips publicados con vistas (tienes {len(fs)}).")
    return "\n".join(lineas), res
