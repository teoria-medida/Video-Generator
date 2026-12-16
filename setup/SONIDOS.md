# Catálogo de sonidos (común a todos los diseños)

Los sintetiza `setup/motor/sfx.py` (numpy, sin internet) y se usan desde cualquier escena con `self.sfx(nombre, palabra="…")`. Cada diseño puede ajustar su volumen con `GANANCIA_SFX`.
Los efectos de sonido son la mitad del impacto en un reel. Para pedirlos basta con usar estos nombres; si no pides ninguno, los pongo yo según la columna *Va con*.

| Nombre | Cómo suena | Va con | Ejemplo |
|---|---|---|---|
| `crash` | Golpe seco con vidrio o metal y algo de eco | Error, choque, la idea ingenua que falla | El taxi choca con la cuadra |
| `impacto` | Golpe grave y corto (*boom*), sin vidrio | Revelar el resultado o una cifra grande | Aparece `= 7` |
| `whoosh` | Barrido de aire rápido | Entrada o salida de una escena, píldora o panel, movimiento rápido | Entra la tarjeta "VS" |
| `despliegue` | Barrido que sube y se abre (*swoosh* + brillo) | Un panel de zoom, una tarjeta o un menú que se abre | Abre `ZOOM · UN METRO` |
| `escalonado` | Serie de *pops* o *ticks* que suben de tono, uno por elemento | Elementos que aparecen en cascada | Se encienden las cuadras o los 8 puntos del rombo |
| `pop` | Burbuja corta | Un punto, una etiqueta o una ✓ que aparece sola | Aparece `A (0, 0)` |
| `tic` | Clic seco y repetido | Contadores, números que suben, escritura de ecuaciones | El contador 0 → 7 |
| `ding` | Campana limpia | Respuesta correcta, ✓, llegada al destino | El dron llega a B |
| `subida` | Sonido que crece en tensión (*riser*) de 1 a 2 s | Antes del momento "wow", la pregunta o el reto | Antes de "los círculos son cuadrados" |
| `caida` | Golpe grave al final de una subida (*drop*) | Justo en el momento "wow" | El círculo se vuelve rombo |
| `glitch` | Interferencia digital corta | Corrección o "rebobinar", cambio brusco de idea | "Pero el taxi no puede…" |
| `scratch` | Disco rayado | Frenazo, "un momento…", la sorpresa cómica | "¿Y si zigzaguea?" |
| `error` | Zumbido grave de "incorrecto" | ✗ sin choque físico | 31 m > 30 m |

**Reglas para que suenen bien sin saturar:**
- Los efectos van **por debajo de la voz** (unos −12 dB); la narración siempre se entiende.
- Como máximo un efecto fuerte (`crash`, `impacto`, `caida`) por momento. Los suaves (`pop`, `tic`, `escalonado`) pueden acompañar cada animación.
- La fórmula más viral es **tensión y golpe**: `subida` → silencio corto → `caida` o `impacto` en la palabra clave.
- El sonido empieza **en el mismo cuadro** que el efecto visual: un sonido adelantado o atrasado se nota más que uno ausente.
- **Archivos propios:** pon un `.mp3` o `.wav` en `setup/motor/sonidos/` con el nombre del catálogo (`crash.mp3`) y ese reemplaza al que genero (vale para todos los diseños). Regenerar los sintetizados: `.venv/bin/python setup/motor/sfx.py`.
