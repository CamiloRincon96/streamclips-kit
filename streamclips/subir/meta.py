"""Publicar Reels en tu página de Facebook y en tu Instagram profesional, con la Graph API oficial de Meta.

Paso a paso (con capturas de qué tocar) en curso/08-otras-redes.md; el panel lo guía en «Configurar → Instagram y Facebook».
En corto:
1. Una app tuya en developers.facebook.com (tipo «Empresa»), con su App ID y su clave secreta → .env
   (META_APP_ID, META_APP_SECRET).
2. En el Explorador de la Graph API, con tu app, un token de usuario con los permisos de PERMISOS.
3. Lo pegas en el asistente: se cambia por uno de 60 días, se saca el de tu página (ese no vence mientras no cambies la
   contraseña ni quites el permiso) y se guarda en .secretos/meta.json. Tu Instagram tiene que ser profesional y estar
   unido a esa página.

Facebook: subida en 3 fases a /{página}/video_reels (máx. 90 s, 30 al día por la API).
Instagram: contenedor REELS reanudable, se sube el archivo, se espera a FINISHED y /media_publish (máx. 100 al día).
"""
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

from .. import config

VERSION = "v27.0"
GRAPH = "https://graph.facebook.com"
RUPLOAD = "https://rupload.facebook.com"
PERMISOS = ["pages_show_list", "pages_read_engagement", "pages_manage_posts", "read_insights",
            "instagram_basic", "instagram_content_publish", "instagram_manage_insights", "business_management"]
EXPLORADOR = "https://developers.facebook.com/tools/explorer/"


class ErrorMeta(SystemExit):
    pass


def _token_f():
    return config.secretos_dir() / "meta.json"


def _pedir(url, datos=None, metodo=None, headers=None, cuerpo=None):
    if datos is not None and cuerpo is None:
        cuerpo = urllib.parse.urlencode(datos).encode()
    req = urllib.request.Request(url, data=cuerpo, method=metodo or ("POST" if cuerpo is not None else "GET"),
                                 headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read() or b"{}").get("error") or {}
        except ValueError:
            err = {}
        raise ErrorMeta(f"Meta dice: {err.get('message') or e.reason} (código {err.get('code', e.code)})") from None


def _g(ruta, **params):
    return _pedir(f"{GRAPH}/{VERSION}/{ruta.lstrip('/')}?{urllib.parse.urlencode(params)}")


def _app():
    config.cargar_env()
    a, s = os.environ.get("META_APP_ID"), os.environ.get("META_APP_SECRET")
    if not a or not s:
        raise ErrorMeta("Faltan META_APP_ID y META_APP_SECRET (los de tu app en developers.facebook.com).")
    return a, s


def token_largo(token_corto):
    """El token del Explorador (1-2 h) → uno de ~60 días."""
    a, s = _app()
    res = _g("oauth/access_token", grant_type="fb_exchange_token", client_id=a, client_secret=s,
             fb_exchange_token=token_corto.strip())
    return res["access_token"]


def paginas_con_token(token_corto):
    """Las páginas que administras, cada una con su token y su Instagram unido (si tiene)."""
    if not token_corto.strip():
        raise ErrorMeta("Pega el token que copiaste del Explorador de la Graph API.")
    largo = token_largo(token_corto)
    res = _g("me/accounts", fields="id,name,access_token,instagram_business_account{id,username}",
             access_token=largo, limit=100)
    paginas = []
    for p in res.get("data") or []:
        ig = p.get("instagram_business_account") or {}
        paginas.append({"id": p["id"], "nombre": p.get("name"), "token": p["access_token"],
                        "instagram_id": ig.get("id"), "instagram_usuario": ig.get("username")})
    if not paginas:
        raise ErrorMeta("Ese token no ve ninguna página. Al generarlo, marca tu página en la ventana de permisos "
                        "y agrega pages_show_list.")
    return paginas


def guardar(pagina):
    datos = {"pagina_id": pagina["id"], "pagina_nombre": pagina.get("nombre"), "token": pagina["token"],
             "instagram_id": pagina.get("instagram_id"), "instagram_usuario": pagina.get("instagram_usuario"),
             "guardado": time.strftime("%Y-%m-%d")}
    f = _token_f()
    f.write_text(json.dumps(datos, indent=1), encoding="utf-8")
    try:
        os.chmod(f, 0o600)
    except OSError:
        pass
    return datos


def cargar():
    f = _token_f()
    if not f.exists():
        raise ErrorMeta("Falta conectar Meta: en el panel, «Configurar → Instagram y Facebook».")
    return json.loads(f.read_text(encoding="utf-8"))


def _subir_archivo(url, video, token):
    tam = os.path.getsize(video)
    with open(video, "rb") as h:
        return _pedir(url, cuerpo=h.read(), metodo="POST",
                      headers={"Authorization": f"OAuth {token}", "offset": "0", "file_size": str(tam),
                               "Content-Type": "application/octet-stream"})


