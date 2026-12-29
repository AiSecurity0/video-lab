#!/usr/bin/env bash
# video-lab — confere o ambiente do Colab (ou de qualquer Linux) e diz o que falta.
# Uso:  bash /content/video-lab/colab/verificar_colab.sh
set -uo pipefail

ROOT="${VIDEO_LAB_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
export EDITLABS_DATA="${EDITLABS_DATA:-/content/editlabs-data}"
[ -f "$ROOT/.colab_env.sh" ] && . "$ROOT/.colab_env.sh"

ok=0; falta=0
bom()  { printf "  ✓ %s\n" "$*"; ok=$((ok+1)); }
ruim() { printf "  ✗ %s\n" "$*"; falta=$((falta+1)); }

echo "== video-lab · verificação =="
echo "pacote: $ROOT"
echo "dados : $EDITLABS_DATA"
echo
echo "1) Sistema"
for c in ffmpeg ffprobe unzip; do
  if command -v "$c" >/dev/null 2>&1; then bom "$c ($(command -v "$c"))"; else ruim "$c ausente"; fi
done
echo
echo "2) Pacote"
[ -f "$ROOT/SKILL.md" ] && bom "SKILL.md" || ruim "SKILL.md"
[ -d "$ROOT/skills" ] && bom "skills/ ($(ls "$ROOT/skills" | wc -l | tr -d ' ') pastas)" || ruim "skills/"
echo
echo "3) Python do Colab (para motion-neon e scripts leves)"
for mod in PIL numpy cv2 edge_tts; do
  if python3 -c "import $mod" >/dev/null 2>&1; then bom "python3 importa $mod"; else ruim "python3 sem $mod (rode: python3 -m pip install -q edge-tts)"; fi
done
echo
echo "4) Ambientes do plugin (venvs em $EDITLABS_DATA)"
check_venv() { # nome, módulos...
  local nome="$1"; shift
  local py="$EDITLABS_DATA/$nome/bin/python"
  if [ ! -x "$py" ]; then ruim "$nome ausente (rode bash $ROOT/colab/setup_colab.sh)"; return; fi
  local mods="" m okall=1
  for m in "$@"; do
    if "$py" -c "import $m" >/dev/null 2>&1; then mods="$mods $m"; else mods="$mods !$m"; okall=0; fi
  done
  if [ "$okall" = 1 ]; then bom "$nome:$mods"; else ruim "$nome:$mods"; fi
}
check_venv venv-motion PIL numpy cv2 faster_whisper edge_tts
check_venv venv-corte yaml jsonschema cv2 faster_whisper numpy PIL
check_venv venv-colagem numpy cv2 PIL edge_tts
echo
echo "5) Total"
echo "  ok=$ok  faltando=$falta"
if [ "$falta" -gt 0 ]; then
  echo "  → Rode: bash $ROOT/colab/setup_colab.sh   (instala os venvs que faltam)"
  exit 1
fi
echo "  TUDO PRONTO — pode trabalhar (ex.: source $ROOT/.colab_env.sh)."
