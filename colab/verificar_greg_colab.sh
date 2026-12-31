#!/usr/bin/env bash
# video-lab — confere o motor Greg Video Lab (estilos greg-*) no Colab (ou Linux).
# Uso:  bash /content/video-lab/colab/verificar_greg_colab.sh
set -uo pipefail

ROOT="${VIDEO_LAB_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
GREG="$ROOT/greg-video-lab"
[ -f "$ROOT/.colab_env.sh" ] && . "$ROOT/.colab_env.sh"
export CHROME_PATH="${CHROME_PATH:-}"
export GREG_PYTHON="${GREG_PYTHON:-$GREG/.venv/bin/python}"

ok=0; falta=0
bom()  { printf "  ✓ %s\n" "$*"; ok=$((ok+1)); }
ruim() { printf "  ✗ %s\n" "$*"; falta=$((falta+1)); }

echo "== Greg Video Lab · verificação =="
echo "motor: $GREG"
echo
echo "1) Ferramentas"
ffmpeg -version >/dev/null 2>&1 && bom "ffmpeg ($(command -v ffmpeg))" || ruim "ffmpeg ausente"
ffprobe -version >/dev/null 2>&1 && bom "ffprobe" || ruim "ffprobe ausente"
if command -v node >/dev/null 2>&1; then
  v="$(node -v | sed 's/^v//')"; major="${v%%.*}"; rest="${v#*.}"; minor="${rest%%.*}"
  if [ "${major:-0}" -gt 22 ] || { [ "${major:-0}" -eq 22 ] && [ "${minor:-0}" -ge 14 ]; }; then
    bom "node v$v ($(command -v node))"
  else
    ruim "node v$v < 22.14 (rode setup_greg_colab.sh)"
  fi
  command -v npm >/dev/null 2>&1 && bom "npm $(npm -v)" || ruim "npm ausente"
else
  ruim "node ausente (rode: bash $ROOT/colab/setup_greg_colab.sh)"
fi
ch="${CHROME_PATH:-}"
for c in "$ch" /usr/bin/google-chrome /usr/bin/google-chrome-stable /usr/bin/chromium /usr/bin/chromium-browser; do
  [ -n "$c" ] && [ -x "$c" ] && { ch="$c"; break; }
done
if [ -n "$ch" ] && [ -x "$ch" ]; then bom "Chrome ($ch)"; else ruim "Chrome ausente (rode setup_greg_colab.sh)"; fi

echo
echo "2) Pacote Greg"
[ -f "$GREG/package.json" ] && bom "greg-video-lab/package.json" || ruim "greg-video-lab ausente"
[ -d "$GREG/node_modules/three" ] && [ -d "$GREG/node_modules/puppeteer-core" ] && bom "node_modules (three + puppeteer-core)" || ruim "node_modules ausente (npm ci)"
[ -d "$GREG/.opencode/skills/greg-video-lab" ] && bom "manual oficial (.opencode/skills/greg-video-lab)" || ruim "manual oficial ausente"
[ -f "$ROOT/skills/greg-relief-map/SKILL.md" ] && bom "6 skills greg-* em skills/" || ruim "skills greg-* ausentes"

echo
echo "3) Python + Kokoro offline"
if [ -x "$GREG/.venv/bin/python" ]; then
  bom "venv ($("$GREG/.venv/bin/python" -V 2>&1))"
  for mod in numpy scipy kokoro_onnx espeakng_loader; do
    if "$GREG/.venv/bin/python" -c "import $mod" >/dev/null 2>&1; then bom "import $mod"; else ruim "falta $mod (rode setup_greg_colab.sh)"; fi
  done
else
  ruim ".venv ausente (rode setup_greg_colab.sh)"
fi
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -f "$GREG/.models/$f" ] && bom ".models/$f" || ruim ".models/$f ausente (rode setup_greg_colab.sh)"
done

echo
echo "4) Total"
echo "  ok=$ok  faltando=$falta"
if [ "$falta" -gt 0 ]; then
  echo "  → Rode: bash $ROOT/colab/setup_greg_colab.sh"
  exit 1
fi
echo "  GREG PRONTO — source $ROOT/.colab_env.sh e use --cpu nos renders."
