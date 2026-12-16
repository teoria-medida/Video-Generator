"""manifest.json + linea_tiempo.json → subtítulos .ass tipo karaoke (la palabra dicha se ilumina).

El estilo (fuente, colores, tamaño) lo pone el diseño del video: ESTILO_SUBTITULOS en disenos/<nombre>/.

Uso: python setup/herramientas/subtitulos.py <slug>
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
MAX_PALABRAS, MAX_CHARS, CORTE_PAUSA = 4, 24, 0.35

CABECERA = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,{fuente},{tamano},{dicho},{por_decir},{contorno},{sombra},{negrita},{cursiva},0,0,100,100,{espaciado},0,1,{grosor},{sombra_px},2,60,60,{margen_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def _norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def _ts(t):
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def alinear(texto, palabras):
    """Devuelve las palabras con la forma escrita del guion (con tildes y signos)."""
    tokens, k, salida = texto.split(), 0, []
    for p in palabras:
        objetivo, hallado = _norm(p["texto"]), None
        for m in range(k, min(k + 4, len(tokens))):
            if _norm(tokens[m]) == objetivo or (objetivo and objetivo in _norm(tokens[m])):
                hallado = m
                break
        if hallado is None:
            salida.append(dict(p, escrito=p["texto"]))
            continue
        salida.append(dict(p, escrito=" ".join(tokens[k:hallado + 1])))
        k = hallado + 1
    if salida and k < len(tokens):
        salida[-1]["escrito"] += " " + " ".join(tokens[k:])
    return salida


def bloques(palabras):
    grupo = []
    for i, p in enumerate(palabras):
        grupo.append(p)
        sig = palabras[i + 1] if i + 1 < len(palabras) else None
        largo = sum(len(q["escrito"]) + 1 for q in grupo)
        corte = (sig is None or len(grupo) >= MAX_PALABRAS or largo >= MAX_CHARS
                 or p["escrito"][-1] in ".,;:?!…" or sig["t"] - (p["t"] + p["d"]) > CORTE_PAUSA)
        if corte:
            yield grupo
            grupo = []


ESTILO_POR_DEFECTO = {
    "fuente": "DejaVu Sans", "tamano": 58, "negrita": True, "cursiva": False, "espaciado": 0,
    "dicho": "&H00EED322", "por_decir": "&H00F9F5F1", "contorno": "&H00180A07", "sombra": "&HA0180A07",
    "grosor": 6, "sombra_px": 2, "margen_v": 140,
}


def cabecera(estilo=None):
    e = {**ESTILO_POR_DEFECTO, **(estilo or {})}
    e["negrita"] = -1 if e["negrita"] else 0
    e["cursiva"] = -1 if e["cursiva"] else 0
    return CABECERA.format(**e)


def estilo_del_video(slug):
    sys.path.insert(0, str(RAIZ / "setup"))
    from motor.diseno import de_video
    return getattr(de_video(slug), "ESTILO_SUBTITULOS", None)


def generar(slug, estilo=None):
    carpeta = RAIZ / "videos" / slug
    if estilo is None:
        estilo = estilo_del_video(slug)
    manifest = json.loads((carpeta / "audio" / "manifest.json").read_text(encoding="utf-8"))
    inicios = {b["n"]: b["inicio"] for b in json.loads((carpeta / "salida" / "linea_tiempo.json").read_text())["beats"]}
    eventos = []
    for beat in manifest:
        t0 = inicios[beat["n"]]
        grupos = list(bloques(alinear(beat["texto"], beat["palabras"])))
        for gi, g in enumerate(grupos):
            ini = t0 + g[0]["t"]
            fin_habla = t0 + g[-1]["t"] + g[-1]["d"]
            fin = t0 + grupos[gi + 1][0]["t"] if gi + 1 < len(grupos) else fin_habla + 0.3
            partes, cursor = [], ini
            for p in g:
                cs = max(1, round((t0 + p["t"] + p["d"] - cursor) * 100))
                partes.append(f"{{\\kf{cs}}}{p['escrito']}")
                cursor = t0 + p["t"] + p["d"]
            texto = " ".join(partes)
            eventos.append(f"Dialogue: 0,{_ts(ini)},{_ts(min(fin, fin_habla + 0.6))},Sub,,0,0,0,,"
                           f"{{\\fad(80,60)}}{texto}")
    ruta = carpeta / "salida" / f"{slug}.ass"
    ruta.write_text(cabecera(estilo) + "\n".join(eventos) + "\n", encoding="utf-8")
    print(f"{len(eventos)} subtítulos → {ruta}")
    return ruta


if __name__ == "__main__":
    generar(sys.argv[1])
