"""Diseño «pacman»: noche neón, píldoras de sección, DejaVu Sans Bold y subtítulos karaoke cian.

Uso en una escena:
    from disenos.pacman import EscenaPacman
    from disenos.pacman.componentes import Panel, Punto, ecuacion, neon, texto
    from disenos.pacman.tema import CIAN, VERDE, Y_ECUACIONES
"""
from manim import DOWN, UP, FadeIn, FadeOut, ImageMobject, Succession, config
from manim.utils.rate_functions import ease_out_back

from motor.escena_base import EscenaNarrada

from .componentes import Pildora
from .fondo import generar_fondo
from .tema import ALTO_PX, ALTO_U, ANCHO_PX, COLORES, FONDO, Y_PILDORA

NOMBRE = "pacman"
config.background_color = FONDO

# Estilo de los subtítulos (.ass). Colores en formato ASS: &HAABBGGRR
ESTILO_SUBTITULOS = {
    "fuente": "DejaVu Sans", "tamano": 58, "negrita": True,
    "dicho": "&H00EED322",      # cian: la palabra que ya se dijo
    "por_decir": "&H00F9F5F1",  # blanco
    "contorno": "&H00180A07", "sombra": "&HA0180A07", "grosor": 6, "sombra_px": 2, "margen_v": 140,
}


class EscenaPacman(EscenaNarrada):
    COLORES = COLORES

    def montar_fondo(self):
        self.pildora = None
        self.fondo = ImageMobject(generar_fondo(ANCHO_PX, ALTO_PX)).scale_to_fit_height(ALTO_U)
        self.add(self.fondo)

    def cambiar_seccion(self, titulo, color):
        self.cambiar_pildora(titulo, color)

    def cambiar_pildora(self, txt, color, run_time=0.6):
        nueva = Pildora(txt, color).move_to([0, Y_PILDORA, 0])
        self.sfx("whoosh", ganancia=-19)   # cada cambio de sección lleva un barrido suave
        anims = []
        if self.pildora is not None:
            anims.append(FadeOut(self.pildora, shift=UP * 0.4, run_time=run_time * 0.5))
        anims.append(FadeIn(nueva, shift=DOWN * 0.3, scale=0.85, rate_func=ease_out_back, run_time=run_time))
        self.play(Succession(*anims) if len(anims) > 1 else anims[0])
        self.pildora = nueva


# Alias para escenas escritas antes de la separación por diseños
EscenaNarradaPacman = EscenaPacman
