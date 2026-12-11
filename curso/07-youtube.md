# 07 · YouTube: Shorts que se suben solos

Se usa la **YouTube Data API** oficial, con **tu propio** proyecto de Google Cloud.

## Paso 1 · El proyecto

1. Entra a <https://console.cloud.google.com> y crea un proyecto.
2. «APIs y servicios» → «Biblioteca» → activa **YouTube Data API v3**.
3. «Pantalla de consentimiento de OAuth»: tipo **Externo**, pon un nombre, tu correo, y en «Usuarios de prueba» agrega la cuenta de Google del canal.

## Paso 2 · El cliente

1. «Credenciales» → «Crear credenciales» → **ID de cliente de OAuth** → tipo **App de escritorio**.
2. Descarga el JSON y guárdalo como `.secretos/youtube-cliente.json` en la carpeta del proyecto.

## Paso 3 · Conectar (una vez)

```bash
pip install "streamclips-kit[youtube]"    # si no instalaste con [todo]
streamclips conectar youtube
```

Se abre Google: entras con la cuenta del canal (si es una cuenta de marca, elige el canal). El aviso «Google no ha verificado esta app» es normal: es **tu** app; sigue por «Configuración avanzada» → «Ir a …». El permiso queda en `.secretos/youtube-token.json`.

## Paso 4 · Publicar

```bash
streamclips publicar clips/<carpeta>/clips/m03 youtube
```

Sube con el título, la portada (si el canal está verificado) y pone el primer comentario. Por defecto sube **privado** (`privacidad_youtube = "private"`): míralo en YouTube Studio y, cuando confíes, cámbialo a `public` en `config.toml`.

## Ojo con esto

- Google dice que los videos subidos por proyectos de API **no auditados** pueden quedar **privados y bloqueados**. Revisa el primero en YouTube Studio; si pasa, pide la auditoría con el formulario «YouTube API Services - Audit and Quota Extension».
- La cuota diaria (10.000 unidades) da para unas 6 subidas al día por proyecto (cada subida gasta ~1.600).
- Un Short es vertical y de hasta 3 minutos.
