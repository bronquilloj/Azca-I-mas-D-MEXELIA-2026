"""La carga del Excel real reproduce los totales de control de docs/05.

Cifras dadas por buenas por Bernardo el 22-dic-2026. Son horas ESTIMADAS (P-01).
Se omiten si data/raw/imputacion_personal.xlsx no está (no se versiona: D-001).
"""
import openpyxl
import pytest

from src.carga import HOJA, RUTA_POR_DEFECTO, agregar, cargar_imputacion

pytestmark = pytest.mark.skipif(
    not RUTA_POR_DEFECTO.exists(),
    reason="Falta data/raw/imputacion_personal.xlsx: ./scripts/sync_data.sh <carpeta>",
)

# docs/05 · Horas por persona y anualidad: bloque -> (iniciales, 2025, 2026, PT1 2026, PT2 2026, PT3 2026)
PERSONAS = {
    "T1": ("EC", 55, 200, 85, 60, 55),
    "T2": ("MB", 50, 205, 90, 60, 55),
    "T3": ("JO", 50, 215, 90, 65, 60),
    "T4": ("JG", 55, 205, 85, 65, 55),
    "T5": ("GV", 55, 200, 85, 60, 55),
    "T6": ("LAC", 55, 210, 85, 65, 60),
    "T7": ("PG", 55, 200, 85, 60, 55),
    "T8": ("JM", 55, 210, 85, 65, 60),
    "T9": ("DSH", 55, 205, 85, 65, 55),
    "T10": ("KA", 60, 200, 85, 60, 55),
    "T11": ("JGO", 0, 0, 0, 0, 0),  # P-07: origen corregido el 23-dic-2026
    "T12": (None, 0, 0, 0, 0, 0),
    "T13": (None, 0, 0, 0, 0, 0),
}
PT_ANIO = {(1, 2025): 290, (1, 2026): 860, (2, 2025): 255, (2, 2026): 625, (3, 2026): 565}
TAREAS_2026 = {"1.1": 410, "1.2": 210, "1.3": 80, "1.4": 80, "1.5": 80,
               "2.1": 50, "2.2": 530, "2.3": 45, "3.1": 50, "3.2": 250, "3.3": 265}
TAREAS_2025 = {"1.1": 290, "2.1": 255}
MESES = {(2025, 10): 200, (2025, 11): 190, (2025, 12): 155,
         (2026, 1): 190, (2026, 2): 150, (2026, 3): 150, (2026, 4): 150, (2026, 5): 150,
         (2026, 6): 170, (2026, 7): 180, (2026, 8): 190, (2026, 9): 210, (2026, 10): 255,
         (2026, 11): 205, (2026, 12): 50}
TARIFA_PROVISIONAL = 26.34  # D-005, supuesto (P-04)


@pytest.fixture(scope="module")
def imp():
    return cargar_imputacion()


def test_estructura(imp):
    assert [p.bloque for p in imp.personas] == [f"T{i}" for i in range(1, 14)]
    assert len(imp.meses) == 33 and imp.meses[0] == (2025, 10) and imp.meses[-1] == (2028, 6)
    assert len(imp.titulos_pt) == 5 and len(imp.titulos_tarea) == 24


def test_sin_avisos_del_origen(imp):
    assert imp.avisos == []


def test_horas_por_persona_y_anualidad(imp):
    por_anio = agregar(imp.registros, lambda r: (r.bloque, r.anio))
    por_pt = agregar([r for r in imp.registros if r.anio == 2026], lambda r: (r.bloque, r.pt))
    for bloque, (ini, h25, h26, p1, p2, p3) in PERSONAS.items():
        assert imp.persona(bloque).iniciales == ini, bloque
        assert por_anio.get((bloque, 2025), 0) == h25, bloque
        assert por_anio.get((bloque, 2026), 0) == h26, bloque
        assert [por_pt.get((bloque, pt), 0) for pt in (1, 2, 3)] == [p1, p2, p3], bloque


def test_t4_y_t11_tienen_iniciales_distintas(imp):
    # P-07, respondida por Bernardo el 23-dic-2026: T4 es JG y T11 es JGO.
    assert (imp.persona("T4").id, imp.persona("T11").id) == ("T4 · JG", "T11 · JGO")


def test_totales_generales(imp):
    assert agregar(imp.registros, lambda r: r.anio) == {2025: 545, 2026: 2050}
    assert imp.total_horas == 2595


def test_horas_por_pt(imp):
    assert agregar(imp.registros, lambda r: (r.pt, r.anio)) == PT_ANIO


def test_horas_por_tarea(imp):
    assert agregar([r for r in imp.registros if r.anio == 2026], lambda r: r.tarea) == TAREAS_2026
    assert agregar([r for r in imp.registros if r.anio == 2025], lambda r: r.tarea) == TAREAS_2025


def test_horas_por_mes(imp):
    assert agregar(imp.registros, lambda r: (r.anio, r.mes)) == MESES


def test_coste_provisional(imp):
    # Comprobación de docs/05; el cálculo de coste irá en src/calculos.py.
    por_anio = agregar(imp.registros, lambda r: r.anio)
    assert round(por_anio[2025] * TARIFA_PROVISIONAL, 2) == 14355.30
    assert round(por_anio[2026] * TARIFA_PROVISIONAL, 2) == 53997.00


def test_cada_registro_apunta_a_su_celda(imp):
    ws = openpyxl.load_workbook(RUTA_POR_DEFECTO, data_only=True)[HOJA]
    for r in imp.registros:
        hoja, celda = r.celda.split("!")
        assert hoja == f"'{HOJA}'"
        assert ws[celda].value == r.horas, r.celda
        assert str(ws.cell(r.fila, 6).value).startswith(f"{r.tarea} ·"), r.celda


def test_la_tabla_resumen_de_la_hoja_cuadra(imp):
    # Tabla AT–AY junto al bloque T1: control, no fuente.
    ws = openpyxl.load_workbook(RUTA_POR_DEFECTO, data_only=True)[HOJA]
    por_tarea = agregar(imp.registros, lambda r: r.tarea)
    comprobadas = 0
    for fila in range(1, 60):
        etiqueta = ws[f"AT{fila}"].value
        if isinstance(etiqueta, str) and etiqueta[:1].isdigit() and " · " in etiqueta:
            tarea = etiqueta.split(" · ")[0].strip()
            assert ws[f"AU{fila}"].value == por_tarea.get(tarea, 0), tarea
            comprobadas += 1
    assert comprobadas == 24
