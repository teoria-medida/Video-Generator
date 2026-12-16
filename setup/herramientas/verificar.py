"""Pruebas del stack: diseños, videos (narrativa + config JSON), guiones, subtítulos, sonidos y un render de humo por diseño.

Uso:  .venv/bin/python setup/herramientas/verificar.py [--rapido] [--diseno NOMBRE]
      --rapido  omite el render de humo (unos segundos por diseño y formato: 9:16 y 16:9)
Sale con código 1 si algo falla.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SETUP = RAIZ / "setup"
sys.path[:0] = [str(SETUP), str(SETUP / "herramientas"), str(RAIZ)]

from guion import leer_guion  # noqa: E402
from motor import diseno as dis  # noqa: E402

CLASE_ESCENA = re.compile(r"^class (\w+)\((?:\w+\.)?Escena\w*\)", re.M)
CLAVES_SUBS = {"fuente", "tamano", "dicho", "por_decir"}
fallas, avisos = [], []


def ok(msg):
    print(f"  \033[32m✓\033[0m {msg}")


def falla(msg):
    fallas.append(msg)
    print(f"  \033[31m✗\033[0m {msg}")


def aviso(msg):
    avisos.append(msg)
    print(f"  \033[33m!\033[0m {msg}")


def revisar_diseno(nombre):
    from motor.escena_base import EscenaNarrada
    try:
        mod = dis.cargar(nombre)
    except Exception as e:  # noqa: BLE001
        falla(f"{nombre}: no se puede importar ({type(e).__name__}: {e})")
        return None
    escenas = [v for v in vars(mod).values()
               if isinstance(v, type) and issubclass(v, EscenaNarrada) and v is not EscenaNarrada]
    if not escenas:
        falla(f"{nombre}: no define una subclase de EscenaNarrada")
    else:
        e = escenas[0]
        if not e.COLORES:
            falla(f"{nombre}: {e.__name__}.COLORES está vacío")
        for gancho in ("montar_fondo", "cambiar_seccion"):
            if getattr(e, gancho) is getattr(EscenaNarrada, gancho):
                falla(f"{nombre}: {e.__name__} no implementa {gancho}()")
    est = getattr(mod, "ESTILO_SUBTITULOS", None)
    if not isinstance(est, dict) or not CLAVES_SUBS <= est.keys():
        falla(f"{nombre}: ESTILO_SUBTITULOS debe ser un dict con {sorted(CLAVES_SUBS)}")
    else:
        from subtitulos import cabecera
        for formato in ("9:16", "16:9"):
            cab = cabecera(est, formato)
            if "Style: Sub," not in cab or "{" in cab:
                falla(f"{nombre}: la cabecera .ass {formato} no se formó bien")
    doc = RAIZ / "disenos" / nombre / "DISENO.md"
    if not doc.exists():
        falla(f"{nombre}: falta DISENO.md (el manual de estilo)")
    elif not re.search(r"^> ", doc.read_text(encoding="utf-8"), re.M):
        aviso(f"{nombre}: DISENO.md sin línea '> descripción' (el resumen del diseño)")
    if not fallas or not any(f.startswith(nombre + ":") for f in fallas):
        ok(f"diseño {nombre}: {escenas[0].__name__ if escenas else '?'}, {len(escenas[0].COLORES) if escenas else 0} colores, subtítulos en {est.get('fuente') if est else '?'}")
    return mod


def revisar_video(carpeta):
    slug = carpeta.name
    try:
        cfg = dis.config_video(slug)
    except Exception as e:  # noqa: BLE001
        falla(f"{slug}: {e}")
        return
    mod = dis.cargar(cfg["diseno"])
    colores = next(v for v in vars(mod).values() if isinstance(v, type) and hasattr(v, "COLORES") and v.COLORES).COLORES
    problemas = 0
    guion_md = carpeta / "guion.md"
    beats = leer_guion(guion_md) if guion_md.exists() else []
    if not beats:
        aviso(f"{slug}: guion.md sin beats todavía")
    for b in beats:
        if b["color"] not in colores and not b["color"].startswith("#"):
            falla(f"{slug}: beat {b['n']} usa el color '{b['color']}', que no existe en {cfg['diseno']}")
            problemas += 1
        if not b["texto"]:
            falla(f"{slug}: beat {b['n']} sin narración")
            problemas += 1
    escena = carpeta / "escena.py"
    if escena.exists():
        if not CLASE_ESCENA.search(escena.read_text(encoding="utf-8")):
            falla(f"{slug}: escena.py no tiene `class X(Escena…)`")
            problemas += 1
        if f"disenos.{cfg['diseno']}" not in escena.read_text(encoding="utf-8"):
            aviso(f"{slug}: escena.py no importa disenos.{cfg['diseno']} (¿cambió \"diseno\" en el JSON de la narrativa?)")
    manifest = carpeta / "audio" / "manifest.json"
    if manifest.exists() and beats:
        m = json.loads(manifest.read_text(encoding="utf-8"))
        if [b["texto"] for b in m] != [b["texto"] for b in beats]:
            aviso(f"{slug}: la narración cambió desde la última voz: produce sin --reusar-audio")
        total = sum(b["duracion"] for b in m)
        if abs(total - cfg["duracion_s"]) > 0.15 * cfg["duracion_s"]:
            aviso(f"{slug}: la voz dura {total:.0f} s y \"duracion_s\" pide {cfg['duracion_s']} s (±15 %)")
    if not problemas:
        ok(f"video {slug}: diseño {cfg['diseno']} {cfg['formato']}, {len(beats)} beats, objetivo {cfg['duracion_s']} s,"
           f" logo {'sí' if cfg['logo'] else 'no'}, subtítulos {'sí' if cfg['subtitulos'] else 'no'}")


def revisar_sonidos():
    from motor.sfx import CATALOGO, ruta_sonido
    try:
        for n in CATALOGO:
            assert Path(ruta_sonido(n)).exists()
        ok(f"{len(CATALOGO)} efectos de sonido disponibles para todos los diseños")
    except Exception as e:  # noqa: BLE001
        falla(f"sonidos: {e}")


ESCENA_HUMO = '''
import sys
from pathlib import Path
sys.path.insert(0, {raiz!r})
from manim import Circle, Create, FadeIn
from disenos.{nombre} import *  # noqa
import disenos.{nombre} as D
from motor.escena_base import EscenaNarrada

Base = next(v for v in vars(D).values() if isinstance(v, type) and issubclass(v, EscenaNarrada) and v is not EscenaNarrada)


class Humo(Base):
    carpeta = Path(__file__).resolve().parent

    def construct(self):
        for n in (1, 2):
            self.beat(n)
            c = Circle(radius=1 + n * 0.5, color=list(self.COLORES.values())[n])
            self.sfx("pop")
            self.play(Create(c), run_time=self.restante(0.3))
            self.cerrar_beat()
'''


def render_humo(nombre, formato, guardar=None):
    with tempfile.TemporaryDirectory(prefix=f"humo_{nombre}_") as tmp:
        tmp = Path(tmp)
        colores = list(next(v for v in vars(dis.cargar(nombre)).values()
                            if isinstance(v, type) and hasattr(v, "COLORES") and v.COLORES).COLORES)
        (tmp / "guion.md").write_text(
            f"## 1 | Prueba de humo | {colores[0]}\nUno dos tres cuatro.\n\n## 2 | Segunda sección | {colores[1]}\nCinco seis siete.\n",
            encoding="utf-8")
        (tmp / "escena.py").write_text(textwrap.dedent(ESCENA_HUMO.format(raiz=str(RAIZ), nombre=nombre)), encoding="utf-8")
        env = dict(os.environ, CALIDAD="preview", SIN_AUDIO="1", FORMATO=formato)
        r = subprocess.run([sys.executable, "-m", "manim", "render", "-q", "l", "--disable_caching", "--media_dir",
                            str(tmp / "media"), str(tmp / "escena.py"), "Humo"],
                           cwd=RAIZ, env=env, capture_output=True, text=True)
        videos = list((tmp / "media").rglob("Humo.mp4"))
        if r.returncode != 0 or not videos:
            falla(f"render de humo {nombre} {formato}: {r.stderr.strip().splitlines()[-1] if r.stderr.strip() else 'sin video'}")
            return
        tl = json.loads((tmp / "salida" / "linea_tiempo.json").read_text())
        w, h = (int(v) for v in subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
             "-of", "csv=p=0", str(videos[0])], text=True).strip().split(",")[:2])
        esperado = (540, 960) if formato == "9:16" else (960, 540)
        if (w, h) != esperado:
            falla(f"render de humo {nombre} {formato}: salió {w}×{h}, se esperaba {esperado[0]}×{esperado[1]}")
            return
        if guardar:
            Path(guardar).mkdir(parents=True, exist_ok=True)
            shutil.copy(videos[0], Path(guardar) / f"humo_{nombre}_{formato.replace(':', 'x')}.mp4")
        ok(f"render de humo {nombre} {formato}: {w}×{h}, {len(tl['beats'])} beats, {tl['total']:.1f}s")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rapido", action="store_true")
    ap.add_argument("--diseno")
    ap.add_argument("--guardar-humo", metavar="DIR", help="copia los videos de humo a DIR para revisarlos")
    a = ap.parse_args()

    nombres = [a.diseno] if a.diseno else dis.disponibles()
    print("Diseños")
    for n in nombres:
        revisar_diseno(n)
    print("Videos")
    for c in sorted(p for p in dis.VIDEOS.iterdir() if p.is_dir()):
        revisar_video(c)
    print("Sonidos")
    revisar_sonidos()
    if not a.rapido:
        print("Render de humo (muda, preview)")
        for n in nombres:
            for formato in ("9:16", "16:9"):
                render_humo(n, formato, a.guardar_humo)
    print()
    if fallas:
        print(f"\033[31m{len(fallas)} falla(s)\033[0m, {len(avisos)} aviso(s)")
        sys.exit(1)
    print(f"\033[32mTodo bien\033[0m ({len(avisos)} aviso(s))")


if __name__ == "__main__":
    main()
