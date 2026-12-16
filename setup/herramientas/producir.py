"""Una sola orden: voz → animación → subtítulos → video final.

La configuración (diseño, formato, voz, ritmo, logo, subtítulos) es el bloque JSON de
videos/<slug>/narrativa_*.md; las opciones de la línea de órdenes tienen prioridad.

Uso:
  python setup/herramientas/producir.py <slug> [--voz VOZ] [--ritmo +0%] [--calidad final|preview] [--formato 9:16|16:9]
                                         [--reusar-audio] [--reusar-render] [--sin-subtitulos] [--sin-logo]
                                         [--sufijo NOMBRE]
  --reusar-render  no vuelve a animar: rehace solo logo y subtítulos sobre el último render de Manim
                   (útil tras cambiar "logo" o "subtitulos" en el JSON). Implica --reusar-audio.
  --sufijo NOMBRE  guarda una variante sin pisar el video principal: <slug>_NOMBRE.mp4
                   p. ej. --sin-logo --reusar-render --sufijo sin_logo
Salida: videos/<slug>/salida/<slug>.mp4 (o <slug>_preview.mp4)
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]           # raíz del proyecto
SETUP = RAIZ / "setup"
PY = sys.executable
LOGO = SETUP / "motor" / "marca" / "logo.webp"        # marca de agua del proyecto
CLASE_ESCENA = re.compile(r"^class (\w+)\((?:\w+\.)?Escena\w*\)", re.M)
# Posición del logo por defecto; un diseño puede cambiarla con un dict LOGO en su __init__.py
LOGO_POR_DEFECTO = {"ancho": 0.12, "x": 0.028, "y_centro": 0.0625, "opacidad": 0.85}  # fracciones del video


def medidas(video):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height", "-of", "csv=p=0", str(video)], text=True)
    w, h = out.strip().split(",")[:2]
    return int(w), int(h)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--voz")
    ap.add_argument("--ritmo")
    ap.add_argument("--calidad", default="final", choices=["final", "preview"])
    ap.add_argument("--formato", choices=["9:16", "16:9"], help="por defecto, el del JSON")
    ap.add_argument("--reusar-audio", action="store_true")
    ap.add_argument("--reusar-render", action="store_true")
    ap.add_argument("--sin-subtitulos", action="store_true")
    ap.add_argument("--sin-logo", action="store_true")
    ap.add_argument("--sufijo", help="variante: <slug>_<sufijo>.mp4")
    a = ap.parse_args()

    carpeta = RAIZ / "videos" / a.slug
    sys.path.insert(0, str(SETUP))
    from motor.diseno import cargar, config_video
    cfg = config_video(a.slug)
    diseno = cfg["diseno"]
    voz, ritmo, formato = a.voz or cfg["voz"], a.ritmo or cfg["ritmo"], a.formato or cfg["formato"]
    con_logo = cfg["logo"] and not a.sin_logo
    con_subs = cfg["subtitulos"] and not a.sin_subtitulos
    logo = {**LOGO_POR_DEFECTO, **getattr(cargar(diseno), "LOGO", {})}
    print(f"Video {a.slug} · diseño {diseno} · {formato} · {voz} {ritmo} · logo {'sí' if con_logo else 'no'}"
          f" · subtítulos {'sí' if con_subs else 'no'}")
    salida = carpeta / "salida"
    salida.mkdir(exist_ok=True)
    escena_py = carpeta / "escena.py"
    m = CLASE_ESCENA.search(escena_py.read_text())
    if not m:
        sys.exit(f"{escena_py}: no encontré `class X(Escena...)`")
    clase = m.group(1)

    # 1 · voz
    manifest = carpeta / "audio" / "manifest.json"
    if not ((a.reusar_audio or a.reusar_render) and manifest.exists()):
        subprocess.run([PY, str(SETUP / "herramientas" / "tts.py"), a.slug, "--voz", voz, "--ritmo", ritmo], check=True)
    elif (carpeta / "audio" / "voz.json").exists():
        previa = json.loads((carpeta / "audio" / "voz.json").read_text())
        if (previa["voz"], previa["ritmo"]) != (voz, ritmo):
            print(f"Aviso: el audio reusado es {previa['voz']} {previa['ritmo']}; quita --reusar-audio para usar {voz} {ritmo}")

    # 2 · animación (el audio lo mezcla Manim en cada beat).
    #     Sin caché: con caché, Manim 0.21 perdía tramos del audio al mezclar voz + efectos.
    #     El render de cada calidad queda en media/videos/escena/<1920p30 | 960p15>/.
    #     Manim nombra la carpeta por alto y fps (1920p30, 960p15, 1080p30, 540p15).
    largo, corto, fps = (1920, 1080, 30) if a.calidad == "final" else (960, 540, 15)
    previo = salida / "media" / "videos" / "escena" / f"{largo if formato == '9:16' else corto}p{fps}" / f"{clase}.mp4"
    if a.reusar_render and previo.exists():
        video = previo
    else:
        if a.reusar_render:
            print(f"No hay render previo ({previo.relative_to(carpeta)}): animo de nuevo")
        env = dict(os.environ, CALIDAD=a.calidad, FORMATO=formato)
        subprocess.run([PY, "-m", "manim", "render", "--disable_caching", "--media_dir", str(salida / "media"), str(escena_py), clase],
                       check=True, env=env, cwd=RAIZ)
        video = previo

    # 3 · marca de agua (arriba a la izquierda) + subtítulos quemados con el estilo del diseño
    nombre = a.slug + ("" if a.calidad == "final" else "_preview") + (f"_{a.sufijo}" if a.sufijo else "")
    final = salida / f"{nombre}.mp4"
    w, h = medidas(video)
    entradas, filtros, cadena = ["-i", str(video)], [], "[0:v]"
    if con_logo:
        corto = min(w, h)                                # medidas relativas al lado corto: igual en 9:16 y 16:9
        tam, x = round(corto * logo["ancho"]), round(corto * logo["x"])
        y = round(h * logo["y_centro"] - tam / 2) if h > w else x   # en 16:9, mismo margen arriba que a la izquierda
        entradas += ["-i", str(LOGO)]
        filtros += [f"[1:v]scale={tam}:-1:flags=lanczos,format=rgba,colorchannelmixer=aa={logo['opacidad']}[logo]",
                    f"{cadena}[logo]overlay={x}:{y}[v1]"]
        cadena = "[v1]"
    if con_subs:
        sys.path.insert(0, str(SETUP / "herramientas"))
        from subtitulos import generar
        ass = generar(a.slug, formato=formato)
        filtros.append(f"{cadena}ass={ass.name}[v2]")
        cadena = "[v2]"
    if filtros:
        cmd = ["ffmpeg", "-y", "-v", "error", *entradas, "-filter_complex", ";".join(filtros),
               "-map", cadena, "-map", "0:a?", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
               "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", str(final)]
    else:
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(video), "-c", "copy", str(final)]
    subprocess.run(cmd, check=True, cwd=salida)
    print(f"\nVideo listo: {final}")


if __name__ == "__main__":
    main()
