"""Subir Shorts a YouTube con la API oficial, desde tu computador (curso/07-youtube.md tiene el paso a paso).

Necesitas un cliente OAuth «App de escritorio» de TU proyecto de Google Cloud, bajado como JSON y guardado en
.secretos/youtube-cliente.json. El permiso queda en .secretos/youtube-token.json. Nada de eso va a git.
"""
import json

from .. import config

SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.readonly",
          "https://www.googleapis.com/auth/youtube.force-ssl"]


def _servicio():
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError:
        raise SystemExit('Falta la parte de YouTube: pip install "streamclips-kit[youtube]"')
    d = config.secretos_dir()
    tok_f, cli_f = d / "youtube-token.json", d / "youtube-cliente.json"
    cred = Credentials.from_authorized_user_file(str(tok_f), SCOPES) if tok_f.exists() else None
    if cred and cred.expired and cred.refresh_token:
        cred.refresh(Request())
    if not cred or not cred.valid:
        if not cli_f.exists():
            raise SystemExit(f"Falta {cli_f}: el cliente OAuth de tu proyecto de Google (curso/07-youtube.md, paso 3).")
        cred = InstalledAppFlow.from_client_secrets_file(str(cli_f), SCOPES).run_local_server(port=0)
    tok_f.write_text(cred.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=cred, cache_discovery=False)


def conectar():
    yt = _servicio()
    canal = yt.channels().list(part="snippet", mine=True).execute().get("items", [{}])[0]
    print("✅ YouTube conectado al canal:", canal.get("snippet", {}).get("title", "?"))


def subir(video, titulo, descripcion="", privacidad="private", publicar_en=None, portada=None, etiquetas=None):
    """→ {"id", "url"}. publicar_en: fecha ISO con zona (el video sube privado y YouTube lo publica a esa hora)."""
    from googleapiclient.http import MediaFileUpload
    yt = _servicio()
    estado = {"privacyStatus": "private" if publicar_en else privacidad, "selfDeclaredMadeForKids": False}
    if publicar_en:
        estado["publishAt"] = publicar_en
    cuerpo = {"snippet": {"title": titulo[:100], "description": descripcion[:5000], "categoryId": "20",
                          "tags": etiquetas or []}, "status": estado}
    pedido = yt.videos().insert(part="snippet,status", body=cuerpo,
                                media_body=MediaFileUpload(str(video), chunksize=-1, resumable=True))
    respuesta = None
    while respuesta is None:
        _, respuesta = pedido.next_chunk()
    vid = respuesta["id"]
    if portada:
        try:
            yt.thumbnails().set(videoId=vid, media_body=str(portada)).execute()
        except Exception as e:  # canales sin verificar no pueden poner miniaturas
            print("La miniatura no se pudo poner:", str(e)[:200])
    return {"id": vid, "url": f"https://youtube.com/shorts/{vid}"}


def comentar(video_id, texto):
    yt = _servicio()
    yt.commentThreads().insert(part="snippet", body={"snippet": {"videoId": video_id, "topLevelComment": {
        "snippet": {"textOriginal": texto}}}}).execute()


def metricas(ids):
    """{id: {"vistas", "likes", "comentarios"}}"""
    yt = _servicio()
    salida = {}
    ids = [i for i in ids if i]
    for k in range(0, len(ids), 50):
        r = yt.videos().list(part="statistics", id=",".join(ids[k:k + 50])).execute()
        for v in r.get("items", []):
            s = v.get("statistics", {})
            salida[v["id"]] = {"vistas": int(s.get("viewCount", 0)), "likes": int(s.get("likeCount", 0)),
                               "comentarios": int(s.get("commentCount", 0))}
    return salida
