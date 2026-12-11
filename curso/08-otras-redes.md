# 08 · Instagram y Facebook

Los clips que salen de aquí (1080×1920, H.264, AAC) sirven tal cual para Reels. Publicarlos solos pide la **Graph API de Meta**, que este proyecto todavía no automatiza. Lo que funciona:

## A mano (lo más simple)

Pasa `clip.mp4` al celular y súbelo. Usa `clip.json → titulo` como texto, en una línea, sin hashtags de más.

## Con la API (si quieres automatizar)

1. Una **cuenta profesional** de Instagram conectada a una **página de Facebook**.
2. Una app en <https://developers.facebook.com> con los permisos `instagram_content_publish`, `pages_manage_posts` y `pages_read_engagement`.
3. **Instagram:** el video tiene que estar en una URL pública; se crea un contenedor (`/{ig-user-id}/media` con `media_type=REELS`, `video_url`, `caption`) y luego se publica (`/{ig-user-id}/media_publish`). En algunas cuentas la API rechaza reels largos: prueba con clips de 40 s o menos.
4. **Facebook:** se sube a la página con `/{page-id}/video_reels` (inicio, subida y fin).

Si lo construyes, ¡manda un pull request!
