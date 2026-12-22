"""Libros sintéticos con la forma de la hoja «Imputación de personal».

Reproducen la estructura descrita en docs/04 (cabecera por bloque, TOTAL, PT y
tareas, dos filas finales sin horas) con datos inventados, para probar la carga
sin depender de data/raw/, que no se versiona.
"""
from __future__ import annotations

import datetime as dt
from pathlib import Path

import openpyxl
import pytest

from src.carga import HOJA, NUM_MESES, PRIMER_MES, TAREAS_POR_PT

COL_MES0 = 12          # L
COL_ANIO = {2025: 8, 2026: 9, 2027: 10, 2028: 11}
FILA_CAB0 = 7
ALTO_BLOQUE = 34


def meses():
    anio, mes = PRIMER_MES
    for _ in range(NUM_MESES):
        yield anio, mes
        mes += 1
        if mes == 13:
            anio, mes = anio + 1, 1


MESES = list(meses())


def construir_libro(ruta: Path, personas: dict, truncar_ultimo: bool = True) -> dict:
    """Crea el libro y devuelve {(bloque, tarea): fila} para poder alterarlo después.

    ``personas``: {"T1": {"iniciales": "AB", "horas": {("1.1", 0): 10, ...}}, ...},
    con el índice del mes (0 = oct-2025).
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = HOJA
    wb.create_sheet("Resumen")
    for i, (a, m) in enumerate(MESES):
        ws.cell(FILA_CAB0 - 1, COL_MES0 + i, dt.datetime(a, m, 1))
    filas = {}
    bloques = list(personas.items())
    for b, (bloque, datos) in enumerate(bloques):
        f0 = FILA_CAB0 + b * ALTO_BLOQUE
        for c, v in enumerate([bloque, "GC", "Titulación", "Personal", "Cargo", "Actividad", "TOTAL"], start=1):
            ws.cell(f0, c, v)
        for anio, c in COL_ANIO.items():
            ws.cell(f0, c, anio)
        for i in range(NUM_MESES):
            ws.cell(f0, COL_MES0 + i, f"M{i + 1}")
        horas = datos.get("horas", {})
        f = f0 + 1
        f_total = f
        ws.cell(f_total, 3, "Titulación de prueba")
        ws.cell(f_total, 6, "TOTAL MEXELIA")
        f += 1
        filas_pt = []
        for pt, n in TAREAS_POR_PT.items():
            f_pt = f
            filas_pt.append(f_pt)
            ws.cell(f_pt, 6, f"PT{pt} · Paquete {pt}")
            if pt == 1:
                ws.cell(f_pt, 4, datos.get("iniciales"))
                ws.cell(f_pt, 5, "Cargo de prueba")
            f += 1
            filas_t = []
            for k in range(1, n + 1):
                tarea = f"{pt}.{k}"
                ws.cell(f, 6, f"{tarea} · Tarea {tarea}")
                for i in range(NUM_MESES):
                    h = horas.get((tarea, i))
                    if h is not None:
                        ws.cell(f, COL_MES0 + i, h)
                filas[(bloque, tarea)] = f
                filas_t.append(f)
                f += 1
            _subtotales(ws, f_pt, filas_t)
        _subtotales(ws, f_total, filas_pt)
        for f_any in [f_total, *filas_pt, *(v for (bb, _), v in filas.items() if bb == bloque)]:
            _anios_y_total(ws, f_any)
        filas[(bloque, "TOTAL")] = f_total
        if not (truncar_ultimo and b == len(bloques) - 1):
            ws.cell(f0 + ALTO_BLOQUE - 2, 7, "TOTAL PROYECTO IMPUTADAS")
            ws.cell(f0 + ALTO_BLOQUE - 2, COL_MES0, 2025)
            ws.cell(f0 + ALTO_BLOQUE - 1, 6, "horas programadas")
            for i, (a, m) in enumerate(MESES):
                ws.cell(f0 + ALTO_BLOQUE - 1, COL_MES0 + i, dt.datetime(a, m, 1))
    wb.save(ruta)
    return filas


def _subtotales(ws, fila, hijas):
    for i in range(NUM_MESES):
        c = COL_MES0 + i
        ws.cell(fila, c, sum(ws.cell(h, c).value or 0 for h in hijas))


def _anios_y_total(ws, fila):
    total = 0
    for anio, c in COL_ANIO.items():
        s = sum(ws.cell(fila, COL_MES0 + i).value or 0 for i, (a, _) in enumerate(MESES) if a == anio)
        ws.cell(fila, c, s)
        total += s
    ws.cell(fila, 7, total)


PERSONAS_BASE = {
    "T1": {"iniciales": "AB", "horas": {("1.1", 0): 10, ("1.1", 1): 5, ("2.3", 3): 7.5, ("3.7", 14): 4}},
    "T2": {"iniciales": "AB", "horas": {("5.5", 32): 2}},
    "T3": {"iniciales": None, "horas": {}},
}


@pytest.fixture
def libro(tmp_path):
    ruta = tmp_path / "imputacion.xlsx"
    filas = construir_libro(ruta, PERSONAS_BASE)
    return ruta, filas
