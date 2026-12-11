@echo off
REM Doble clic para instalar streamclips en Windows. Al terminar se abre el panel con el asistente.
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "scripts\instalar.ps1"
echo.
pause
