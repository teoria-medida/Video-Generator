"""Piezas del diseño geometric_plane: texto serif, fórmulas, puntos, bolas, flechas, paneles con pestaña."""
import numpy as np
from manim import (
    DOWN, LEFT, ORIGIN, RIGHT, UP, Arrow, Circle, CurvedArrow, DashedVMobject, Dot, Line, MathTex,
    RoundedRectangle, Text, VGroup,
)

from .tema import AZUL, AZUL_CLARO, BLANCO, FUENTE, PANEL, TEAL, TEAL_CLARO

CLAROS = {AZUL: AZUL_CLARO, TEAL: TEAL_CLARO}


def claro(color):
    """Versión brillante de un color de la paleta (núcleo de trazos con brillo)."""
    return CLAROS.get(color, color)


def texto(s, size=34, color=BLANCO, slant="NORMAL", weight="NORMAL", fuente=FUENTE):
    return Text(s, font=fuente, font_size=size, color=color, slant=slant, weight=weight)


def tex(*partes, size=48, color=BLANCO, colores=None):
    """MathTex por partes; `colores` = {índice: color} o {"subcadena": color}."""
    m = MathTex(*partes, font_size=size, color=color)
    for k, c in (colores or {}).items():
        if isinstance(k, int):
            m[k].set_color(c)
        else:
            m.set_color_by_tex(k, c)
    return m


def ec(*partes, mapa=None, size=44, color=BLANCO):
    """Fórmula por trozos coloreados por su texto exacto: ec("d(", "y", ",", "x_0", ")", mapa={"y": DORADO}).
    Así cada símbolo conserva su color (ver la tabla de significado en DISENO.md)."""
    m = MathTex(*partes, font_size=size, color=color)
    for i, trozo in enumerate(partes):
        if mapa and trozo in mapa:
            m[i].set_color(mapa[trozo])
    return m


def alinear_en(lineas, indices):
    """Alinea una cadena de fórmulas por su relación (≤, <, =): `indices[k]` es la parte de la línea k
    que debe quedar en la misma columna que la de la primera línea."""
    x = lineas[0][indices[0]].get_left()[0]
    for ln, i in zip(lineas[1:], indices[1:]):
        ln.shift(RIGHT * (x - ln[i].get_left()[0]))
    return lineas


def brillo(mob, color, capas=((26, 0.05), (15, 0.09), (8, 0.18))):
    """Halo eléctrico: copias del trazo más gruesas y transparentes detrás del original."""
    halos = VGroup(*[mob.copy().set_fill(opacity=0).set_stroke(color, width=w, opacity=o) for w, o in capas])
    return VGroup(halos, mob)


class Punto(VGroup):
    """Punto con núcleo blanco o de color y halo suave."""

    def __init__(self, pos=ORIGIN, color=BLANCO, radio=0.075, **kw):
        halos = VGroup(*[Dot(pos, radius=radio * f, color=color, fill_opacity=o) for f, o in ((3.4, 0.07), (2.2, 0.16))])
        nucleo = Dot(pos, radius=radio, color=color)
        super().__init__(halos, nucleo, **kw)
        self.nucleo = nucleo

    @property
    def pos(self):
        return self.nucleo.get_center()


class Bola(VGroup):
    """Bola abierta: relleno translúcido, anillo interior tenue, halo y borde PUNTEADO (la frontera no es parte de la bola)."""

    def __init__(self, centro, radio, color=AZUL, relleno=0.16, punteada=True, n_guiones=None, **kw):
        centro = np.array(centro, dtype=float)
        disco = Circle(radius=radio, stroke_width=0, fill_color=color, fill_opacity=relleno).move_to(centro)
        interior = Circle(radius=radio * 0.82, stroke_color=claro(color), stroke_width=1.6,
                          stroke_opacity=0.35, fill_color=color, fill_opacity=relleno * 0.6).move_to(centro)
        borde = Circle(radius=radio, stroke_color=claro(color), stroke_width=3.2).move_to(centro)
        halo = VGroup(*[Circle(radius=radio, stroke_color=color, stroke_width=w, stroke_opacity=o).move_to(centro)
                        for w, o in ((28, 0.05), (16, 0.09), (8, 0.2))])
        if punteada:
            n = n_guiones or max(18, int(radio * 22))
            borde = DashedVMobject(borde, num_dashes=n, dashed_ratio=0.58)
        super().__init__(disco, interior, halo, borde, **kw)
        self.disco, self.interior, self.halo, self.borde = disco, interior, halo, borde
        self.color_base = color

    @property
    def centro(self):
        return self.disco.get_center()

    @property
    def radio(self):
        return self.disco.width / 2


