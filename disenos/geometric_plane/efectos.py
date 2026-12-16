"""Efectos animados del diseño geometric_plane: energía eléctrica, láser, destello y estallido de partículas.

Todos son deterministas (semilla fija) para que el preview y el final se vean igual.
"""
import numpy as np
from manim import (
    LEFT, ORIGIN, RIGHT, UP, Animation, Circle, Dot, Ellipse, Line, Rectangle, UpdateFromAlphaFunc, VGroup,
    VMobject, rate_functions,
)

from .componentes import claro
from .tema import AMBAR, AZUL, BLANCO, CIAN, DORADO

_rng = np.random.default_rng(11)


# ── energía alrededor de un círculo ──
def _anillo_irregular(centro, radio, t, amp, semilla):
    rng = np.random.default_rng(semilla + int(t * 24))           # cambia ~24 veces por segundo: parpadeo
    th = np.linspace(0, 2 * np.pi, 220)
    ruido = (0.55 * np.sin(5 * th + 2.3 * t) + 0.35 * np.sin(13 * th - 3.1 * t + 1.0)
             + 0.25 * np.sin(29 * th + 5.7 * t))
    picos = rng.normal(0, 0.45, th.size) * (rng.random(th.size) < 0.18)
    r = radio * (1 + amp * (ruido + picos))
    pts = np.stack([centro[0] + r * np.cos(th), centro[1] + r * np.sin(th), np.zeros_like(th)], axis=1)
    return pts


def energia(bola, color=None, amp=0.018, opacidad=0.6, semilla=0):
    """Chispa eléctrica que tiembla sobre el borde de una Bola (o de cualquier círculo con .disco).

    Devuelve un VMobject con updater: agrégalo con self.add(...) o FadeIn.
    """
    color = claro(color or getattr(bola, "color_base", AZUL))
    ref = getattr(bola, "disco", bola)
    chispa = VMobject(stroke_color=color, stroke_width=1.8, stroke_opacity=opacidad)
    chispa._t = 0.0

    def upd(m, dt):
        m._t += dt
        c, r = ref.get_center(), ref.width / 2
        m.set_points_as_corners(_anillo_irregular(c, r, m._t, amp, semilla))

    upd(chispa, 0)
    chispa.add_updater(upd)
    return chispa


# ── láser / rebanada eléctrica ──
class Laser(VGroup):
    """Línea brillante con un filamento eléctrico que tiembla (las "rebanadas" de la referencia)."""

    def __init__(self, p1, p2, color=AMBAR, grosor=3.0, semilla=1, **kw):
        p1, p2 = np.array(p1, dtype=float), np.array(p2, dtype=float)
        base = Line(p1, p2)
        halos = VGroup(*[base.copy().set_stroke(color, width=w, opacity=o) for w, o in ((34, 0.05), (18, 0.1), (9, 0.22))])
        nucleo = base.copy().set_stroke(claro(color) if color != AMBAR else "#FFE3B8", width=grosor)
        filamento = VMobject(stroke_color=BLANCO, stroke_width=1.4, stroke_opacity=0.75)
        super().__init__(halos, nucleo, filamento, **kw)
        self.nucleo, self.filamento = nucleo, filamento
        self._t, self._semilla = 0.0, semilla
        filamento.add_updater(self._temblar)
        self._temblar(filamento, 0)

    def _temblar(self, m, dt):
        self._t += dt
        a, b = self.nucleo.get_start(), self.nucleo.get_end()
        largo = np.linalg.norm(b - a)
        if largo < 1e-6:
            return
        n = max(8, int(largo * 14))
        u = (b - a) / largo
        perp = np.array([-u[1], u[0], 0])
        rng = np.random.default_rng(self._semilla + int(self._t * 30))
        s = np.linspace(0, 1, n)
        desv = rng.normal(0, 0.035, n) * np.sin(np.pi * s) ** 0.3
        pts = a + np.outer(s, b - a) + np.outer(desv, perp)
        m.set_points_as_corners(pts)


# ── destello (lens flare) ──
def destello(centro=ORIGIN, color=DORADO, radio=0.6):
    """Núcleo de luz con halo y una raya horizontal. Úsalo con FadeIn(scale=…) y FadeOut."""
    c = np.array(centro, dtype=float)
    halos = VGroup(*[Dot(c, radius=radio * f, color=color, fill_opacity=o)
                     for f, o in ((3.2, 0.05), (2.0, 0.1), (1.2, 0.2), (0.6, 0.45))])
    nucleo = Dot(c, radius=radio * 0.25, color="#FFF6E0")
    raya = VGroup(*[Ellipse(width=radio * w, height=radio * h, stroke_width=0, fill_color=color, fill_opacity=o).move_to(c)
                    for w, h, o in ((14, 0.12, 0.25), (8, 0.06, 0.5))])
    return VGroup(halos, raya, nucleo)


# ── estallido de partículas ──
def particulas(centro=ORIGIN, n=150, colores=(DORADO, DORADO, DORADO, CIAN, "#DDE8F0"), semilla=5):
    """Partículas (pequeñas rayitas) listas para `estallar`. Cada una guarda su dirección y velocidad."""
    rng = np.random.default_rng(semilla)
    c = np.array(centro, dtype=float)
    grupo = VGroup()
    for _ in range(n):
        ang = rng.uniform(0, 2 * np.pi)
        largo = rng.uniform(0.06, 0.2)
        p = Rectangle(width=largo, height=largo * rng.uniform(0.3, 0.5), stroke_width=0,
                      fill_color=colores[rng.integers(len(colores))], fill_opacity=1)
        p.rotate(ang).move_to(c)
        p._dir = np.array([np.cos(ang), np.sin(ang), 0])
        p._dist = rng.uniform(1.2, 5.2) * rng.choice([1, 1, 1, 0.5])
        p._op = rng.uniform(0.55, 1.0)
        grupo.add(p)
    grupo._centro = c
    return grupo


def estallar(grupo, run_time=1.6):
    """Las partículas salen disparadas desde el centro y quedan flotando tenues."""
    c = grupo._centro

    def actualizar(g, alpha):
        a = rate_functions.ease_out_expo(alpha) if hasattr(rate_functions, "ease_out_expo") else rate_functions.smooth(alpha)
        for p in g:
            p.move_to(c + p._dir * p._dist * a)
            p.set_fill(opacity=p._op * (0.25 + 0.75 * (1 - alpha) ** 0.6) if alpha > 0.02 else p._op)
    return UpdateFromAlphaFunc(grupo, actualizar, run_time=run_time)


def flotar(grupo, velocidad=0.08):
    """Updater: deriva lenta hacia afuera de las partículas después del estallido."""
    def upd(g, dt):
        for p in g:
            p.shift(p._dir * velocidad * dt)
    grupo.add_updater(upd)
    return grupo


__all__ = ["energia", "Laser", "destello", "particulas", "estallar", "flotar"]
