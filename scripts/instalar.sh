#!/usr/bin/env bash
# Instala streamclips-kit en Mac (o Linux). Uso: bash scripts/instalar.sh
set -e
cd "$(dirname "$0")/.."
if [ "$(uname)" = "Darwin" ]; then
  if ! command -v brew >/dev/null; then
    echo "Falta Homebrew: https://brew.sh (pega el comando de esa página y vuelve a correr este script)"; exit 1
  fi
  command -v ffmpeg >/dev/null || brew install ffmpeg
  PY=""
  for p in python3.13 python3.12 python3.11 python3; do
    if command -v $p >/dev/null && $p -c 'import sys; sys.exit(sys.version_info < (3, 11))'; then PY=$(command -v $p); break; fi
  done
  if [ -z "$PY" ]; then brew install python@3.12; PY=$(brew --prefix)/bin/python3.12; fi
else
  command -v ffmpeg >/dev/null || sudo apt-get install -y ffmpeg
  PY=python3
  $PY -c 'import sys; sys.exit(sys.version_info < (3, 11))' || { echo "Hace falta Python 3.11 o más nuevo"; exit 1; }
fi
"$PY" -m venv .venv
.venv/bin/python -m pip install --upgrade pip >/dev/null
.venv/bin/python -m pip install -e ".[todo]"
.venv/bin/streamclips iniciar
chmod +x "Abrir streamclips.command" 2>/dev/null || true
echo
echo "================================================================"
echo "  Listo. Ahora se abre el panel en tu navegador con el asistente."
echo "  La próxima vez: doble clic en «Abrir streamclips.command»."
echo "================================================================"
.venv/bin/streamclips panel
