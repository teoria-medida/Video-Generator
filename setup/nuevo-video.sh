#!/usr/bin/env bash
# Crea la carpeta de un video nuevo.
#
# Uso:  bash setup/nuevo-video.sh <slug>
# Crea: videos/<slug>/narrativa_<slug>.md  (con el bloque JSON de plantilla-json.md al inicio)
#       videos/<slug>/guion.md
# Luego: ajusta el JSON (diseño, formato, voz…), escribe la historia y pon las imágenes junto a ella.
set -euo pipefail

SETUP="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAIZ="$(dirname "$SETUP")"
SLUG="${1:-}"
[[ "$SLUG" == "-h" || "$SLUG" == "--help" ]] && { sed -n 2,7p "$0" | sed 's/^# \{0,1\}//'; exit 0; }
[[ -z "$SLUG" || $# -gt 1 ]] && { echo "Uso: bash setup/nuevo-video.sh <slug>"; exit 1; }
[[ "$SLUG" =~ ^[A-Za-z0-9_-]+$ ]] || { echo "El slug solo admite letras, números, - y _: $SLUG"; exit 1; }
DESTINO="$RAIZ/videos/$SLUG"
[[ -e "$DESTINO" ]] && { echo "Ya existe videos/$SLUG: no sobrescribo nada."; exit 1; }

# El bloque ```json … ``` de plantilla-json.md es la única plantilla de configuración
JSON="$(awk '/^```json/{dentro=1} dentro{print} dentro && /^```$/{exit}' "$RAIZ/plantilla-json.md")"
[[ -n "$JSON" ]] || { echo "No encontré el bloque \`\`\`json en plantilla-json.md"; exit 1; }

mkdir -p "$DESTINO"
{ printf '%s\n\n' "$JSON"; cat "$SETUP/plantilla-video/narrativa.md"; } > "$DESTINO/narrativa_$SLUG.md"
cp "$SETUP/plantilla-video/guion.md" "$DESTINO/guion.md"
echo "✓ videos/$SLUG creado"
echo "  1. Ajusta el bloque JSON de narrativa_$SLUG.md (opciones en plantilla-json.md)"
echo "  2. Escribe la historia y pon tus imágenes en la misma carpeta"
echo "  3. Pide: Haz el video de videos/$SLUG"
