"""El asistente de configuración: las fases, si cada una está lista, y lo que hace cada botón del panel.

Es lo mismo que se puede hacer con comandos, pero de la mano y sin terminal. El panel lo muestra en la pestaña
«Configurar»; cada fase dice qué hace, qué hay que hacer y dónde queda lo que produce.
"""
import json
import platform
import shutil
import threading

from . import ajustes, catalogo, config, herramientas, trabajos

SISTEMA = platform.system()
CONEXIONES = {}  # red → {"estado": "esperando" | "ok" | "error", "mensaje": …}


def _estado_f():
    d = config.raiz() / ".streamclips"
    d.mkdir(exist_ok=True)
    return d / "asistente.json"


def hecho(fase):
    """Si la persona ya pasó por esa fase y la guardó (para no saltarse sus elecciones)."""
    try:
        return fase in json.loads(_estado_f().read_text(encoding="utf-8")).get("hechas", [])
    except (OSError, ValueError):
        return False


def marcar(fase):
    f = _estado_f()
    try:
        datos = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        datos = {}
    datos["hechas"] = sorted(set(datos.get("hechas", [])) | {fase})
    f.write_text(json.dumps(datos), encoding="utf-8")


def _hilo(red, funcion):
    def correr():
        CONEXIONES[red] = {"estado": "esperando", "mensaje": "Se abrió una pestaña del navegador: acepta ahí."}
        try:
            funcion()
            CONEXIONES[red] = {"estado": "ok", "mensaje": "Conectado."}
        except SystemExit as e:
            CONEXIONES[red] = {"estado": "error", "mensaje": str(e)}
        except Exception as e:
            CONEXIONES[red] = {"estado": "error", "mensaje": f"{type(e).__name__}: {e}"}
    threading.Thread(target=correr, daemon=True).start()
    return {"ok": True}


