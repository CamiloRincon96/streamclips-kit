"""Subir a TikTok con la Content Posting API oficial (curso/06-tiktok.md tiene el paso a paso para crear tu app).

- «borrador» (por defecto): el video llega a tu bandeja de TikTok y lo terminas en la app (música, texto, publicar).
  Pide el permiso video.upload. Es lo más fluido mientras tu app no esté auditada. Máximo 5 pendientes al día.
- «directo»: se publica solo. Pide video.publish; mientras TikTok no audite tu app, sale solo como privado (SELF_ONLY).

Las claves van en .env: TIKTOK_CLIENT_KEY, TIKTOK_CLIENT_SECRET (de TU app en developers.tiktok.com) y, si quieres,
TIKTOK_REDIRECT (por defecto http://127.0.0.1:3455/callback/, que tienes que registrar igual en la app).
El permiso queda en .secretos/tiktok-token.json (fuera de git). Nunca subas .env ni .secretos/.
"""
import hashlib
import http.server
import json
import os
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path

from .. import config

API = "https://open.tiktokapis.com"
AUTORIZAR = "https://www.tiktok.com/v2/auth/authorize/"
REDIRECT = "http://127.0.0.1:3455/callback/"
SCOPES = "user.info.basic,video.upload,video.publish,video.list"
MB = 1024 * 1024


def _token_f():
    return config.secretos_dir() / "tiktok-token.json"


def _claves():
    config.cargar_env()
    k, s = os.environ.get("TIKTOK_CLIENT_KEY"), os.environ.get("TIKTOK_CLIENT_SECRET")
    if not k or not s:
        raise SystemExit("Faltan TIKTOK_CLIENT_KEY y TIKTOK_CLIENT_SECRET en .env (curso/06-tiktok.md, paso 2).")
    return k, s, os.environ.get("TIKTOK_REDIRECT", REDIRECT)


