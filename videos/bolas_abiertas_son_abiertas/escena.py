"""Una bola abierta es abierta: demostración construida paso a paso. Diseño geometric_plane.

Vista previa:  .venv/bin/python setup/herramientas/producir.py bolas_abiertas_son_abiertas --calidad preview
Final:         .venv/bin/python setup/herramientas/producir.py bolas_abiertas_son_abiertas --reusar-audio
Solo animación (muda):
  CALIDAD=preview SIN_AUDIO=1 .venv/bin/python -m manim render videos/bolas_abiertas_son_abiertas/escena.py BolaAbiertaEsAbierta
"""
import sys
from pathlib import Path

import numpy as np

RAIZ = next(p for p in Path(__file__).resolve().parents if (p / "disenos").is_dir())
sys.path.insert(0, str(RAIZ))

from manim import (  # noqa: E402
    DOWN, LEFT, PI, RIGHT, TAU, UP, AnimationGroup, Circumscribe, Create, FadeIn, FadeOut, GrowFromCenter,
    GrowFromPoint, Indicate, LaggedStart, Restore, UpdateFromAlphaFunc, VGroup, VMobject, Write, linear,
    rate_functions, smooth,
)

from disenos.geometric_plane import CAPA_FINAL, EscenaGeometrica  # noqa: E402
from disenos.geometric_plane.componentes import (  # noqa: E402
    Bola, Punto, alinear_en, brillo, check, ec, flecha, segmento, tex, texto,
)
from disenos.geometric_plane.efectos import Laser, destello, energia, estallar, flotar, particulas  # noqa: E402
from disenos.geometric_plane.tema import (  # noqa: E402
    AMBAR, AZUL, BANDA, BLANCO, CIAN, DORADO, GRIS, GRIS_TEAL, TEAL,
)

# ── Geometría de la prueba (coordenadas del plano) ──
X0 = np.array([0.3, 2.0, 0.0])
R = 2.9
DIR = np.array([np.cos(5 * PI / 4), np.sin(5 * PI / 4), 0.0])   # de x0 hacia x (abajo a la izquierda)
D = 1.75                                                         # d(x, x0)
X = X0 + DIR * D
S = R - D                                                        # s = r − d(x, x0)
BORDE = X0 + DIR * R                                             # donde B_s(x) toca a B_r(x0)
Y = X + 0.72 * np.array([np.cos(1.66), np.sin(1.66), 0.0])       # y ∈ B_s(x)
ANG_R = 3 * PI / 4                                               # dirección de la flecha r

# Encuadres de cámara: (centro, ancho). 9 = sin zoom.
VISTA = (np.array([0.0, 0.0, 0.0]), 9.0)
ZOOM_X = (X + np.array([0.0, -0.35, 0.0]), 4.4)                  # golpe de zoom sobre x
PRUEBA = (np.array([-0.69, -0.07, 0.0]), 7.5)                    # x y el borde, con x0 a la vista
TRIANGULO = (np.array([-0.5, 0.15, 0.0]), 5.6)
AZUL_BRILLO = "#CFEAFF"

# Color de cada símbolo en las fórmulas
MAPA = {
    "x_0": AZUL, "r": AZUL, "B_r(x_0)": AZUL, "X": BLANCO,
    "x": TEAL, "B_s(x)": TEAL, "s": AMBAR, "y": DORADO, "U": CIAN, "p": CIAN, "B_r(p)": CIAN,
}


def f(*partes, size=44):
    return ec(*partes, mapa=MAPA, size=size)


def rotulo(s, pos, color, size=40):
    return tex(s, size=size, color=color).move_to(pos)


