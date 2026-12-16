"""Lienzo común a todos los diseños. El formato sale de FORMATO (9:16 | 16:9) y la calidad, de CALIDAD.

La altura en unidades Manim es siempre 16, así que las zonas Y_* de los diseños (título arriba,
ecuaciones, franja de subtítulos y < -6.1) valen en ambos formatos. En 16:9 el lienzo se ensancha:
x va de -14.2 a 14.2 en lugar de -4.5 a 4.5.
"""
import os

FORMATO = os.environ.get("FORMATO", "9:16")              # 9:16 | 16:9
CALIDAD = os.environ.get("CALIDAD", "preview")          # preview | final
if FORMATO not in ("9:16", "16:9"):
    raise ValueError(f"FORMATO={FORMATO!r}: usa 9:16 o 16:9")
_LARGO, _CORTO, FPS = (1920, 1080, 30) if CALIDAD == "final" else (960, 540, 15)
ANCHO_PX, ALTO_PX = (_CORTO, _LARGO) if FORMATO == "9:16" else (_LARGO, _CORTO)
ALTO_U = 16.0                                            # unidades Manim
ANCHO_U = ALTO_U * ANCHO_PX / ALTO_PX                    # 9 (vertical) o 28.44 (horizontal)
Y_SUBTITULOS = -6.1      # por debajo de esta altura solo van los subtítulos
