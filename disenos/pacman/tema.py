"""Diseño pacman: paleta y medidas tomadas de dron-ruta-mas-corta.mp4 (muestreo de píxeles)."""
from motor.lienzo import ALTO_PX, ALTO_U, ANCHO_PX, ANCHO_U, CALIDAD, FPS  # noqa: F401

# ── Colores ──
FONDO = "#070A18"
FONDO_PANEL = "#0A1226"
CUADRA_RELLENO = "#141B3A"
CUADRA_BORDE = "#2C3B7A"
CALLE = "#0C1122"
CALLE_LINEA = "#555F73"
VENTANA = "#987A40"
FAROLA = "#F9C85A"
BLANCO = "#F1F5F9"
GRIS = "#8A94AD"

CIAN = "#22D3EE"
AZUL = "#5B8CFF"
TEAL = "#2DD4BF"
VERDE = "#3EF0A0"
ROJO = "#F2626A"
NARANJA = "#FF993D"
MORADO = "#9B7FFF"
AMARILLO = "#FACC15"
ROSA = "#F472B6"

COLORES = {
    "cian": CIAN, "azul": AZUL, "teal": TEAL, "verde": VERDE, "rojo": ROJO,
    "naranja": NARANJA, "morado": MORADO, "amarillo": AMARILLO, "rosa": ROSA,
}

# ── Tipografía (la referencia usa DejaVu Sans Bold) ──
FUENTE = "DejaVu Sans"

# ── Zonas de la pantalla (y en unidades) ──
Y_PILDORA = 5.9          # título de sección
Y_ESCENA = 2.0           # centro de la zona de dibujo
Y_ECUACIONES = -2.9      # primera línea de ecuaciones
Y_PILDORA_BAJA = -5.2    # píldora inferior; deja libre la franja de subtítulos (y < -6.1)
