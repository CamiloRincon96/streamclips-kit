# 06 · TikTok: que se suban solos

TikTok deja publicar por su **Content Posting API** oficial. Cada persona crea **su propia app** (gratis) en el portal de desarrolladores. Este proyecto no trae claves de nadie.

## Dos modos

| `modo_tiktok` | Qué pasa | Qué pide |
|---|---|---|
| `borrador` (por defecto) | el video llega a tu bandeja de TikTok; abres la app, le pones música o texto y publicas | permiso `video.upload` |
| `directo` | se publica solo, con el título | permiso `video.publish`. **Mientras TikTok no audite tu app, sale solo como privado** (`SELF_ONLY`) |

Para empezar, `borrador` es lo más fluido: te llega listo al celular y publicas con un toque. Límite de TikTok: 5 borradores pendientes cada 24 h.

## Paso 1 · Crear tu app

1. Entra a <https://developers.tiktok.com> con tu cuenta y crea una **app** (Manage apps → Connect an app).
2. Agrega los productos **Login Kit** y **Content Posting API**.
3. En Content Posting API, activa **Direct Post** si quieres el modo `directo`.
4. Pide los **scopes**: `user.info.basic`, `video.upload`, `video.publish` y `video.list` (este último, para leer las vistas en el panel).
5. En Login Kit, plataforma **Desktop**, agrega el **redirect URI**:
   ```
   http://127.0.0.1:3455/callback/
   ```
   (exacto, con la barra final; si usas otro puerto, ponlo igual en `TIKTOK_REDIRECT` de `.env`).
6. Mientras la app está en revisión, usa el modo **Sandbox** y agrega tu cuenta como usuario de prueba.

## Paso 2 · Tus claves en `.env`

```
TIKTOK_CLIENT_KEY=tu_client_key
TIKTOK_CLIENT_SECRET=tu_client_secret
```

Están en tu app → «App details». Nunca las pegues en un chat ni las subas a git.

## Paso 3 · Conectar (una vez)

```bash
streamclips conectar tiktok
```

Se abre TikTok en el navegador, aceptas, y el permiso queda en `.secretos/tiktok-token.json`. Dura 2 horas y se renueva solo (hasta 180 días; luego se vuelve a conectar).

## Paso 4 · Publicar

```bash
streamclips publicar clips/<carpeta>/clips/m03 tiktok
streamclips auto <enlace> --publicar tiktok          # todo de una
```

O desde el panel, con el botón «Subir a TikTok».

## Que todo fluya con los TikTok LIVE

1. `streamclips vigilar https://www.tiktok.com/@usuario/live --cada 10 --minutos 30 --publicar tiktok`
   mira cada 10 minutos si está en vivo; si sí, graba 30 minutos, saca los clips y te los manda como borrador.
2. Te llegan al celular; los terminas y publicas cuando quieras.
3. `streamclips metricas` y `streamclips calibrar` después de unos días.

Ver [10 · En automático](10-automatizar.md) para dejarlo corriendo.

## La auditoría

Para que el modo `directo` publique en público, TikTok tiene que **auditar** tu app (piden mostrar cómo se usa, con un video, y que la interfaz deje elegir privacidad, comentarios, etc.). Hasta entonces:
- usa `borrador`, o
- `directo` con privacidad privada y la cambias a pública en la app.

## Si algo falla

| Error | Qué hacer |
|---|---|
| `unaudited_client_can_only_post_to_private_accounts` | tu app no está auditada: usa `borrador` |
| `spam_risk_too_many_posts` | llegaste al tope de publicaciones del día |
| `spam_risk_too_many_pending_share` | tienes 5 borradores sin terminar: termina o borra alguno |
| el navegador dice «redirect_uri mismatch» | el redirect de tu app y el de `.env` no son idénticos |
| `duration_check_failed` | el video pasa de 10 minutos o es muy corto |
