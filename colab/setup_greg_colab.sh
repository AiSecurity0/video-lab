#!/usr/bin/env bash
# video-lab — prepara o motor Greg Video Lab (estilos greg-*) dentro do Google Colab (ou Linux).
# Uso:  bash /content/video-lab/colab/setup_greg_colab.sh
# O que faz (1x por sessão do Colab, porque /content é efêmero):
#   1) Node.js 22.14 (se faltar) em /content/greg-tools/node
#   2) Chrome/Chromium (se faltar) via Chrome for Testing em /content/greg-tools/chrome
#   3) npm ci em greg-video-lab/ (three, puppeteer-core, fontes) ~80 MB
#   4) .venv Python + Kokoro ONNX offline + modelos (~354 MB)
#   5) exports em video-lab/.colab_env.sh (GREG_ROOT, GREG_PYTHON, CHROME_PATH)
set -euo pipefail

ROOT="${VIDEO_LAB_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
GREG="$ROOT/greg-video-lab"
TOOLS="${GREG_TOOLS:-/content/greg-tools}"
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8

echo "== Greg Video Lab · setup =="
echo "pacote: $ROOT"
echo "motor : $GREG"
[ -f "$GREG/package.json" ] || { echo "ERRO: $GREG/package.json não encontrado"; exit 1; }

# 1) ffmpeg/ffprobe
if ! command -v ffmpeg >/dev/null 2>&1 || ! command -v ffprobe >/dev/null 2>&1; then
  echo "-- ffmpeg ausente: instalando via apt-get"
  apt-get update -qq && apt-get install -y -qq ffmpeg
fi
command -v ffmpeg >/dev/null 2>&1 || { echo "ERRO: ffmpeg não encontrado"; exit 1; }

# 2) Node >= 22.14
NODE_V=22.14.0
need_node=0
if command -v node >/dev/null 2>&1; then
  cur="$(node -v | sed 's/^v//')"
  major="${cur%%.*}"; rest="${cur#*.}"; minor="${rest%%.*}"
  if [ "${major:-0}" -lt 22 ] || { [ "${major:-0}" -eq 22 ] && [ "${minor:-0}" -lt 14 ]; }; then need_node=1; fi
else need_node=1; fi
NODE_BIN_DIR=""
if [ "$need_node" = 1 ]; then
  echo "-- instalando Node v$NODE_V em $TOOLS/node"
  mkdir -p "$TOOLS/node"
  if [ ! -x "$TOOLS/node/node-v$NODE_V-linux-x64/bin/node" ]; then
    curl -fsSL "https://nodejs.org/dist/v$NODE_V/node-v$NODE_V-linux-x64.tar.xz" -o "$TOOLS/node/node.tar.xz"
    curl -fsSL "https://nodejs.org/dist/v$NODE_V/SHASUMS256.txt" -o "$TOOLS/node/SHASUMS256.txt"
    (cd "$TOOLS/node" && grep "node-v$NODE_V-linux-x64.tar.xz" SHASUMS256.txt | sha256sum -c -)
    tar -xJf "$TOOLS/node/node.tar.xz" -C "$TOOLS/node"
    rm -f "$TOOLS/node/node.tar.xz"
  fi
  NODE_BIN_DIR="$TOOLS/node/node-v$NODE_V-linux-x64/bin"
  export PATH="$NODE_BIN_DIR:$PATH"
  for b in node npm npx; do
    if [ -w /usr/local/bin ]; then ln -sf "$NODE_BIN_DIR/$b" "/usr/local/bin/$b" 2>/dev/null || true; fi
  done
fi
echo "-- node $(node -v) em $(command -v node) | npm $(npm -v)"

# 3) Chrome/Chromium
CHROME_PATH="${CHROME_PATH:-}"
if [ -z "$CHROME_PATH" ] || [ ! -x "$CHROME_PATH" ]; then
  CHROME_PATH=""
  for c in /usr/bin/google-chrome /usr/bin/google-chrome-stable /usr/bin/chromium /usr/bin/chromium-browser; do
    if [ -x "$c" ]; then CHROME_PATH="$c"; break; fi
  done
