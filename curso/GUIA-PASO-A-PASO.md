# Guía paso a paso (sin comandos)

Esta guía es para quien no quiere tocar la terminal. Todo se hace con **doble clic** y desde el **panel**, que es una página en tu navegador que solo existe en tu computador.

Tiempo: 15 minutos para tener tu primer clip; 10-20 minutos más por cada red que conectes.

## Antes de empezar: qué necesita tu computador

| | Mac | Windows |
|---|---|---|
| Sistema | macOS 12 o más nuevo, Intel o Apple Silicon | **Windows 10 versión 1809 o más nuevo, u 11, de 64 bits** |
| Procesador | cualquiera | Intel o AMD. En ARM (Surface, Snapdragon) funciona emulado y más lento |
| Memoria | 8 GB (16 GB si usas el modelo «preciso» de Whisper) | igual |
| Disco | **5 GB libres** para instalar; cada hora de directo ocupa 1-3 GB más | igual |
| Internet | para instalar, bajar directos y publicar | igual |
| Permiso de administrador | la contraseña del Mac, solo si hay que instalar Homebrew | **una vez**, para «Visual C++ Redistributable» de Microsoft (lo necesita Whisper). Lo demás se instala sin administrador |
| Tarjeta gráfica | no hace falta | no hace falta. Si tienes NVIDIA sin CUDA instalado, streamclips sigue con el procesador solo |

**Lo que instala solo el instalador** (no tienes que bajar nada a mano):

| Qué | Para qué | Mac | Windows |
|---|---|---|---|
| ffmpeg | cortar y montar el video | Homebrew | winget (`Gyan.FFmpeg`) |
| Python 3.11-3.13 | el programa | Homebrew si no tienes | winget (`Python.Python.3.12`, 64 bits, solo para tu usuario) |
| Visual C++ Redistributable | que Whisper cargue | — | winget (`Microsoft.VCRedist.2015+.x64`), **pide administrador** |
| Whisper, yt-dlp, Pillow… | oír, bajar, dibujar | dentro de la carpeta `.venv` del proyecto | igual |

**En Windows, ojo con esto:**
- **winget** («Instalador de aplicación») viene con Windows 10/11 actualizado. Si el instalador dice que no está, instálalo gratis desde Microsoft Store: <https://apps.microsoft.com/detail/9NBLGGH4NNS1>.
- **No pongas la carpeta dentro de OneDrive** (Escritorio y Documentos suelen estarlo): OneDrive bloquea archivos mientras sincroniza. Mejor `C:\streamclips`.
- **Ruta corta:** Windows limita las rutas a 260 letras. `C:\streamclips` evita problemas.
- **SmartScreen** («Windows protegió tu PC») sale la primera vez porque el archivo viene de internet: «Más información» → «Ejecutar de todas formas». El instalador quita esa marca al resto de archivos.
- **Antivirus / «Acceso controlado a carpetas»:** si bloquea a Python o a ffmpeg, permítelos (son los que escriben los clips).
- **Firewall:** no hace falta abrir nada. El panel y las conexiones con TikTok y YouTube solo usan `127.0.0.1` (tu propio computador), así que Windows no pregunta.
- **Suspensión:** si dejas la vigilancia encendida, que el PC no se duerma (Configuración → Sistema → Inicio/apagado y suspensión → «Nunca» con el cargador).
- La primera vez que oye, Whisper baja su modelo (75 MB a 1,5 GB según la precisión). Si sale un aviso de «symlinks», es normal.

---

## Fase 0 · Bajar el proyecto

1. En la página del proyecto en GitHub, botón verde **Code → Download ZIP**.
2. Descomprímelo en una carpeta corta y fuera de OneDrive: en Windows `C:\streamclips`, en Mac `Documentos/streamclips`. **Esa carpeta es tu proyecto**: ahí va a quedar todo.

> Si sabes usar git: `git clone https://github.com/CamiloRincon96/streamclips-kit.git`

## Fase 1 · Instalar (una vez)

| | Mac | Windows |
|---|---|---|
| Qué abres | doble clic en **`Instalar (Mac).command`** | doble clic en **`Instalar (Windows).bat`** |
| Si no abre | clic derecho → **Abrir** → Abrir (macOS avisa porque lo bajaste de internet) | «Windows protegió tu PC» → **Más información → Ejecutar de todas formas** |
| Qué instala | Homebrew (si no está, te dice cómo), ffmpeg, Python | revisa tu Windows, y con winget ffmpeg, Visual C++ y Python |
| Qué te pide | la contraseña del Mac (solo para Homebrew) | aceptar **un** cuadro de administrador (Visual C++) |

Se abre una **ventana de terminal** con texto que va pasando. Tarda de 3 a 10 minutos. No tienes que escribir nada (en Mac te puede pedir la contraseña del computador para Homebrew).

Al final dice **«Listo»** y abre el panel en tu navegador. Sigue en la Fase 2.

> **Windows:** el instalador va en 6 pasos y en cada uno dice OK o qué falta y cómo arreglarlo. Si algo falla, lo arreglas y vuelves a hacer doble clic: lo ya instalado no se repite.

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
| ❌ faster-whisper en Windows | falta Visual C++: <https://aka.ms/vs/17/release/vc_redist.x64.exe> |
| «path too long» al instalar | mueve la carpeta a `C:\streamclips` y vuelve a instalar |
| Los clips se quedan a medias en Windows | ¿está en OneDrive o lo bloquea el antivirus? Ver «Antes de empezar» |
| TikTok: «redirect_uri mismatch» | el Redirect URI de tu app no es idéntico al del asistente (cópialo con el botón) |
| YouTube: «Google no ha verificado esta app» | normal: es tu app. «Configuración avanzada» → «Ir a …» |
| Meta: «ese token no ve ninguna página» | al generar el token no marcaste tu página; vuelve a generarlo y márcala |
| Meta: «tu página no tiene un Instagram profesional unido» | cambia Instagram a profesional y únelo a la página; luego «Buscar mis páginas» otra vez |
| Cualquier otra cosa | abre `.streamclips/registros/` y mira el último `.log` |
