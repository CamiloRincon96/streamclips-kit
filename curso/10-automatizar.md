# 10 · En automático

## Vigilar directos

```bash
streamclips vigilar https://www.tiktok.com/@uno/live https://www.twitch.tv/otro --cada 10 --minutos 30
```

Cada 10 minutos mira si alguno está en vivo. Si sí, graba 30 minutos y saca los clips. Con `--publicar tiktok` te los manda como borrador. Déjalo corriendo en una ventana; Ctrl+C lo para.

## Que arranque solo

### Mac (launchd)

Crea `~/Library/LaunchAgents/com.streamclips.vigilar.plist` (cambia las rutas):

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.streamclips.vigilar</string>
  <key>WorkingDirectory</key><string>/Users/TU_USUARIO/streamclips-kit</string>
  <key>ProgramArguments</key><array>
    <string>/Users/TU_USUARIO/streamclips-kit/.venv/bin/streamclips</string>
    <string>vigilar</string><string>https://www.tiktok.com/@usuario/live</string>
  </array>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>StandardOutPath</key><string>/tmp/streamclips.log</string>
  <key>StandardErrorPath</key><string>/tmp/streamclips.log</string>
</dict></plist>
```

`launchctl load ~/Library/LaunchAgents/com.streamclips.vigilar.plist`. Si macOS pide permiso para el disco, dáselo a Python y a ffmpeg en «Privacidad y seguridad».

### Windows (Programador de tareas)

En PowerShell (cambia la ruta):

```powershell
$accion = New-ScheduledTaskAction -Execute "C:\ruta\streamclips-kit\.venv\Scripts\streamclips.exe" `
  -Argument "vigilar https://www.tiktok.com/@usuario/live" -WorkingDirectory "C:\ruta\streamclips-kit"
$inicio = New-ScheduledTaskTrigger -AtLogOn
Register-ScheduledTask -TaskName "streamclips-vigilar" -Action $accion -Trigger $inicio
```

## Las métricas cada día

Igual que arriba, con `streamclips metricas` una vez al día (Mac: `StartCalendarInterval`; Windows: `New-ScheduledTaskTrigger -Daily -At 9am`).

## Consejos

- Que el computador no se duerma mientras vigila (Mac: Ajustes → Batería; Windows: Energía).
- El disco se llena: borra `fuente.mp4` y `audio.wav` de los directos viejos (los clips quedan).
- Revisa los primeros clips a mano antes de dejar `--publicar` encendido.
