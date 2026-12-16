#!/usr/bin/env bash
# Crea la carpeta de un video nuevo y le asigna un diseño.
#
# Uso:  bash setup/nuevo-video.sh <slug> [--diseno <nombre>]
#       Sin --diseno muestra un menú con los diseños de disenos/.
# Crea: videos/<slug>/{narrativa_<slug>.md (con el JSON de config), guion.md}
#       Pon tus imágenes en la misma carpeta, junto a la narrativa.
set -euo pipefail

SETUP="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAIZ="$(dirname "$SETUP")"
SLUG="" ; DISENO=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --diseno) DISENO="${2:-}"; shift 2 ;;
    --diseno=*) DISENO="${1#*=}"; shift ;;
    -h|--help) sed -n 2,8p "$0"; exit 0 ;;
    *) SLUG="$1"; shift ;;
  esac
done
[[ -z "$SLUG" ]] && { echo "Uso: bash setup/nuevo-video.sh <slug> [--diseno <nombre>]"; exit 1; }
[[ "$SLUG" =~ ^[A-Za-z0-9_-]+$ ]] || { echo "El slug solo admite letras, números, - y _: $SLUG"; exit 1; }
DESTINO="$RAIZ/videos/$SLUG"
[[ -e "$DESTINO" ]] && { echo "Ya existe videos/$SLUG: no sobrescribo nada."; exit 1; }

# pacman (el diseño original) primero; los demás en orden alfabético
DISENOS=()
[[ -f "$RAIZ/disenos/pacman/__init__.py" ]] && DISENOS+=("pacman")
for d in "$RAIZ"/disenos/*/; do
  n="$(basename "$d")"
  [[ -f "$d/__init__.py" && "$n" != _* && "$n" != pacman ]] && DISENOS+=("$n")
done
[[ ${#DISENOS[@]} -eq 0 ]] && { echo "No hay diseños en disenos/."; exit 1; }

if [[ -z "$DISENO" ]]; then
  echo "¿Qué diseño quieres para videos/$SLUG?"
  i=1
  for n in "${DISENOS[@]}"; do
    desc="$(sed -n 's/^> *//p' "$RAIZ/disenos/$n/DISENO.md" 2>/dev/null | head -1)"
    printf '  %d) %-16s %s\n' "$i" "$n" "$desc"; i=$((i + 1))
  done
  printf '  %d) %-16s %s\n' "$i" "other" "crear un diseño nuevo (te explico cómo)"
  read -rp "Elige [1-$i]: " op
  if [[ "$op" == "$i" || "$op" == "other" ]]; then
    echo
    echo "Para un diseño nuevo: copia uno existente y ajústalo, p. ej."
    echo "  cp -r disenos/geometric_plane disenos/<nuevo>  (y borra su _cache/ y referencia/)"
    echo "El contrato que debe cumplir está en disenos/README.md. Luego vuelve a correr este script."
    exit 0
  fi
  [[ "$op" =~ ^[0-9]+$ && "$op" -ge 1 && "$op" -lt "$i" ]] || { echo "Opción inválida: $op"; exit 1; }
  DISENO="${DISENOS[$((op - 1))]}"
fi
printf '%s\n' "${DISENOS[@]}" | grep -qx "$DISENO" || { echo "Diseño desconocido: $DISENO (opciones: ${DISENOS[*]})"; exit 1; }

mkdir -p "$DESTINO"
sed -e "s|<diseno>|$DISENO|g" "$SETUP/plantilla-video/narrativa.md" > "$DESTINO/narrativa_$SLUG.md"
cp "$SETUP/plantilla-video/guion.md" "$DESTINO/guion.md"
echo "✓ videos/$SLUG creado con el diseño $DISENO"
echo "  Escribe la historia en narrativa_$SLUG.md (ajusta su bloque JSON), pon tus imágenes junto a ella"
echo "  y pide: Haz el video de videos/$SLUG"
