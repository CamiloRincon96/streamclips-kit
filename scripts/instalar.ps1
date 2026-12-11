# Instala streamclips-kit en Windows 10 (1809 o mas nuevo) u 11, 64 bits.
# Lo normal: doble clic en "Instalar (Windows).bat". A mano (PowerShell):
#   powershell -ExecutionPolicy Bypass -File scripts\instalar.ps1            (al final abre el panel)
#   powershell -ExecutionPolicy Bypass -File scripts\instalar.ps1 -SinPanel  (solo instala)
#
# Que necesita y por que (todo se instala solo; Windows puede pedir permiso de administrador UNA vez):
#   - winget ("Instalador de aplicacion", viene con Windows 10/11 actualizado): para instalar lo demas.
#   - ffmpeg: cortar y montar el video.                         (winget: Gyan.FFmpeg, sin administrador)
#   - Python 3.11-3.13 de 64 bits (Intel/AMD): el programa.     (winget: Python.Python.3.12, sin administrador)
#   - Visual C++ Redistributable x64: lo usa Whisper para oir.  (winget: Microsoft.VCRedist.2015+.x64, PIDE ADMINISTRADOR)
#   - 5 GB libres y una carpeta fuera de OneDrive, con ruta corta (p. ej. C:\streamclips).
# Este archivo va sin tildes a proposito: Windows PowerShell 5 lee mal los acentos si el archivo no tiene BOM.
param([switch]$SinPanel)
$ErrorActionPreference = "Continue"   # con "Stop", PowerShell 5 corta al primer aviso de un programa externo
$raiz = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $raiz

function Paso($t) { Write-Host ""; Write-Host "==> $t" -ForegroundColor Cyan }
function Bien($t) { Write-Host "    OK  $t" -ForegroundColor Green }
function Aviso($t) { Write-Host "    !!  $t" -ForegroundColor Yellow }
function Falla($t) {
  Write-Host ""; Write-Host "XX  $t" -ForegroundColor Red
  Write-Host "    Arreglalo y vuelve a hacer doble clic en 'Instalar (Windows).bat'. Lo ya instalado no se repite."
  exit 1
}
function Recargar-Path {
  # lo que winget acaba de instalar no aparece en esta ventana hasta releer el PATH
  $env:Path = $env:Path + ";" + [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" +
              [Environment]::GetEnvironmentVariable("Path", "User") + ";" +
              (Join-Path $env:LOCALAPPDATA "Microsoft\WinGet\Links")
}
$hayWinget = [bool](Get-Command winget -ErrorAction SilentlyContinue)
function Con-Winget($id, $nombre, [string[]]$extra = @()) {
  if (-not $hayWinget) {
    Falla "Falta $nombre y este Windows no tiene winget. Instala 'Instalador de aplicacion' (App Installer) desde Microsoft Store: https://apps.microsoft.com/detail/9NBLGGH4NNS1"
  }
  Write-Host "    Instalando $nombre (puede tardar unos minutos)..."
  winget install --id $id -e --silent --accept-source-agreements --accept-package-agreements @extra
  Recargar-Path
}

# ---------------------------------------------------------------- 1. el computador
Paso "1/6  Revisando tu Windows"
$v = [Environment]::OSVersion.Version
if ($v.Major -lt 10 -or ($v.Major -eq 10 -and $v.Build -lt 17763)) { Falla "Hace falta Windows 10 version 1809 o mas nuevo (o Windows 11)." }
if (-not [Environment]::Is64BitOperatingSystem) { Falla "Hace falta Windows de 64 bits." }
Bien "Windows $($v.Major) build $($v.Build), 64 bits"
if ($env:PROCESSOR_ARCHITECTURE -eq "ARM64" -or $env:PROCESSOR_ARCHITEW6432 -eq "ARM64") {
  Aviso "Procesador ARM (Surface, Snapdragon): se instala Python x64, que corre emulado. Funciona, pero Whisper va mas lento."
}
if ($raiz -match "OneDrive") {
  Aviso "La carpeta esta dentro de OneDrive ($raiz). OneDrive bloquea archivos mientras sincroniza y puede romper el montaje."
  Aviso "Recomendado: cierra esto, mueve la carpeta a C:\streamclips y vuelve a instalar."
}
if ($raiz.Length -gt 90) { Aviso "La ruta es larga ($($raiz.Length) letras). Windows limita las rutas a 260: mejor C:\streamclips." }
$libre = [math]::Round((Get-PSDrive -Name $raiz.Substring(0, 1)).Free / 1GB, 1)
if ($libre -lt 5) { Falla "Hay $libre GB libres en el disco. Hacen falta al menos 5 GB (programas + modelo de Whisper + videos)." }
Bien "$libre GB libres"
# los archivos bajados en un ZIP traen la marca de internet; se quita para que Windows no los bloquee
Get-ChildItem -Path $raiz -Recurse -File -ErrorAction SilentlyContinue |
  Where-Object { $_.FullName -notmatch "\\\.venv\\" } | Unblock-File -ErrorAction SilentlyContinue

# ---------------------------------------------------------------- 2. ffmpeg
Paso "2/6  ffmpeg (cortar y montar el video)"
Recargar-Path
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) { Con-Winget "Gyan.FFmpeg" "ffmpeg" }
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
  Falla "ffmpeg quedo instalado pero esta ventana no lo ve. Cierra TODAS las ventanas de terminal y vuelve a hacer doble clic en el instalador."
}
Bien "ffmpeg: $((Get-Command ffmpeg).Source)"

