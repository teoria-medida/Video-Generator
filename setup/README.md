# setup/ · motor común y portable

El flujo para crear y producir un video está en el [README de la raíz](../README.md). Aquí está lo técnico del módulo: qué hay, cómo migrarlo y qué hacer si algo falla.

| En `setup/` | Para qué |
|---|---|
| `instalar.sh` | Revisa el sistema, crea `.venv` en la raíz y genera los sonidos |
| `nuevo-video.sh` | Crea `videos/<slug>/narrativa_<slug>.md` con el bloque JSON de `plantilla-json.md` (sin menú: todo se elige en el JSON) |
| `archivo.sh` | Archiva un video (mp4 a una Release de GitHub y carpeta fuera de tu disco) o lo recupera |
| `requirements.txt` | Paquetes de Python con versiones fijadas (manim 0.21.0, edge-tts 7.3.1, **pillow 11.3.0**) |
| `SONIDOS.md` | Catálogo de efectos de sonido, común a todos los diseños |
| `voces/` | `VOCES.md` (catálogo y cómo elegir) y `muestras/` (mp3 de referencia; por video en `muestras/<slug>/`) |
| `plantilla-video/` | Plantillas del cuerpo de `narrativa.md` y de `guion.md` (el JSON sale de `plantilla-json.md`, en la raíz) |
| `motor/` | `escena_base.py` (escena narrada por beats), `lienzo.py` (formato 9:16 o 16:9 y calidad), `sfx.py`, `diseno.py` (diseños y config JSON de cada video), `marca/logo.webp` |
| `herramientas/` | `producir.py` (todo en una orden), `tts.py`, `subtitulos.py`, `guion.py`, `muestras_voz.py`, `verificar.py` |

## Pipeline
`producir.py <slug>` lee la config del bloque JSON de `videos/<slug>/narrativa_*.md` (`motor/diseno.py`, esquema en `video.schema.json`) y encadena (el `formato` viaja a Manim y a los subtítulos como `FORMATO`):

1. **Voz:** `tts.py` lee `guion.md` (beats `## n | TÍTULO | color`; las líneas `>` no se leen) y escribe `audio/beat_NN.mp3` y `audio/manifest.json` con los tiempos de cada palabra.
2. **Animación:** Manim renderiza `escena.py` sin caché (con caché, Manim 0.21 pierde tramos de audio) y escribe `salida/linea_tiempo.json`.
3. **Post:** `subtitulos.py` genera el `.ass` con el estilo del diseño; ffmpeg pone el logo y quema los subtítulos.

## Migrar el stack
Copia `setup/`, `disenos/`, `video.schema.json`, `plantilla-json.md` y `videos/` (o clona el repositorio) y corre `bash setup/instalar.sh` en la nueva ubicación. `--sin-venv` solo revisa el sistema.

## Personalizar
| Quiero… | Cómo |
|---|---|
| Mi propio sonido | Pon `crash.mp3` (o cualquier nombre del catálogo) en `setup/motor/sonidos/` |
| Otra marca de agua | Reemplaza `setup/motor/marca/logo.webp` (fondo transparente). Su posición la ajusta cada diseño (`LOGO`) |
| Cambiar colores de un diseño | `disenos/<diseno>/tema.py` |
| Un diseño nuevo | Receta en `disenos/README.md` |

## Si algo falla
| Síntoma | Solución |
|---|---|
| Falla la voz (`tts.py`) | Revisa la conexión a internet: ya reintenta solo 4 veces |
| `Invalid mode for data type` | Pillow 12 o superior instalado: `.venv/bin/pip install "pillow<12"` |
| No aparecen subtítulos | ffmpeg sin libass: instala el ffmpeg de tu distribución |
| Error de LaTeX | `sudo apt install texlive texlive-latex-extra texlive-fonts-extra dvisvgm` |
| `falta narrativa_<tema>.md` o `falta el bloque ```json` | Pega el bloque de `plantilla-json.md` al inicio de la narrativa |
| Una animación "excede la narración" | Aviso de ritmo: acorta esa animación o alarga la frase |