def flecha(p1, p2, color=BLANCO, grosor=3.2, punta=0.2):
    """Flecha fina con punta pequeña (radios, desplazamientos)."""
    a = Arrow(np.array(p1, dtype=float), np.array(p2, dtype=float), buff=0, color=color, stroke_width=grosor,
              max_tip_length_to_length_ratio=0.5, tip_length=punta, max_stroke_width_to_length_ratio=20)
    return brillo(a, color, ((10, 0.08), (5, 0.18)))


def segmento(p1, p2, color=BLANCO, grosor=3.0, punteado=False):
    ln = Line(np.array(p1, dtype=float), np.array(p2, dtype=float), color=color, stroke_width=grosor)
    if punteado:
        ln = DashedVMobject(ln, num_dashes=max(6, int(ln.get_length() * 7)), dashed_ratio=0.55)
    return brillo(ln, color, ((10, 0.07), (5, 0.16)))


def senalador(desde, hacia, color=BLANCO, angulo=-0.9):
    """Flecha curva que señala de un rótulo a una figura (como en las láminas de referencia)."""
    return CurvedArrow(np.array(desde, dtype=float), np.array(hacia, dtype=float), angle=angulo,
                       color=color, stroke_width=2.6, tip_length=0.16)


class Panel(VGroup):
    """Recuadro de ecuaciones con borde fino de color y una pestaña con su rótulo ("Sea", "p.d.", "Lema")."""

    def __init__(self, ancho, alto, rotulo=None, color=AZUL, **kw):
        caja = RoundedRectangle(width=ancho, height=alto, corner_radius=0.16, stroke_color=color,
                                stroke_width=2.2, stroke_opacity=0.9, fill_color=PANEL, fill_opacity=0.82)
        halo = caja.copy().set_fill(opacity=0).set_stroke(color, width=10, opacity=0.1)
        partes = [halo, caja]
        self.pestana = None
        if rotulo:
            t = texto(rotulo, size=30, color=BLANCO)
            pest = RoundedRectangle(width=t.width + 0.5, height=t.height + 0.32, corner_radius=0.12,
                                    stroke_color=color, stroke_width=2.2, fill_color="#16283A", fill_opacity=1)
            pest.move_to(caja.get_corner(UP + LEFT) + RIGHT * (pest.width / 2 + 0.25))
            t.move_to(pest)
            self.pestana = VGroup(pest, t)
            partes.append(self.pestana)
        super().__init__(*partes, **kw)
        self.caja = caja


def check(pos=ORIGIN, color=TEAL, escala=1.0):
    from manim import VMobject
    v = VMobject(stroke_color=color, stroke_width=6)
    v.set_points_as_corners([[-0.22, 0.0, 0], [-0.06, -0.17, 0], [0.26, 0.22, 0]])
    return brillo(v.scale(escala).move_to(pos), color, ((14, 0.08), (7, 0.18)))


def apilar(*mobs, buff=0.3, alinear=LEFT):
    """Columna de líneas alineadas (por defecto a la izquierda)."""
    g = VGroup(*mobs).arrange(DOWN, buff=buff, aligned_edge=alinear)
    return g


__all__ = ["claro", "texto", "tex", "ec", "alinear_en", "brillo", "Punto", "Bola", "flecha", "segmento", "senalador", "Panel",
           "check", "apilar", "UP", "DOWN", "LEFT", "RIGHT"]
