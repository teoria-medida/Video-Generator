"""Diseños visuales intercambiables. Cada subcarpeta cumple el contrato descrito en disenos/README.md."""
import sys
from pathlib import Path

_SETUP = Path(__file__).resolve().parent.parent / "setup"
if str(_SETUP) not in sys.path:
    sys.path.insert(0, str(_SETUP))      # el motor común se importa como `motor`
