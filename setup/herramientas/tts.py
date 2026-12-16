"""Guion → un mp3 por beat con edge-tts + manifest.json con duraciones y tiempos por palabra.

Uso: python setup/herramientas/tts.py <slug> [--voz es-MX-DaliaNeural] [--ritmo +8%]
Sin --voz / --ritmo usa los del bloque JSON de videos/<slug>/narrativa_*.md.
"""
import argparse
import asyncio
import json
import sys
from pathlib import Path

import edge_tts
from mutagen.mp3 import MP3

sys.path.insert(0, str(Path(__file__).parent))
from guion import leer_guion

RAIZ = Path(__file__).resolve().parents[2]   # raíz del proyecto (setup/herramientas/ → ../..)
sys.path.insert(0, str(RAIZ / "setup"))
from motor.diseno import config_video  # noqa: E402


async def sintetizar(texto, voz, ritmo, archivo):
    com = edge_tts.Communicate(texto, voz, rate=ritmo, boundary="WordBoundary")
    palabras = []
    with open(archivo, "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                palabras.append({"t": round(ch["offset"] / 1e7, 3), "d": round(ch["duration"] / 1e7, 3),
                                 "texto": ch["text"]})
    return palabras


async def generar(carpeta, voz, ritmo):
    beats = leer_guion(carpeta / "guion.md")
    dir_audio = carpeta / "audio"
    dir_audio.mkdir(exist_ok=True)
    manifest = []
    for b in beats:
        archivo = dir_audio / f"beat_{b['n']:02d}.mp3"
        for intento in range(1, 5):   # el servicio a veces corta la conexión: reintentar
            try:
                palabras = await sintetizar(b["texto"], voz, ritmo, archivo)
                break
            except Exception as e:  # noqa: BLE001
                if intento == 4:
                    raise
                print(f"  beat {b['n']}: {type(e).__name__}, reintento {intento}…")
                await asyncio.sleep(2 * intento)
        dur = round(MP3(archivo).info.length, 3)
        manifest.append({"n": b["n"], "texto": b["texto"], "archivo": f"audio/{archivo.name}",
                         "duracion": dur, "palabras": palabras})
        print(f"beat {b['n']:02d}: {dur:5.2f}s  {len(palabras)} palabras")
    (dir_audio / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    (dir_audio / "voz.json").write_text(json.dumps({"voz": voz, "ritmo": ritmo}), encoding="utf-8")
    print(f"Total narración: {sum(m['duracion'] for m in manifest):.1f}s  ({voz}, {ritmo})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--voz")
    ap.add_argument("--ritmo")
    a = ap.parse_args()
    cfg = config_video(a.slug)
    asyncio.run(generar(RAIZ / "videos" / a.slug, a.voz or cfg["voz"], a.ritmo or cfg["ritmo"]))
