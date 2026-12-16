"""Genera el mismo fragmento del guion con varias voces de edge-tts para elegir la mejor.

Uso: python setup/herramientas/muestras_voz.py <slug>
Lee los beats 1 y 3 de videos/<slug>/guion.md y escribe setup/voces/muestras/<slug>/<voz>_<ritmo>.mp3.
La voz elegida se pone en el bloque JSON de la narrativa ("voz", "ritmo"). Catálogo: setup/voces/VOCES.md.
"""
import asyncio
import sys
from pathlib import Path

import edge_tts

sys.path.insert(0, str(Path(__file__).parent))
from guion import leer_guion

RAIZ = Path(__file__).resolve().parents[2]
VOCES = [
    "es-MX-JorgeNeural", "es-MX-DaliaNeural", "es-US-AlonsoNeural", "es-US-PalomaNeural",
    "es-ES-AlvaroNeural", "es-CO-GonzaloNeural",
    "en-US-AndrewMultilingualNeural", "en-US-BrianMultilingualNeural",
    "en-US-EmmaMultilingualNeural", "en-US-AvaMultilingualNeural",
]
RITMOS = ["+0%", "+8%"]


async def main(slug):
    beats = leer_guion(RAIZ / "videos" / slug / "guion.md")
    texto = " ".join(b["texto"] for b in beats if b["n"] in (1, 3))
    salida = RAIZ / "setup" / "voces" / "muestras" / slug
    salida.mkdir(parents=True, exist_ok=True)
    for voz in VOCES:
        for ritmo in RITMOS:
            nombre = salida / f"{voz.replace('Neural', '')}_{ritmo.replace('%', '').replace('+', 'r')}.mp3"
            await edge_tts.Communicate(texto, voz, rate=ritmo).save(str(nombre))
            print(nombre.relative_to(RAIZ))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Uso: python setup/herramientas/muestras_voz.py <slug>")
    asyncio.run(main(sys.argv[1]))
