"""Genera el prototipo HTML de una versión: plantilla.html + datos JSON embebidos.

Un único archivo sin dependencias externas: contabilidad lo abre con doble clic.
No calcula nada: presenta los datos de ``src.datos.construir_datos``.
"""
from __future__ import annotations

import json
from pathlib import Path

PLANTILLA = Path(__file__).resolve().parent / "plantilla.html"
MARCA = "/*__DATOS__*/null"


def incrustar(datos: dict) -> str:
    plantilla = PLANTILLA.read_text(encoding="utf-8")
    if plantilla.count(MARCA) != 1:
        raise ValueError(f"La plantilla debe tener exactamente una marca {MARCA}")
    # «</» escapado: ningún texto de los datos puede cerrar el <script>.
    js = json.dumps(datos, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return plantilla.replace(MARCA, js)


def generar(salida: Path, datos: dict) -> Path:
    salida.write_text(incrustar(datos), encoding="utf-8", newline="\n")  # mismo archivo en cualquier sistema
    return salida
