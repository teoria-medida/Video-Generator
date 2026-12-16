# Diseños

Un diseño es el **estilo** de un video: paleta, fondo, tipografía, rótulo de sección, piezas visuales, efectos animados y estilo de subtítulos. El **motor** (voz, sincronía por beats, efectos de sonido, subtítulos, ensamblado) es común y vive en `setup/`. Cada video elige su diseño en el bloque JSON de su narrativa (`videos/<slug>/narrativa_<tema>.md`, esquema en `video.schema.json`):

```json
{ "diseno": "geometric_plane" }
```

Al añadir un diseño, agrega su nombre al `enum` de `diseno` en `video.schema.json`, para que el editor lo ofrezca. El validador acepta igual cualquier carpeta de `disenos/`.

| Diseño | Para qué | Manual |
|---|---|---|
| `pacman` | Noche neón con píldoras de sección; problemas paso a paso (ciudad, plano, rutas) | `pacman/DISENO.md` |
| `geometric_plane` | Construcción geométrica en el plano con brillo eléctrico, zoom de cámara y tipografía LaTeX; demostraciones | `geometric_plane/DISENO.md` |

## Contrato de un diseño
`disenos/<nombre>/__init__.py` debe exponer:

| Qué | Para qué |
|---|---|
| Una subclase de `motor.escena_base.EscenaNarrada` (`EscenaPacman`, `EscenaGeometrica`…) | La heredan las escenas de los videos |
| ↳ `COLORES` | Nombre de color del guion (`## n \| Título \| azul`) → hex |
| ↳ `montar_fondo()` | Agrega el fondo |
| ↳ `cambiar_seccion(titulo, color)` | Muestra el rótulo de sección de cada beat |
| ↳ `GANANCIA_SFX` (opcional) | Ajusta el volumen de los efectos comunes |
| `ESTILO_SUBTITULOS` | dict con `fuente`, `tamano`, `dicho`, `por_decir` (colores ASS `&H00BBGGRR`) y opcionales `negrita`, `cursiva`, `contorno`, `sombra`, `grosor`, `sombra_px`, `margen_v`, `espaciado` |
| `LOGO` (opcional) | Posición de la marca de agua: `ancho`, `x`, `y_centro` (fracciones del video), `opacidad` |
| `DISENO.md` | Manual de estilo; su primera línea `> …` resume el diseño. Debe describir la composición en 9:16 y en 16:9 |

Lo demás (`tema.py`, `fondo.py`, `componentes.py`, `efectos.py`) es libre. El motor común se importa como `motor` (este paquete pone `setup/` en `sys.path`).

## Crear uno nuevo
1. `cp -r disenos/geometric_plane disenos/<nuevo>` y borra `_cache/` y `referencia/`.
2. Cambia `tema.py` (paleta, fuentes, zonas), `fondo.py` y los componentes. Si partes de un video de referencia, guárdalo en `referencia/` y muestrea sus colores con ffmpeg.
3. Ajusta `ESTILO_SUBTITULOS`, `LOGO` y escribe `DISENO.md`.
4. Comprueba con `.venv/bin/python setup/herramientas/verificar.py --diseno <nuevo>` (renderiza una prueba en 9:16 y otra en 16:9). Usa `ANCHO_U` y `ALTO_U` de `motor.lienzo` en lugar de medidas fijas.
5. Añade su nombre al `enum` de `diseno` en `video.schema.json` y a la tabla de `plantilla-json.md`.
