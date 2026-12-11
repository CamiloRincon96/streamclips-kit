"""La música de los clips, con licencia que se puede usar y compartir.

- `streamclips musica`             la lista, por ánimo
- `streamclips musica bajar [ánimo]`  baja las pistas CC BY 4.0 del sitio de su autor a <proyecto>/musica/
- en config.toml, `[video] musica = "auto"` elige una por el ánimo del momento (o "animo:tension", o la ruta de un archivo)

El repo no trae los mp3: cada pista se baja de su autor (así el proyecto pesa poco y la licencia queda clara).
Las CC BY piden el crédito: se agrega solo a la descripción al publicar.
La Biblioteca de audio de YouTube no se puede redistribuir: aquí solo van sus nombres, para buscarlas en tu Studio.
"""
import json
import random
import urllib.request
from pathlib import Path

from . import config

CATALOGO = Path(__file__).parent / "datos" / "musica.json"
ANIMOS = ["tension", "caos", "travesura", "curioso", "misterio", "miedo", "epico", "persecucion", "triunfo", "triste",
          "tierno", "relajado", "ritmo", "noticia"]


def catalogo():
    return json.loads(CATALOGO.read_text(encoding="utf-8"))


def carpeta():
    return config.raiz() / "musica"


def archivo_de(pista):
    return carpeta() / (pista["titulo"].replace("/", "-") + ".mp3")


def credito(pista):
    return (f"Música: «{pista['titulo']}» de {pista['artista']} (incompetech.com), "
            "licencia CC BY 4.0: https://creativecommons.org/licenses/by/4.0/")


def bajar(animo=None):
    carpeta().mkdir(exist_ok=True)
    hechas = []
    for p in catalogo()["cc_by"]:
        if animo and animo not in p["animos"]:
            continue
        f = archivo_de(p)
        if not f.exists():
            print("  bajando", p["titulo"], "…")
            req = urllib.request.Request(p["url"], headers={"User-Agent": "streamclips-kit"})
            with urllib.request.urlopen(req, timeout=120) as r:
                f.write_bytes(r.read())
        hechas.append(p)
    creditos = ["# Créditos de la música", "", "Pistas con licencia Creative Commons Attribution 4.0. Si las usas,",
                "el crédito va en la descripción (streamclips lo pone solo al publicar).", ""]
    creditos += [f"- {credito(p)}" for p in catalogo()["cc_by"] if archivo_de(p).exists()]
    (carpeta() / "CREDITOS.md").write_text("\n".join(creditos) + "\n", encoding="utf-8")
    return hechas


def elegir(valor, animo=None, semilla=None):
    """Lo que dice config.toml → (ruta, pista o None). "" = sin música; "auto" = por el ánimo; "animo:x"; o una ruta."""
    if not valor:
        return None, None
    if valor not in ("auto",) and not str(valor).startswith("animo:"):
        ruta = Path(valor)
        return (ruta, None) if ruta.exists() else (None, None)
    pedido = animo if valor == "auto" else str(valor).split(":", 1)[1]
    bajadas = [p for p in catalogo()["cc_by"] if archivo_de(p).exists()]
    if not bajadas:
        print("No hay música bajada: `streamclips musica bajar` (sigo sin música).")
        return None, None
    con_animo = [p for p in bajadas if pedido in p["animos"]] or bajadas
    p = random.Random(semilla).choice(con_animo)
    return archivo_de(p), p


def listar():
    c = catalogo()
    print("Para bajar y usar (CC BY 4.0, con crédito):")
    for p in c["cc_by"]:
        print(f"  {'✅' if archivo_de(p).exists() else '  '} {p['titulo']:28} {', '.join(p['animos'])}")
    print("\nDe la Biblioteca de audio de YouTube (búscalas en YouTube Studio → Biblioteca de audio;")
    print("no se pueden compartir los archivos, cada quien las baja con su cuenta):")
    for p in c["youtube"]:
        print(f"     {p['titulo']} — {p['artista']:24} {', '.join(p['animos'])}")
    print(f"\nÁnimos: {', '.join(ANIMOS)}")
