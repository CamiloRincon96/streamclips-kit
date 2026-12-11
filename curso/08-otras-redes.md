# 08 · Instagram y Facebook: Reels que se suben solos

Se usa la **Graph API oficial de Meta**, con **tu propia app** (gratis). Lo más fácil es hacerlo desde el panel: **Configurar → Instagram y Facebook** te lleva de la mano y tiene los enlaces directos. Aquí está lo mismo, explicado.

## Antes de empezar

- Una **página de Facebook** que administres.
- Tu **Instagram como cuenta profesional** (creador o empresa) y **unido a esa página**:
  - Instagram: Configuración → Tipo de cuenta y herramientas → Cambiar a cuenta profesional.
  - Página de Facebook: Configuración → Cuentas vinculadas → Instagram → Conectar.
- Sin Instagram unido, igual puedes publicar en Facebook.

## Parte 1 · Tu app de Meta (una vez)

1. <https://developers.facebook.com/apps/creation/> → si te lo pide, regístrate como desarrollador.
2. Caso de uso **Otro** → tipo **Empresa** → nombre → Crear.
3. Agrega los productos **Instagram** (con inicio de sesión de Facebook) y **Facebook Login para empresas**.
4. **Configuración de la app → Básica**: copia el **Identificador de la app** y la **Clave secreta**. En el panel van en «App ID» y «Clave secreta» (quedan en `.env` como `META_APP_ID` y `META_APP_SECRET`).

Mientras la app esté en **modo desarrollo** funciona con tus propias cuentas (las que administras con ese Facebook), que es justo lo que necesitas: no hace falta pasar la revisión de Meta para publicar en tu página y tu Instagram.

## Parte 2 · El permiso de tu página

1. Abre el **[Explorador de la Graph API](https://developers.facebook.com/tools/explorer/)**.
2. Arriba a la derecha: en «App de Meta» elige **tu app**; en «Usuario o página», **Token de usuario**.
3. En «Permisos» agrega:
   `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`, `read_insights`, `instagram_basic`, `instagram_content_publish`, `instagram_manage_insights`, `business_management`
4. **Generate Access Token** → en la ventana marca **tu página** y **tu Instagram** → aceptar.
5. Copia el token y pégalo en el panel → **Buscar mis páginas** → elige la página → **Usar esta página**.

Ese token dura una hora. streamclips lo cambia por uno de 60 días y con él saca el **token de tu página**, que no vence mientras no cambies la contraseña ni quites el permiso. Queda en `.secretos/meta.json` (nunca en git). Si algún día deja de funcionar, repite la Parte 2.

En la terminal es lo mismo: `streamclips conectar meta`.

## Publicar

Desde el panel (botones «Subir a Facebook» / «Subir a Instagram») o:

```bash
streamclips publicar clips/<carpeta>/clips/m01 facebook
streamclips publicar clips/<carpeta>/clips/m01 instagram
streamclips auto <enlace> --publicar tiktok instagram facebook
```

| | Facebook Reels | Instagram Reels |
|---|---|---|
| Cómo sube | 3 fases a la página (`video_reels`): empezar, subir el archivo, publicar | contenedor `REELS` reanudable, subir el archivo, esperar a que Meta lo procese, publicar |
| Duración | 3 a 90 s | 3 s a 15 min |
| Tope por la API | 30 al día | 100 al día |
| Texto | el título y los hashtags de `config.toml` | igual (máx. 2.200 caracteres, 30 hashtags) |

Los clips de streamclips (1080×1920, H.264, AAC) ya cumplen el formato.

## Métricas

«Actualizar métricas» (o `streamclips metricas`) lee las reproducciones de cada reel: en Instagram `views`, en Facebook `fb_reels_total_plays`. Meta puede tardar hasta 48 h en tenerlas completas.

## Si algo falla

| Mensaje | Qué hacer |
|---|---|
| «Faltan META_APP_ID y META_APP_SECRET» | pega los dos de Configuración de la app → Básica |
| «Ese token no ve ninguna página» | al generar el token no marcaste la página, o falta `pages_show_list` |
| «Tu página no tiene un Instagram profesional unido» | ver «Antes de empezar»; luego «Buscar mis páginas» otra vez |
| «(#10) Application does not have permission» | falta un permiso de la lista al generar el token |
| «Error validating access token» | el token de la página se invalidó (cambiaste la contraseña): repite la Parte 2 |
| Instagram «ERROR» al procesar | el video no cumple el formato: 9:16, H.264/AAC, 23-60 fps |
