"""Bolas abiertas y conjuntos abiertos — topología de espacios métricos.

Diseño: pacman (bloque JSON de narrativa_topologia-espacios-metricos.md)
Vista previa:  .venv/bin/python setup/herramientas/producir.py topologia-espacios-metricos --calidad preview
Final:         .venv/bin/python setup/herramientas/producir.py topologia-espacios-metricos --reusar-audio
"""
import random
import sys
from pathlib import Path

import numpy as np

RAIZ = next(p for p in Path(__file__).resolve().parents if (p / "disenos").is_dir())
sys.path.insert(0, str(RAIZ))

from manim import (  # noqa: E402
    DOWN, LEFT, PI, RIGHT, UP, Arrow, Circle, Circumscribe, Create, DashedLine, DashedVMobject, FadeIn,
    FadeOut, Flash, GrowArrow, GrowFromCenter, Indicate, LaggedStart, Line, MathTex, Polygon,
    ReplacementTransform, RoundedRectangle, Square, Succession, Transform, ValueTracker, VGroup,
    VMobject, Write, always_redraw, logger, smooth,
)

from disenos.pacman.componentes import Panel, Pildora, Punto, check, cruz, ecuacion, neon, texto  # noqa: E402
from disenos.pacman import EscenaPacman  # noqa: E402
from disenos.pacman.tema import (  # noqa: E402
    AMARILLO, AZUL, BLANCO, CIAN, FONDO, FONDO_PANEL, GRIS, MORADO, NARANJA, ROJO, ROSA, TEAL, VERDE,
    Y_ECUACIONES, Y_PILDORA_BAJA,
)

ANCHO_MAX = 8.3


# ── piezas ──
def bola(c, r, color=CIAN, relleno=0.14):
    """Bola abierta: disco tenue con borde punteado (el borde no pertenece)."""
    c = np.array(c, dtype=float)
    fondo = Circle(radius=r).move_to(c).set_fill(color, relleno).set_stroke(width=0)
    borde = DashedVMobject(Circle(radius=r, stroke_color=color, stroke_width=4).move_to(c),
                           num_dashes=max(10, int(26 * r)))
    return VGroup(fondo, neon(borde, color, ((10, 0.10),)))


def eq(*partes, colores=None, size=46, y=Y_ECUACIONES):
    m = ecuacion(*partes, colores=colores, size=size)
    if m.width > ANCHO_MAX:
        m.scale_to_fit_width(ANCHO_MAX)
    return m.move_to([0, y, 0])


def tex(s, color=BLANCO, size=38):
    return MathTex(s, color=color, font_size=size)


def pildora_baja(txt, color):
    return Pildora(txt, color, size=26).move_to([0, Y_PILDORA_BAJA, 0])


def trazo(fn, xs, color, ancho=5):
    return VMobject(stroke_color=color, stroke_width=ancho).set_points_as_corners([[x, fn(x), 0] for x in xs])


def superelipse(p, centro, radio, color):
    """|x|^p + |y|^p = radio^p."""
    t = np.linspace(0, 2 * PI, 360)
    c, s = np.cos(t), np.sin(t)
    x = np.sign(c) * np.abs(c) ** (2 / p)
    y = np.sign(s) * np.abs(s) ** (2 / p)
    pts = np.c_[x * radio, y * radio, np.zeros_like(x)] + centro
    return VMobject(stroke_color=color, stroke_width=5).set_points_as_corners(pts)


def puntos_sueltos(n, semilla, centro, sep=1.05, x=(-3.6, 3.6), y=(-0.7, 4.7)):
    rnd = random.Random(semilla)
    pos = [np.array(centro, dtype=float)]
    while len(pos) < n:
        p = np.array([rnd.uniform(*x), rnd.uniform(*y), 0.0])
        if all(np.linalg.norm(p - q) > sep for q in pos):
            pos.append(p)
    return pos


