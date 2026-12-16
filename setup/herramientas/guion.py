"""Lee un guion.md con beats `## <n> | <PÍLDORA> | <color>`."""
import re
from pathlib import Path

PATRON = re.compile(r"^##\s*(\d+)\s*\|\s*(.+?)\s*\|\s*(\w+)\s*$")


def leer_guion(ruta):
    beats, actual = [], None
    for linea in Path(ruta).read_text(encoding="utf-8").splitlines():
        m = PATRON.match(linea.strip())
        if m:
            actual = {"n": int(m[1]), "pildora": m[2], "color": m[3], "texto": "", "visual": ""}
            beats.append(actual)
        elif actual and linea.strip():
            if linea.lstrip().startswith(">"):
                actual["visual"] += linea.lstrip()[1:].strip() + " "
            else:
                actual["texto"] += linea.strip() + " "
    for b in beats:
        b["texto"], b["visual"] = b["texto"].strip(), b["visual"].strip()
    return beats
