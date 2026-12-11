#!/bin/bash
# Doble clic para instalar streamclips en Mac. Al terminar se abre el panel con el asistente.
cd "$(dirname "$0")" || exit 1
bash scripts/instalar.sh
echo
read -n 1 -s -r -p "Pulsa una tecla para cerrar esta ventana…"