class BolasAbiertas(EscenaPacman):
    carpeta = Path(__file__).resolve().parent

    # ── utilidades ──
    def hasta(self, palabra, ocurrencia=1, adelanto=0.08):
        """Espera a que la voz llegue a `palabra` dentro del beat actual."""
        if self._n not in self.manifest:
            return
        from subtitulos import _norm
        buscada, vistas = _norm(palabra), 0
        for w in self.manifest[self._n]["palabras"]:
            if _norm(w["texto"]) == buscada:
                vistas += 1
                if vistas == ocurrencia:
                    falta = self._inicio + w["t"] - adelanto - self.t
                    if falta > 0.02:
                        self.wait(falta)
                    return
        logger.warning(f"hasta: no encontré '{palabra}' ({ocurrencia}) en el beat {self._n}")

    def limpiar(self, run_time=0.4):
        quedan = {id(self.fondo), id(self.pildora)}
        sobrantes = [m for m in self.mobjects if id(m) not in quedan]
        for m in sobrantes:
            m.clear_updaters()
        if sobrantes:
            self.play(*[FadeOut(m, shift=DOWN * 0.15) for m in sobrantes], run_time=run_time)

    def sacudir(self, fuerza=0.09):
        f = self.camera.frame
        c = f.get_center()
        self.play(Succession(*[f.animate(run_time=0.05).move_to(c + np.array([dx, dy, 0]) * fuerza)
                               for dx, dy in [(1, 0.5), (-1, -0.3), (0.7, -0.6), (-0.5, 0.4), (0, 0)]]))

    def construct(self):
        self.gancho()
        self.definicion()
        self.normado()
        self.discreta()
        self.normas_p()
        self.uniforme()
        self.conjunto_abierto()
        self.intervalos()
        self.metrica_decide()
        self.reto()

    # ═══ 1 · GANCHO ═══
    def gancho(self):
        self.beat(1)
        C, R = np.array([0, 2.4, 0]), 2.1
        circ = neon(Circle(radius=R, stroke_color=CIAN, stroke_width=5).move_to(C), CIAN)
        cuad = neon(Square(2 * R, stroke_color=NARANJA, stroke_width=5).move_to(C), NARANJA)
        romb = neon(Square(R * np.sqrt(2), stroke_color=ROSA, stroke_width=5).rotate(PI / 4).move_to(C), ROSA)
        centro = Punto(C, AZUL)
        titulo = texto("BOLAS ABIERTAS", 58, BLANCO).move_to([0, Y_ECUACIONES - 0.3, 0])
        sub = texto("y conjuntos abiertos", 34, GRIS).next_to(titulo, DOWN, buff=0.35)
        self.sfx("pop")
        self.play(GrowFromCenter(centro), Create(circ), run_time=0.9)
        self.hasta("depende")
        self.sfx("whoosh")
        self.play(ReplacementTransform(circ, cuad), run_time=0.7)
        self.sfx("whoosh")
        self.play(ReplacementTransform(cuad, romb), run_time=0.7)
        self.hasta("hoy")
        self.sfx("impacto")
        self.play(FadeIn(titulo, scale=1.25), run_time=0.5)
        self.play(FadeIn(sub, shift=UP * 0.2), run_time=0.5)
        self.play(Indicate(titulo, color=CIAN, scale_factor=1.08), run_time=self.restante(0.4))
        self.cerrar_beat()

    # ═══ 2 · BOLA ABIERTA ═══
    def definicion(self):
        self.beat(2)
        self.limpiar()
        C, R = np.array([0, 2.2, 0]), 2.0
        b = bola(C, R)
        x0 = Punto(C, AZUL)
        lx0 = tex("x_0", AZUL).next_to(C, DOWN + LEFT, buff=0.12)
        extremo = C + R * np.array([np.cos(0.5), np.sin(0.5), 0])
        rad = Line(C, extremo, color=AMARILLO, stroke_width=5)
        lr = tex("r", AMARILLO).move_to(rad.get_center() + np.array([-0.15, 0.32, 0]))
        self.sfx("pop")
        self.play(GrowFromCenter(x0), FadeIn(lx0), run_time=0.5)
        self.hasta("radio")
        self.sfx("despliegue")
        self.play(Create(rad), FadeIn(lr), FadeIn(b, scale=0.3), run_time=0.9)
        e = eq("B_r(x_0)", "=", r"\{\, x \in X :", "d(x, x_0)", "<", "r", r"\,\}",
               colores={0: CIAN, 5: AMARILLO})
        self.play(Write(e), run_time=1.1)
        self.hasta("puntos")
        dentro = VGroup(*[Punto(C + np.array([*p, 0]), VERDE, 0.065)
                          for p in [(-1.0, 0.6), (0.9, -0.8), (0.2, 1.3), (-0.6, -1.1)]])
        fuera = VGroup(*[Punto(C + np.array([*p, 0]), ROJO, 0.065)
                         for p in [(2.7, 1.0), (-2.8, -0.4), (1.9, -1.9)]])
        self.sfx("escalonado", n=4, duracion=0.6)
        self.play(LaggedStart(*[GrowFromCenter(d) for d in dentro], lag_ratio=0.2), run_time=0.6)
        self.play(LaggedStart(*[GrowFromCenter(d) for d in fuera], lag_ratio=0.2), run_time=0.5)
        self.hasta("borde")
        pb = C + R * np.array([np.cos(2.4), np.sin(2.4), 0])
        hueco = Circle(radius=0.11, stroke_color=ROJO, stroke_width=4).move_to(pb).set_fill(FONDO, 1)
        baja = pildora_baja("EL BORDE NO ENTRA", ROJO)
        self.sfx("error")
        self.play(GrowFromCenter(hueco), Indicate(e[4], color=ROJO, scale_factor=1.5), run_time=0.6)
        self.play(FadeIn(baja, shift=UP * 0.2), run_time=self.restante(0.4))
        self.cerrar_beat()

    # ═══ 3 · ESPACIO NORMADO ═══
    def normado(self):
        self.beat(3)
        self.limpiar()
        O, X0, R = np.array([-2.3, 0.3, 0]), np.array([1.6, 3.4, 0]), 1.05
        ejes = VGroup(Line(O + LEFT * 1.9, O + RIGHT * 6.3), Line(O + DOWN * 1.7, O + UP * 4.8)).set_stroke(GRIS, 2.5, 0.7)
        b0 = bola(O, R)
        l0 = tex("B_r(0)", CIAN, 34).next_to(b0, DOWN, buff=0.12)
        self.play(Create(ejes), run_time=0.5)
        self.hasta("origen")
        self.sfx("pop")
        self.play(FadeIn(b0, scale=0.5), Write(l0), run_time=0.7)
        self.hasta("cualquier")
        vec = Arrow(O, X0, buff=0, color=AZUL, stroke_width=5, max_tip_length_to_length_ratio=0.07)
        lv = tex("x_0", AZUL, 36).move_to(vec.get_center() + np.array([-0.35, 0.3, 0]))
        self.play(GrowArrow(vec), FadeIn(lv), run_time=0.6)
        copia = b0.copy()
        self.sfx("whoosh")
        self.play(copia.animate.move_to(X0), run_time=0.9)
        lX = tex("B_r(x_0)", CIAN, 34).next_to(copia, RIGHT, buff=0.1)
        e = eq("B_r(x_0)", "=", "x_0", "+", "B_r(0)", colores={0: CIAN, 2: AZUL, 4: CIAN}, size=54)
        self.sfx("tic")
        self.play(GrowFromCenter(Punto(X0, AZUL)), Write(lX), Write(e), run_time=0.9)
        baja = pildora_baja("SOLO HAY QUE TRASLADAR", AZUL)
        self.sfx("ding")
        self.play(FadeIn(baja, shift=UP * 0.2), Circumscribe(e, color=CIAN), run_time=self.restante(0.5))
        self.cerrar_beat()

    # ═══ 4 · MÉTRICA DISCRETA ═══
    def discreta(self):
        self.beat(4)
        self.limpiar()
        C = np.array([0, 2.1, 0])
        pos = puntos_sueltos(13, 8, C)[1:]
        puntos = VGroup(*[Punto(p, BLANCO, 0.07) for p in pos])
        pc = Punto(C, AZUL, 0.09)
        lc = tex("x_0", AZUL, 34).next_to(C, DOWN, buff=0.22)
        self.sfx("escalonado", n=8, duracion=0.8)
        self.play(LaggedStart(*[GrowFromCenter(p) for p in puntos], lag_ratio=0.06),
                  GrowFromCenter(pc), FadeIn(lc), run_time=0.9)
        e1 = eq(r"d(x,y) =", r"\begin{cases} 0, & x = y \\ 1, & x \neq y \end{cases}", size=44)
        self.play(Write(e1), run_time=1.0)
        self.hasta("uno", 1)
        cercanos = sorted(pos, key=lambda p: np.linalg.norm(p - C))[:5]
        lineas = VGroup(*[DashedLine(C, p, dash_length=0.1, color=AMARILLO, stroke_width=2.5) for p in cercanos])
        unos = VGroup(*[texto("1", 22, AMARILLO).move_to((C + p) / 2 + UP * 0.2) for p in cercanos])
        self.sfx("tic")
        self.play(Create(lineas), FadeIn(unos), run_time=0.6)
        self.hasta("radio")
        anillo = bola(C, 0.42)
        e2 = eq(r"r \le 1", r"\;\Rightarrow\;", r"B_r(x_0) = \{x_0\}", colores={0: AMARILLO, 2: CIAN})
        self.play(FadeOut(lineas), FadeOut(unos), FadeOut(e1), run_time=0.4)
        self.hasta("centro")
        self.sfx("pop")
        self.play(FadeIn(anillo, scale=0.4), Write(e2), *[p.animate.set_color(GRIS) for p in puntos], run_time=0.8)
        self.hasta("todo")
        caja = RoundedRectangle(width=8.2, height=6.3, corner_radius=0.5).move_to([0, 2.0, 0])
        todo = VGroup(caja.copy().set_fill(CIAN, 0.08).set_stroke(width=0),
                      neon(DashedVMobject(caja.copy().set_stroke(CIAN, 4), num_dashes=70), CIAN, ((10, 0.1),)))
        e3 = eq(r"r > 1", r"\;\Rightarrow\;", r"B_r(x_0) = X", colores={0: AMARILLO, 2: CIAN})
        self.sfx("impacto")
        self.play(ReplacementTransform(anillo, todo), *[p.animate.set_color(CIAN) for p in puntos],
                  ReplacementTransform(e2, e3), run_time=0.8)
        self.play(Indicate(e3, color=CIAN, scale_factor=1.08), run_time=self.restante(0.4))
        self.cerrar_beat()

    # ═══ 5 · NORMAS p ═══
    def normas_p(self):
        self.beat(5)
        self.limpiar()
        C, R = np.array([0, 2.1, 0]), 2.3
        ejes = VGroup(Line(C + LEFT * 3.4, C + RIGHT * 3.4), Line(C + DOWN * 3.0, C + UP * 3.0)).set_stroke(GRIS, 2.5, 0.6)
        e = eq(r"\|x\|_p", "=", r"\big(|x_1|^p + |x_2|^p\big)^{1/p}", colores={0: AMARILLO})
        leyenda = VGroup(tex("p=1", ROSA), tex("p=2", VERDE), tex(r"p=\infty", NARANJA)).arrange(RIGHT, buff=1.0)
        leyenda.move_to([0, Y_ECUACIONES - 1.3, 0])
        self.play(Create(ejes), Write(e), run_time=1.0)
        formas = [neon(superelipse(1, C, R, ROSA), ROSA), neon(superelipse(2, C, R, VERDE), VERDE),
                  neon(Square(2 * R, stroke_color=NARANJA, stroke_width=5).move_to(C), NARANJA)]
        self.hasta("uno")
        self.sfx("pop")
        self.play(Create(formas[0]), FadeIn(leyenda[0], scale=0.8), run_time=0.7)
        self.hasta("dos")
        self.sfx("pop")
        self.play(Create(formas[1]), FadeIn(leyenda[1], scale=0.8), run_time=0.7)
        self.hasta("infinito")
        self.sfx("subida", d=0.9)
        self.hasta("cuadrado")
        self.sfx("caida")
        self.play(Create(formas[2]), FadeIn(leyenda[2], scale=0.8), Flash(C + np.array([R, R, 0]), color=NARANJA),
                  run_time=0.6)
        p = ValueTracker(1.0)
        barrido = always_redraw(lambda: superelipse(p.get_value(), C, R, AMARILLO).set_stroke(width=4))
        self.add(barrido)
        self.play(p.animate.set_value(14), run_time=self.restante(0.5), rate_func=smooth)
        barrido.clear_updaters()
        self.cerrar_beat()

    # ═══ 6 y 7 · NORMA UNIFORME ═══
    def uniforme(self):
        self.beat(6)
        self.limpiar()
        xs = np.linspace(-3.5, 3.5, 220)
        r = 0.75

        def f0(x):
            return 2.0 + 0.9 * np.sin(0.85 * x) + 0.15 * x

        def f(x):
            return f0(x) + 0.42 * np.sin(2.6 * x + 0.5)

        def g(x):
            return f(x) + 1.35 * np.exp(-((x - 1.3) / 0.28) ** 2)

        ejes = VGroup(Line([-3.9, -0.7, 0], [3.9, -0.7, 0]), Line([-3.9, -0.7, 0], [-3.9, 4.9, 0])).set_stroke(GRIS, 2.5, 0.7)
        marcas = VGroup(tex("a", GRIS, 32).move_to([-3.5, -1.05, 0]), tex("b", GRIS, 32).move_to([3.5, -1.05, 0]))
        c0 = neon(trazo(f0, xs, TEAL), TEAL)
        l0 = tex("f_0", TEAL, 36).move_to([3.95, f0(3.5), 0])
        self.play(Create(ejes), FadeIn(marcas), run_time=0.5)
        self.hasta("funciones")
        self.play(Create(c0), FadeIn(l0), run_time=0.9)
        self.hasta("uniforme")
        e1 = eq(r"\|f - f_0\|_\infty", "<", "r", colores={2: AMARILLO})
        self.play(Write(e1), run_time=0.8)
        self.hasta("franja")
        arriba = [[x, f0(x) + r, 0] for x in xs]
        abajo = [[x, f0(x) - r, 0] for x in xs[::-1]]
        banda = Polygon(*arriba, *abajo).set_fill(CIAN, 0.13).set_stroke(width=0)
        bordes = VGroup(*[DashedVMobject(trazo(lambda x, s=s: f0(x) + s * r, xs, CIAN, 3), num_dashes=46)
                          for s in (1, -1)])
        self.sfx("despliegue")
        self.play(FadeIn(banda), Create(bordes), run_time=0.7)
        cf = trazo(f, xs, NARANJA)
        lf = tex("f", NARANJA, 36).move_to([-3.2, f0(-3.2) + 1.15, 0])
        self.play(Create(cf), FadeIn(lf), run_time=1.0)
        e2 = eq(r"|f(x) - f_0(x)|", "<", "r", r"\quad \forall x", colores={2: AMARILLO}, y=Y_ECUACIONES - 1.15)
        ok = check([3.3, 4.6, 0], escala=1.2)
        self.sfx("ding")
        self.play(Write(e2), GrowFromCenter(ok), run_time=self.restante(0.5))
        self.cerrar_beat()

        # ── 7 · se sale de la franja ──
        self.beat(7)
        cg = trazo(g, xs, ROJO)
        pico = np.array([1.3, g(1.3), 0])
        self.hasta("escapa")
        self.sfx("crash")
        self.play(Transform(cf, cg), FadeOut(ok), lf.animate.set_color(ROJO), run_time=0.7)
        self.sacudir()
        x_mal = cruz(pico + UP * 0.45, escala=1.0)
        baja = pildora_baja("FUERA DE LA BOLA", ROJO)
        self.play(GrowFromCenter(x_mal), Flash(pico, color=ROJO, flash_radius=0.4), Indicate(e2, color=ROJO, scale_factor=1.05),
                  run_time=0.6)
        self.play(FadeIn(baja, shift=UP * 0.2), run_time=self.restante(0.3))
        self.cerrar_beat()

    # ═══ 8 · CONJUNTO ABIERTO ═══
    def conjunto_abierto(self):
        self.beat(8)
        self.limpiar()
        C = np.array([0, 2.1, 0])

        def radio(t):
            return 2.4 + 0.45 * np.sin(3 * t) + 0.3 * np.cos(2 * t + 0.5)

        def en(t, frac):
            return C + frac * radio(t) * np.array([np.cos(t), 0.92 * np.sin(t), 0])

        ts = np.linspace(0, 2 * PI, 500)
        contorno = np.array([en(t, 1.0) for t in ts])

        def dist_borde(p):
            return np.min(np.linalg.norm(contorno - p, axis=1))

        forma = VMobject().set_points_smoothly(contorno)
        U = VGroup(forma.copy().set_fill(MORADO, 0.14).set_stroke(width=0),
                   neon(DashedVMobject(forma.copy().set_stroke(MORADO, 4), num_dashes=80), MORADO, ((10, 0.1),)))
        lU = tex("U", MORADO, 46).move_to(en(1.25, 1.0) + np.array([0.35, 0.35, 0]))
        self.sfx("despliegue")
        self.play(FadeIn(U, scale=0.9), FadeIn(lU), run_time=0.8)
        self.hasta("U", 1)
        e = eq(r"\forall\, p \in U", r"\ \ \exists\, r > 0 :", r"\ \ B_r(p) \subseteq U",
               colores={0: MORADO, 1: AMARILLO, 2: CIAN})
        self.play(Write(e), run_time=1.0)
        self.hasta("alrededor")
        pts = [en(0, 0), en(0.3, 0.55), en(2.3, 0.7), en(4.0, 0.78), en(5.3, 0.85)]
        grupos = [VGroup(bola(p, 0.85 * dist_borde(p)), Punto(p, BLANCO, 0.06)) for p in pts]
        self.sfx("escalonado", n=len(grupos), duracion=1.0)
        self.play(LaggedStart(*[FadeIn(gr, scale=0.3) for gr in grupos], lag_ratio=0.25), run_time=1.2)
        self.hasta("borde")
        frac = ValueTracker(0.3)
        movil = always_redraw(lambda: VGroup(
            bola(en(1.85, frac.get_value()), 0.85 * dist_borde(en(1.85, frac.get_value())), AMARILLO, 0.18),
            Punto(en(1.85, frac.get_value()), AMARILLO, 0.07)))
        self.add(movil)
        self.play(frac.animate.set_value(0.95), run_time=self.restante(0.6), rate_func=smooth)
        movil.clear_updaters()
        self.cerrar_beat()

    # ═══ 9 y 10 · INTERVALOS ═══
    def intervalos(self):
        self.beat(9)
        self.limpiar()
        Y, a, b = 2.4, -3.2, 3.2
        recta = Line([-4.3, Y, 0], [4.3, Y, 0]).set_stroke(GRIS, 3, 0.8)
        tramo = neon(Line([a, Y, 0], [b, Y, 0]).set_stroke(CIAN, 7), CIAN)

        def hueco(x, color=CIAN):
            return Circle(radius=0.13, stroke_color=color, stroke_width=4).move_to([x, Y, 0]).set_fill(FONDO, 1)

        ha, hb = hueco(a), hueco(b)
        la, lb = tex("a", BLANCO).move_to([a, Y - 0.55, 0]), tex("b", BLANCO).move_to([b, Y - 0.55, 0])
        self.play(Create(recta), run_time=0.4)
        self.play(Create(tramo), FadeIn(ha), FadeIn(hb), FadeIn(la), FadeIn(lb), run_time=0.8)
        x = ValueTracker(1.1)
        px = always_redraw(lambda: Punto([x.get_value(), Y, 0], AZUL, 0.09))
        lx = always_redraw(lambda: tex("x", AZUL).move_to([x.get_value(), Y - 0.55, 0]))
        self.hasta("cada")
        self.sfx("pop")
        self.play(FadeIn(px, scale=0.5), FadeIn(lx), run_time=0.4)
        xv = x.get_value()
        c1 = VGroup(DashedLine([a, Y + 1.5, 0], [xv, Y + 1.5, 0], color=ROSA, stroke_width=3),
                    tex("x-a", ROSA, 32).move_to([(a + xv) / 2, Y + 1.85, 0]))
        c2 = VGroup(DashedLine([xv, Y + 0.8, 0], [b, Y + 0.8, 0], color=MORADO, stroke_width=3),
                    tex("b-x", MORADO, 32).move_to([(xv + b) / 2, Y + 1.15, 0]))
        e1 = eq(r"r = \min\{\, x-a,\ b-x \,\}", size=46)
        self.hasta("radio")
        self.play(Create(c1), Create(c2), Write(e1), run_time=0.9)

        def bola_recta():
            xv = x.get_value()
            r = min(xv - a, b - xv)
            yb = Y - 1.25
            return VGroup(neon(Line([xv - r, yb, 0], [xv + r, yb, 0]).set_stroke(AMARILLO, 7), AMARILLO),
                          Circle(radius=0.11, stroke_color=AMARILLO, stroke_width=4).move_to([xv - r, yb, 0]).set_fill(FONDO, 1),
                          Circle(radius=0.11, stroke_color=AMARILLO, stroke_width=4).move_to([xv + r, yb, 0]).set_fill(FONDO, 1),
                          tex("B_r(x)", AMARILLO, 32).move_to([xv, yb - 0.5, 0]))

        bx = always_redraw(bola_recta)
        e2 = eq(r"\Rightarrow\ B_r(x) \subseteq (a,b)", colores={0: VERDE}, y=Y_ECUACIONES - 1.15)
        self.hasta("bola")
        self.sfx("ding")
        self.play(FadeIn(bx), FadeOut(c1), FadeOut(c2), Write(e2), run_time=0.7)
        self.play(Succession(x.animate(run_time=1.0).set_value(-2.3), x.animate(run_time=1.0).set_value(1.9)),
                  run_time=self.restante(0.6))
        self.cerrar_beat()

        # ── 10 · (a, b] no es abierto ──
        self.beat(10)
        bx.clear_updaters()
        px.clear_updaters()
        lx.clear_updaters()
        lleno = Punto([b, Y, 0], NARANJA, 0.12)
        self.play(FadeOut(bx), FadeOut(px), FadeOut(lx), FadeOut(e1), FadeOut(e2), run_time=0.4)
        self.hasta("extremo")
        self.sfx("pop")
        self.play(ReplacementTransform(hb, lleno), lb.animate.set_color(NARANJA), run_time=0.5)
        self.hasta("falla")
        self.sfx("crash")
        self.sacudir()

        def bola_b(r):
            yb = Y - 1.25
            return VGroup(neon(Line([b - r, yb, 0], [b, yb, 0]).set_stroke(AMARILLO, 7), AMARILLO),
                          neon(Line([b, yb, 0], [b + r, yb, 0]).set_stroke(ROJO, 7), ROJO),
                          Line([b, yb - 0.2, 0], [b, yb + 0.2, 0]).set_stroke(BLANCO, 2, 0.6))

        e = eq(r"\forall\, r > 0 :", r"\ \ B_r(b) \not\subseteq (a,b]", colores={1: ROJO})
        bb = bola_b(1.1)
        self.hasta("toda")
        self.play(FadeIn(bb), Write(e), run_time=0.8)
        for r in (0.6, 0.35, 0.2):
            self.sfx("error", ganancia=-20)
            self.play(Transform(bb, bola_b(r)), run_time=0.55)
        baja = pildora_baja("UN SOLO PUNTO BASTA", ROJO)
        self.hasta("así")
        x_mal = cruz([b, Y + 0.9, 0])
        self.sfx("error")
        self.play(GrowFromCenter(x_mal), FadeIn(baja, shift=UP * 0.2), run_time=0.6)
        self.play(Indicate(e, color=ROJO, scale_factor=1.05), run_time=self.restante(0.3))
        self.cerrar_beat()

    # ═══ 11 · LA MÉTRICA DECIDE ═══
    def metrica_decide(self):
        self.beat(11)
        self.limpiar()
        tarjetas = VGroup()
        for simbolo, x in ((r"\varnothing", -2.0), ("X", 2.0)):
            caja = RoundedRectangle(width=3.0, height=3.0, corner_radius=0.3, fill_color=FONDO_PANEL,
                                    fill_opacity=0.95, stroke_color=VERDE, stroke_width=3)
            tarjetas.add(VGroup(neon(caja, VERDE, ((12, 0.12),)), tex(simbolo, BLANCO, 110)).move_to([x, 2.6, 0]))
        marcas = VGroup(*[check(t.get_corner(DOWN + RIGHT) + np.array([-0.4, 0.4, 0])) for t in tarjetas])
        self.sfx("whoosh")
        self.play(LaggedStart(*[FadeIn(t, scale=0.85) for t in tarjetas], lag_ratio=0.3), run_time=0.8)
        self.hasta("abiertos")
        self.sfx("ding")
        self.play(LaggedStart(*[GrowFromCenter(m) for m in marcas], lag_ratio=0.3), run_time=0.6)
        self.hasta("métrica", 1)
        self.play(FadeOut(tarjetas), FadeOut(marcas), run_time=0.4)
        C = np.array([0, 2.1, 0])
        pos = puntos_sueltos(12, 21, C)
        puntos = VGroup(*[Punto(p, GRIS, 0.07) for p in pos])
        self.sfx("escalonado", n=8, duracion=0.7)
        self.play(LaggedStart(*[GrowFromCenter(p) for p in puntos], lag_ratio=0.05), run_time=0.7)
        self.hasta("discreta")
        self.sfx("subida", d=1.0)
        elegidos = [pos[i] for i in (0, 2, 5, 7, 9)]
        bolitas = VGroup(*[bola(p, 0.36, MORADO, 0.2) for p in elegidos])
        self.play(*[puntos[i].animate.set_color(MORADO) for i in (0, 2, 5, 7, 9)], run_time=0.6)
        self.hasta("todo")
        self.sfx("caida")
        baja = pildora_baja("¡TODO CONJUNTO ES ABIERTO!", AMARILLO)
        self.play(LaggedStart(*[FadeIn(bl, scale=0.3) for bl in bolitas], lag_ratio=0.12),
                  FadeIn(baja, shift=UP * 0.2), run_time=0.8)
        self.hasta("medio")
        e = eq(r"B_{1/2}(p) = \{p\}", r"\ \subseteq U", colores={0: CIAN, 1: MORADO}, size=50)
        self.play(Write(e), run_time=0.8)
        self.play(Circumscribe(e, color=AMARILLO), run_time=self.restante(0.4))
        self.cerrar_beat()

    # ═══ 12 · RETO ═══
    def reto(self):
        self.beat(12)
        self.limpiar()
        Yb = 1.4
        semiplano = RoundedRectangle(width=6.0, height=3.4, corner_radius=0.05).move_to([-1.2, Yb + 1.7, 0])
        semiplano.set_fill(AZUL, 0.14).set_stroke(width=0)
        borde = neon(DashedLine([-4.2, Yb, 0], [1.8, Yb, 0], dash_length=0.15).set_stroke(AZUL, 4), AZUL)
        lsp = tex("y > 0", AZUL, 40).move_to([-1.2, Yb + 1.7, 0])
        p = np.array([3.0, 0.2, 0])
        pp = Punto(p, VERDE, 0.1)
        lp = tex(r"\{p\}", VERDE, 40).next_to(pp, DOWN, buff=0.2)
        self.hasta("semiplano")
        self.sfx("pop")
        self.play(FadeIn(semiplano), Create(borde), FadeIn(lsp), run_time=0.7)
        self.hasta("punto")
        self.sfx("pop")
        self.play(GrowFromCenter(pp), FadeIn(lp), run_time=0.5)
        panel = Panel("Reto", ancho=8.3, alto=3.3, color=AMARILLO).move_to([0, Y_ECUACIONES - 1.0, 0])
        lineas = VGroup(
            texto("1. ¿El semiplano y > 0 es abierto en ℝ²?", 25, BLANCO),
            texto("2. ¿Un solo punto es abierto en ℝ?", 25, BLANCO),
            texto("Te leo en los comentarios", 23, AMARILLO),
        ).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        lineas.scale_to_fit_width(min(lineas.width, panel.caja.width - 1.9))
        lineas.next_to(panel.caja.get_left(), RIGHT, buff=0.4).shift(DOWN * 0.15)
        self.sfx("despliegue")
        self.play(FadeIn(panel, scale=0.9), LaggedStart(*[FadeIn(l, shift=UP * 0.2) for l in lineas], lag_ratio=0.25),
                  run_time=1.0)
        interrog = texto("?", 100, AMARILLO).move_to(panel.caja.get_right() + LEFT * 0.55 + DOWN * 0.1)
        self.sfx("impacto")
        self.play(GrowFromCenter(interrog), run_time=0.4)
        self.play(Indicate(interrog, color=AMARILLO, scale_factor=1.3), run_time=self.restante(0.6))
        self.cerrar_beat()
        self.wait(0.8)
