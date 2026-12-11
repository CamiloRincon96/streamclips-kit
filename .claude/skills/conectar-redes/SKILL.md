---
name: conectar-redes
description: Guía de la mano para conectar TikTok, YouTube, Instagram y Facebook a streamclips (cada persona con su propia app y sus propias claves) y para publicar - qué tocar en cada portal, qué pegar en el panel, dónde queda cada permiso y qué hacer con cada error. Úsala con "conecta mi TikTok", "no sube a YouTube", "cómo pongo Instagram", "redirect_uri mismatch", "token de Meta", "publícalo".
argument-hint: "[tiktok|youtube|meta]"
---

# Conectar redes y publicar

Lo más fácil: **panel → Configurar → paso 6, 7 u 8**. Tiene los enlaces directos, los campos y el botón «Conectar». Esta skill es para acompañar a la persona y resolver errores.

## Reglas de seguridad

- Cada persona usa **su propia app** (TikTok), **su propio proyecto** (Google) y **su propia app** (Meta). El kit no trae claves de nadie.
- Las claves se pegan en el panel (o en `.env`), **nunca en el chat**. No las leas en voz alta ni las copies a otro sitio.
- Los permisos quedan en `.secretos/` (fuera de git). Para desconectar: borra el archivo de esa red.

## Las tres

| | Dónde se crea | Qué pega | Queda en | Detalle |
|---|---|---|---|---|
| TikTok | developers.tiktok.com → Connect an app (Login Kit + Content Posting API, redirect `http://127.0.0.1:3455/callback/`) | client key y secret | `.env`, `.secretos/tiktok-token.json` | `curso/06-tiktok.md` |
| YouTube | console.cloud.google.com → proyecto, YouTube Data API v3, consentimiento con usuario de prueba, cliente «App de escritorio» | el JSON del cliente | `.secretos/youtube-*.json` | `curso/07-youtube.md` |
| Meta | developers.facebook.com → app Empresa; Graph API Explorer → token con los permisos | App ID, clave secreta y token | `.env`, `.secretos/meta.json` | `curso/08-otras-redes.md` |

## Publicar

Panel → Clips → «Subir a …», o `streamclips publicar <carpeta del clip> <red>`. Antes, la skill `revisar-clip`. Empieza en privado (YouTube) o borrador (TikTok) hasta confiar.

## Errores frecuentes

| Error | Qué hacer |
|---|---|
| TikTok `redirect_uri mismatch` | el redirect de la app no es idéntico al del panel (con la barra final) |
| TikTok `unaudited_client_can_only_post_to_private_accounts` | usa modo borrador o pide la auditoría |
| TikTok `spam_risk_too_many_pending_share` | 5 borradores sin terminar en la app |
| YouTube «Google no ha verificado esta app» | normal: es su app. Configuración avanzada → Ir a … |
| YouTube `quotaExceeded` | ~6 subidas al día por proyecto; mañana se renueva |
| YouTube video «privado y bloqueado» | proyecto sin auditar: formulario «YouTube API Services – Audit» |
| Meta «ese token no ve ninguna página» | al generar el token no marcó la página |
| Meta «no tiene un Instagram profesional unido» | Instagram profesional + unido a la página, y volver a buscar páginas |
| Meta `Error validating access token` | cambió la contraseña o quitó el permiso: repetir el paso del token |
