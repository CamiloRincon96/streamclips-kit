# Guía paso a paso (sin comandos)

Esta guía es para quien no quiere tocar la terminal. Todo se hace con **doble clic** y desde el **panel**, que es una página en tu navegador que solo existe en tu computador.

Tiempo: 15 minutos para tener tu primer clip; 10-20 minutos más por cada red que conectes.

---

## Fase 0 · Bajar el proyecto

1. En la página del proyecto en GitHub, botón verde **Code → Download ZIP**.
2. Descomprímelo donde quieras (por ejemplo en `Documentos/streamclips-kit`). **Esa carpeta es tu proyecto**: ahí va a quedar todo.

> Si sabes usar git: `git clone https://github.com/CamiloRincon96/streamclips-kit.git`

## Fase 1 · Instalar (una vez)

| | Mac | Windows |
|---|---|---|
| Qué abres | doble clic en **`Instalar (Mac).command`** | doble clic en **`Instalar (Windows).bat`** |
| Si no abre | clic derecho → **Abrir** → Abrir (macOS avisa porque lo bajaste de internet) | «Windows protegió tu PC» → **Más información → Ejecutar de todas formas** |
| Qué instala | Homebrew (si no está, te dice cómo), ffmpeg, Python | ffmpeg y Python con winget |

Se abre una **ventana de terminal** con texto que va pasando. Tarda de 3 a 10 minutos. No tienes que escribir nada (en Mac te puede pedir la contraseña del computador para Homebrew).

Al final dice **«Listo»** y abre el panel en tu navegador. Sigue en la Fase 2.

> **Windows:** si al final dice que no encuentra Python o ffmpeg, cierra la ventana y vuelve a hacer doble clic en el instalador: Windows necesita una ventana nueva para verlos.

## Fase 2 · El asistente del panel

El panel abre en la pestaña **Configurar**, con los pasos a la izquierda. Cada paso dice **qué hace**, **qué tienes que hacer** y, en el cuadro verde, **dónde queda** lo que produce. Los que dicen *opcional* los puedes saltar y volver cuando quieras.

| Paso | Qué haces | Dónde queda |
|---|---|---|
| 1 · Herramientas | nada si todo está en ✅ | dentro de la carpeta `.venv` del proyecto |
| 2 · Dónde quedan tus clips | Guardar (o cambias el nombre de la carpeta) | `<proyecto>/clips/` |
| 3 · Idioma y plataforma | eliges idioma, red principal y qué tan fino oye | `<proyecto>/config.toml` |
| 4 · Quién califica | Claude Code, una clave de Anthropic o «a mano» | la clave en `<proyecto>/.env` |
| 5 · Tu primer clip | pegas un enlace y tocas «Hacer mis primeros clips» | `<proyecto>/clips/<directo>/clips/m01/clip.mp4` |
| 6 · TikTok | creas tu app, pegas 2 claves, «Conectar» | claves en `.env`, permiso en `.secretos/` |
| 7 · YouTube | creas tu proyecto de Google, eliges el JSON, «Conectar» | `.secretos/` |
| 8 · Instagram y Facebook | creas tu app de Meta, pegas App ID, clave y token, eliges la página | claves en `.env`, permiso en `.secretos/meta.json` |
| 9 · En automático | pegas los enlaces de tus streamers y «Encender» | registro en `.streamclips/registros/vigilar.log` |
| 10 · Dónde queda todo | lo lees y lo guardas | — |

Los enlaces de cada paso llevan directo a la página donde hay que tocar. Si quieres más detalle de una red: [06 · TikTok](06-tiktok.md), [07 · YouTube](07-youtube.md), [08 · Instagram y Facebook](08-otras-redes.md).

## Fase 3 · El día a día

**Abrir:** doble clic en **`Abrir streamclips.command`** (Mac) o **`Abrir streamclips.bat`** (Windows).

Pasan dos cosas:

1. **Se abre una ventana negra (la terminal).** Arriba dice *streamclips · NO CIERRES ESTA VENTANA*. Es el motor: **déjala abierta**, puedes minimizarla. Si la cierras, se apagan el panel, los clips que se estén haciendo y la vigilancia.
2. **Se abre el panel** en tu navegador: `http://127.0.0.1:8765`. Si cerraste la pestaña, escribe esa dirección otra vez (el motor sigue mientras la ventana esté abierta).

En el panel:

| Pestaña | Para qué |
|---|---|
| **Hacer clips** | pegas un enlace (directo, VOD o archivo) y tocas Empezar; ves el progreso en vivo |
| **Clips** | ves cada clip con su nota, y lo subes a TikTok, YouTube, Facebook o Instagram con un botón |
| **Calibración** | después de unos días, «Actualizar métricas» en Clips y aquí ves si tus pesos aciertan |
| **Configurar** | vuelves al asistente para conectar otra red o cambiar algo |

**Apagar:** cierra la ventana negra (o Ctrl+C dentro de ella).

## El mapa de tu carpeta

```
streamclips-kit/                 ← tu proyecto
├─ Abrir streamclips.command/.bat   ← doble clic para abrir
├─ config.toml                   ← tus preferencias (las escribe el asistente)
├─ .env                          ← tus claves. NO LO COMPARTAS
├─ .secretos/                    ← los permisos de tus redes. NO LO COMPARTAS
├─ .streamclips/registros/       ← qué pasó (si algo falla, mira aquí)
└─ clips/
   └─ 2026-01-15-nombre-del-directo/
      ├─ video.mp4               ← lo que se bajó o grabó
      └─ clips/m01/clip.mp4      ← el clip listo
```

`.env`, `.secretos/` y `config.toml` nunca se suben a GitHub (están en `.gitignore`). Si vas a compartir tu carpeta con alguien, bórralos de la copia.

## Si algo falla

| Pasa esto | Haz esto |
|---|---|
| El panel no abre / «no se puede acceder» | la ventana negra está cerrada: doble clic en «Abrir streamclips» |
| «El panel ya estaba abierto» | hay otra ventana negra abierta; usa esa o ciérrala |
| Un paso dice ❌ ffmpeg | vuelve a correr el instalador; en Windows, después de cerrar todas las ventanas |
| TikTok: «redirect_uri mismatch» | el Redirect URI de tu app no es idéntico al del asistente (cópialo con el botón) |
| YouTube: «Google no ha verificado esta app» | normal: es tu app. «Configuración avanzada» → «Ir a …» |
| Meta: «ese token no ve ninguna página» | al generar el token no marcaste tu página; vuelve a generarlo y márcala |
| Meta: «tu página no tiene un Instagram profesional unido» | cambia Instagram a profesional y únelo a la página; luego «Buscar mis páginas» otra vez |
| Cualquier otra cosa | abre `.streamclips/registros/` y mira el último `.log` |
