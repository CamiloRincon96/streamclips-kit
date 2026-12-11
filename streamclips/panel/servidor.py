"""El panel local: http://127.0.0.1:8765 (solo en tu computador; no se abre a internet).

- «Configurar»: el asistente que guía fase por fase (herramientas, carpeta, IA, TikTok, YouTube, Meta, automático).
- «Hacer clips»: pegas un enlace y el panel corre todo por detrás, con el registro en vivo.
- «Clips»: cada clip con su video, notas, fuerza, lo publicado y sus vistas; se publica con un botón.
- «Calibración»: si tus pesos aciertan contra las vistas reales.
"""
import json
import mimetypes
import threading
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .. import asistente, calibrar, catalogo, config, publicar, trabajos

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
    ruta_cfg = None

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
        if ruta == "/api/asistente":
            return self._json({"fases": asistente.fases(), "mapa": asistente.mapa(self.cfg)})
        if ruta == "/api/trabajos":
            return self._json(trabajos.estado())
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
            if ruta == "/api/asistente":
                res = asistente.accion(cuerpo.get("fase"), cuerpo.get("que"), cuerpo.get("datos"))
                Panel.cfg = config.cargar(Panel.ruta_cfg)  # lo que se guardó vale desde ya
                return self._json(res)
            if ruta == "/api/trabajos/estilo":
                ref = (cuerpo.get("referencia") or "").strip()
                if not ref:
                    return self._json({"ok": False, "error": "Pega el enlace del perfil, canal o video que te gusta."})
                args = ["estilo", ref, "--cuantos", str(int(cuerpo.get("cuantos") or 8))]
                if cuerpo.get("aplicar"):
                    args.append("--aplicar")
                return self._json(trabajos.empezar("estilo", args))
            if ruta == "/api/trabajos/empezar":
                origen = (cuerpo.get("origen") or "").strip()
                if not origen:
                    return self._json({"ok": False, "error": "Pega un enlace o la ruta de un video."})
                args = ["auto", origen]
                for k in ("minutos", "cuantos", "plataforma"):
                    if cuerpo.get(k):
                        args += [f"--{k}", str(cuerpo[k])]
                if cuerpo.get("publicar"):
                    args += ["--publicar", *[r for r in cuerpo["publicar"] if r in catalogo.REDES]]
                return self._json(trabajos.empezar("clips", args))
            if ruta == "/api/trabajos/parar":
                return self._json(trabajos.parar(str(cuerpo.get("nombre"))))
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


def aviso(url):
    raya = "=" * 64
    return f"""
{raya}
  streamclips está corriendo.

  👉 El panel:  {url}
     (si no se abrió solo, copia esa dirección en tu navegador)

  ⚠️  ESTA VENTANA TIENE QUE QUEDAR ABIERTA.
     Puedes minimizarla, pero si la cierras se apagan el panel,
     los clips que se estén haciendo y la vigilancia automática.

  Para apagar todo: Ctrl+C aquí, o cierra esta ventana.
  Carpeta del proyecto: {config.raiz()}
{raya}
"""


def abrir(cfg=None, abrir_navegador=True, ruta_cfg=None):
    Panel.cfg = cfg or config.cargar(ruta_cfg)
    Panel.ruta_cfg = ruta_cfg
    puerto = int(Panel.cfg["panel"]["puerto"])
    try:
        servidor = ThreadingHTTPServer(("127.0.0.1", puerto), Panel)
    except OSError:
        url = f"http://127.0.0.1:{puerto}"
        print(f"El panel ya estaba abierto (otra ventana lo tiene). Lo abro en el navegador: {url}")
        if abrir_navegador:
            webbrowser.open(url)
        return
    url = f"http://127.0.0.1:{puerto}"
    print(aviso(url), flush=True)
    if abrir_navegador:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nApagando… (los trabajos que estaban corriendo se detienen)")
    finally:
        trabajos.parar_todo()