def fases():
    """La lista de fases con su estado, para dibujar el asistente."""
    cfg = config.cargar()
    raiz = config.raiz()
    clips_dir = raiz / cfg["proyecto"]["carpeta"]
    herr = herramientas.revisar()
    falta = [h for h in herr if h[2] and not h[1]]
    hay_clips = bool(catalogo.clips(cfg))
    tiktok_ok = ajustes.secreto("tiktok-token.json").exists()
    yt_ok = ajustes.secreto("youtube-token.json").exists()
    meta = _meta_guardado()
    vig = cfg.get("vigilar", {})
    return [
        {"id": "herramientas", "titulo": "1 · Las herramientas", "listo": not falta,
         "que": "ffmpeg, yt-dlp, Whisper y Pillow hacen el trabajo pesado en tu computador.",
         "donde": "Se instalaron con el instalador, dentro de la carpeta .venv del proyecto.",
         "datos": {"lista": [{"nombre": h[0], "ok": h[1], "obligatoria": h[2], "instalar": h[3], "para": h[4]}
                             for h in herr], "sistema": SISTEMA,
                  "avisos": herramientas.avisos_sistema()}},
        {"id": "carpeta", "titulo": "2 · Dónde quedan tus clips", "listo": hecho("carpeta"),
         "que": "Cada directo tiene su carpeta con el video, lo que se dijo y sus clips.",
         "donde": str(clips_dir),
         "datos": {"raiz": str(raiz), "clips": str(clips_dir), "carpeta": cfg["proyecto"]["carpeta"]}},
        {"id": "idioma", "titulo": "3 · Idioma y plataforma",
         "listo": hecho("idioma"),
         "que": "El idioma del streamer (para oírlo bien) y para qué red cortas (cambia la duración sugerida).",
         "donde": str(raiz / "config.toml"),
         "datos": {"idioma": cfg["proyecto"]["idioma"], "plataforma": cfg["proyecto"]["plataforma"],
                   "modelo_whisper": cfg["oido"]["modelo_whisper"], "plataformas": config.plataformas()}},
        {"id": "ia", "titulo": "4 · Quién califica los momentos",
         "listo": hecho("ia") and ia_lista(cfg),
         "que": "Una IA lee cada momento, le pone notas con los pesos y escribe el título, la caja y el gancho.",
         "donde": "La clave (si usas la API) queda en " + str(raiz / ".env"),
         "datos": {"proveedor": cfg["ia"]["proveedor"], "claude": bool(shutil.which("claude")),
                   "clave_anthropic": ajustes.hay_env("ANTHROPIC_API_KEY"), "pesos": cfg["pesos"]}},
        {"id": "primero", "titulo": "5 · Tu primer clip", "listo": hay_clips,
         "que": "Pega el enlace de un directo (o la ruta de un video) y el panel hace todo por detrás.",
         "donde": str(clips_dir) + " · y en la pestaña «Clips» de este panel",
         "datos": {"trabajo": trabajos.estado().get("primer-clip")}},
        {"id": "tiktok", "titulo": "6 · TikTok", "listo": tiktok_ok, "opcional": True,
         "que": "Que los clips lleguen solos a tu TikTok (como borrador para terminarlos en la app, o publicados).",
         "donde": "Las claves en .env y el permiso en " + str(config.secretos_dir() / "tiktok-token.json"),
         "datos": {"client_key": ajustes.hay_env("TIKTOK_CLIENT_KEY"), "client_secret": ajustes.hay_env("TIKTOK_CLIENT_SECRET"),
                   "redirect": _redirect_tiktok(), "modo": cfg["subir"]["modo_tiktok"],
                   "conexion": CONEXIONES.get("tiktok")}},
        {"id": "youtube", "titulo": "7 · YouTube Shorts", "listo": yt_ok, "opcional": True,
         "que": "Subir los clips como Shorts a tu canal, con la portada y el primer comentario.",
         "donde": "El cliente y el permiso en " + str(config.secretos_dir()),
         "datos": {"cliente": ajustes.secreto("youtube-cliente.json").exists(),
                   "privacidad": cfg["subir"]["privacidad_youtube"], "conexion": CONEXIONES.get("youtube")}},
        {"id": "meta", "titulo": "8 · Instagram y Facebook", "listo": bool(meta), "opcional": True,
         "que": "Publicar Reels en tu página de Facebook y en tu Instagram profesional.",
         "donde": "Las claves en .env y el permiso de la página en " + str(config.secretos_dir() / "meta.json"),
         "datos": {"app_id": ajustes.hay_env("META_APP_ID"), "app_secret": ajustes.hay_env("META_APP_SECRET"),
                   "pagina": (meta or {}).get("pagina_nombre"), "instagram": (meta or {}).get("instagram_usuario"),
                   "paginas": CONEXIONES.get("meta-paginas", {}).get("paginas"), "conexion": CONEXIONES.get("meta")}},
        {"id": "auto", "titulo": "9 · En automático", "listo": bool(vig.get("urls")), "opcional": True,
         "que": "Mira cada pocos minutos si tus streamers están en vivo; si sí, graba, saca los clips y (si quieres) los publica.",
         "donde": "Corre mientras el panel esté abierto. El registro queda en " + str(trabajos.carpeta() / "vigilar.log"),
         "datos": {"urls": vig.get("urls", []), "cada": vig.get("cada", 10), "minutos": vig.get("minutos", 30),
                   "publicar": vig.get("publicar", []), "corriendo": trabajos.corriendo("vigilar")}},
        {"id": "listo", "titulo": "10 · Dónde queda todo", "listo": hay_clips,
         "que": "El mapa: qué ventana tiene que quedar abierta, dónde ver los clips y dónde está cada cosa.",
         "donde": str(raiz), "datos": mapa(cfg)},
    ]


def ia_lista(cfg):
    prov = cfg["ia"]["proveedor"]
    return (prov == "manual" or (prov == "claude-cli" and bool(shutil.which("claude")))
            or (prov == "anthropic" and ajustes.hay_env("ANTHROPIC_API_KEY")))


def mapa(cfg=None):
    cfg = cfg or config.cargar()
    raiz = config.raiz()
    abrir = "Abrir streamclips.command" if SISTEMA == "Darwin" else "Abrir streamclips.bat"
    return [
        ["La ventana que queda abierta", f"La terminal (o la ventana negra) que se abrió con «{abrir}». Si la cierras, se apaga el panel y lo automático."],
        ["El panel", f"http://127.0.0.1:{cfg['panel']['puerto']} (solo en este computador)"],
        ["Tus clips", str(raiz / cfg["proyecto"]["carpeta"]) + "  →  <directo>/clips/<momento>/clip.mp4"],
        ["Tus preferencias", str(raiz / "config.toml")],
        ["Tus claves (no las compartas)", str(raiz / ".env") + "  y  " + str(config.secretos_dir())],
        ["Los registros (si algo falla)", str(trabajos.carpeta())],
        ["Para volver a abrir todo", f"doble clic en «{abrir}» en la carpeta del proyecto"],
    ]


def _redirect_tiktok():
    import os
    from .subir import tiktok
    config.cargar_env()
    return os.environ.get("TIKTOK_REDIRECT", tiktok.REDIRECT)


def _meta_guardado():
    f = ajustes.secreto("meta.json")
    if f.exists():
        try:
            return json.loads(f.read_text(encoding="utf-8"))
        except ValueError:
            return None
    return None


