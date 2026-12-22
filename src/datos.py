"""Datos comunes de los artefactos de una versión (prototipo HTML y Excel).

Se construyen una sola vez a partir de ``src.calculos``. Los generadores los
presentan y no calculan nada propio: si el HTML o el Excel recalculan (coste
editado, fórmulas), comparan con estos totales y lo dicen.

Solo llevan datos anonimizados de la hoja «Imputación de personal»: bloque,
iniciales, titulación y cargo. Nada de «Control presupuestario» (D-007).
"""
from __future__ import annotations

import subprocess
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from src.calculos import (
    AVISO_ESTIMACION, COSTE_HORA_PROVISIONAL, SUPUESTO_CONVENIO, SUPUESTO_COSTE, SUPUESTO_HORAS,
    Resultado, calcular,
)
from src.carga import Imputacion, cargar_imputacion
from src.preguntas import leer_preguntas

RAIZ = Path(__file__).resolve().parent.parent
PROYECTO = "mexelia"
NOMBRE_PROYECTO = "MEXELIA"
ARCHIVO_ORIGINAL = "anom-MEXELIA_Imputacion_Formato_Plantilla.xlsx"
MESES_ES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def etiqueta_anualidad(anualidades) -> str:
    """(2025, 2026) -> '2025-2026'; (2026,) -> '2026'."""
    a = sorted(anualidades)
    return str(a[0]) if len(a) == 1 else f"{a[0]}-{a[-1]}"


def commit_actual() -> str:
    r = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RAIZ, capture_output=True, text=True)
    return r.stdout.strip() or "—"


def construir_datos(version: str, imp: Imputacion | None = None, res: Resultado | None = None) -> dict:
    imp = imp or cargar_imputacion()
    res = res or calcular(imp)
    s = res.resumen
    anualidades = list(res.anualidades)

    personas = []
    for p in imp.personas:
        por_anio = {a: s["por_persona_anio"].get((p.id, a), {"horas": 0.0, "coste": 0.0}) for a in anualidades}
        if not any(v["horas"] for v in por_anio.values()):
            continue
        personas.append({
            "id": p.id, "bloque": p.bloque, "iniciales": p.iniciales, "titulacion": p.titulacion,
            "cargo": p.cargo, "por_anio": {str(a): v for a, v in por_anio.items()},
        })

    lineas = [{
        "persona": l.persona, "bloque": l.bloque, "pt": l.pt, "tarea": l.tarea, "anio": l.anio,
        "mes": l.mes, "horas": l.horas, "coste_hora": l.coste_hora, "coste": l.coste,
        "celda": l.celda, "supuestos": [a.pregunta for a in l.avisos],
    } for l in res.lineas]

    preguntas = leer_preguntas()
    for q in preguntas:
        dep = s["por_pregunta"].get(q["id"])
        q["importe_dependiente"] = dep["coste"] if dep else None
        q["lineas_dependientes"] = dep["lineas"] if dep else 0

    return {
        "proyecto": NOMBRE_PROYECTO,
        "version": version,
        "generado": datetime.now(ZoneInfo("Europe/Madrid")).strftime("%Y-%m-%d %H:%M"),
        "commit": commit_actual(),
        "anualidades": anualidades,
        "etiqueta_anualidad": etiqueta_anualidad(anualidades),
        "origen": {"archivo": imp.ruta.name, "original": ARCHIVO_ORIGINAL, "hoja": "Imputación de personal"},
        "estimacion": res.estimacion,
        "aviso_estimacion": AVISO_ESTIMACION,
        "parametros": {"coste_hora_provisional": COSTE_HORA_PROVISIONAL},
        "supuestos": {cod: texto for cod, texto in (SUPUESTO_HORAS, SUPUESTO_COSTE, SUPUESTO_CONVENIO)},
        "titulos_pt": {str(k): v for k, v in sorted(imp.titulos_pt.items())},
        "titulos_tarea": imp.titulos_tarea,
        "personas": personas,
        "personas_sin_horas": res.personas_sin_horas,
        "lineas": lineas,
        "horas_fuera_de_anualidades": {str(k): v for k, v in res.horas_fuera_de_anualidades.items()},
        "avisos_origen": [vars(a) for a in res.avisos_origen],
        "preguntas": preguntas,
        "gasto_externo": {"disponible": False, "motivo": "Sin extracto del diario contable (P-06)", "total": 0.0},
        "resumen": {
            "por_anio": {str(a): v for a, v in s["por_anio"].items()},
            "por_pt_anio": [{"pt": pt, "anio": a, **v} for (pt, a), v in sorted(s["por_pt_anio"].items())],
            "por_tarea_anio": [{"tarea": t, "anio": a, **v} for (t, a), v in sorted(
                s["por_tarea_anio"].items(), key=lambda kv: (tuple(map(int, kv[0][0].split("."))), kv[0][1]))],
            "por_mes": [{"anio": a, "mes": m, **v} for (a, m), v in sorted(s["por_mes"].items())],
            "personal": s["total"]["coste"],
            "horas": s["total"]["horas"],
            "gasto_externo": 0.0,
            "total": s["total"]["coste"],
        },
    }


def totales(datos: dict) -> dict:
    r = datos["resumen"]
    return {"personal": r["personal"], "gasto_externo": r["gasto_externo"], "total": r["total"]}
