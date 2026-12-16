"""Diseño geometric_plane: paleta muestreada de referencia/replicar_diseño.mp4.

Pizarra azul-verdosa muy oscura, figuras con brillo eléctrico, tipografía serif de LaTeX.
Cada objeto conserva su color todo el video (ver DISENO.md).
"""
from motor.lienzo import ALTO_PX, ALTO_U, ANCHO_PX, ANCHO_U, CALIDAD, FPS, Y_SUBTITULOS  # noqa: F401

# ── Fondo ──
FONDO = "#1A2026"          # pizarra (centro un poco más claro, bordes más oscuros)
FONDO_CENTRO = "#232A31"
FONDO_BORDE = "#11161B"
CUADRICULA = "#33404B"
PANEL = "#141A20"          # recuadros de ecuaciones

# ── Trazos ──
BLANCO = "#E9ECEF"         # ejes, puntos, texto base (blanco hueso)
GRIS = "#8C97A3"           # texto secundario, punteados
GRIS_TEAL = "#6F8C92"      # punteados de construcción

# ── Objetos (color con significado) ──
AZUL = "#4DA3FF"           # objeto principal (la bola grande)
AZUL_CLARO = "#A9DCFF"     # núcleo brillante de los anillos y láseres azules
TEAL = "#5ED6B5"           # objeto secundario (la bola pequeña)
TEAL_CLARO = "#B5F3E2"
CIAN = "#7FD3E6"           # rótulos de explicación ("Vertical slice:")
AMBAR = "#F5A54A"          # lo que se construye o resalta (cuadros, tramos, láser naranja)
AMBAR_CLARO = "#FFD9A0"
DORADO = "#F4C76B"         # resultado final, ∎, partículas
CORAL = "#FF7A6B"          # lo que falla (contraejemplos)
BANDA = "#3F7D8C"          # relleno translúcido de regiones

COLORES = {
    "azul": AZUL, "teal": TEAL, "cian": CIAN, "ambar": AMBAR, "naranja": AMBAR, "dorado": DORADO,
    "amarillo": DORADO, "blanco": BLANCO, "gris": GRIS, "coral": CORAL, "rojo": CORAL, "verde": TEAL,
}

# ── Tipografía ──
FUENTE = "Latin Modern Roman"            # prosa (Pango); las fórmulas van en MathTex
FUENTE_CAPS = "Latin Modern Roman Caps"  # título principal en versalitas

# ── Zonas de la pantalla (y en unidades; el lienzo va de -8 a 8) ──
Y_TITULO = 6.75          # título de sección (serif)
Y_ESCENA = 1.6           # centro del dibujo
Y_ECUACIONES = -3.3      # primera línea de ecuaciones
Y_PIE = -5.3             # última línea útil: debajo solo subtítulos (y < -6.1)