def subir_facebook(video, descripcion, titulo=None):
    m = cargar()
    tok, pag = m["token"], m["pagina_id"]
    ini = _pedir(f"{GRAPH}/{VERSION}/{pag}/video_reels", {"upload_phase": "start", "access_token": tok})
    vid = ini["video_id"]
    _subir_archivo(f"{RUPLOAD}/video-upload/{VERSION}/{vid}", video, tok)
    fin = {"upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED", "description": descripcion,
           "access_token": tok}
    if titulo:
        fin["title"] = titulo
    _pedir(f"{GRAPH}/{VERSION}/{pag}/video_reels", fin)
    print(f"Facebook: reel {vid} enviado (Meta lo procesa unos minutos antes de mostrarlo).")
    return {"id": vid, "url": f"https://www.facebook.com/reel/{vid}"}


def subir_instagram(video, descripcion, espera_max=600):
    m = cargar()
    ig, tok = m.get("instagram_id"), m["token"]
    if not ig:
        raise ErrorMeta("Tu página no tiene un Instagram profesional unido. En Instagram: Configuración → "
                        "Tipo de cuenta → Profesional, y únelo a la página; luego vuelve a conectar.")
    cont = _pedir(f"{GRAPH}/{VERSION}/{ig}/media", {"media_type": "REELS", "upload_type": "resumable",
                                                    "caption": descripcion[:2200], "share_to_feed": "true",
                                                    "access_token": tok})
    cid = cont["id"]
    _subir_archivo(cont.get("uri") or f"{RUPLOAD}/ig-api-upload/{VERSION}/{cid}", video, tok)
    limite = time.time() + espera_max
    while True:
        est = _g(cid, fields="status_code,status", access_token=tok)
        codigo = est.get("status_code")
        if codigo == "FINISHED":
            break
        if codigo in ("ERROR", "EXPIRED") or time.time() > limite:
            raise ErrorMeta(f"Instagram no lo procesó ({codigo}: {est.get('status') or 'sin detalle'}). "
                            "Revisa que dure de 3 s a 15 min, 9:16 y H.264/AAC.")
        time.sleep(15)
    pub = _pedir(f"{GRAPH}/{VERSION}/{ig}/media_publish", {"creation_id": cid, "access_token": tok})
    mid = pub["id"]
    link = _g(mid, fields="permalink", access_token=tok).get("permalink")
    print(f"Instagram: publicado {link or mid}")
    return {"id": mid, "url": link}


def metricas_instagram(ids):
    tok = cargar()["token"]
    salida = {}
    for i in ids:
        try:
            res = _g(f"{i}/insights", metric="views,reach,likes,comments,shares,saved", access_token=tok)
            v = {x["name"]: (x.get("values") or [{}])[0].get("value") for x in res.get("data") or []}
            salida[i] = {"vistas": v.get("views"), "alcance": v.get("reach"), "likes": v.get("likes"),
                         "comentarios": v.get("comments"), "compartidos": v.get("shares"), "guardados": v.get("saved")}
        except ErrorMeta as e:
            print(f"Instagram {i}: {e}")
    return salida


def metricas_facebook(ids):
    tok = cargar()["token"]
    salida = {}
    for i in ids:
        try:
            res = _g(f"{i}/video_insights", metric="fb_reels_total_plays,post_impressions_unique,"
                     "post_video_avg_time_watched", access_token=tok)
            v = {x["name"]: (x.get("values") or [{}])[0].get("value") for x in res.get("data") or []}
            salida[i] = {"vistas": v.get("fb_reels_total_plays"), "alcance": v.get("post_impressions_unique"),
                         "promedio_visto_ms": v.get("post_video_avg_time_watched")}
        except ErrorMeta as e:
            print(f"Facebook {i}: {e}")
    return salida


class _Red:
    """Lo que catalogo.leer_metricas espera: un módulo con metricas(ids)."""
    def __init__(self, f):
        self.metricas = f


facebook = _Red(metricas_facebook)
instagram = _Red(metricas_instagram)


def conectar():
    """Para la terminal: pide el token y elige la página (en el panel es con botones)."""
    print(f"1) Abre {EXPLORADOR}, elige tu app, «Obtener token de usuario» con estos permisos:\n   "
          + ", ".join(PERMISOS) + "\n2) Copia el token y pégalo aquí.")
    paginas = paginas_con_token(input("Token: "))
    for n, p in enumerate(paginas, 1):
        print(f"  {n}) {p['nombre']}  ·  Instagram: {p['instagram_usuario'] or '(ninguno unido)'}")
    p = paginas[int(input("¿Cuál? ") or 1) - 1]
    guardar(p)
    print(f"Listo: {p['nombre']}" + (f" e Instagram @{p['instagram_usuario']}" if p["instagram_usuario"] else ""))
