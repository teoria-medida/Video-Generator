"""Lienzo vertical común a todos los diseños (9:16). La calidad sale de la variable CALIDAD."""
import os

CALIDAD = os.environ.get("CALIDAD", "preview")          # preview | final
ANCHO_PX, ALTO_PX, FPS = (1080, 1920, 30) if CALIDAD == "final" else (540, 960, 15)
ALTO_U = 16.0                                            # unidades Manim: 9 × 16
ANCHO_U = 9.0
Y_SUBTITULOS = -6.1      # por debajo de esta altura solo van los subtítulos
