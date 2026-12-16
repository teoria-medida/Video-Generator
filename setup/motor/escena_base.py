"""Escena (9:16 o 16:9, ver lienzo.py) sincronizada por beats con la narración. Común a todos los diseños.

Cada diseño la hereda y define:
  - COLORES: nombre de color del guion → hex
  - montar_fondo(): agrega el fondo del diseño
  - cambiar_seccion(titulo, color): el rótulo de sección de cada beat (píldora, título serif…)
  - GANANCIA_SFX (opcional): ajusta la ganancia de los efectos para ese diseño
"""
import json
import os
import sys
from pathlib import Path

from manim import MovingCameraScene, config, logger

from .lienzo import ALTO_PX, ALTO_U, ANCHO_PX, ANCHO_U, FPS
from .sfx import ruta_sonido

HERRAMIENTAS = Path(__file__).resolve().parent.parent / "herramientas"
if str(HERRAMIENTAS) not in sys.path:
    sys.path.insert(0, str(HERRAMIENTAS))
from guion import leer_guion  # noqa: E402
from subtitulos import _norm  # noqa: E402

config.pixel_width, config.pixel_height, config.frame_rate = ANCHO_PX, ALTO_PX, FPS
config.frame_height, config.frame_width = ALTO_U, ANCHO_U

PAUSA = 0.35            # respiro entre beats (s)
PALABRAS_POR_SEG = 2.6  # para estimar duraciones si aún no hay audio
# Ganancia (dB) de cada efecto: siempre por debajo de la voz
GANANCIA_SFX = {"pop": -15, "tic": -16, "escalonado": -14, "whoosh": -13, "despliegue": -13, "ding": -14,
                "impacto": -9, "crash": -9, "caida": -8, "subida": -15, "glitch": -16, "scratch": -13,
                "error": -15}


class EscenaNarrada(MovingCameraScene):
    carpeta = None        # Path de videos/<slug>; la define la escena del video
    COLORES = {}          # lo define el diseño
    GANANCIA_SFX = {}     # ajustes del diseño sobre GANANCIA_SFX

    def setup(self):
        super().setup()
        self.guion = {b["n"]: b for b in leer_guion(self.carpeta / "guion.md")}
        ruta_m = self.carpeta / "audio" / "manifest.json"
        self.manifest = {}
        if ruta_m.exists() and os.environ.get("SIN_AUDIO") != "1":
            self.manifest = {b["n"]: b for b in json.loads(ruta_m.read_text(encoding="utf-8"))}
        else:
            logger.warning("Sin manifest de audio: duraciones estimadas y video mudo.")
        self.linea_tiempo = []
        self._n, self._inicio, self._dur = 0, 0.0, 0.0
        self.montar_fondo()

    # ── ganchos del diseño ──
    def montar_fondo(self):
        """El diseño agrega aquí su fondo."""

    def cambiar_seccion(self, titulo, color):
        """El diseño muestra aquí el rótulo de sección del beat."""

    def color(self, nombre):
        return self.COLORES.get(nombre, nombre)

    # ── tiempo ──
    @property
    def t(self):
        return self.renderer.time

    def duracion_beat(self, n):
        if n in self.manifest:
            return self.manifest[n]["duracion"]
        return len(self.guion[n]["texto"].split()) / PALABRAS_POR_SEG

    def beat(self, n, seccion=True, pildora=None):
        """Inicia el beat n: lanza su audio y (opcional) cambia el rótulo de sección."""
        if pildora is not None:   # nombre anterior del parámetro
            seccion = pildora
        self._n, self._inicio, self._dur = n, self.t, self.duracion_beat(n)
        if n in self.manifest:
            self.add_sound(str(self.carpeta / self.manifest[n]["archivo"]))
        self.linea_tiempo.append({"n": n, "inicio": round(self._inicio, 3)})
        if seccion:
            b = self.guion[n]
            self.cambiar_seccion(b["pildora"], self.color(b["color"]))

    def momento(self, palabra, vez=1):
        """Segundos desde ahora hasta que la narración del beat actual dice `palabra` por `vez`-ésima vez
        (0 si ya pasó). Sin audio, se estima por la posición de la palabra en el texto."""
        buscada = _norm(palabra)
        if self._n in self.manifest:
            tiempos = [w["t"] for w in self.manifest[self._n]["palabras"] if _norm(w["texto"]) == buscada]
        else:
            tiempos = [i / PALABRAS_POR_SEG for i, p in enumerate(self.guion[self._n]["texto"].split())
                       if _norm(p) == buscada]
        if len(tiempos) < vez:
            logger.warning(f"No encontré la palabra '{palabra}' (vez {vez}) en el beat {self._n}")
            return 0.0
        return max(0.0, self._inicio + tiempos[vez - 1] - self.t)

    def sfx(self, nombre, palabra=None, ganancia=None, vez=1, **params):
        """Efecto de sonido ahora (con la siguiente animación) o en la `palabra` del beat actual."""
        desfase = 0.0
        if palabra is not None and self._n in self.manifest:
            desfase = self.momento(palabra, vez)
        if ganancia is None:
            ganancia = {**GANANCIA_SFX, **self.GANANCIA_SFX}.get(nombre, -12)
        self.add_sound(ruta_sonido(nombre, **params), time_offset=desfase, gain=ganancia)

    def esperar_palabra(self, palabra, vez=1, minimo=0.0):
        """Espera hasta que la voz diga `palabra` (útil para sincronizar una animación)."""
        dt = self.momento(palabra, vez)
        if dt > max(0.01, minimo):
            self.wait(dt)

    def restante(self, minimo=0.2):
        return max(minimo, self._inicio + self._dur - self.t)

    def cerrar_beat(self):
        falta = self._inicio + self._dur + PAUSA - self.t
        if falta > 0.01:
            self.wait(falta)
        elif falta < -0.05:
            logger.warning(f"Beat {self._n}: la animación excede la narración por {-falta:.2f}s")

    def tear_down(self):
        super().tear_down()
        salida = self.carpeta / "salida"
        salida.mkdir(exist_ok=True)
        (salida / "linea_tiempo.json").write_text(
            json.dumps({"beats": self.linea_tiempo, "total": round(self.t, 3)}, indent=2), encoding="utf-8")
