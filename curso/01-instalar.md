# 01 · Instalar

Necesitas **Python 3.11 o más nuevo** y **ffmpeg**. El script de instalación los pone si faltan y deja todo en una carpeta `.venv` dentro del proyecto (no toca el resto de tu computador).

> **Requisitos** (Windows 10 1809+ u 11 de 64 bits, 5 GB, un permiso de administrador para Visual C++, fuera de OneDrive): ver [la guía](GUIA-PASO-A-PASO.md#antes-de-empezar-qué-necesita-tu-computador).
>
> **Lo más fácil:** doble clic en `Instalar (Mac).command` o `Instalar (Windows).bat`. Al terminar se abre el panel con el asistente. Detalle en la [guía paso a paso](GUIA-PASO-A-PASO.md). Abajo, lo mismo con la terminal.

## Mac

1. Instala Homebrew si no lo tienes: <https://brew.sh>
2. Baja el proyecto (botón verde «Code» → «Download ZIP», o `git clone`).
3. En la Terminal, dentro de la carpeta:
   ```bash
   bash scripts/instalar.sh
   source .venv/bin/activate
   streamclips doctor
   ```

## Windows

1. Baja el proyecto y descomprímelo.
2. Abre **PowerShell** en esa carpeta (Shift + clic derecho → «Abrir PowerShell aquí»).
3. ```powershell
   powershell -ExecutionPolicy Bypass -File scripts\instalar.ps1
   .\.venv\Scripts\Activate.ps1
   streamclips doctor
   ```
   Si después de instalar ffmpeg dice que no lo encuentra, cierra y vuelve a abrir PowerShell.

## ¿Quién califica los momentos?

`streamclips doctor` te dice qué hay. Tienes tres caminos (se elige en `config.toml → [ia] proveedor`):

| Proveedor | Qué necesitas | Costo |
|---|---|---|
| `claude-cli` (por defecto) | [Claude Code](https://docs.claude.com/en/docs/claude-code) instalado y con tu sesión iniciada | tu suscripción |
| `anthropic` | `ANTHROPIC_API_KEY` en `.env` | lo que gastes en la API |
| `manual` | nada | gratis: pegas el pedido en el chat que quieras |

Con `manual`, el comando te deja `pedido-ia.txt` en la carpeta del directo; lo pegas en tu chat, guardas la respuesta como `respuesta-ia.json` en la misma carpeta y vuelves a correr el comando.

## Tus archivos

`streamclips iniciar` (lo corre el instalador) crea en la carpeta:
- `config.toml`: tus preferencias (idioma, plataforma, pesos, diseño).
- `.env`: tus claves. **Nunca lo compartas ni lo subas a git.**
- `.secretos/`: los permisos de YouTube y TikTok. Tampoco se comparte.
