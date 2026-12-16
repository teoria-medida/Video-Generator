"""Diseño «geometric_plane»: construcción geométrica en el plano, con brillo eléctrico, zoom de cámara y tipografía LaTeX.

Extraído de referencia/replicar_diseño.mp4 (solo estilo, paleta y efectos). Los sonidos son los SFX comunes del motor.

Uso en una escena:
    from disenos.geometric_plane import EscenaGeometrica
    from disenos.geometric_plane.componentes import Bola, Punto, Panel, tex, texto
    from disenos.geometric_plane.efectos import Laser, energia, estallar, particulas
    from disenos.geometric_plane.tema import AZUL, TEAL, AMBAR, DORADO
"""
import numpy as np
from manim import (
    DOWN, UP, FadeIn, FadeOut, ImageMobject, Line, Rectangle, Succession, VGroup, config, smooth,
)

from motor.escena_base import EscenaNarrada

from .componentes import Panel, texto
from .fondo import generar_fondo
from .tema import (
    ALTO_PX, ALTO_U, ANCHO_PX, ANCHO_U, AZUL, BLANCO, COLORES, FONDO, FONDO_BORDE, FUENTE_CAPS, Y_ECUACIONES,
    Y_TITULO,
)

# Capas (z_index): el dibujo vive en 0; lo fijo en pantalla va encima
CAPA_FONDO, CAPA_PANEL, CAPA_CABECERA, CAPA_TITULO, CAPA_FINAL = -10, 6, 8, 9, 12

NOMBRE = "geometric_plane"
config.background_color = FONDO

# Subtítulos: serif de LaTeX, la palabra dicha se enciende en teal. Colores ASS: &HAABBGGRR
ESTILO_SUBTITULOS = {
    "fuente": "Latin Modern Roman", "tamano": 74, "negrita": True, "cursiva": False, "espaciado": 0.5,
    "dicho": "&H00B5D65E",      # teal #5ED6B5
    "por_decir": "&H00EFECE9",  # blanco hueso #E9ECEF
    "contorno": "&H0016120E", "sombra": "&H8016120E", "grosor": 5, "sombra_px": 3, "margen_v": 130,
}

# Marca de agua un poco más pequeña, arriba a la izquierda, a la altura del título
LOGO = {"ancho": 0.10, "x": 0.03, "y_centro": 0.045, "opacidad": 0.8}

# Mezcla de sonido algo más cinematográfica: golpes con presencia, barridos discretos
GANANCIA_SFX = {"whoosh": -16, "despliegue": -12, "escalonado": -13, "impacto": -8, "caida": -7, "subida": -13,
                "ding": -13, "pop": -14}


