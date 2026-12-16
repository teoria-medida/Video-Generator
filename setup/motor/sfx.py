"""Catálogo de efectos de sonido sintetizados con numpy (sin internet ni archivos externos).

Los comparten todos los diseños. Un archivo propio en setup/motor/sonidos/<nombre>.mp3 o .wav
reemplaza al sintetizado. Regenerar todos:  .venv/bin/python setup/motor/sfx.py
"""
import wave
from pathlib import Path

import numpy as np

SR = 44100
DIR_PROPIOS = Path(__file__).parent / "sonidos"
DIR_GEN = DIR_PROPIOS / "_gen"
rng = np.random.default_rng(7)


def _t(d):
    return np.arange(int(SR * d)) / SR


def _env(n, ataque=0.005, decay=8.0):
    t = np.arange(n) / SR
    a = np.clip(t / ataque, 0, 1)
    return a * np.exp(-decay * t)


def _lowpass(x, alpha):
    """Pasa-bajos de un polo; alpha (0-1) puede variar en el tiempo."""
    alpha = np.broadcast_to(alpha, x.shape)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += alpha[i] * (x[i] - acc)
        y[i] = acc
    return y


def _sweep(f0, f1, d, curva="exp"):
    t = _t(d)
    f = f0 * (f1 / f0) ** (t / d) if curva == "exp" else f0 + (f1 - f0) * t / d
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def _reverb(x, cola=0.35, mezcla=0.3):
    y = np.concatenate([x, np.zeros(int(SR * cola))])
    for ms, g in [(29, 0.5), (41, 0.4), (67, 0.3), (97, 0.22), (131, 0.15)]:
        k = int(SR * ms / 1000)
        y[k:k + len(x)] += mezcla * g * x
    return y


def pop(tono=1.0):
    d = 0.09
    return _sweep(700 * tono, 320 * tono, d) * _env(int(SR * d), 0.002, 45)


def tic():
    d = 0.03
    x = np.diff(rng.standard_normal(int(SR * d) + 1)) * 0.5
    return x * _env(len(x), 0.0005, 180)


def ding():
    t = _t(1.3)
    x = sum(a * np.sin(2 * np.pi * f * t) for f, a in [(1318.5, 1), (2637, 0.35), (3955, 0.12), (1975.5, 0.2)])
    return _reverb(x * _env(len(t), 0.002, 3.2))


def whoosh(d=0.5, subir=False):
    n = int(SR * d)
    forma = np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    corte = 0.02 + 0.25 * (np.linspace(0, 1, n) if subir else forma)
    x = _lowpass(rng.standard_normal(n), corte)
    return x * forma


def despliegue():
    w = whoosh(0.55, subir=True)
    t = _t(0.55)
    brillo = sum(np.sin(2 * np.pi * f * t) for f in (2093, 2637, 3136)) * np.clip((t - 0.25) / 0.3, 0, 1)
    return w + 0.08 * brillo * np.exp(-3 * np.clip(t - 0.45, 0, None))


def escalonado(n=6, duracion=1.0):
    total = np.zeros(int(SR * (duracion + 0.15)))
    for k in range(n):
        p = pop(2 ** (k * 2 / 12))   # sube un tono entero por elemento
        i = int(SR * duracion * k / max(n, 1))
        total[i:i + len(p)] += p[:len(total) - i]
    return total


def impacto():
    d = 0.7
    golpe = _sweep(130, 38, d) * _env(int(SR * d), 0.003, 5)
    clic = _lowpass(rng.standard_normal(int(SR * 0.04)), 0.3) * _env(int(SR * 0.04), 0.0005, 80)
    golpe[:len(clic)] += clic
    return _reverb(_lowpass(golpe, 0.08), 0.3, 0.2)


def crash():
    base = impacto()
    d = 0.9
    vidrio = np.diff(rng.standard_normal(int(SR * d) + 1))
    vidrio *= _env(len(vidrio), 0.001, 5.5) * (0.6 + 0.4 * (rng.random(len(vidrio)) > 0.97))
    x = np.zeros(max(len(base), len(vidrio)))
    x[:len(base)] += base
    x[:len(vidrio)] += 0.55 * vidrio
    return _reverb(x, 0.4, 0.35)


def subida(d=1.6):
    t = _t(d)
    tono = _sweep(180, 1400, d)
    ruido = _lowpass(rng.standard_normal(len(t)), 0.02 + 0.3 * t / d)
    return (0.6 * tono + ruido) * (t / d) ** 2


def caida():
    d = 1.1
    sub = _sweep(90, 32, d) * _env(int(SR * d), 0.004, 3)
    imp = impacto()[:len(sub)]
    sub[:len(imp)] += 0.6 * imp
    return _reverb(_lowpass(sub, 0.06), 0.4, 0.3)


def glitch():
    trozos = []
    for _ in range(9):
        d = rng.uniform(0.015, 0.045)
        t = _t(d)
        if rng.random() < 0.5:
            trozos.append(np.sign(np.sin(2 * np.pi * rng.uniform(200, 1800) * t)) * 0.6)
        else:
            trozos.append(rng.standard_normal(len(t)) * 0.5)
        trozos.append(np.zeros(int(SR * rng.uniform(0, 0.02))))
    return np.concatenate(trozos)


def scratch():
    d = 0.45
    t = _t(d)
    vel = np.sin(2 * np.pi * 6 * t) * np.exp(-2 * t)
    fase = np.cumsum(300 + 900 * vel) / SR
    sierra = 2 * (fase * 1 % 1) - 1
    return _lowpass(sierra + 0.3 * rng.standard_normal(len(t)), 0.35) * _env(len(t), 0.005, 3)


def error():
    t = _t(0.22)
    tono = np.sign(np.sin(2 * np.pi * 140 * t)) * 0.5 * _env(len(t), 0.003, 6)
    return np.concatenate([tono, np.zeros(int(SR * 0.06)), tono])


CATALOGO = {
    "pop": pop, "tic": tic, "ding": ding, "whoosh": whoosh, "despliegue": despliegue,
    "escalonado": escalonado, "impacto": impacto, "crash": crash, "subida": subida,
    "caida": caida, "glitch": glitch, "scratch": scratch, "error": error,
}


def _guardar(x, ruta):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
    pcm = (x * 32767).astype(np.int16)
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def ruta_sonido(nombre, **params):
    """Ruta del sonido: archivo propio si existe; si no, lo sintetiza (con caché)."""
    for ext in (".mp3", ".wav"):
        propio = DIR_PROPIOS / f"{nombre}{ext}"
        if propio.exists() and not params:
            return str(propio)
    if nombre not in CATALOGO:
        raise KeyError(f"Sonido desconocido: {nombre}. Opciones: {', '.join(CATALOGO)}")
    DIR_GEN.mkdir(parents=True, exist_ok=True)
    sufijo = "_".join(f"{k}{v}" for k, v in sorted(params.items()))
    ruta = DIR_GEN / f"{nombre}{'_' + sufijo if sufijo else ''}.wav"
    if not ruta.exists():
        _guardar(CATALOGO[nombre](**params), ruta)
    return str(ruta)


if __name__ == "__main__":
    for n in CATALOGO:
        print(ruta_sonido(n))