fi
if [ -z "$CHROME_PATH" ]; then
  echo "-- Chrome ausente: baixando Chrome for Testing em $TOOLS/chrome"
  mkdir -p "$TOOLS/chrome"
  if ! npx --yes @puppeteer/browsers install chrome@stable --path "$TOOLS/chrome" > "$TOOLS/chrome-install.log" 2>&1; then
    echo "ERRO: falhou baixar o Chrome. Log:"; tail -20 "$TOOLS/chrome-install.log" || true; exit 1
  fi
  CHROME_PATH="$(find "$TOOLS/chrome" -type f \( -name chrome -o -name chrome-headless-shell \) 2>/dev/null | head -1 || true)"
  if command -v apt-get >/dev/null 2>&1; then
    apt-get update -qq >/dev/null 2>&1 || true
    # Ubuntu 24.04+ (Colab) usa sufixo t64 em algumas libs; 22.04/Debian usam o nome antigo.
    CHROME_LIBS_T64="libnss3 libatk1.0-0t64 libatk-bridge2.0-0t64 libcups2t64 libdrm2 libxkbcommon0 \
      libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libasound2t64 libpango-1.0-0 libcairo2 \
      libatspi2.0-0t64 libxshmfence1 fonts-liberation"
    CHROME_LIBS_LEGACY="libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 \
      libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libasound2 libpango-1.0-0 libcairo2 \
      libatspi2.0-0 libxshmfence1 fonts-liberation"
    if ! apt-get install -y -qq $CHROME_LIBS_T64 >/dev/null 2>&1; then
      apt-get install -y -qq $CHROME_LIBS_LEGACY >/dev/null 2>&1 || true
    fi
    if ldd "$CHROME_PATH" 2>/dev/null | grep -q "not found"; then
      echo "AVISO: ainda faltam libs para o Chrome:"; ldd "$CHROME_PATH" | grep "not found" || true
    fi
  fi
fi
[ -n "$CHROME_PATH" ] && [ -x "$CHROME_PATH" ] || { echo "ERRO: Chrome não encontrado"; exit 1; }
export CHROME_PATH
echo "-- Chrome: $CHROME_PATH"

# 4) dependências JS
cd "$GREG"
if [ ! -d node_modules/three ] || [ ! -d node_modules/puppeteer-core ]; then
  echo "-- npm ci (three, puppeteer-core, fontes) ~80 MB"
  npm ci --ignore-scripts --no-audit --no-fund
else
  echo "-- node_modules já instalado"
fi

# 5) .venv (Python 3.11–3.14) + Kokoro offline
PY_SYS="${PYTHON_BIN:-python3}"
command -v "$PY_SYS" >/dev/null 2>&1 || PY_SYS=python
if [ ! -x .venv/bin/python ] || ! .venv/bin/python -m pip --version >/dev/null 2>&1; then
  echo "-- criando .venv (Python + pip)"
  rm -rf .venv
  PY_BASE=""
  for c in python3.12 python3.11 python3.13 python3.10 python3; do
    if command -v "$c" >/dev/null 2>&1; then
      if "$c" -c 'import sys; sys.exit(0 if (3,11) <= sys.version_info[:2] <= (3,14) else 1)' >/dev/null 2>&1; then
        PY_BASE="$(command -v "$c")"; break
      fi
    fi
  done
  [ -n "$PY_BASE" ] || { echo "ERRO: precisa de Python 3.11–3.14 para o áudio do Greg"; exit 1; }
  if command -v virtualenv >/dev/null 2>&1; then
    virtualenv -q -p "$PY_BASE" .venv
  else
    "$PY_SYS" -m pip install -q virtualenv >/dev/null 2>&1 \
      || "$PY_SYS" -m pip install -q --break-system-packages virtualenv >/dev/null 2>&1 \
      || "$PY_SYS" -m pip install -q --user virtualenv >/dev/null 2>&1 \
      || { echo "ERRO: não consegui instalar virtualenv"; exit 1; }
    if command -v virtualenv >/dev/null 2>&1; then
      virtualenv -q -p "$PY_BASE" .venv
    else
      "$PY_SYS" -m virtualenv -q -p "$PY_BASE" .venv
    fi
  fi
fi
.venv/bin/python -V
.venv/bin/python -m pip --version >/dev/null 2>&1 || {
  echo "ERRO: .venv sem pip. Rode: python3 -m pip install -q virtualenv && python3 -m virtualenv -p python3.12 $GREG/.venv && bash $ROOT/colab/setup_greg_colab.sh"; exit 1; }
echo "-- instalando áudio (numpy/scipy/kokoro-onnx) + modelos Kokoro (~354 MB)"
npm run --silent sound -- setup --voice

# 6) exports para a sessão
ENVFILE="$ROOT/.colab_env.sh"
touch "$ENVFILE"
sed -i '/^export GREG_ROOT=/d;/^export GREG_PYTHON=/d;/^export CHROME_PATH=/d;/^# greg-tools/d;/^export PATH=.*greg-tools/d' "$ENVFILE" 2>/dev/null || true
{
  echo "export GREG_ROOT=\"$GREG\""
  echo "export GREG_PYTHON=\"$GREG/.venv/bin/python\""
  echo "export CHROME_PATH=\"$CHROME_PATH\""
  if [ -n "$NODE_BIN_DIR" ]; then
    echo "# greg-tools (node)"
    echo "export PATH=\"$NODE_BIN_DIR:\$PATH\""
  fi
} >> "$ENVFILE"

# 7) conferência
echo "-- conferindo"
npm run --silent lab -- doctor
npm run --silent sound -- doctor --offline

echo
echo "OK — Greg Video Lab pronto."
echo "Nesta sessão:  source $ROOT/.colab_env.sh"
echo "Lembrete: no Colab use --cpu nos renders (WebGL por software): npm run lab -- render NOME --width 1080 --cpu"