class EscenaGeometrica(EscenaNarrada):
    """Escena con cámara móvil: el dibujo vive en coordenadas del plano y se puede hacer zoom sobre él;
    el fondo, el título y lo que se registre con `hud()` quedan fijos en pantalla."""

    COLORES = COLORES
    GANANCIA_SFX = GANANCIA_SFX

    def montar_fondo(self):
        self.titulo = None
        self.fondo = ImageMobject(generar_fondo(ANCHO_PX, ALTO_PX)).scale_to_fit_height(ALTO_U)
        # Banda oscura difusa detrás del título: lo que se amplía con zoom pasa por debajo
        tope = ALTO_U / 2
        self.cabecera = VGroup(*[
            Rectangle(width=ANCHO_U + 0.2, height=1.75 + 0.1 * i, stroke_width=0, fill_color=FONDO_BORDE, fill_opacity=0.075)
            .move_to([0, tope - (1.75 + 0.1 * i) / 2, 0]) for i in range(12)
        ])   # 12 capas tenues = degradado suave, sin borde visible
        self.add(self.hud(self.fondo, CAPA_FONDO), self.hud(self.cabecera, CAPA_CABECERA))

    # ── capa fija en pantalla (HUD) ──
    def hud(self, mob, capa=None):
        """Fija `mob` a la pantalla: sus coordenadas actuales se leen como coordenadas de pantalla
        (lienzo de ANCHO_U × 16 centrado en el origen: 9 × 16 o 28.4 × 16) y se mantienen aunque la cámara haga zoom o se mueva.
        `capa` (z_index) lo pone por encima del dibujo: CAPA_PANEL, CAPA_TITULO…"""
        if capa is not None:
            mob.set_z_index(capa)
        mob._hud_c = mob.get_center().copy()
        mob._hud_s = 1.0

        def seguir(m):
            f = self.camera.frame
            s = f.width / ANCHO_U
            if abs(s - m._hud_s) > 1e-9:
                m.scale(s / m._hud_s)
                m._hud_s = s
            m.move_to(f.get_center() + m._hud_c * s)

        mob.add_updater(seguir)
        seguir(mob)
        if not hasattr(self, "_huds"):
            self._huds = []
        self._huds.append(mob)
        return mob

    def _reubicar_hud(self):
        """Tras mover la cámara, recoloca también lo fijo que aún no está en escena (líneas por escribir)."""
        for m in getattr(self, "_huds", []):
            m.update()

    def soltar(self, mob):
        """Quita el anclaje de pantalla (por ejemplo, antes de animar su posición)."""
        mob.clear_updaters()
        return mob

    # ── cámara ──
    def zoom(self, centro, ancho=None, run_time=1.4, rate_func=smooth, sonido=True):
        """Mueve la cámara a `centro` (coordenadas del plano) con un ancho de cuadro `ancho` (ANCHO_U = sin zoom: 9 en 9:16, 28.4 en 16:9)."""
        f = self.camera.frame
        anim = f.animate(run_time=run_time, rate_func=rate_func).move_to(np.array(centro, dtype=float))
        if ancho is not None:
            anim = anim.set(width=ancho)
        if sonido:
            self.sfx("whoosh")
        self.play(anim)
        self._reubicar_hud()

    def a_pantalla(self, p):
        """Coordenadas del plano → coordenadas de pantalla (para colocar HUD junto a una figura)."""
        f = self.camera.frame
        return (np.array(p, dtype=float) - f.get_center()) / (f.width / ANCHO_U)

    def de_pantalla(self, p):
        f = self.camera.frame
        return f.get_center() + np.array(p, dtype=float) * (f.width / ANCHO_U)

    # ── títulos ──
    def titulo_principal(self, linea1, linea2=None, y=5.6, size=50):
        """Título de portada en versalitas (como el de la referencia). Devuelve el grupo (ya fijado en pantalla)."""
        lineas = [texto(linea1, size=size, fuente=FUENTE_CAPS, slant="ITALIC")]
        if linea2:
            lineas.append(texto(linea2, size=size, fuente=FUENTE_CAPS, slant="ITALIC"))
        g = VGroup(*lineas).arrange(DOWN, buff=0.12).move_to([0, y, 0])
        if g.width > ANCHO_U - 1.0:
            g.scale_to_fit_width(ANCHO_U - 1.0)
        return self.hud(g, CAPA_TITULO)

    def cambiar_seccion(self, titulo, color, run_time=0.7):
        """Título de sección en serif blanco con una línea fina del color del beat debajo."""
        t = texto(titulo, size=40, color=BLANCO)
        if t.width > ANCHO_U - 2.4:
            t.scale_to_fit_width(ANCHO_U - 2.4)
        raya = Line([-0.5, 0, 0], [0.5, 0, 0], stroke_color=color, stroke_width=3).set_width(min(t.width * 0.6, 3.5))
        nuevo = VGroup(t, raya).arrange(DOWN, buff=0.14).move_to([0, Y_TITULO, 0])
        self.hud(nuevo, CAPA_TITULO)
        self.sfx("whoosh")
        entra = FadeIn(nuevo, shift=UP * 0.25, run_time=run_time * 0.6)
        if self.titulo is not None:   # primero se va el anterior, luego entra el nuevo: nunca se enciman
            self.play(Succession(FadeOut(self.titulo, shift=UP * 0.25, run_time=run_time * 0.4), entra))
        else:
            self.play(entra)
        self.titulo = nuevo

    # ── panel de ecuaciones (fijo en pantalla, por encima del dibujo) ──
    def panel(self, contenido, rotulo=None, color=AZUL, y=None, ancho=8.3, alto=None, run_time=0.5, sonido=True, x=0.0):
        """Cambia el panel de ecuaciones: se va el anterior (con sus líneas) y entra la caja nueva, vacía.
        `contenido` es un VGroup ya armado (líneas alineadas); se centra en la caja y cada línea queda
        fija en pantalla, lista para aparecer con Write/FadeIn. Devuelve `contenido`.
        `x` desplaza la caja (en 16:9, p. ej. x=7 deja el dibujo a la izquierda y las ecuaciones a la derecha)."""
        y = Y_ECUACIONES - 0.15 if y is None else y
        extra = 0.45 if rotulo else 0.0
        alto = alto or max(1.4, contenido.height + 0.9 + extra)
        caja = Panel(ancho, alto, rotulo, color).move_to([x, y, 0])
        if contenido.width > ancho - 0.6:
            contenido.scale_to_fit_width(ancho - 0.6)
        contenido.move_to(caja.caja.get_center() + DOWN * extra / 2)
        self.hud(caja, CAPA_PANEL)
        for ln in contenido:
            self.hud(ln, CAPA_PANEL + 1)
        anims = [FadeIn(caja, shift=UP * 0.2, run_time=run_time)]
        viejo = getattr(self, "_panel", None)
        if viejo is not None:
            anims.insert(0, FadeOut(viejo, run_time=run_time * 0.7))
        if sonido:
            self.sfx("despliegue")
        self.play(*anims)
        # el grupo "viejo" incluye las líneas que estén en escena en ese momento
        self._panel = VGroup(caja, contenido)
        return contenido
