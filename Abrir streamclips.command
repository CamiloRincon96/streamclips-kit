#!/bin/bash
# Doble clic para abrir streamclips en Mac. ESTA VENTANA TIENE QUE QUEDAR ABIERTA mientras lo uses.
cd "$(dirname "$0")" || exit 1
printf '\033]0;streamclips · NO CIERRES ESTA VENTANA\007'
if [ ! -x .venv/bin/streamclips ]; then
  echo "Todavía no está instalado. Haz doble clic en «Instalar (Mac).command» primero."
  read -n 1 -s -r -p "Pulsa una tecla para cerrar…"; exit 1
fi
.venv/bin/streamclips panel
echo
read -n 1 -s -r -p "streamclips se apagó. Pulsa una tecla para cerrar esta ventana…"
