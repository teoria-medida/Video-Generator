"""Piezas visuales con el look de la referencia: píldoras, etiquetas, cotas, paneles, marcas, neón."""
import numpy as np
from manim import (
    BOLD, DOWN, LEFT, ORIGIN, RIGHT, UP, Circle, DashedLine, Dot, Line, MathTex, Rectangle,
    RoundedRectangle, Text, VGroup, VMobject,
)

from .tema import (
    BLANCO, CIAN, FAROLA, FONDO_PANEL, FUENTE, ROJO, VERDE,
)


def texto(s, size=30, color=BLANCO, weight=BOLD):
    return Text(s, font=FUENTE, weight=weight, font_size=size, color=color)


def neon(mob, color, capas=((14, 0.08), (7, 0.18))):
    """Halo: copias del trazo más gruesas y transparentes detrás del original."""
    halos = VGroup(*[
        mob.copy().set_fill(opacity=0).set_stroke(color, width=w, opacity=o) for w, o in capas
    ])
    return VGroup(halos, mob)


class Pildora(VGroup):
    """Título de sección: caja redondeada oscura con borde y texto del mismo color."""

    def __init__(self, txt, color=CIAN, size=30, **kw):
        t = texto(txt.upper(), size=size, color=color)
        caja = RoundedRectangle(
            width=t.width + 0.75, height=t.height + 0.55, corner_radius=0.22,
            fill_color=FONDO_PANEL, fill_opacity=0.94, stroke_color=color, stroke_width=3,
        )
        halo = caja.copy().set_fill(opacity=0).set_stroke(color, width=12, opacity=0.14)
        super().__init__(halo, caja, t, **kw)
        self.color_base = color


class Etiqueta(VGroup):
    """`A (0, 15)`: letra de color y coordenadas en blanco sobre un fondo oscuro tenue."""

    def __init__(self, letra, coords="", color=CIAN, size=28, **kw):
        partes = [texto(letra, size=size, color=color)]
        if coords:
            partes.append(texto(coords, size=size, color=BLANCO))
        fila = VGroup(*partes).arrange(RIGHT, buff=0.12)
        fondo = RoundedRectangle(
            width=fila.width + 0.2, height=fila.height + 0.16, corner_radius=0.06,
            fill_color=FONDO_PANEL, fill_opacity=0.72, stroke_width=0,
        ).move_to(fila)
        super().__init__(fondo, fila, **kw)


class Punto(VGroup):
    def __init__(self, pos=ORIGIN, color=BLANCO, radio=0.075, **kw):
        halo = Dot(pos, radius=radio * 2.6, color=color, fill_opacity=0.16)
        nucleo = Dot(pos, radius=radio, color=color)
        super().__init__(halo, nucleo, **kw)


class Cota(VGroup):
    """Medida punteada con etiqueta (`24 m`), desplazada hacia `lado`."""

    def __init__(self, p1, p2, etiqueta, color=BLANCO, lado=UP, sep=0.28, size=26, **kw):
        p1, p2 = np.array(p1, dtype=float), np.array(p2, dtype=float)
        linea = DashedLine(p1, p2, dash_length=0.09, dashed_ratio=0.55, color=color, stroke_width=3)
        lab = texto(etiqueta, size=size, color=color)
        lab.move_to((p1 + p2) / 2 + np.array(lado) * sep)
        super().__init__(linea, lab, **kw)
        self.linea, self.etiqueta = linea, lab


def check(pos=ORIGIN, color=VERDE, escala=1.0):
    v = VMobject(stroke_color=color, stroke_width=7)
    v.set_points_as_corners([[-0.22, 0.0, 0], [-0.06, -0.17, 0], [0.26, 0.22, 0]])
    return neon(v.scale(escala).move_to(pos), color)


def cruz(pos=ORIGIN, color=ROJO, escala=1.0):
    a = Line([-0.2, -0.2, 0], [0.2, 0.2, 0], stroke_color=color, stroke_width=7)
    b = Line([-0.2, 0.2, 0], [0.2, -0.2, 0], stroke_color=color, stroke_width=7)
    return neon(VGroup(a, b).scale(escala).move_to(pos), color)


class Panel(VGroup):
    """Panel de zoom: caja con borde de color y título `ZOOM · …` arriba a la izquierda."""

    def __init__(self, titulo, ancho=6.0, alto=3.2, color=CIAN, **kw):
        caja = RoundedRectangle(
            width=ancho, height=alto, corner_radius=0.2, fill_color=FONDO_PANEL,
            fill_opacity=0.96, stroke_color=color, stroke_width=3,
        )
        halo = caja.copy().set_fill(opacity=0).set_stroke(color, width=12, opacity=0.14)
        tit = texto(titulo.upper(), size=22, color=color).next_to(caja.get_corner(UP + LEFT), DOWN + RIGHT, buff=0.2)
        super().__init__(halo, caja, tit, **kw)
        self.caja, self.titulo = caja, tit


def ecuacion(*partes, colores=None, size=46):
    """MathTex por partes; `colores` = {índice: color}. Las partes sin color van en blanco."""
    m = MathTex(*partes, font_size=size, color=BLANCO)
    for i, c in (colores or {}).items():
        m[i].set_color(c)
    return m


def taxi(color=FAROLA, largo=0.52):
    """Taxi visto desde arriba; el frente apunta a +x."""
    k = largo / 0.52
    cuerpo = RoundedRectangle(width=0.52, height=0.3, corner_radius=0.08, fill_color=color,
                              fill_opacity=1, stroke_color="#FFF3C4", stroke_width=1.5)
    parabrisas = RoundedRectangle(width=0.09, height=0.22, corner_radius=0.03, fill_color="#1B2238",
                                  fill_opacity=1, stroke_width=0).shift(RIGHT * 0.12)
    techo = Rectangle(width=0.16, height=0.22, fill_color="#E0A800", fill_opacity=1, stroke_width=0).shift(LEFT * 0.04)
    letrero = Rectangle(width=0.05, height=0.15, fill_color=BLANCO, fill_opacity=1, stroke_width=0).shift(LEFT * 0.04)
    faros = VGroup(*[Dot([0.26, y, 0], radius=0.03, color="#FFFBEA") for y in (0.09, -0.09)])
    luz = VGroup(*[Dot([0.3, y, 0], radius=0.05, color=FAROLA, fill_opacity=0.35) for y in (0.09, -0.09)])
    t = VGroup(luz, cuerpo, parabrisas, techo, letrero, faros).scale(k)
    t.angulo = 0.0
    return t


def dron(color=CIAN, tam=0.62):
    """Dron cuadricóptero visto desde arriba, con halo."""
    brazos = VGroup(*[Line(ORIGIN, [np.cos(a), np.sin(a), 0]) for a in np.pi / 4 + np.arange(4) * np.pi / 2])
    brazos.set_stroke(BLANCO, width=3).scale(0.28)
    rotores = VGroup(*[
        Circle(radius=0.12, stroke_color=color, stroke_width=3).move_to(b.get_end()) for b in brazos
    ])
    cuerpo = RoundedRectangle(width=0.2, height=0.2, corner_radius=0.05, fill_color=BLANCO,
                              fill_opacity=1, stroke_width=0)
    halo = Dot(radius=0.42, color=color, fill_opacity=0.12)
    d = VGroup(halo, brazos, neon(rotores, color, ((8, 0.15),)), cuerpo).scale(tam / 0.62)
    return d
