"""Taxista vs. euclidiana — estilo de example/dron-ruta-mas-corta.mp4.

Ejemplo de referencia del diseño pacman. Para producirlo, copia esta carpeta (con su
narrativa_taxista-vs-euclidiana.md, que trae la config JSON) a videos/taxista-vs-euclidiana/ y corre:
               .venv/bin/python setup/herramientas/producir.py taxista-vs-euclidiana --calidad preview
"""
import random
import sys
from pathlib import Path

import numpy as np

RAIZ = next(p for p in Path(__file__).resolve().parents if (p / "disenos").is_dir())
sys.path.insert(0, str(RAIZ))

from manim import (  # noqa: E402
    DOWN, LEFT, ORIGIN, PI, RIGHT, UP, AnimationGroup, Circle, Create, DashedLine, DecimalNumber,
    FadeIn, FadeOut, Flash, GrowFromCenter, GrowFromEdge, Indicate, LaggedStart, Line, MoveAlongPath,
    Polygon, Rectangle, ReplacementTransform, Rotate, RoundedRectangle, Succession, Transform,
    ValueTracker, VGroup, Write, always_redraw, linear, rate_functions, there_and_back,
)

from disenos.pacman.componentes import (  # noqa: E402
    Cota, Etiqueta, Panel, Pildora, Punto, check, cruz, dron, ecuacion, neon, taxi, texto,
)
from disenos.pacman import EscenaPacman  # noqa: E402
from disenos.pacman.tema import (  # noqa: E402
    AMARILLO, AZUL, BLANCO, CALLE_LINEA, CIAN, CUADRA_BORDE, CUADRA_RELLENO, FAROLA, GRIS, MORADO,
    NARANJA, ROJO, ROSA, TEAL, VENTANA, VERDE, Y_ECUACIONES, Y_PILDORA_BAJA,
)

# ── Geometría de la ciudad: intersecciones (i, j), i∈[-1,5], j∈[-1,4] ──
S = 1.3          # distancia entre calles (1 cuadra)
YC = 1.65        # centro vertical de la ciudad
CALLE = 0.34     # ancho de calle


def P(i, j):
    return np.array([(i - 2) * S, YC + (j - 1.5) * S, 0.0])


def ciudad(semilla=3):
    rnd = random.Random(semilla)
    cuadras = VGroup()
    acentos = [CUADRA_BORDE] * 6 + [AZUL, MORADO, TEAL]
    for i in range(-1, 5):
        for j in range(-1, 4):
            centro = (P(i, j) + P(i + 1, j + 1)) / 2
            lado = S - CALLE
            borde = rnd.choice(acentos)
            caja = RoundedRectangle(width=lado, height=lado, corner_radius=0.06, fill_color=CUADRA_RELLENO,
                                    fill_opacity=1, stroke_color=borde,
                                    stroke_width=2.5, stroke_opacity=0.9 if borde != CUADRA_BORDE else 0.75).move_to(centro)
            ventanas = VGroup()
            for a in range(3):
                for b in range(3):
                    ventanas.add(Rectangle(width=0.11, height=0.11, stroke_width=0, fill_color=VENTANA,
                                           fill_opacity=rnd.choice([0.15, 0.25, 0.55, 0.85]))
                                 .move_to(centro + np.array([(a - 1) * 0.26, (b - 1) * 0.26, 0])))
            c = VGroup(caja, ventanas)
            c.celda, c.caja = (i, j), caja
            cuadras.add(c)
    lineas = VGroup()
    for j in range(-1, 5):
        lineas.add(DashedLine(P(-1, j) + LEFT * 0.3, P(5, j) + RIGHT * 0.3, dash_length=0.12,
                              color=CALLE_LINEA, stroke_width=2, stroke_opacity=0.55))
    for i in range(-1, 6):
        lineas.add(DashedLine(P(i, -1) + DOWN * 0.3, P(i, 4) + UP * 0.3, dash_length=0.12,
                              color=CALLE_LINEA, stroke_width=2, stroke_opacity=0.55))
    farolas = VGroup(*[
        VGroup(Punto(P(i, j) + np.array([0.13, 0.13, 0]), color=FAROLA, radio=0.035))
        for i, j in [(-1, 1), (1, -1), (2, 2), (3, 0), (5, 2), (1, 4), (4, 4), (0, 3), (5, -1)]
    ])
    return cuadras, lineas, farolas


