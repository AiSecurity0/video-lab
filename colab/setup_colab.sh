#!/usr/bin/env bash
# video-lab — prepara TUDO dentro do Google Colab (ou Linux com pip + ffmpeg):
#   venv-motion  (motion-vox, motion-arquivo, motion-neon, explicador-vox + edge-tts)
#   venv-corte   (corte-viral, decupagem-inteligente + faster-whisper)
#   venv-colagem (colagem-camadas, colagem-historia, explicador-vox)
# + biblioteca da motion-vox em $EDITLABS_DATA/motion-vox/biblioteca
# Uso:  bash /content/video-lab/colab/setup_colab.sh
set -euo pipefail

ROOT="${VIDEO_LAB_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
export EDITLABS_DATA="${EDITLABS_DATA:-/content/editlabs-data}"
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
echo "== video-lab setup =="
echo "pacote: $ROOT"
echo "dados : $EDITLABS_DATA"

# 1) ffmpeg/ffprobe (Colab já tem; instala se faltar e houver apt)
if ! command -v ffmpeg >/dev/null 2>&1 || ! command -v ffprobe >/dev/null 2>&1; then
  echo "-- ffmpeg ausente: instalando via apt-get"
  apt-get update -qq && apt-get install -y -qq ffmpeg
fi
command -v ffmpeg >/dev/null 2>&1 || { echo "ERRO: ffmpeg não encontrado"; exit 1; }

# 2) Python base e virtualenv (no Colab o python3.12 não tem ensurepip -> usamos virtualenv)
PY_SYS="${PYTHON_BIN:-python3}"
command -v "$PY_SYS" >/dev/null 2>&1 || PY_SYS=python
"$PY_SYS" -m pip install -q virtualenv >/dev/null 2>&1 \
  || "$PY_SYS" -m pip install -q --break-system-packages virtualenv >/dev/null 2>&1 \
  || { echo "ERRO: não consegui instalar virtualenv"; exit 1; }

PY_BASE=""
for c in python3.12 python3.11 python3.10 python3 "$PY_SYS"; do
  if command -v "$c" >/dev/null 2>&1; then
    if "$c" -c 'import sys; sys.exit(0 if (3,9) <= sys.version_info[:2] <= (3,12) else 1)' >/dev/null 2>&1; then
      PY_BASE="$(command -v "$c")"; break
    fi
  fi
done
[ -n "$PY_BASE" ] || PY_BASE="$(command -v "$PY_SYS")"
echo "-- Python base: $PY_BASE ($("$PY_BASE" -V 2>&1))"

criar_venv() {
  local d="$1"
  if [ -x "$d/bin/python" ] && "$d/bin/python" -m pip --version >/dev/null 2>&1; then
    echo "-- venv já existe: $d"
    return 0
  fi
  rm -rf "$d"
  mkdir -p "$(dirname "$d")"
  "$PY_SYS" -m virtualenv -q -p "$PY_BASE" "$d"
}

instalar() {
  local d="$1"; shift
  "$d/bin/python" -m pip install -q --upgrade pip >/dev/null 2>&1 || true
  local req
  for req in "$@"; do
    echo "-- pip install -r ${req#$ROOT/}"
    "$d/bin/python" -m pip install -q -r "$req"
  done
  "$d/bin/python" -m pip install -q edge-tts
}

mkdir -p "$EDITLABS_DATA"

echo "[1/3] venv-motion"
criar_venv "$EDITLABS_DATA/venv-motion"
instalar "$EDITLABS_DATA/venv-motion" \
  "$ROOT/skills/motion-vox/requirements.txt" \
  "$ROOT/skills/motion-arquivo/requirements.txt"

echo "[2/3] venv-corte"
criar_venv "$EDITLABS_DATA/venv-corte"
instalar "$EDITLABS_DATA/venv-corte" \
  "$ROOT/skills/corte-viral/requirements.txt" \
  "$ROOT/skills/decupagem-inteligente/requirements.txt"
"$EDITLABS_DATA/venv-corte/bin/python" -m pip install -q faster-whisper

echo "[3/3] venv-colagem"
criar_venv "$EDITLABS_DATA/venv-colagem"
instalar "$EDITLABS_DATA/venv-colagem" "$ROOT/motor/colagem/requirements.txt"

# biblioteca persistente da motion-vox (assets que o kit copia para $MOTION_VOX)
mkdir -p "$EDITLABS_DATA/motion-vox"
if [ ! -d "$EDITLABS_DATA/motion-vox/biblioteca" ]; then
  cp -R "$ROOT/skills/motion-vox/biblioteca" "$EDITLABS_DATA/motion-vox/biblioteca"
fi

# utilitários opcionais (não falham o setup)
"$PY_SYS" -m pip install -q yt-dlp >/dev/null 2>&1 || true

# ambiente para os próximos shells/células
# (preserva os exports do Greg se o setup_greg_colab.sh já tiver rodado antes)
GREG_SAVED="$(grep -E '^export (GREG_ROOT|GREG_PYTHON|CHROME_PATH)=|^# greg-tools|^export PATH=.*greg-tools' "$ROOT/.colab_env.sh" 2>/dev/null || true)"
cat > "$ROOT/.colab_env.sh" <<EOF
export VIDEO_LAB_ROOT="$ROOT"
export CLAUDE_PLUGIN_ROOT="$ROOT"
export EDITLABS_DATA="$EDITLABS_DATA"
export PYTHONUTF8=1
export PATH="$ROOT/bin:\$HOME/.deno/bin:\$PATH"
EOF
if [ -n "$GREG_SAVED" ]; then
  printf '%s\n' "$GREG_SAVED" >> "$ROOT/.colab_env.sh"
fi

echo "OK — ambientes prontos em $EDITLABS_DATA"
echo "Para usar nesta sessão:  source $ROOT/.colab_env.sh"
echo "Para os 6 estilos greg-*, rode também: bash $ROOT/colab/setup_greg_colab.sh"