class BolaAbiertaEsAbierta(EscenaGeometrica):
    carpeta = Path(__file__).resolve().parent

    def construct(self):
        self.portada()
        self.bola_abierta()
        self.conjunto_abierto()
        self.lema()
        self.sea_x()
        self.radio_que_sobra()
        self.bola_pequena()
        self.sea_y()
        self.triangulo()
        self.conclusion()

    # 1 ─ gancho ────────────────────────────────────────────────────────────────
    def portada(self):
        self.beat(1, seccion=False)
        self.portada_txt = self.titulo_principal("Una bola abierta", "¿es abierta?", y=6.2, size=54)
        bola = Bola(X0, R, AZUL, relleno=0.13)
        chispa = energia(bola, AZUL, amp=0.02)
        self.sfx("despliegue")
        self.play(FadeIn(self.portada_txt, shift=DOWN * 0.3, run_time=0.9),
                  GrowFromCenter(bola, run_time=1.4, rate_func=rate_functions.ease_out_back))
        self.add(chispa)

        self.esperar_palabra("redundante")
        signo = texto("?", size=170, color=DORADO).move_to(X0)
        luz = destello(X0, DORADO, radio=0.55)
        self.sfx("pop")
        self.play(FadeIn(luz, scale=0.4, run_time=0.5), FadeIn(signo, scale=0.6, rate_func=rate_functions.ease_out_back, run_time=0.6))

        self.esperar_palabra("demostrarlo")
        self.sfx("impacto")
        self.play(Indicate(signo, color=DORADO, scale_factor=1.25, run_time=0.8),
                  luz.animate(run_time=0.8).scale(1.5).fade(0.5))

        self.esperar_palabra("construir")
        chica = Bola(BORDE + (X0 - BORDE) * 0.4, R * 0.4, TEAL, relleno=0.14)
        self.sfx("whoosh")
        self.play(FadeOut(signo, scale=1.4), FadeOut(luz), GrowFromCenter(chica), run_time=0.8)
        self.play(Indicate(chica, color=TEAL, scale_factor=1.08, run_time=self.restante(0.6)))
        self.cerrar_beat()
        self.salida_portada = VGroup(self.portada_txt, bola, chica, chispa)

    # 2 ─ bola abierta ──────────────────────────────────────────────────────────
    def bola_abierta(self):
        self.beat(2)
        chispa_vieja = self.salida_portada[-1]
        chispa_vieja.clear_updaters()
        self.play(FadeOut(self.salida_portada, run_time=0.5))

        self.esperar_palabra("centro")
        self.p0 = Punto(X0, AZUL)
        self.l0 = rotulo("x_0", X0 + np.array([0.38, -0.3, 0]), AZUL)
        self.sfx("pop")
        self.play(FadeIn(self.p0, scale=0.3), Write(self.l0), run_time=0.5)

        self.esperar_palabra("radio")
        punta = X0 + R * np.array([np.cos(ANG_R), np.sin(ANG_R), 0])
        self.fr = flecha(X0, punta, AZUL)
        self.play(GrowFromPoint(self.fr, X0), run_time=0.5)

        # la flecha gira una vuelta y va trazando el borde punteado
        self.bola = Bola(X0, R, AZUL)
        for parte in (self.bola.borde, self.bola.halo):
            parte.rotate(ANG_R, about_point=X0)
        f0 = self.fr.copy()

        def girar(m, a):
            m.become(f0.copy().rotate(TAU * a, about_point=X0))

        self.sfx("whoosh", ganancia=-12)
        self.play(Create(self.bola.borde, lag_ratio=1), Create(self.bola.halo, lag_ratio=0),
                  UpdateFromAlphaFunc(self.fr, girar), run_time=2.2, rate_func=linear)
        self.lr = rotulo("r", (X0 + punta) / 2 + np.array([0.28, 0.22, 0]), AZUL)
        self.play(FadeIn(self.bola.disco), FadeIn(self.bola.interior), Write(self.lr), run_time=0.6)
        self.add(self.bola, self.fr, self.p0, self.l0, self.lr)   # orden: la bola debajo de flecha, centro y rótulos
        self.chispa = energia(self.bola, AZUL, amp=0.012, opacidad=0.45)
        self.add(self.chispa)

        self.esperar_palabra("distancia")
        lineas = VGroup(f("B_r(x_0)", "=", r"\{", "x", r"\in", "X", ":", "d(", "x", ",", "x_0", ")", "<", "r", r"\}", size=50))
        self.panel(lineas, color=AZUL)
        self.sfx("tic")
        self.play(Write(lineas[0]), run_time=1.4)

        self.esperar_palabra("borde")
        self.sfx("ding", ganancia=-17)
        self.play(Indicate(self.bola.borde, color=BLANCO, scale_factor=1.03),
                  Circumscribe(lineas[0][12], color=AMBAR, buff=0.06), run_time=self.restante(0.8))
        self.cerrar_beat()

    # 3 ─ conjunto abierto ─────────────────────────────────────────────────────
    def conjunto_abierto(self):
        self.beat(3)
        self.bola_todo = VGroup(self.bola, self.fr, self.p0, self.l0, self.lr)
        self.chispa.clear_updaters()
        self.remove(self.chispa)

        th = np.linspace(0, TAU, 240)
        rad = 2.55 * (1 + 0.13 * np.sin(3 * th + 0.5) + 0.07 * np.cos(5 * th + 1.2))
        contorno = np.stack([0.15 + 1.12 * rad * np.cos(th), 1.95 + 0.95 * rad * np.sin(th), 0 * th], axis=1)
        u = VMobject().set_points_smoothly(contorno)
        u.set_stroke(CIAN, width=0).set_fill(BANDA, opacity=0.28)
        borde_u = u.copy().set_fill(opacity=0).set_stroke(CIAN, width=2.6)
        from manim import DashedVMobject
        borde_u = DashedVMobject(borde_u, num_dashes=70, dashed_ratio=0.55)
        lu = rotulo("U", contorno[25] + np.array([0.45, 0.35, 0]), CIAN, size=48)

        self.play(FadeOut(self.bola_todo, run_time=0.5))
        self.esperar_palabra("U")
        self.play(FadeIn(u), Create(borde_u), Write(lu), run_time=0.9)

        # bolitas: el radio es la distancia al borde (un poco menos): más chicas cerca del borde
        puntos = [np.array(p) for p in ([0.2, 2.1, 0], [-1.6, 2.6, 0], [1.9, 1.2, 0], [-1.0, 0.4, 0],
                                         [2.4, 3.0, 0], [-2.6, 1.6, 0], [0.9, 3.9, 0], [-0.3, -0.25, 0])]
        bolitas = VGroup()
        for p in puntos:
            dist = np.min(np.linalg.norm(contorno - p, axis=1))
            bolitas.add(VGroup(Bola(p, 0.86 * dist, TEAL, relleno=0.18, n_guiones=max(12, int(dist * 26))),
                               Punto(p, BLANCO, radio=0.05)))
        self.esperar_palabra("cada")
        self.sfx("escalonado", n=8, duracion=1.6)
        self.play(LaggedStart(*[GrowFromCenter(b) for b in bolitas], lag_ratio=0.35, run_time=2.4))

        self.esperar_palabra("existe")
        lineas = VGroup(f(r"\forall", "p", r"\in", "U", r"\;\exists", "r", ">", "0", ":", "B_r(p)", r"\subseteq", "U", size=50))
        lineas[0][5].set_color(CIAN)
        self.panel(lineas, color=CIAN)
        self.sfx("tic")
        self.play(Write(lineas[0]), run_time=1.3)
        self.play(Indicate(bolitas[-1], color=TEAL), Indicate(bolitas[5], color=TEAL), run_time=self.restante(0.6))
        self.cerrar_beat()
        self.conjunto = VGroup(u, borde_u, lu, bolitas)

    # 4 ─ el lema ───────────────────────────────────────────────────────────────
    def lema(self):
        self.beat(4)
        self.play(FadeOut(self.conjunto), FadeIn(self.bola_todo), run_time=0.7)
        self.chispa = energia(self.bola, AZUL, amp=0.012, opacidad=0.45)
        self.add(self.chispa)

        l1 = f("(X,d)", r"\ \text{espacio m\'etrico},", r"\quad", "x_0", r"\in", "X", ",", r"\quad", "r", ">", "0", size=40)
        l2 = f(r"\Longrightarrow", r"\quad", "B_r(x_0)", r"\ \text{es un subconjunto}", size=44)
        l3 = f(r"\text{abierto}", r"\ \text{de}\ ", "X", size=50)
        l3[0].set_color(AMBAR)
        lineas = VGroup(l1, l2, l3).arrange(DOWN, buff=0.3)
        self.esperar_palabra("dice")
        self.panel(lineas, rotulo="Lema", color=AMBAR)

        self.esperar_palabra("si")
        self.sfx("tic")
        self.play(Write(l1), run_time=2.6)
        self.esperar_palabra("entonces")
        self.play(Write(l2), run_time=1.6)
        self.esperar_palabra("abierto")
        self.sfx("impacto")
        luz = destello(X0, AZUL, radio=0.4)
        self.play(FadeIn(l3, scale=1.3, rate_func=rate_functions.ease_out_back),
                  Indicate(self.bola.borde, color=AZUL, scale_factor=1.04),
                  FadeIn(luz, scale=0.3), run_time=0.7)
        self.play(FadeOut(luz), run_time=self.restante(0.4))
        self.cerrar_beat()

    # 5 ─ sea x ────────────────────────────────────────────────────────────────
    def sea_x(self):
        self.beat(5)
        self.px = Punto(X, TEAL)
        self.lx = rotulo("x", X + np.array([-0.28, -0.25, 0]), TEAL)
        self.sfx("pop", palabra="x")
        self.play(FadeIn(self.px, scale=0.2), Write(self.lx), self.fr.animate.fade(0.65), run_time=0.5)
        self.zoom(*ZOOM_X, run_time=0.9, rate_func=rate_functions.ease_in_out_cubic)

        l1 = f("x", r"\in", "B_r(x_0)", size=50)
        l2 = f(r"\text{p.d.}", r"\quad", r"\exists", "s", ">", "0", ",", size=50)
        l3 = f("B_s(x)", r"\subseteq", "B_r(x_0)", size=50)
        lineas = VGroup(l1, l2, l3).arrange(DOWN, buff=0.28)
        self.panel(lineas, rotulo="Sea", color=TEAL, sonido=False)
        self.sfx("tic")
        self.play(Write(l1), run_time=0.8)

        self.esperar_palabra("demostrar")
        self.zoom(*PRUEBA, run_time=1.1)
        self.play(Write(l2), run_time=1.0)
        self.esperar_palabra("tal")
        self.sfx("tic")
        self.play(Write(l3), run_time=1.0)
        self.play(Indicate(self.px, color=TEAL, scale_factor=1.6), run_time=self.restante(0.5))
        self.cerrar_beat()

    # 6 ─ el radio que sobra ───────────────────────────────────────────────────
    def radio_que_sobra(self):
        self.beat(6)
        self.esperar_palabra("falta")
        self.laser_s = Laser(X, BORDE, AMBAR)
        self.sfx("whoosh", ganancia=-11)
        self.play(GrowFromPoint(self.laser_s, X), run_time=0.8)
        self.ls = rotulo("s", (X + BORDE) / 2 + np.array([0.3, -0.26, 0]), AMBAR, size=44)

        lineas = VGroup(
            f("s", ":=", "r", "-", "d(", "x", ",", "x_0", ")", size=50),
            f("x", r"\in", "B_r(x_0)", r"\;\Longrightarrow\;", "d(", "x", ",", "x_0", ")", "<", "r", size=44),
            f(r"\Longrightarrow", r"\;", "0", "<", "r", "-", "d(", "x", ",", "x_0", ")", "=", "s", size=44),
        ).arrange(DOWN, buff=0.3)
        self.esperar_palabra("s")
        self.panel(lineas, rotulo="Elegimos", color=AMBAR, sonido=False)
        self.sfx("pop")
        self.play(Write(self.ls), Write(lineas[0]), run_time=1.2)

        self.esperar_palabra("distancia")
        self.seg_d = segmento(X0, X, BLANCO, grosor=2.4, punteado=True)
        perp = np.array([-DIR[1], DIR[0], 0])
        self.ld = rotulo(r"d(x,x_0)", (X0 + X) / 2 + perp * 0.42, BLANCO, size=32).rotate(PI / 4)
        self.sfx("tic")
        self.play(Create(self.seg_d), Write(self.ld), run_time=0.9)

        self.esperar_palabra("Como")
        self.play(Write(lineas[1]), run_time=1.4)
        self.esperar_palabra("así")
        self.play(Write(lineas[2]), run_time=1.0)
        self.esperar_palabra("positivo")
        self.sfx("ding")
        self.play(Circumscribe(lineas[2][-1], color=AMBAR, buff=0.08), Indicate(self.laser_s, color=AMBAR, scale_factor=1.0),
                  run_time=self.restante(0.6))
        self.cerrar_beat()

    # 7 ─ la bola pequeña ──────────────────────────────────────────────────────
    def bola_pequena(self):
        self.beat(7)
        self.bs = Bola(X, S, TEAL, relleno=0.2)
        self.esperar_palabra("dibujamos")
        self.sfx("despliegue")
        self.play(GrowFromCenter(self.bs, rate_func=rate_functions.ease_out_back), run_time=1.3)
        self.bring_to_front(self.laser_s, self.seg_d, self.px, self.lx, self.ls)
        self.chispa_s = energia(self.bs, TEAL, amp=0.02, opacidad=0.55, semilla=4)
        self.add(self.chispa_s)
        self.lbs = rotulo("B_s(x)", X + np.array([-1.25, -1.05, 0]), TEAL, size=40)
        self.play(Write(self.lbs), run_time=0.5)

        self.esperar_palabra("Toca")
        luz = destello(BORDE, "#DDF6FF", radio=0.28)
        self.sfx("ding", ganancia=-15)
        self.play(FadeIn(luz, scale=0.2), run_time=0.4)
        self.play(FadeOut(luz, scale=1.6), run_time=0.6)

        self.esperar_palabra("Falta")
        lineas = VGroup(f(r"\text{p.d.}", r"\quad", "B_s(x)", r"\subseteq", "B_r(x_0)", size=54))
        self.panel(lineas, rotulo="Falta", color=TEAL)
        self.play(Write(lineas[0]), run_time=self.restante(0.6))
        self.cerrar_beat()

    # 8 ─ sea y ────────────────────────────────────────────────────────────────
    def sea_y(self):
        self.beat(8)
        self.py = Punto(Y, DORADO, radio=0.065)
        self.ly = rotulo("y", Y + np.array([-0.25, 0.22, 0]), DORADO)
        self.esperar_palabra("y")
        self.sfx("pop")
        self.play(FadeIn(self.py, scale=0.2), Write(self.ly), run_time=0.5)

        l1 = f("y", r"\in", "B_s(x)", size=48)
        l2 = f(r"\Longrightarrow", r"\;", "d(", "y", ",", "x", ")", "<", "s", size=48)
        l3 = f("=", "r", "-", "d(", "x", ",", "x_0", ")", size=48)
        lineas = VGroup(l1, l2, l3).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        alinear_en([l2, l3], [7, 0])
        self.panel(lineas, rotulo="Sea", color=DORADO)
        self.play(Write(l1), run_time=0.8)

        self.esperar_palabra("distancia")
        self.seg_yx = segmento(Y, X, DORADO, grosor=2.6)
        self.sfx("tic")
        self.play(Create(self.seg_yx), Write(l2), run_time=1.2)
        self.esperar_palabra("vez")
        self.play(Write(l3), run_time=1.1)
        self.play(Indicate(l3[1], color=AZUL), Indicate(self.laser_s, color=AMBAR, scale_factor=1.0),
                  run_time=self.restante(0.5))
        self.cerrar_beat()

    # 9 ─ desigualdad del triángulo ────────────────────────────────────────────
    def triangulo(self):
        self.beat(9)
        self.zoom(*TRIANGULO, run_time=1.0)
        l1 = f("d(", "y", ",", "x_0", ")", r"\le", "d(", "y", ",", "x", ")", "+", "d(", "x", ",", "x_0", ")", size=46)
        l2 = f("<", "s", "+", "d(", "x", ",", "x_0", ")", size=46)
        l3 = f("=", "r", size=54)
        lineas = VGroup(l1, l2, l3).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        alinear_en([l1, l2, l3], [5, 0, 0])
        self.panel(lineas, rotulo="Triángulo", color=AMBAR, sonido=False)

        # los tres lados se encienden como láseres
        lado_y0 = Laser(Y, X0, DORADO, grosor=2.6, semilla=7)
        lado_yx = Laser(Y, X, TEAL, grosor=2.4, semilla=8)
        lado_x0 = Laser(X, X0, BLANCO, grosor=2.4, semilla=9)
        self.esperar_palabra("distancia")
        self.sfx("whoosh", ganancia=-11)
        self.play(GrowFromPoint(lado_y0, Y), FadeOut(self.ld), run_time=0.7)
        self.play(Write(l1[:6]), run_time=0.8)
        self.sfx("whoosh", ganancia=-14)
        self.play(GrowFromPoint(lado_yx, Y), GrowFromPoint(lado_x0, X), Write(l1[6:]), run_time=1.4)

        self.esperar_palabra("Eso")
        self.sfx("tic")
        self.play(Write(l2), run_time=1.0)
        self.esperar_palabra("da")
        self.play(Write(l3[0]), run_time=0.4)
        self.esperar_palabra("r", vez=1)
        self.sfx("impacto")
        luz = destello(X0, AZUL, radio=0.35)
        self.play(FadeIn(l3[1], scale=1.6, rate_func=rate_functions.ease_out_back), FadeIn(luz, scale=0.3),
                  Indicate(self.bola.borde, color=AZUL_BRILLO, scale_factor=1.02), run_time=0.6)
        self.play(FadeOut(luz), run_time=self.restante(0.3))
        self.cerrar_beat()
        self.lados = VGroup(lado_y0, lado_yx, lado_x0)

    # 10 ─ conclusión ──────────────────────────────────────────────────────────
    def conclusion(self):
        self.beat(10)
        l1 = f(r"\therefore", r"\;", "y", r"\in", "B_r(x_0)", size=58)
        lineas = VGroup(l1)
        self.panel(lineas, color=DORADO, sonido=False)
        self.play(Write(l1), run_time=1.0)
        self.esperar_palabra("grande")
        self.sfx("ding")
        self.play(Indicate(self.py, color=DORADO, scale_factor=1.8), run_time=0.6)

        self.esperar_palabra("Como")
        for lado in self.lados:
            lado.filamento.clear_updaters()
        self.play(FadeOut(self.lados), FadeOut(self.seg_yx), FadeOut(self.seg_d), run_time=0.4)
        self.zoom(*VISTA, run_time=1.2)
        self.esperar_palabra("completa")
        self.play(Indicate(self.bs, color=TEAL, scale_factor=1.05), run_time=0.6)

        # muchos x, cada uno con su bola de radio r − d(x, x0)
        rng = np.random.default_rng(3)
        otras = VGroup()
        for ang, dist in [(0.4, 1.1), (1.3, 2.1), (2.2, 0.6), (2.9, 1.9), (3.7, 2.4), (4.4, 1.3), (5.2, 2.2),
                          (5.9, 0.9), (1.0, 2.55), (3.3, 1.2), (4.9, 2.6)]:
            p = X0 + dist * np.array([np.cos(ang), np.sin(ang), 0])
            rad = (R - dist) * rng.uniform(0.82, 0.95)
            otras.add(VGroup(Bola(p, rad, TEAL, relleno=0.12, n_guiones=max(10, int(rad * 22))), Punto(p, BLANCO, radio=0.045)))
        self.esperar_palabra("Y", vez=3)   # "y" ya sonó dos veces en este beat
        self.sfx("escalonado", n=8, duracion=1.4)
        self.sfx("subida", palabra="toda", d=1.0)
        self.play(LaggedStart(*[GrowFromCenter(b) for b in otras], lag_ratio=0.18, run_time=1.6))

        # estallido final: primero se apaga el dibujo (con la subida), luego estalla el resultado
        dibujo = [m for m in self.mobjects if m not in (self.fondo, self.cabecera)]
        self.chispa.clear_updaters()
        self.chispa_s.clear_updaters()
        self.play(*[FadeOut(m) for m in dibujo], run_time=0.45)
        centro = np.array([0, 1.0, 0])
        final = tex(r"B_r(x_0)", r"\text{ es abierto }", r"\blacksquare", size=78, color=DORADO).move_to(centro)
        sub = texto("Toda bola abierta es un conjunto abierto", size=30, color=BLANCO, slant="ITALIC")
        sub.next_to(final, DOWN, buff=0.45)
        luz = destello(centro + UP * 0.05, DORADO, radio=0.9)
        chispas = particulas(centro, n=170)
        for m in (luz, chispas):
            self.hud(m, CAPA_FINAL - 1)   # la luz y las partículas detrás del texto
        for m in (final, sub):
            self.hud(m, CAPA_FINAL)
        self.sfx("caida", palabra="abierta")
        self.play(FadeIn(luz, scale=0.2), estallar(chispas, run_time=1.6),
                  FadeIn(final, scale=0.7, rate_func=rate_functions.ease_out_back, run_time=1.0), run_time=1.6)
        flotar(chispas)
        nucleo = luz[2]   # el núcleo blanco se apaga: queda solo el resplandor detrás del texto
        self.play(FadeIn(sub, shift=UP * 0.2), FadeOut(nucleo), luz[:2].animate.scale(0.6).fade(0.5), run_time=0.8)
        self.cerrar_beat()
        self.wait(1.6)

