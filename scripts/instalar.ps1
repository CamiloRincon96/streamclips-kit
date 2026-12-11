# Instala streamclips-kit en Windows. Uso (PowerShell): powershell -ExecutionPolicy Bypass -File scripts\instalar.ps1
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
  winget install --id Gyan.FFmpeg -e --accept-source-agreements --accept-package-agreements
  Write-Host "ffmpeg instalado: cierra y vuelve a abrir PowerShell si no lo encuentra."
}
$ok = $false
if (Get-Command py -ErrorAction SilentlyContinue) {
  py -3 -c "import sys; sys.exit(sys.version_info < (3, 11))"
  $ok = ($LASTEXITCODE -eq 0)
}
if (-not $ok) {
  winget install --id Python.Python.3.12 -e --accept-source-agreements --accept-package-agreements
  Write-Host "Python instalado: si el siguiente paso falla, cierra y vuelve a abrir PowerShell y corre otra vez este script."
}
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip | Out-Null
.\.venv\Scripts\python.exe -m pip install -e ".[todo]"
.\.venv\Scripts\streamclips.exe iniciar
Write-Host ""
Write-Host "================================================================"
Write-Host "  Listo. Ahora se abre el panel en tu navegador con el asistente."
Write-Host "  La proxima vez: doble clic en 'Abrir streamclips.bat'."
Write-Host "================================================================"
.\.venv\Scripts\streamclips.exe panel
