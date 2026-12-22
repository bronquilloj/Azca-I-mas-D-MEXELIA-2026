"""Lee el resumen de preguntas de ``docs/08-preguntas-contabilidad.md``.

Los artefactos muestran el estado de cada pregunta tal como está en docs/08, sin
copiarlo a mano: si una pregunta pasa a «enviada» allí, la siguiente versión lo
refleja.
"""
from __future__ import annotations

import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DOC_PREGUNTAS = RAIZ / "docs" / "08-preguntas-contabilidad.md"

_FILA = re.compile(r"^\|\s*(P-\d{2})\s*\|(.*)\|\s*$")


def leer_preguntas(ruta: Path = DOC_PREGUNTAS) -> list[dict]:
    """Filas de la tabla «Resumen»: id, tema, prioridad, estado, enviada, respondida."""
    preguntas = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        m = _FILA.match(linea.strip())
        if not m:
            continue
        celdas = [c.strip() for c in m.group(2).split("|")]
        if len(celdas) != 5:
            raise ValueError(f"Fila de resumen de {m.group(1)} con {len(celdas)} columnas en {ruta.name}")
        tema, prioridad, estado, enviada, respondida = celdas
        preguntas.append({"id": m.group(1), "tema": tema, "prioridad": prioridad, "estado": estado,
                          "enviada": enviada, "respondida": respondida})
    if not preguntas:
        raise ValueError(f"No se encuentra la tabla de preguntas en {ruta}")
    ids = [p["id"] for p in preguntas]
    if len(set(ids)) != len(ids):
        raise ValueError(f"Preguntas repetidas en {ruta.name}: {ids}")
    return preguntas