def accion(fase, que, datos):
    """Lo que hace cada botón. → dict para el navegador (nunca con claves)."""
    res = _accion(fase, que, datos or {})
    if res.get("ok") and que == "guardar":
        marcar(fase)
    return res


def _accion(fase, que, d):
    if fase == "carpeta" and que == "guardar":
        nombre = "".join(c for c in d.get("carpeta", "clips") if c.isalnum() or c in "-_") or "clips"
        ajustes.poner("proyecto", carpeta=nombre)
        return {"ok": True}
    if fase == "idioma" and que == "guardar":
        ajustes.poner("proyecto", idioma=d["idioma"], plataforma=d["plataforma"])
        ajustes.poner("oido", modelo_whisper=d.get("modelo_whisper", "small"))
        return {"ok": True}
    if fase == "ia" and que == "guardar":
        ajustes.poner("ia", proveedor=d["proveedor"])
        ajustes.poner_env(ANTHROPIC_API_KEY=d.get("clave"))
        return {"ok": True}
    if fase == "ia" and que == "pesos":
        ajustes.poner("pesos", **{k: int(v) for k, v in d.items() if str(v).isdigit()})
        return {"ok": True}
    if fase == "primero" and que == "empezar":
        origen = (d.get("origen") or "").strip()
        if not origen:
            return {"ok": False, "error": "Pega un enlace o la ruta de un video."}
        args = ["auto", origen]
        if d.get("minutos"):
            args += ["--minutos", str(d["minutos"])]
        return trabajos.empezar("primer-clip", args)
    if fase == "tiktok" and que == "claves":
        ajustes.poner_env(TIKTOK_CLIENT_KEY=d.get("client_key"), TIKTOK_CLIENT_SECRET=d.get("client_secret"))
        ajustes.poner("subir", modo_tiktok=d.get("modo", "borrador"))
        return {"ok": True}
    if fase == "tiktok" and que == "conectar":
        from .subir import tiktok
        return _hilo("tiktok", tiktok.conectar)
    if fase == "youtube" and que == "cliente":
        try:
            contenido = json.loads(d.get("json") or "")
            assert "installed" in contenido, "Ese JSON no es de un cliente «App de escritorio»."
        except (ValueError, AssertionError) as e:
            return {"ok": False, "error": str(e) or "El archivo no es un JSON válido."}
        ajustes.guardar_secreto("youtube-cliente.json", json.dumps(contenido))
        return {"ok": True}
    if fase == "youtube" and que == "conectar":
        from .subir import youtube
        ajustes.poner("subir", privacidad_youtube=d.get("privacidad", "private"))
        return _hilo("youtube", youtube.conectar)
    if fase == "meta" and que == "paginas":
        from .subir import meta
        ajustes.poner_env(META_APP_ID=d.get("app_id"), META_APP_SECRET=d.get("app_secret"))
        try:
            paginas = meta.paginas_con_token(d.get("token") or "")
        except Exception as e:
            return {"ok": False, "error": str(e)}
        CONEXIONES["meta-paginas"] = {"paginas": [{"id": p["id"], "nombre": p["nombre"], "instagram": p.get("instagram_usuario")}
                                                  for p in paginas], "_todo": paginas}
        return {"ok": True}
    if fase == "meta" and que == "elegir":
        from .subir import meta
        todas = CONEXIONES.get("meta-paginas", {}).get("_todo") or []
        p = next((x for x in todas if x["id"] == d.get("id")), None)
        if not p:
            return {"ok": False, "error": "Vuelve a pegar el token: la lista de páginas se perdió."}
        meta.guardar(p)
        CONEXIONES.pop("meta-paginas", None)
        return {"ok": True}
    if fase == "auto" and que == "guardar":
        urls = [u.strip() for u in (d.get("urls") or "").splitlines() if u.strip()]
        ajustes.poner("vigilar", urls=urls, cada=float(d.get("cada") or 10), minutos=float(d.get("minutos") or 30),
                      publicar=[r for r in d.get("publicar", []) if r in ("tiktok", "youtube", "facebook", "instagram")])
        return {"ok": True}
    if fase == "auto" and que in ("encender", "apagar"):
        if que == "apagar":
            return trabajos.parar("vigilar")
        vig = config.cargar().get("vigilar", {})
        if not vig.get("urls"):
            return {"ok": False, "error": "Primero guarda al menos un enlace."}
        args = ["vigilar", *vig["urls"], "--cada", str(vig.get("cada", 10)), "--minutos", str(vig.get("minutos", 30))]
        if vig.get("publicar"):
            args += ["--publicar", *vig["publicar"]]
        return trabajos.empezar("vigilar", args)
    return {"ok": False, "error": f"No sé hacer «{que}» en «{fase}»."}