# ---------------------------------------------------------------- 3. Visual C++
Paso "3/6  Visual C++ Redistributable (lo necesita Whisper)"
$dlls = @("msvcp140.dll", "vcruntime140.dll", "vcruntime140_1.dll") | ForEach-Object { Join-Path $env:SystemRoot "System32\$_" }
if (($dlls | Where-Object { -not (Test-Path $_) }).Count -gt 0) {
  Aviso "Windows va a pedir permiso de administrador para instalarlo: acepta el cuadro (es de Microsoft)."
  Con-Winget "Microsoft.VCRedist.2015+.x64" "Visual C++ Redistributable"
}
if (($dlls | Where-Object { -not (Test-Path $_) }).Count -gt 0) {
  Falla "Falta Visual C++. Bajalo de Microsoft y doble clic: https://aka.ms/vs/17/release/vc_redist.x64.exe"
}
Bien "Visual C++ listo"

# ---------------------------------------------------------------- 4. Python
Paso "4/6  Python 3.11-3.13 de 64 bits"
function Buscar-Python {
  $c = @()
  if (Get-Command py -ErrorAction SilentlyContinue) {
    foreach ($ver in "3.12", "3.13", "3.11") {
      $p = & py "-$ver" -c "import sys; print(sys.executable)" 2>$null
      if ($LASTEXITCODE -eq 0 -and $p) { $c += "$p".Trim() }
    }
  }
  $c += Get-Command python, python3 -All -ErrorAction SilentlyContinue | ForEach-Object { $_.Source }
  foreach ($d in @("$env:LOCALAPPDATA\Programs\Python", "$env:ProgramFiles")) {
    foreach ($n in "Python312", "Python313", "Python311") { $c += Join-Path $d "$n\python.exe" }
  }
  foreach ($x in $c) {
    # nunca el "python" de Microsoft Store (WindowsApps): es un atajo que abre la tienda
    if (-not (Test-Path $x) -or $x -match "WindowsApps") { continue }
    & $x -c "import sys, platform; sys.exit(not ((3, 11) <= sys.version_info[:2] <= (3, 13) and platform.machine().upper() in ('AMD64', 'X86_64')))" 2>$null
    if ($LASTEXITCODE -eq 0) { return $x }
  }
  return $null
}
$py = Buscar-Python
if (-not $py) {
  Con-Winget "Python.Python.3.12" "Python 3.12" @("--architecture", "x64", "--scope", "user")
  $py = Buscar-Python
}
if (-not $py) { Falla "No encuentro Python 3.12 despues de instalarlo. Bajalo de https://www.python.org/downloads/windows/ (Windows installer 64-bit) y vuelve a correr esto." }
Bien "Python: $py"

# ---------------------------------------------------------------- 5. streamclips
Paso "5/6  streamclips y sus librerias (Whisper, yt-dlp...). La primera vez tarda 3-8 minutos"
$venvPy = Join-Path $raiz ".venv\Scripts\python.exe"
if (Test-Path $venvPy) {
  & $venvPy -c "import sys; sys.exit(sys.version_info < (3, 11))" 2>$null
  if ($LASTEXITCODE -ne 0) { Remove-Item -Recurse -Force (Join-Path $raiz ".venv") }
}
if (-not (Test-Path $venvPy)) {
  & $py -m venv .venv
  if ($LASTEXITCODE -ne 0) { Falla "No se pudo crear la carpeta .venv. Si el antivirus pregunto algo, permitelo." }
}
& $venvPy -m pip install --upgrade pip --quiet --disable-pip-version-check
& $venvPy -m pip install -e ".[todo]" --disable-pip-version-check
if ($LASTEXITCODE -ne 0) { Falla "pip no pudo instalar las librerias (mira el error de arriba). Revisa tu internet; si dice 'path too long', mueve la carpeta a C:\streamclips." }
& $venvPy -c "import ctranslate2, faster_whisper, av, PIL, yt_dlp" 2>$null
if ($LASTEXITCODE -ne 0) {
  & $venvPy -c "import ctranslate2, faster_whisper, av, PIL, yt_dlp"
  Falla "Las librerias se instalaron pero no cargan (normalmente es Visual C++: https://aka.ms/vs/17/release/vc_redist.x64.exe)."
}
Bien "Whisper, yt-dlp y Pillow cargan"

# ---------------------------------------------------------------- 6. listo
Paso "6/6  Revisando todo"
$env:PYTHONUTF8 = "1"
& (Join-Path $raiz ".venv\Scripts\streamclips.exe") iniciar
Write-Host ""
Write-Host "================================================================" -ForegroundColor Green
Write-Host "  Listo. La proxima vez: doble clic en 'Abrir streamclips.bat'." -ForegroundColor Green
Write-Host "  Al abrirlo queda una ventana negra: NO LA CIERRES mientras uses" -ForegroundColor Green
Write-Host "  streamclips (puedes minimizarla)." -ForegroundColor Green
Write-Host "================================================================" -ForegroundColor Green
if (-not $SinPanel) {
  Write-Host "  Abriendo el panel con el asistente..."
  & (Join-Path $raiz ".venv\Scripts\streamclips.exe") panel
}
