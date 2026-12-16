"""Diseños disponibles y configuración de cada video.

La configuración de un video es el primer bloque ```json de videos/<slug>/narrativa_*.md,
validado contra video.schema.json (raíz del proyecto). Solo `diseno` es obligatorio.
"""
import importlib
import json
import re
import sys
from pathlib import Path

SETUP = Path(__file__).resolve().parent.parent
RAIZ = SETUP.parent
DISENOS = RAIZ / "disenos"
VIDEOS = RAIZ / "videos"
ESQUEMA = RAIZ / "video.schema.json"
BLOQUE_JSON = re.compile(r"^```json[ \t]*\n(.*?)^```", re.M | re.S)
TIPOS = {"string": str, "integer": int, "boolean": bool, "object": dict}


def disponibles():
    return sorted(p.name for p in DISENOS.iterdir() if (p / "__init__.py").exists() and not p.name.startswith("_"))


def narrativa(carpeta):
    """La única narrativa_<tema>.md (o narrativa-<tema>.md) de la carpeta del video."""
    carpeta = Path(carpeta)
    halladas = sorted(carpeta.glob("narrativa[_-]*.md"))
    if not halladas:
        raise FileNotFoundError(f"{carpeta}: falta narrativa_<tema>.md (créala con setup/nuevo-video.sh)")
    if len(halladas) > 1:
        raise ValueError(f"{carpeta}: hay {len(halladas)} narrativas ({', '.join(p.name for p in halladas)}); deja una")
    return halladas[0]


def validar(datos, esquema, donde="config"):
    """Validador mínimo de JSON Schema (type, enum, pattern, minimum, maximum, required, additionalProperties)."""
    errores = []
    if not isinstance(datos, dict):
        return [f"{donde}: debe ser un objeto JSON {{…}}"]
    props = esquema.get("properties", {})
    for clave in esquema.get("required", []):
        if clave not in datos:
            errores.append(f"falta \"{clave}\"")
    for clave, valor in datos.items():
        regla = props.get(clave)
        if regla is None:
            if esquema.get("additionalProperties") is False:
                errores.append(f"\"{clave}\" no existe (opciones: {', '.join(k for k in props if k != '$schema')})")
            continue
        tipo = TIPOS[regla["type"]]
        if not isinstance(valor, tipo) or (tipo is int and isinstance(valor, bool)):
            errores.append(f"\"{clave}\" debe ser {regla['type']}, no {json.dumps(valor, ensure_ascii=False)}")
            continue
        if "enum" in regla and valor not in regla["enum"]:
            errores.append(f"\"{clave}\": {valor!r} no es válido (opciones: {', '.join(regla['enum'])})")
        if "pattern" in regla and not re.search(regla["pattern"], valor):
            errores.append(f"\"{clave}\": {valor!r} no tiene el formato esperado ({regla.get('description', regla['pattern'])})")
        if "minimum" in regla and valor < regla["minimum"]:
            errores.append(f"\"{clave}\": {valor} es menor que {regla['minimum']}")
        if "maximum" in regla and valor > regla["maximum"]:
            errores.append(f"\"{clave}\": {valor} es mayor que {regla['maximum']}")
    return errores


def leer_config(ruta_md):
    """Config validada (con valores por defecto) del primer bloque ```json de una narrativa."""
    ruta_md = Path(ruta_md)
    nombre = f"{ruta_md.parent.name}/{ruta_md.name}"
    m = BLOQUE_JSON.search(ruta_md.read_text(encoding="utf-8"))
    if not m:
        raise ValueError(f"{nombre}: falta el bloque ```json con la configuración (cópialo de plantilla-json.md)")
    try:
        datos = json.loads(m.group(1))
    except json.JSONDecodeError as e:
        raise ValueError(f"{nombre}: el bloque JSON no es válido (línea {e.lineno} del bloque: {e.msg})") from None
    esquema = json.loads(ESQUEMA.read_text(encoding="utf-8"))
    # el esquema fija los diseños conocidos, pero manda lo que haya en disenos/
    esquema["properties"]["diseno"]["enum"] = disponibles()
    errores = validar(datos, esquema)
    if errores:
        raise ValueError(f"{nombre}: " + "; ".join(errores))
    defectos = {k: v["default"] for k, v in esquema["properties"].items() if "default" in v}
    datos.pop("$schema", None)
    return {**defectos, **datos}


def config_video(slug):
    """Config de videos/<slug>/ (diseno, formato, duracion_s, voz, ritmo, logo, subtitulos)."""
    return leer_config(narrativa(VIDEOS / slug))


def cargar(nombre):
    """Importa el paquete disenos.<nombre>."""
    if str(RAIZ) not in sys.path:
        sys.path.insert(0, str(RAIZ))
    return importlib.import_module(f"disenos.{nombre}")


def de_video(slug):
    return cargar(config_video(slug)["diseno"])
