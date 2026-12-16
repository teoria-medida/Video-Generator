"""Fondo nocturno pre-renderizado con Pillow: degradado, cuadrícula, bokeh desenfocado, estrellas y luna."""
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

CACHE = Path(__file__).parent / "_cache"   # se regenera solo


def _hex(c, a=255):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def generar_fondo(w=1080, h=1920, semilla=7, luna=True):
    CACHE.mkdir(exist_ok=True)
    ruta = CACHE / f"fondo_{w}x{h}_{semilla}_{int(luna)}.png"
    if ruta.exists():
        return str(ruta)
    k = h / 1920               # escala de trazos: misma medida en unidades en 9:16 y 16:9
    u = h * 9 / 16             # ancho de referencia (= w en 9:16) para radios de luces
    img = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(img)
    top, bot = _hex("#060816"), _hex("#090B19")
    for y in range(h):
        t = y / h
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3)) + (255,))

    # Bokeh: círculos grandes muy difuminados (morado, teal, granate)
    capa = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dc = ImageDraw.Draw(capa)
    for cx, cy, r, col, a in [
        (0.28, 0.17, 0.33, "#1E1A3C", 150), (0.95, 0.60, 0.30, "#0F2A38", 150),
        (0.34, 0.77, 0.32, "#22142A", 140), (0.80, 0.05, 0.10, "#1B2040", 90),
    ]:
        dc.ellipse([cx * w - r * u, cy * h - r * u, cx * w + r * u, cy * h + r * u], fill=_hex(col, a))
    capa = capa.filter(ImageFilter.GaussianBlur(28 * k))
    img = Image.alpha_composite(img, capa)

    # Cuadrícula tenue
    rej = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(rej)
    paso = int(60 * k)
    for x in range(0, w, paso):
        dr.line([(x, 0), (x, h)], fill=_hex("#1A2244", 55), width=1)
    for y in range(0, h, paso):
        dr.line([(0, y), (w, y)], fill=_hex("#1A2244", 55), width=1)
    img = Image.alpha_composite(img, rej)

    # Estrellas
    rnd = random.Random(semilla)
    est = ImageDraw.Draw(img)
    for _ in range(int(90)):
        x, y = rnd.random() * w, rnd.random() * h * 0.55
        r = rnd.choice([1, 1, 1.5, 2]) * k
        est.ellipse([x - r, y - r, x + r, y + r], fill=_hex("#8A94AD", rnd.randint(60, 160)))

    # Luna con halos
    if luna:
        cx, cy = 0.893 * w, 0.0625 * h
        halo = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        dh = ImageDraw.Draw(halo)
        for r, a in [(115, 22), (75, 40)]:
            r *= k
            dh.ellipse([cx - r, cy - r, cx + r, cy + r], fill=_hex("#C8D2F0", a))
        halo = halo.filter(ImageFilter.GaussianBlur(4 * k))
        img = Image.alpha_composite(img, halo)
        r = 40 * k
        ImageDraw.Draw(img).ellipse([cx - r, cy - r, cx + r, cy + r], fill=_hex("#DDE3F2"))
    img.convert("RGB").save(ruta)
    return str(ruta)
