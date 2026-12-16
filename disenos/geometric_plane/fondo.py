"""Fondo de pizarra pre-renderizado con Pillow: viñeta, cuadrícula fina, piso en perspectiva y polvo.

Se genera una vez por resolución y se guarda en _cache/.
"""
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .tema import CUADRICULA, FONDO_BORDE, FONDO_CENTRO

CACHE = Path(__file__).parent / "_cache"
VERSION = 2   # súbelo si cambias el dibujo para invalidar la caché


def _rgb(c):
    c = c.lstrip("#")
    return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], dtype=float)


def generar_fondo(w=1080, h=1920, semilla=3, piso=True):
    CACHE.mkdir(exist_ok=True)
    ruta = CACHE / f"fondo_v{VERSION}_{w}x{h}_{semilla}_{int(piso)}.png"
    if ruta.exists():
        return str(ruta)
    k = h / 1920               # escala de trazos: misma medida en unidades en 9:16 y 16:9
    u = h * 9 / 16             # ancho de referencia (= w en 9:16) para radios de luces

    # Viñeta radial: centro algo más claro, bordes casi negros
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    d = np.sqrt(((xx - w * 0.5) / (w * 0.75)) ** 2 + ((yy - h * 0.42) / (h * 0.62)) ** 2)
    t = np.clip(d, 0, 1) ** 1.6
    base = _rgb(FONDO_CENTRO) * (1 - t[..., None]) + _rgb(FONDO_BORDE) * t[..., None]
    img = Image.fromarray(base.astype(np.uint8), "RGB").convert("RGBA")

    # Cuadrícula fina uniforme (como papel milimetrado oscuro)
    rej = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(rej)
    col = tuple(int(v) for v in _rgb(CUADRICULA))
    paso = 72 * k
    x0 = (w / 2) % paso
    for i in range(int(w / paso) + 2):
        x = x0 + i * paso
        dr.line([(x, 0), (x, h)], fill=col + (70,), width=max(1, round(k)))
    for i in range(int(h / paso) + 2):
        y = i * paso
        dr.line([(0, y), (w, y)], fill=col + (70,), width=max(1, round(k)))
    img = Image.alpha_composite(img, rej)

    # Piso en perspectiva en la franja baja: líneas que fugan a un punto y horizontales que se juntan
    if piso:
        capa = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        dp = ImageDraw.Draw(capa)
        horizonte, fuga_x = h * 0.70, w * 0.5
        for i in range(-14, 15):
            x_abajo = fuga_x + i * 150 * k
            dp.line([(fuga_x + i * 14 * k, horizonte), (x_abajo, h)], fill=(120, 140, 155, 60), width=max(1, round(1.3 * k)))
        for j in range(1, 16):
            y = horizonte + (h - horizonte) * (j / 15) ** 1.8
            dp.line([(0, y), (w, y)], fill=(120, 140, 155, int(25 + 45 * j / 15)), width=max(1, round(1.3 * k)))
        # se desvanece hacia el horizonte
        masc = Image.new("L", (w, h), 0)
        dm = ImageDraw.Draw(masc)
        for y in range(int(horizonte), h):
            dm.line([(0, y), (w, y)], fill=int(255 * min(1, (y - horizonte) / (h * 0.12))))
        capa.putalpha(Image.fromarray(np.minimum(np.array(capa.split()[3]), np.array(masc))))
        img = Image.alpha_composite(img, capa)

    # Reflejos suaves (azul a la izquierda, teal a la derecha) como luz de las figuras
    luz = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dl = ImageDraw.Draw(luz)
    for cx, cy, r, c, a in [(0.18, 0.80, 0.30, "#2A5A8C", 55), (0.85, 0.82, 0.28, "#2C7A6C", 45),
                            (0.5, 0.35, 0.45, "#26323D", 60)]:
        dl.ellipse([cx * w - r * u, cy * h - r * u, cx * w + r * u, cy * h + r * u],
                   fill=tuple(int(v) for v in _rgb(c)) + (a,))
    img = Image.alpha_composite(img, luz.filter(ImageFilter.GaussianBlur(90 * k)))

    # Polvo: puntitos tenues
    rnd = random.Random(semilla)
    dd = ImageDraw.Draw(img)
    for _ in range(120):
        x, y = rnd.random() * w, rnd.random() * h
        r = rnd.choice([0.8, 1, 1.4]) * k
        dd.ellipse([x - r, y - r, x + r, y + r], fill=(170, 190, 205, rnd.randint(20, 70)))
    img.convert("RGB").save(ruta)
    return str(ruta)


if __name__ == "__main__":
    print(generar_fondo())
