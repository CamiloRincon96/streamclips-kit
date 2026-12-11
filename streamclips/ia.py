"""La IA que califica los momentos (a ciegas, con la rúbrica de pesos.py) y escribe el título, la caja de arriba, el
gancho y el primer comentario. Tres caminos: Claude Code (`claude -p`, con tu suscripción), la API de Anthropic, o
«manual» (te deja el pedido en un archivo para pegarlo en el chat que quieras y guardar la respuesta).
"""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from . import pesos as P

RUBRICA = """Eres un editor de clips verticales para {plataforma}. Te paso momentos candidatos de un directo de
streaming, con lo que se dice (transcripción) y su segundo. Quien ve el clip llega deslizando el feed, no conoce al
streamer y decide en 1-3 segundos si se queda.

Para CADA momento:
1. Califícalo de 0 a 10 en cada nota (sé duro: 5 es «del montón», 8 o más es raro):
{notas}
2. Escribe en el idioma «{idioma}», como lo escribe una persona (no una IA):
   - "titulo": 30-60 letras, promete algo concreto que el clip cumple; sin emoji, sin «no vas a creer», sin dos puntos.
   - "caja": el texto fijo de arriba, 3-8 palabras, empieza por quién y qué hace, solo la premisa (nunca el final).
     Marca UNA palabra clave entre *asteriscos*.
   - "gancho": 2-6 palabras para los 2 primeros segundos, lo que está en juego o una pregunta de dos lados.
   - "comentario": un primer comentario que tome partido con un detalle concreto del clip (sin «qué opinan»).
   - "recorte": [desde, hasta] en segundos dentro del momento para que empiece en la tensión y termine justo después
     de la reacción más fuerte; dura {dur_min}-{dur_max} s.
   - "animo": uno de tension, caos, travesura, curioso, misterio, miedo, epico, persecucion, triunfo, triste, tierno,
     relajado, ritmo (para elegir la música).
   - "por_que": una frase.

Responde SOLO con JSON válido: {{"momentos": [{{"id": "m01", "notas": {{"pico": 0, "juicio": 0, "comentable": 0,
"promesa": 0, "se_entiende": 0, "arranque": 0, "prediccion": 0}}, "titulo": "", "caja": "", "gancho": "",
"comentario": "", "recorte": [0, 0], "animo": "", "por_que": ""}}]}}

MOMENTOS:
{momentos}
"""


def pedido(candidatos, cfg, plataforma):
    notas = "\n".join(f"   - {k}: {v}" for k, v in P.NOTAS.items())
    momentos = "\n\n".join(f"[{c['id']}] del segundo {c['desde']} al {c['hasta']} (pico de volumen en el {c['pico']}):\n"
                           f"{c['texto'][:2500]}" for c in candidatos)
    d0, d1 = plataforma.get("duracion_sugerida", [15, 45])
    texto = RUBRICA.format(plataforma=plataforma.get("nombre", "redes"), notas=notas, idioma=cfg["proyecto"]["idioma"],
                           momentos=momentos, dur_min=d0, dur_max=d1)
    est = (cfg.get("estilo") or {}).get("notas")
    if est:  # de `streamclips estilo --aplicar`: que los títulos y cortes se parezcan a la referencia
        texto += f"\n\nESTILO DE REFERENCIA que la persona quiere imitar (la forma, nunca el contenido): {est}"
    return texto


def _json_de(texto):
    m = re.search(r"\{.*\}", texto, re.S)
    if not m:
        raise ValueError("La IA no devolvió JSON")
    return json.loads(m.group(0))


def preguntar(texto, cfg, carpeta):
    """Le pasa el pedido a la IA configurada y devuelve su respuesta (texto)."""
    prov = cfg["ia"]["proveedor"]
    claude = shutil.which("claude")  # en Windows es claude.cmd: hay que llamarlo por su ruta completa
    if prov == "claude-cli" and claude:
        r = subprocess.run([claude, "-p", "--output-format", "text"], input=texto, capture_output=True, text=True,
                           encoding="utf-8", timeout=900)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout
        print("Claude Code no respondió:", (r.stderr or "").strip()[-300:])
    if prov in ("anthropic", "claude-cli") and os.environ.get("ANTHROPIC_API_KEY"):
        import anthropic
        cliente = anthropic.Anthropic()
        r = cliente.messages.create(model=cfg["ia"]["modelo"], max_tokens=8000,
                                    messages=[{"role": "user", "content": texto}])
        return "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
    # manual
    pedido_f, resp_f = Path(carpeta) / "pedido-ia.txt", Path(carpeta) / "respuesta-ia.json"
    pedido_f.write_text(texto, encoding="utf-8")
    if resp_f.exists():
        return resp_f.read_text(encoding="utf-8")
    raise SystemExit(f"Modo manual: copia {pedido_f} en tu chat de IA, guarda lo que responda en {resp_f} y vuelve a "
                     "correr el comando.")


def calificar(carpeta, candidatos, cfg, plataforma):
    """Califica todos los candidatos en una sola llamada y guarda notas.json, ordenado por fuerza."""
    respuesta = _json_de(preguntar(pedido(candidatos, cfg, plataforma), cfg, carpeta))
    por_id = {c["id"]: c for c in candidatos}
    salida = []
    for m in respuesta.get("momentos", []):
        c = por_id.get(m.get("id"))
        if not c:
            continue
        rec = m.get("recorte") or [c["desde"], c["hasta"]]
        try:
            a, b = float(rec[0]), float(rec[1])
        except (TypeError, ValueError, IndexError):
            a, b = c["desde"], c["hasta"]
        if not (c["desde"] - 30 <= a < b <= c["hasta"] + 30):
            a, b = c["desde"], c["hasta"]
        salida.append({**c, **{k: m.get(k) for k in ("notas", "titulo", "caja", "gancho", "comentario", "animo", "por_que")},
                       "desde": a, "hasta": b})
    salida = P.ordenar(salida, cfg["pesos"], cfg["puertas"]["fuerza_min"])
    (Path(carpeta) / "notas.json").write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf-8")
    return salida
