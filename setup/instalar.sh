#!/usr/bin/env bash
# Prepara este proyecto para producir videos: revisa el sistema, crea .venv y genera los efectos de sonido.
#
# Uso:  bash setup/instalar.sh [--sin-venv]
# Para migrar el stack a otra máquina o carpeta: copia setup/ y disenos/ (y videos/ si quieres tus videos)
# y corre este script allí. No copia nada ni escribe fuera de la carpeta del proyecto.
set -euo pipefail

SETUP="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAIZ="$(dirname "$SETUP")"
CON_VENV=1
for a in "$@"; do
  case "$a" in
    --sin-venv) CON_VENV=0 ;;
    -h|--help) sed -n 2,6p "$0"; exit 0 ;;
    *) echo "Opción desconocida: $a"; exit 1 ;;
  esac
done

ok()   { printf '  \033[32m✓\033[0m %s\n' "$1"; }
aviso(){ printf '  \033[33m!\033[0m %s\n' "$1"; FALTAS=1; }
FALTAS=0

echo "1 · Estructura en $RAIZ"
if [[ -d "$RAIZ/disenos" ]]; then
  LISTA=""
  for d in "$RAIZ"/disenos/*/; do [[ -f "$d/__init__.py" ]] && LISTA+="$(basename "$d") "; done
  ok "disenos/: $LISTA"
else
  aviso "falta disenos/ junto a setup/: copia también esa carpeta"
fi
mkdir -p "$RAIZ/videos" "$SETUP/motor/sonidos"
ok "videos/"

echo "2 · Revisando programas del sistema"
command -v ffmpeg >/dev/null && ok "ffmpeg" || aviso "falta ffmpeg (sudo apt install ffmpeg)"
FILTROS="$(ffmpeg -hide_banner -filters 2>/dev/null || true)"
grep -q " ass " <<<"$FILTROS" && ok "ffmpeg con libass (subtítulos)" \
  || aviso "ffmpeg sin filtro 'ass': los subtítulos no se podrán quemar"
command -v latex >/dev/null && ok "LaTeX" || aviso "falta LaTeX (sudo apt install texlive texlive-latex-extra texlive-fonts-extra)"
command -v dvisvgm >/dev/null && ok "dvisvgm" || aviso "falta dvisvgm (sudo apt install dvisvgm)"
pkg-config --exists cairo pangocairo 2>/dev/null && ok "cairo y pango" \
  || aviso "faltan cairo/pango (sudo apt install libcairo2-dev libpango1.0-dev pkg-config)"
FUENTES="$(fc-list 2>/dev/null || true)"
grep -qi "DejaVu Sans" <<<"$FUENTES" && ok "fuente DejaVu Sans (pacman)" || aviso "falta DejaVu Sans (sudo apt install fonts-dejavu)"
grep -qi "Latin Modern Roman" <<<"$FUENTES" && ok "fuente Latin Modern Roman (geometric_plane)" \
  || aviso "falta Latin Modern Roman (sudo apt install fonts-lmodern)"

if [[ $CON_VENV -eq 1 ]]; then
  echo "3 · Entorno de Python (.venv) — tarda unos minutos la primera vez"
  [[ -x "$RAIZ/.venv/bin/python" ]] || python3 -m venv "$RAIZ/.venv"
  "$RAIZ/.venv/bin/pip" install -q --upgrade pip >/dev/null
  "$RAIZ/.venv/bin/pip" install -q -r "$SETUP/requirements.txt"
  (cd "$RAIZ" && .venv/bin/python -c "import manim, edge_tts; print('  ✓ manim', manim.__version__, '+ edge-tts')")
  (cd "$RAIZ" && .venv/bin/python setup/motor/sfx.py >/dev/null) && ok "efectos de sonido generados en setup/motor/sonidos/_gen"
else
  echo "3 · Entorno de Python omitido (--sin-venv)"
fi

echo
[[ $FALTAS -eq 1 ]] && echo "Hay avisos arriba: instala lo que falte antes de producir."
echo "Listo. Nuevo video:  bash setup/nuevo-video.sh <slug>   ·  Guía: setup/README.md"
