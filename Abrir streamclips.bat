@echo off
REM Doble clic para abrir streamclips en Windows. ESTA VENTANA TIENE QUE QUEDAR ABIERTA mientras lo uses.
cd /d "%~dp0"
title streamclips - NO CIERRES ESTA VENTANA
if not exist ".venv\Scripts\streamclips.exe" (
  echo Todavia no esta instalado. Haz doble clic en "Instalar (Windows).bat" primero.
  pause
  exit /b 1
)
".venv\Scripts\streamclips.exe" panel
echo.
echo streamclips se apago.
pause
