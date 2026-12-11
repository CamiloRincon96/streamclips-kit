"""El panel local: http://127.0.0.1:8765 (solo en tu computador; no se abre a internet).

Muestra cada clip con su video, sus notas y su fuerza, lo publicado y sus vistas, y la calibración de tus pesos.
Desde ahí puedes publicar un clip en YouTube o TikTok y actualizar las métricas.
"""
import json
import mimetypes
import threading
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .. import calibrar, catalogo, config, publicar

HTML = Path(__file__).with_name("index.html")


def _resumen(carpeta, d, base):
    rel = carpeta.relative_to(base).as_posix()
    vistas = {r: (m or {}).get("vistas") for r, m in (d.get("metricas") or {}).items()}
    return {"ruta": rel, "titulo": d.get("titulo"), "caja": d.get("caja"), "gancho": d.get("gancho"),
            "comentario": d.get("comentario"), "notas": d.get("notas") or {}, "fuerza": d.get("fuerza"),
            "duracion": d.get("duracion"), "directo": d.get("directo"), "por_que": d.get("por_que"),
            "publicado": d.get("publicado") or {}, "vistas": vistas,
            "video": f"/media/{rel}/clip.mp4", "portada": f"/media/{rel}/portada.jpg"}


class Panel(BaseHTTPRequestHandler):
    cfg = None

    def _json(self, datos, codigo=200):
        cuerpo = json.dumps(datos, ensure_ascii=False).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def _base(self):
        return (config.raiz() / self.cfg["proyecto"]["carpeta"]).resolve()

    def do_GET(self):
        ruta = urllib.parse.urlparse(self.path).path
        if ruta == "/":
            cuerpo = HTML.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(cuerpo)))
            self.end_headers()
            return self.wfile.write(cuerpo)
        if ruta == "/api/clips":
            base = self._base()
            return self._json([_resumen(c, d, base) for c, d in catalogo.clips(self.cfg)])
        if ruta == "/api/calibracion":
            texto, res = calibrar.informe(self.cfg)
            return self._json({"texto": texto, "notas": res, "pesos": self.cfg["pesos"]})
        if ruta.startswith("/media/"):
            base = self._base()
            f = (base / urllib.parse.unquote(ruta[len("/media/"):])).resolve()
            if base not in f.parents or not f.is_file() or f.suffix not in (".mp4", ".jpg"):
                return self._json({"error": "no"}, 404)
            return self._archivo(f)
        self._json({"error": "no existe"}, 404)

    def _archivo(self, f):
        tam = f.stat().st_size
        rango = self.headers.get("Range")
        inicio, fin = 0, tam - 1
        if rango and rango.startswith("bytes="):
            a, _, b = rango[6:].partition("-")
            inicio, fin = int(a or 0), int(b) if b else tam - 1
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {inicio}-{fin}/{tam}")
        else:
            self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(f.name)[0] or "application/octet-stream")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(fin - inicio + 1))
        self.end_headers()
        with open(f, "rb") as h:
            h.seek(inicio)
            self.wfile.write(h.read(fin - inicio + 1))

    def do_POST(self):
        ruta = urllib.parse.urlparse(self.path).path
        largo = int(self.headers.get("Content-Length") or 0)
        cuerpo = json.loads(self.rfile.read(largo) or b"{}")
        if self.headers.get("Origin") not in (None, f"http://127.0.0.1:{self.server.server_port}",
                                              f"http://localhost:{self.server.server_port}"):
            return self._json({"error": "origen no permitido"}, 403)
        try:
            if ruta == "/api/metricas":
                catalogo.leer_metricas(self.cfg)
                return self._json({"ok": True})
            if ruta == "/api/publicar":
                base = self._base()
                c = (base / cuerpo["ruta"]).resolve()
                if base not in c.parents:
                    return self._json({"error": "ruta"}, 400)
                return self._json(publicar.publicar(c, cuerpo["red"], self.cfg))
        except SystemExit as e:
            return self._json({"error": str(e)}, 400)
        except Exception as e:  # el panel muestra el error en vez de caerse
            return self._json({"error": f"{type(e).__name__}: {e}"}, 500)
        self._json({"error": "no existe"}, 404)

    def log_message(self, *a):
        pass


def abrir(cfg=None, abrir_navegador=True):
    Panel.cfg = cfg or config.cargar()
    puerto = int(Panel.cfg["panel"]["puerto"])
    servidor = ThreadingHTTPServer(("127.0.0.1", puerto), Panel)
    url = f"http://127.0.0.1:{puerto}"
    print(f"Panel en {url} (Ctrl+C para cerrarlo)")
    if abrir_navegador:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
