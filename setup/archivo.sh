#!/usr/bin/env bash
# Archiva un video (lo quita de tu disco) y lo recupera cuando quieras editarlo.
#
# Uso:  bash setup/archivo.sh archivar  <slug>   sube los mp4 finales a la Release video-<slug> y quita la carpeta
#       bash setup/archivo.sh recuperar <slug>   vuelve a traer la carpeta (desde git) y sus mp4 (desde la Release)
#       bash setup/archivo.sh lista               qué videos están en local, archivados y con Release
#
# Lo fuente del video (narrativa, imágenes, guion, escena, audio) vive en git; los mp4 finales, en la
# Release de GitHub. Archivar usa git sparse-checkout: la carpeta desaparece de tu disco sin que git
# lo vea como un borrado pendiente, y sigue intacta en el repositorio.
set -euo pipefail

RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$RAIZ"
ACCION="${1:-}" ; SLUG="${2:-}"
uso() { sed -n 2,6p "$0" | sed 's/^# \{0,1\}//'; exit 1; }
git rev-parse --is-inside-work-tree >/dev/null 2>&1 || { echo "Esto no es un repositorio git."; exit 1; }

# Patrones de exclusión actuales (una línea '!/videos/<slug>/' por video archivado)
excluidos() {
  if [[ "$(git config --bool core.sparseCheckout || true)" == "true" ]]; then
    git sparse-checkout list 2>/dev/null | sed -n 's|^!/videos/\(.*\)/$|\1|p'
  fi
}
aplicar() {   # aplica la lista de slugs excluidos que llega por stdin
  local lista ; lista="$(grep -v '^$' || true)"
  if [[ -z "$lista" ]]; then
    git sparse-checkout disable
  else
    # shellcheck disable=SC2046
    git sparse-checkout set --no-cone '/*' $(printf '!/videos/%s/\n' $lista)
  fi
}
assets() { find "videos/$1/salida" -maxdepth 1 -name "$1*.mp4" ! -name '*_preview*.mp4' 2>/dev/null | sort; }

case "$ACCION" in
  archivar)
    [[ -n "$SLUG" ]] || uso
    [[ -d "videos/$SLUG" ]] || { echo "No existe videos/$SLUG (¿ya está archivado? mira: bash setup/archivo.sh lista)"; exit 1; }
    git ls-files --error-unmatch "videos/$SLUG" >/dev/null 2>&1 || { echo "videos/$SLUG no está en git: haz commit primero."; exit 1; }
    if [[ -n "$(git status --porcelain -- "videos/$SLUG")" ]]; then
      echo "videos/$SLUG tiene cambios sin commit:"; git status --short -- "videos/$SLUG"; exit 1
    fi
    git fetch -q origin main
    if [[ -n "$(git log --oneline origin/main..HEAD -- "videos/$SLUG")" ]]; then
      echo "Hay commits de videos/$SLUG sin subir: git push origin main"; exit 1
    fi
    mapfile -t MP4 < <(assets "$SLUG")
    if [[ ${#MP4[@]} -eq 0 ]]; then
      if gh release view "video-$SLUG" >/dev/null 2>&1; then
        echo "Sin mp4 local: se conserva lo que ya tiene la Release video-$SLUG."
      else
        echo "Aviso: no hay mp4 final en videos/$SLUG/salida/ ni Release; al recuperarlo habrá que producirlo de nuevo."
      fi
    elif gh release view "video-$SLUG" >/dev/null 2>&1; then
      gh release upload "video-$SLUG" "${MP4[@]}" --clobber
    else
      gh release create "video-$SLUG" "${MP4[@]}" --target main --title "$SLUG" \
        --notes "Video final de videos/$SLUG. Recupera la carpeta con: bash setup/archivo.sh recuperar $SLUG"
    fi
    [[ ${#MP4[@]} -gt 0 ]] && echo "✓ ${#MP4[@]} mp4 en la Release video-$SLUG"
    { excluidos; echo "$SLUG"; } | sort -u | aplicar
    rm -rf "videos/$SLUG"   # tras sparse-checkout solo quedan archivos ignorados (salida/, __pycache__)
    echo "✓ videos/$SLUG archivado (fuera de tu disco, intacto en git)"
    ;;
  recuperar)
    [[ -n "$SLUG" ]] || uso
    excluidos | grep -qx "$SLUG" || { echo "videos/$SLUG no está archivado."; exit 1; }
    { excluidos | grep -vx "$SLUG" || true; } | aplicar   # grep sin salida (último archivado) devuelve 1
    echo "✓ videos/$SLUG recuperado desde git"
    if gh release view "video-$SLUG" >/dev/null 2>&1; then
      mkdir -p "videos/$SLUG/salida"
      gh release download "video-$SLUG" --pattern '*.mp4' --dir "videos/$SLUG/salida" --clobber
      echo "✓ mp4 descargados en videos/$SLUG/salida/"
    else
      echo "  (sin Release: produce el video con setup/herramientas/producir.py $SLUG --reusar-audio)"
    fi
    ;;
  lista)
    mapfile -t ARCH < <(excluidos)
    RELEASES="$(gh release list --limit 200 2>/dev/null | cut -f3 || true)"
    printf '%-36s %-10s %s\n' VIDEO ESTADO RELEASE
    for s in $(git ls-tree -d --name-only HEAD videos/ | sed 's|^videos/||'); do
      estado="local"; printf '%s\n' "${ARCH[@]}" | grep -qx "$s" && estado="archivado"
      rel="—"; grep -qx "video-$s" <<<"$RELEASES" && rel="video-$s"
      printf '%-36s %-10s %s\n' "$s" "$estado" "$rel"
    done
    ;;
  *) uso ;;
esac