def _post_form(url, datos):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(datos).encode(),
                                 headers={"Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def _api(ruta, cuerpo=None, token=None):
    req = urllib.request.Request(API + ruta, data=json.dumps(cuerpo or {}).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {token or token_vigente()}",
                                          "Content-Type": "application/json; charset=UTF-8"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            res = json.loads(r.read())
    except urllib.error.HTTPError as e:
        res = json.loads(e.read() or b"{}")
    err = res.get("error") or {}
    if err.get("code") not in (None, "", "ok"):
        raise RuntimeError(f"TikTok: {err.get('code')} · {err.get('message')}")
    return res.get("data") or {}


def reto_pkce():
    """TikTok pide el code_challenge como SHA256 en hexadecimal (no en base64url como el estándar)."""
    verificador = secrets.token_urlsafe(64)[:96]
    return verificador, hashlib.sha256(verificador.encode()).hexdigest()


def conectar():
    """Abre TikTok en el navegador, tú aceptas, y el permiso queda guardado."""
    clave, secreto, redirect = _claves()
    verificador, reto = reto_pkce()
    estado = secrets.token_urlsafe(16)
    url = AUTORIZAR + "?" + urllib.parse.urlencode({
        "client_key": clave, "scope": SCOPES, "response_type": "code", "redirect_uri": redirect, "state": estado,
        "code_challenge": reto, "code_challenge_method": "S256"})
    partes = urllib.parse.urlparse(redirect)
    recibido = {}

    class Manejo(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            recibido.update({k: v[0] for k, v in q.items()})
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write("<h2>Listo. Ya puedes cerrar esta pestaña y volver a la terminal.</h2>".encode())

        def log_message(self, *a):
            pass

    servidor = http.server.HTTPServer((partes.hostname, partes.port), Manejo)
    print("Se abre TikTok en tu navegador. Si no se abre, copia esto:\n" + url)
    webbrowser.open(url)
    while "code" not in recibido and "error" not in recibido:
        servidor.handle_request()
    if recibido.get("error") or recibido.get("state") != estado:
        raise SystemExit(f"TikTok no dio el permiso: {recibido.get('error_description') or recibido.get('error') or 'estado distinto'}")
    tok = _post_form(API + "/v2/oauth/token/", {
        "client_key": clave, "client_secret": secreto, "code": recibido["code"], "grant_type": "authorization_code",
        "redirect_uri": redirect, "code_verifier": verificador})
    _guardar(tok)
    print("✅ TikTok conectado. Permisos:", tok.get("scope"))


def _guardar(tok):
    if "access_token" not in tok:
        raise SystemExit(f"TikTok no devolvió el permiso: {tok}")
    tok["vence"] = time.time() + int(tok.get("expires_in", 7200)) - 120
    _token_f().write_text(json.dumps(tok), encoding="utf-8")


def token_vigente():
    f = _token_f()
    if not f.exists():
        raise SystemExit("TikTok no está conectado: `streamclips conectar tiktok`.")
    tok = json.loads(f.read_text(encoding="utf-8"))
    if time.time() < tok.get("vence", 0):
        return tok["access_token"]
    clave, secreto, _ = _claves()
    nuevo = _post_form(API + "/v2/oauth/token/", {"client_key": clave, "client_secret": secreto,
                                                  "grant_type": "refresh_token", "refresh_token": tok["refresh_token"]})
    _guardar(nuevo)  # el refresh_token cambia cada vez: se guarda el nuevo
    return nuevo["access_token"]


def partes_de(tamano):
    """(chunk_size, total_chunk_count): hasta 64 MB va en una sola parte; si no, partes de 10 MB (la última absorbe
    el resto, hasta 128 MB permitidos)."""
    if tamano <= 64 * MB:
        return tamano, 1
    parte = 10 * MB
    return parte, tamano // parte


def subir(video, titulo, modo="borrador", privacidad=None, esperar=True):
    """→ {"publish_id", "status", "post_id"}."""
    video = Path(video)
    tam = video.stat().st_size
    parte, total = partes_de(tam)
    fuente = {"source": "FILE_UPLOAD", "video_size": tam, "chunk_size": parte, "total_chunk_count": total}
    if modo == "directo":
        info = _api("/v2/post/publish/creator_info/query/")
        opciones = info.get("privacy_level_options") or ["SELF_ONLY"]
        privacidad = privacidad if privacidad in opciones else "SELF_ONLY"
        datos = _api("/v2/post/publish/video/init/", {"post_info": {
            "title": titulo[:2200], "privacy_level": privacidad, "disable_comment": False, "disable_duet": False,
            "disable_stitch": False, "video_cover_timestamp_ms": 1000}, "source_info": fuente})
    else:
        datos = _api("/v2/post/publish/inbox/video/init/", {"source_info": fuente})
    with open(video, "rb") as f:
        for i in range(total):
            inicio = i * parte
            fin = tam - 1 if i == total - 1 else inicio + parte - 1
            f.seek(inicio)
            trozo = f.read(fin - inicio + 1)
            req = urllib.request.Request(datos["upload_url"], data=trozo, method="PUT", headers={
                "Content-Type": "video/mp4", "Content-Length": str(len(trozo)),
                "Content-Range": f"bytes {inicio}-{fin}/{tam}"})
            urllib.request.urlopen(req, timeout=600).read()
    salida = {"publish_id": datos["publish_id"], "modo": modo, "privacidad": privacidad}
    while esperar:
        st = _api("/v2/post/publish/status/fetch/", {"publish_id": datos["publish_id"]})
        salida["status"] = st.get("status")
        if st.get("status") in ("PUBLISH_COMPLETE", "SEND_TO_USER_INBOX", "FAILED"):
            salida["post_id"] = (st.get("publicaly_available_post_id") or [None])[0]
            salida["error"] = st.get("fail_reason")
            break
        time.sleep(5)
    return salida


def metricas(ids):
    """{id: {"vistas", "likes", "comentarios", "compartidos"}} de tus videos públicos en TikTok."""
    salida = {}
    ids = [str(i) for i in ids if i]
    for k in range(0, len(ids), 20):
        d = _api("/v2/video/query/?fields=id,view_count,like_count,comment_count,share_count",
                 {"filters": {"video_ids": ids[k:k + 20]}})
        for v in d.get("videos") or []:
            salida[str(v["id"])] = {"vistas": v.get("view_count"), "likes": v.get("like_count"),
                                    "comentarios": v.get("comment_count"), "compartidos": v.get("share_count")}
    return salida