def ruta(pasos, inicio=(0, 0)):
    """'RRUU…' → lista de intersecciones."""
    i, j = inicio
    puntos = [P(i, j)]
    for p in pasos:
        i, j = (i + 1, j) if p == "R" else (i, j + 1)
        puntos.append(P(i, j))
    return puntos


class TaxistaVsEuclidiana(EscenaPacman):
    carpeta = Path(__file__).resolve().parent

    # ── utilidades de movimiento ──
    def recorrer(self, movil, puntos, vel=2.2, trazo=None, contador=None, desplaz=ORIGIN):
        """Animaciones para recorrer `puntos` girando en cada esquina; dibuja el trazo y sube el contador."""
        anims, recorrido = [], 0.0
        trazos = VGroup()
        for p0, p1 in zip(puntos[:-1], puntos[1:]):
            d = p1 - p0
            ang = np.arctan2(d[1], d[0])
            giro = (ang - movil.angulo + PI) % (2 * PI) - PI
            if abs(giro) > 1e-3:
                anims.append(Rotate(movil, giro, run_time=0.22))
                movil.angulo = ang
            seg = Line(p0 + desplaz, p1 + desplaz)
            recorrido += np.linalg.norm(d) / S
            grupo = [MoveAlongPath(movil, seg.copy(), rate_func=linear)]
            if trazo:
                t = neon(seg.copy().set_stroke(trazo, 6), trazo)
                trazos.add(t)
                grupo.append(Create(t, rate_func=linear))
            if contador is not None:
                grupo.append(contador.animate(rate_func=linear).set_value(recorrido))
            anims.append(AnimationGroup(*grupo, run_time=np.linalg.norm(d) / vel))
        return Succession(*anims), trazos

    def sacudir(self, fuerza=0.09):
        f = self.camera.frame
        c = f.get_center()
        self.play(Succession(*[f.animate(run_time=0.05).move_to(c + np.array([dx, dy, 0]) * fuerza)
                               for dx, dy in [(1, 0.5), (-1, -0.3), (0.7, -0.6), (-0.5, 0.4), (0, 0)]]))

    def limpiar_abajo(self, *mobs):
        mobs = [m for m in mobs if m is not None]
        if mobs:
            self.play(*[FadeOut(m, shift=DOWN * 0.2) for m in mobs], run_time=0.4)

    def construct(self):
        cuadras, lineas, farolas = ciudad()
        A, B = P(0, 0), P(4, 3)

        # ═══ 1 · DRON VS TAXI ═══
        self.beat(1)
        orden = sorted(cuadras, key=lambda c: np.linalg.norm(c.get_center() - P(2, 1.5)))
        self.sfx("escalonado", n=12, duracion=1.5)
        self.play(
            LaggedStart(*[FadeIn(c, scale=0.6) for c in orden], lag_ratio=0.04, run_time=1.6),
            Create(lineas, run_time=1.2),
        )
        self.play(LaggedStart(*[GrowFromCenter(f) for f in farolas], lag_ratio=0.1, run_time=0.6))
        pA, pB = Punto(A, AZUL), Punto(B, TEAL)
        el_taxi = taxi().move_to(A)
        el_dron = dron().move_to(A + UP * 0.05)
        el_dron.angulo = 0.0
        destino = VGroup(Circle(radius=0.32, color=TEAL, stroke_width=3), Circle(radius=0.5, color=TEAL, stroke_width=2,
                                                                               stroke_opacity=0.5)).move_to(B)
        self.sfx("pop")
        self.play(GrowFromCenter(pA), GrowFromCenter(pB), FadeIn(el_taxi, scale=0.3), run_time=0.6)
        self.sfx("whoosh")
        self.play(FadeIn(el_dron, shift=DOWN * 0.6, scale=1.6), Create(destino), run_time=0.7)
        # tarjeta "versus"
        vs = VGroup(
            VGroup(dron(tam=1.3), texto("DRON", 34, CIAN)).arrange(DOWN, buff=0.35),
            texto("VS", 64, BLANCO),
            VGroup(taxi(largo=1.25), texto("TAXI", 34, FAROLA)).arrange(DOWN, buff=0.55),
        ).arrange(RIGHT, buff=1.0).move_to([0, Y_ECUACIONES - 0.9, 0])
        pregunta = texto("¿Quién recorre menos?", 40, BLANCO).next_to(vs, DOWN, buff=0.7)
        self.sfx("despliegue")
        self.play(LaggedStart(FadeIn(vs[0], shift=RIGHT), GrowFromCenter(vs[1]), FadeIn(vs[2], shift=LEFT),
                              lag_ratio=0.3, run_time=1.0))
        self.play(Write(pregunta), run_time=0.8)
        self.sfx("impacto")
        self.play(Indicate(vs[1], color=ROSA, scale_factor=1.3), run_time=self.restante(0.5))
        self.cerrar_beat()

        # ═══ 2 · LA CIUDAD EN UN PLANO ═══
        self.beat(2)
        self.limpiar_abajo(vs, pregunta)
        eje_x = neon(Line(P(-1, 0) + LEFT * 0.2, P(5, 0) + RIGHT * 0.25).set_stroke(BLANCO, 3, 0.8), BLANCO)
        eje_y = neon(Line(P(0, -1) + DOWN * 0.2, P(0, 4) + UP * 0.25).set_stroke(BLANCO, 3, 0.8), BLANCO)
        nums = VGroup(*[texto(str(k), 20, GRIS).move_to(P(k, 0) + np.array([0.2, -0.22, 0])) for k in range(1, 5)],
                      *[texto(str(k), 20, GRIS).move_to(P(0, k) + np.array([-0.22, 0.2, 0])) for k in range(1, 4)])
        lA = Etiqueta("A", "(0, 0)", AZUL).next_to(A, DOWN + LEFT, buff=0.12)
        lB = Etiqueta("B", "(4, 3)", TEAL).next_to(B, UP, buff=0.3)
        self.play(Create(eje_x), Create(eje_y), run_time=0.9)
        self.sfx("escalonado", n=7, duracion=0.6)
        self.play(LaggedStart(*[FadeIn(n, scale=0.5) for n in nums], lag_ratio=0.08), run_time=0.7)
        self.sfx("pop")
        self.play(FadeIn(lA, shift=UP * 0.2), Flash(A, color=AZUL, flash_radius=0.35), run_time=0.6)
        self.sfx("pop")
        self.play(FadeIn(lB, shift=DOWN * 0.2), Flash(B, color=TEAL, flash_radius=0.35), run_time=0.6)
        c_uno = Cota(P(1, 2) + UP * 0.02, P(2, 2) + UP * 0.02, "1", BLANCO, lado=UP, sep=0.25)
        eqA = ecuacion("A", "=", "(0,\\,0)", colores={0: AZUL})
        eqB = ecuacion("B", "=", "(4,\\,3)", colores={0: TEAL})
        eqs = VGroup(eqA, eqB).arrange(RIGHT, buff=1.0).move_to([0, Y_ECUACIONES, 0])
        eq1 = ecuacion("\\text{1 cuadra}", "=", "1", colores={2: AMARILLO}).next_to(eqs, DOWN, buff=0.45)
        self.sfx("tic")
        self.play(Write(eqs), Create(c_uno), run_time=1.0)
        self.play(Write(eq1), Indicate(c_uno.etiqueta, color=AMARILLO), run_time=self.restante(0.5))
        self.cerrar_beat()

        # ═══ 3 · DISTANCIA EUCLIDIANA ═══
        self.beat(3)
        self.limpiar_abajo(eqs, eq1)
        self.play(FadeOut(c_uno), FadeOut(nums), run_time=0.3)
        diag = neon(Line(A, B).set_stroke(VERDE, 6), VERDE)
        self.sfx("whoosh")
        self.play(Create(diag, rate_func=linear), MoveAlongPath(el_dron, Line(A, B), rate_func=rate_functions.smooth),
                  run_time=2.2)
        self.sfx("ding")
        self.play(Flash(B, color=VERDE, flash_radius=0.5, num_lines=14), run_time=0.5)
        cx = Cota(A + DOWN * 0.02, P(4, 0) + DOWN * 0.02, "4", ROSA, lado=DOWN, sep=0.28, size=30)
        cy = Cota(P(4, 0), B, "3", AZUL, lado=RIGHT, sep=0.28, size=30)
        self.play(Create(cx), Create(cy), run_time=0.8)
        e1 = ecuacion("\\Delta x", "=", "4", ",\\quad", "\\Delta y", "=", "3",
                      colores={0: ROSA, 2: ROSA, 4: AZUL, 6: AZUL}).move_to([0, Y_ECUACIONES, 0])
        e2 = ecuacion("d_E", "=", "\\sqrt{", "4^2", "+", "3^2", "}", colores={0: VERDE, 3: ROSA, 5: AZUL})
        e2.next_to(e1, DOWN, buff=0.5)
        self.sfx("tic")
        self.play(Write(e1), run_time=0.9)
        self.play(Write(e2), run_time=1.1)
        e3 = ecuacion("d_E", "=", "\\sqrt{", "4^2", "+", "3^2", "}", "=", "5",
                      colores={0: VERDE, 3: ROSA, 5: AZUL, 8: VERDE}).move_to(e2)
        self.sfx("impacto")
        self.play(Transform(e2, e3), run_time=0.6)
        cinco = texto("5", 34, VERDE).move_to((A + B) / 2 + np.array([-0.35, 0.45, 0]))
        self.play(Flash(e2[-1], color=VERDE), GrowFromCenter(cinco), run_time=0.5)
        self.play(Indicate(e2, color=VERDE, scale_factor=1.06), run_time=self.restante(0.4))
        self.cerrar_beat()

        # ═══ 4 · ¿Y EL TAXI? ═══
        self.beat(4)
        self.limpiar_abajo(e1, e2)
        self.play(diag.animate.set_opacity(0.3), cinco.animate.set_opacity(0.4), FadeOut(cx), FadeOut(cy), run_time=0.4)
        ang = np.arctan2(3, 4)
        self.play(Rotate(el_taxi, ang), run_time=0.3)
        el_taxi.angulo = ang
        choque = A + np.array([0.24, 0.18, 0])
        self.play(el_taxi.animate.move_to(choque), run_time=0.7, rate_func=rate_functions.ease_in_quad)
        bloque = next(c for c in cuadras if c.celda == (0, 0))
        x_mark = cruz(choque + np.array([0.6, 0.55, 0]), escala=1.3)
        self.sfx("crash")
        self.play(Flash(choque, color=ROJO, num_lines=16, flash_radius=0.55, line_length=0.3),
                  bloque.caja.animate.set_stroke(ROJO, width=5, opacity=1),
                  GrowFromCenter(x_mark), run_time=0.45)
        self.sacudir()
        self.play(el_taxi.animate.move_to(A + np.array([0.05, 0.04, 0])), run_time=0.35)
        aviso = Pildora("Solo puede ir por las calles", ROJO, size=26).move_to([0, Y_ECUACIONES - 0.4, 0])
        self.sfx("error")
        self.play(FadeIn(aviso, scale=0.85, rate_func=rate_functions.ease_out_back), run_time=0.5)
        self.play(Indicate(bloque, color=ROJO, scale_factor=1.04), run_time=self.restante(0.4))
        self.cerrar_beat()

        # ═══ 5 · DISTANCIA DEL TAXISTA ═══
        self.beat(5)
        self.play(FadeOut(x_mark), FadeOut(aviso), bloque.caja.animate.set_stroke(ROJO, width=3, opacity=0.6),
                  el_taxi.animate.move_to(A), run_time=0.4)
        self.play(Rotate(el_taxi, -el_taxi.angulo), run_time=0.25)
        el_taxi.angulo = 0.0
        km = ValueTracker(0)
        cont = always_redraw(lambda: VGroup(
            RoundedRectangle(width=0.62, height=0.42, corner_radius=0.1, fill_color="#0A1226", fill_opacity=0.9,
                             stroke_color=NARANJA, stroke_width=2),
            DecimalNumber(km.get_value(), num_decimal_places=0, font_size=30, color=NARANJA),
        ).next_to(el_taxi, RIGHT, buff=0.12))
        self.add(cont)
        anim, ruta_L = self.recorrer(el_taxi, ruta("RRRRUUU"), vel=2.4, trazo=NARANJA, contador=km)
        self.sfx("escalonado", n=7, duracion=3.8)
        self.play(anim)
        self.sfx("ding")
        self.play(Flash(B, color=NARANJA, flash_radius=0.5), run_time=0.4)
        cx = Cota(A + DOWN * 0.3, P(4, 0) + DOWN * 0.3, "4", ROSA, lado=DOWN, sep=0.25, size=30)
        cy = Cota(P(4, 0) + RIGHT * 0.3, B + RIGHT * 0.3, "3", AZUL, lado=RIGHT, sep=0.25, size=30)
        self.play(Create(cx), Create(cy), run_time=0.6)
        t1 = ecuacion("d_T", "=", "|\\Delta x|", "+", "|\\Delta y|", colores={0: NARANJA, 2: ROSA, 4: AZUL})
        t1.move_to([0, Y_ECUACIONES, 0])
        t2 = ecuacion("d_T", "=", "4", "+", "3", "=", "7", colores={0: NARANJA, 2: ROSA, 4: AZUL, 6: NARANJA})
        t2.next_to(t1, DOWN, buff=0.5)
        self.play(Write(t2), run_time=1.0)
        self.sfx("impacto")
        self.play(Flash(t2[-1], color=NARANJA), Indicate(t2[-1], color=NARANJA, scale_factor=1.4), run_time=0.6)
        nombre = Pildora("Métrica del taxista · Manhattan", NARANJA, size=24).move_to([0, Y_PILDORA_BAJA, 0])
        self.play(Write(t1), run_time=1.0)
        self.sfx("despliegue")
        self.play(FadeIn(nombre, scale=0.85, rate_func=rate_functions.ease_out_back), run_time=0.5)
        self.play(Indicate(t1, color=NARANJA, scale_factor=1.05), run_time=self.restante(0.4))
        self.cerrar_beat()

        # ═══ 6 · ¿Y SI ZIGZAGUEA? ═══
        self.beat(6)
        self.sfx("scratch")
        self.play(*[FadeOut(m, shift=DOWN * 0.2) for m in (t1, t2, nombre)], FadeOut(cx), FadeOut(cy),
                  FadeOut(cont), ruta_L.animate.set_opacity(0.25), run_time=0.4)
        rutas = [("RURURUR", MORADO, np.array([-0.09, 0.09, 0])), ("UURRRUR", CIAN, np.array([0.09, -0.09, 0])),
                 ("URRUURR", ROSA, ORIGIN)]
        anims, trazos, taxis, kms, conts = [], VGroup(), VGroup(), [], VGroup()
        for pasos, col, dz in rutas:
            tx = taxi(color=col, largo=0.42).move_to(A + dz)
            k = ValueTracker(0)
            c = always_redraw(lambda tx=tx, k=k, col=col: DecimalNumber(
                k.get_value(), num_decimal_places=0, font_size=26, color=col).next_to(tx, UP, buff=0.08))
            a, tr = self.recorrer(tx, ruta(pasos), vel=3.3, trazo=col, contador=k, desplaz=dz)
            anims.append(a)
            trazos.add(tr)
            taxis.add(tx)
            kms.append(k)
            conts.add(c)
        self.play(FadeOut(el_taxi), LaggedStart(*[FadeIn(t, scale=0.4) for t in taxis], lag_ratio=0.2), run_time=0.5)
        self.add(conts)
        self.sfx("escalonado", n=7, duracion=3.3)
        self.play(AnimationGroup(*anims))
        filas = VGroup(*[
            VGroup(texto(n, 28, col), ecuacion("=", "7", colores={1: col}, size=46), check(escala=0.8))
            .arrange(RIGHT, buff=0.3)
            for n, (_, col, _) in zip(["Ruta 1", "Ruta 2", "Ruta 3"], rutas)
        ]).arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to([0, Y_ECUACIONES - 0.7, 0])
        self.sfx("escalonado", n=3, duracion=0.45)
        self.play(LaggedStart(*[FadeIn(f, shift=RIGHT * 0.3) for f in filas], lag_ratio=0.25), run_time=0.7)
        self.sfx("ding")
        self.play(Flash(B, color=VERDE, flash_radius=0.6, num_lines=18), run_time=self.restante(0.4))
        self.cerrar_beat()

        # ═══ 7 · COMPARACIÓN ═══
        self.beat(7)
        self.limpiar_abajo(filas)
        self.play(FadeOut(trazos), FadeOut(taxis), FadeOut(conts), ruta_L.animate.set_opacity(1),
                  diag.animate.set_opacity(1), cinco.animate.set_opacity(1), run_time=0.5)
        u = 0.72
        barras = VGroup()
        for nom, val, col in [("DRON", 5, VERDE), ("TAXI", 7, NARANJA)]:
            et = texto(nom, 28, col)
            barra = RoundedRectangle(width=val * u, height=0.5, corner_radius=0.1, fill_color=col,
                                     fill_opacity=0.85, stroke_width=0)
            v = texto(str(val), 30, BLANCO)
            barras.add(VGroup(et, barra, v))
        for i, f in enumerate(barras):
            f[0].move_to([-3.4, Y_ECUACIONES - i * 0.85, 0])
            f[1].next_to([-2.6, Y_ECUACIONES - i * 0.85, 0], RIGHT, buff=0)
            f[2].next_to(f[1], RIGHT, buff=0.2)
        self.play(*[FadeIn(f[0]) for f in barras], run_time=0.3)
        self.sfx("whoosh")
        self.play(*[GrowFromEdge(f[1], LEFT) for f in barras], run_time=1.0)
        self.play(*[FadeIn(f[2], scale=0.5) for f in barras], run_time=0.3)
        desig = ecuacion("d_E", "\\le", "d_T", colores={0: VERDE, 2: NARANJA}, size=64)
        desig.move_to([0, Y_ECUACIONES - 2.4, 0])
        self.sfx("impacto")
        self.play(Write(desig), run_time=0.8)
        self.play(Indicate(desig, color=AMARILLO, scale_factor=1.15), run_time=self.restante(0.4))
        self.cerrar_beat()

        # ═══ 8 · ¿CÓMO SE VE UN CÍRCULO? ═══
        self.beat(8)
        self.limpiar_abajo(barras, desig)
        self.play(*[FadeOut(m) for m in (diag, cinco, ruta_L, el_dron, lA, lB, pA, pB, destino)],
                  bloque.caja.animate.set_stroke(CUADRA_BORDE, 2.5, 0.75), run_time=0.6)
        Pc = P(2, 2)
        pP = Punto(Pc, MORADO, radio=0.09)
        lP = Etiqueta("P", "(2, 2)", MORADO).next_to(Pc, DOWN + RIGHT, buff=0.12)
        self.sfx("pop")
        self.play(GrowFromCenter(pP), FadeIn(lP), Flash(Pc, color=MORADO), run_time=0.6)
        R = 2 * S
        radio = Line(Pc, Pc + RIGHT * R).set_stroke(VERDE, 4)
        r_lab = texto("2", 28, VERDE).next_to(radio, UP, buff=0.12)
        self.play(Create(radio), FadeIn(r_lab), run_time=0.5)
        circ = neon(Circle(radius=R, color=VERDE, stroke_width=6).move_to(Pc), VERDE)
        self.remove(r_lab)
        self.sfx("whoosh", d=1.6)
        self.play(Create(circ, rate_func=linear), Rotate(radio, 2 * PI, about_point=Pc, rate_func=linear),
                  run_time=2.0)
        ec = ecuacion("\\sqrt{\\Delta x^2", "+", "\\Delta y^2}", "=", "2", colores={0: VERDE, 2: VERDE, 4: VERDE})
        ec.move_to([0, Y_ECUACIONES, 0])
        self.play(Write(ec), run_time=0.9)
        self.sfx("subida")
        self.play(circ[1].animate.set_stroke(width=9), run_time=self.restante(0.3), rate_func=there_and_back)
        self.cerrar_beat()

        # ═══ 9 · UN CÍRCULO… CUADRADO ═══
        self.beat(9)
        self.play(FadeOut(radio), circ[0].animate.set_stroke(opacity=0.04), circ[1].animate.set_stroke(opacity=0.4), run_time=0.3)
        pts = [(4, 2), (3, 3), (2, 4), (1, 3), (0, 2), (1, 1), (2, 0), (3, 1)]
        puntos_t = VGroup(*[Punto(P(*p), NARANJA, radio=0.09) for p in pts])
        self.sfx("escalonado", n=8, duracion=1.1)
        self.play(LaggedStart(*[AnimationGroup(GrowFromCenter(d), Flash(d, color=NARANJA, flash_radius=0.3))
                                for d in puntos_t], lag_ratio=0.15), run_time=1.3)
        rombo = neon(Polygon(P(4, 2), P(2, 4), P(0, 2), P(2, 0), color=NARANJA, stroke_width=6), NARANJA)
        self.play(Create(rombo), run_time=1.0)
        ec2 = ecuacion("|\\Delta x|", "+", "|\\Delta y|", "=", "2", colores={0: NARANJA, 2: NARANJA, 4: NARANJA})
        ec2.next_to(ec, DOWN, buff=0.5)
        self.play(Write(ec2), run_time=0.8)
        fantasma = circ[1].copy().set_stroke(opacity=1)
        self.sfx("caida")
        self.play(ReplacementTransform(fantasma, rombo.copy()), run_time=0.9)
        frase = Pildora("¡Los círculos son cuadrados!", NARANJA, size=28).move_to([0, Y_PILDORA_BAJA, 0])
        self.sfx("despliegue")
        self.play(FadeIn(frase, scale=0.8, rate_func=rate_functions.ease_out_back),
                  rombo[1].animate.set_stroke(width=9), run_time=0.6)
        self.play(frase.animate(rate_func=there_and_back).scale(1.1), run_time=self.restante(0.4))
        self.cerrar_beat()

        # ═══ 10 · RETO ═══
        self.beat(10)
        self.limpiar_abajo(ec, ec2, frase)
        quedan = {id(m) for m in [self.fondo, self.pildora, cuadras, lineas, farolas, *cuadras, *lineas, *farolas]}
        sobrantes = [m for m in self.mobjects if id(m) not in quedan]
        self.sfx("glitch")
        self.play(*[FadeOut(m) for m in sobrantes], run_time=0.5)
        pA, pB = Punto(A, AZUL), Punto(B, TEAL)
        lA = Etiqueta("A", "(0, 0)", AZUL).next_to(A, DOWN + LEFT, buff=0.12)
        lB = Etiqueta("B", "(4, 3)", TEAL).next_to(B, UP, buff=0.3)
        self.play(GrowFromCenter(pA), GrowFromCenter(pB), FadeIn(lA), FadeIn(lB), run_time=0.5)
        panel = Panel("Reto", ancho=8.3, alto=3.6, color=AMARILLO).move_to([0, Y_ECUACIONES - 1.3, 0])
        lineas_reto = VGroup(
            texto("A (0, 0)  →  B (4, 3)", 26, BLANCO),
            texto("Solo por calles, sin retroceder", 23, GRIS),
            texto("¿Cuántas rutas de longitud 7?", 27, AMARILLO),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to(panel.caja).shift(DOWN * 0.15 + LEFT * 0.55)
        self.sfx("despliegue")
        self.play(FadeIn(panel, scale=0.9), LaggedStart(*[FadeIn(l, shift=UP * 0.2) for l in lineas_reto],
                                                        lag_ratio=0.25), run_time=1.0)
        rnd = random.Random(11)
        destellos = []
        for _ in range(6):
            pasos = list("RRRRUUU")
            rnd.shuffle(pasos)
            pl = VGroup(*[Line(a, b) for a, b in zip(ruta(pasos)[:-1], ruta(pasos)[1:])])
            pl.set_stroke(AMARILLO, 5, 0.85)
            destellos.append(Succession(Create(pl, run_time=0.55), FadeOut(pl, run_time=0.35)))
        self.sfx("escalonado", n=6, duracion=1.6)
        self.play(LaggedStart(*destellos, lag_ratio=0.35))
        interrog = texto("?", 110, AMARILLO).move_to(panel.caja.get_right() + LEFT * 0.7 + DOWN * 0.1)
        self.sfx("impacto")
        self.play(GrowFromCenter(interrog), run_time=0.4)
        self.play(Indicate(interrog, color=AMARILLO, scale_factor=1.3), run_time=self.restante(0.6))
        self.cerrar_beat()
        self.wait(0.8)
