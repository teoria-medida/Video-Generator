# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Qué es este repo
Fábrica de videos de matemáticas en 9:16 (1080×1920) o 16:9 (1920×1080), 30 fps: animación Manim, voz edge-tts, subtítulos karaoke quemados, efectos de sonido sintetizados y marca de agua. Repositorio git en `git@github.com:teoria-medida/Video-Generator.git` (solo `main`). La guía de uso es `README.md` (raíz). Tres módulos:

- `setup/`: **motor común y portable, una sola copia**. Contiene `motor/` (escena narrada por beats, lienzo 9:16 | 16:9, SFX, carga de diseños, marca de agua `motor/marca/logo.webp`), `herramientas/` (producir, tts, subtítulos, guion, muestras de voz, verificar), plantillas (`plantilla-video/narrativa.md`, `guion.md`), `instalar.sh`, `nuevo-video.sh`, `archivo.sh` (archivar/recuperar videos), `voces/` (`VOCES.md` y muestras), `SONIDOS.md` (catálogo de SFX común) y `README.md` (técnico).
- `disenos/`: estilos intercambiables, cada uno con su `DISENO.md` (manual de estilo: **léelo antes de escribir una escena**). Ahora mismo hay `pacman` (noche neón con píldoras; el estilo original) y `geometric_plane` (construcción geométrica con brillo eléctrico, zoom de cámara y LaTeX, extraído de `geometric_plane/referencia/replicar_diseño.mp4`). El contrato de un diseño está en `disenos/README.md`.
- `videos/<slug>/`: un directorio autocontenido por video con `narrativa_<tema>.md` (el pedido del usuario en narrativa libre; empieza con un bloque ```json de config validado contra `video.schema.json`: `diseno` obligatorio, `formato` (9:16 | 16:9), `duracion_s`, `voz`, `ritmo`, `logo`, `subtitulos`), las imágenes al mismo nivel (sin `ref/`), `guion.md`, `escena.py`, `audio/` (generado, va a git) y `salida/` (generado, fuera de git; el mp4 final va a la Release `video-<slug>`).

Versiones fijadas en `setup/requirements.txt`: manim 0.21.0, edge-tts 7.3.1 y **pillow 11.3.0 (12+ rompe `ImageMobject`)**. Python ≥ 3.11; la voz necesita internet. `.venv` vive en la raíz.

## Comandos (desde la raíz)
```bash
bash setup/instalar.sh [--sin-venv]                     # revisa el sistema, crea .venv, genera SFX (también para migrar el stack)
bash setup/nuevo-video.sh <slug>                        # crea videos/<slug>/narrativa_<slug>.md con el JSON de plantilla-json.md (sin menú)
.venv/bin/python setup/herramientas/producir.py <slug> --calidad preview   # 540×960 o 960×540, 15 fps → salida/<slug>_preview.mp4
.venv/bin/python setup/herramientas/producir.py <slug> --reusar-audio      # final 1080×1920 o 1920×1080 → salida/<slug>.mp4
#   opciones: --voz es-MX-JorgeNeural --ritmo +0% --formato 16:9 --sin-subtitulos --sin-logo
#   la config sale del JSON de la narrativa; --reusar-render (solo post) · --sufijo X (variante <slug>_X.mp4)
.venv/bin/python setup/herramientas/tts.py <slug>                          # solo regenerar la voz
.venv/bin/python setup/herramientas/muestras_voz.py <slug>                 # 10 voces → setup/voces/muestras/<slug>/
bash setup/archivo.sh archivar|recuperar|lista [<slug>]                    # mp4 a Release + sacar/traer la carpeta
.venv/bin/python setup/herramientas/verificar.py [--rapido]                # pruebas: diseños, videos, guiones, SFX, render de humo
CALIDAD=preview FORMATO=16:9 SIN_AUDIO=1 .venv/bin/python -m manim render videos/<slug>/escena.py <Clase>  # solo animación, muda (FORMATO por defecto 9:16)
.venv/bin/python setup/motor/sfx.py                                        # regenerar efectos de sonido
```
Quita `--reusar-audio` si cambió la narración (`verificar.py` avisa). No hay linter. La verificación consiste en correr `verificar.py`, renderizar el preview, revisar los avisos de ritmo y mirar un mosaico de fotogramas (`ffmpeg -ss t … tile=`).

## Arquitectura del pipeline
`producir.py` lee la config del bloque JSON de `videos/<slug>/narrativa_*.md` (`motor/diseno.py`: `config_video`; prioridad CLI > JSON > defecto) y encadena tres etapas. Los archivos intermedios son el contrato entre ellas:
1. **Voz**: `tts.py` lee `guion.md` con `guion.leer_guion` (beats `## <n> | <TÍTULO> | <color>`; las líneas normales son narración y las líneas `>` son descripción visual que no se lee) y escribe `audio/beat_NN.mp3` y `audio/manifest.json` con la duración y el tiempo de cada palabra.
2. **Animación**: Manim renderiza `escena.py`. La clase se encuentra con la regex `class X(Escena…)`. Se renderiza con `--disable_caching` a propósito (con caché, Manim 0.21 pierde tramos de audio). La resolución sale de la variable `CALIDAD` (`motor/lienzo.py`). Al terminar, `EscenaNarrada.tear_down` escribe `salida/linea_tiempo.json`.
3. **Post**: `subtitulos.py` cruza el manifest con la línea de tiempo y genera el `.ass` con el `ESTILO_SUBTITULOS` del diseño. Después ffmpeg superpone la marca de agua (posición `LOGO` del diseño) y quema los subtítulos.

### Escribir una escena
- Lee `disenos/<diseno>/DISENO.md` y su video de ejemplo: `videos/topologia-espacios-metricos` (pacman), `videos/bolas_abiertas_son_abiertas` (geometric_plane) o `disenos/pacman/ejemplo/taxista-vs-euclidiana`.
- La escena hereda la clase del diseño (`EscenaPacman`, `EscenaGeometrica`) con `carpeta = Path(__file__).resolve().parent`. Para importar `disenos.*`, inserta la raíz en `sys.path` (`RAIZ = next(p for p in Path(__file__).resolve().parents if (p / "disenos").is_dir())`); `disenos/__init__.py` pone `setup/` en el path para importar `motor`.
- Patrón por beat: `self.beat(n)` (lanza el audio y muestra el título de sección con el color del guion), luego `self.esperar_palabra("…", vez=k)` y las animaciones; la última lleva `run_time=self.restante(...)`, y se termina con `self.cerrar_beat()` (avisa si la animación excede la narración).
- `self.sfx(nombre, palabra="…", vez=k)` sincroniza un efecto con la k-ésima aparición de una palabra (se normalizan acentos y mayúsculas). Los sonidos son comunes (`setup/motor/sfx.py`, catálogo en `setup/SONIDOS.md`); cada diseño ajusta sus ganancias con `GANANCIA_SFX`.
- geometric_plane: el dibujo vive en coordenadas del plano y `self.zoom(centro, ancho)` mueve la cámara. Lo que va fijo en pantalla (título, panel, resultado) se registra con `self.hud(mob, capa)`, y el panel de ecuaciones se arma con `self.panel(VGroup(líneas), rotulo=…)`. Para atenuar usa `.fade()`, no `.set_opacity()`: las capas de brillo tienen opacidades bajas y `set_opacity` las aclararía.
- Deja libre y < -6.1 (subtítulos).
- Formato (`motor/lienzo.py`, variable `FORMATO`): la altura es siempre 16 unidades; el ancho `ANCHO_U` es 9 (9:16) o 28.44 (16:9). Usa `ANCHO_U` en vez de 9 fijo. En 16:9 compón en dos columnas (dibujo en x ≈ -7, ecuaciones en x ≈ +7; `self.panel(…, x=7, y=1.0)` en geometric_plane). Cada `DISENO.md` tiene su sección *Composición en 16:9*.

## Marca de agua
Es `setup/motor/marca/logo.webp` (256×256 con alfa) y ffmpeg la lee directamente. Cada diseño puede ajustar su tamaño y posición con `LOGO`.

## Flujo para un video
`nuevo-video.sh <slug>` (crea `narrativa_<slug>.md` con el JSON de `plantilla-json.md`) → el usuario ajusta el JSON, escribe la historia y deja las imágenes → Claude escribe `guion.md` (8–12 beats de 6–12 s, ajustado a `duracion_s`) y `escena.py` con las piezas del diseño → `verificar.py` → preview → ajustes → final. La narrativa **no se sigue literalmente**: hay que abstraer su esencia y derivar un guion propio para el formato del JSON. No hay tabla de momentos.

**Nunca sobrescribas un `<slug>.mp4` final ya producido** para hacer una variante: usa `--sufijo` (p. ej. `--reusar-render --sin-logo --sufijo sin_logo` → `<slug>_sin_logo.mp4`). `--reusar-render` rehace solo logo y subtítulos sobre el último render de Manim.

## Git y archivo
- Todo va a `main` (`git push origin main`), sin ramas. `.gitignore` excluye `.venv/`, `videos/*/salida/`, `disenos/*/_cache/`, `setup/motor/sonidos/_gen/` y `setup/voces/muestras/*/`.
- `bash setup/archivo.sh archivar|recuperar|lista <slug>`: sube los mp4 finales a la Release `video-<slug>` y saca la carpeta del disco con `git sparse-checkout` (git status queda limpio); recuperar la reincluye y descarga los mp4.

## Respaldo
`/home/gabriel/test/fable-respaldo-20261216.tar.gz` guarda el estado anterior a la modularización (sin `.venv` ni `salida/media`).
