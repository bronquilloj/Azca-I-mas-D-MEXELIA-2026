"""Cálculo del coste de personal: libros sintéticos y totales de control de docs/05."""
import pytest

from src.calculos import (
    AVISO_ESTIMACION, COSTE_HORA_PROVISIONAL, CosteAcreditado, calcular, coste_linea, redondear,
)
from src.carga import RUTA_POR_DEFECTO, cargar_imputacion

# PERSONAS_BASE (conftest): T1 = 10 + 5 h en 2025, 7,5 h en 2026 y 4 h en dic-2026; T2 = 2 h en 2028.


def test_lineas_con_origen_y_supuestos(libro):
    ruta, _ = libro
    res = calcular(cargar_imputacion(ruta))
    assert res.anualidades == (2025, 2026)
    assert res.total_horas == 26.5
    l = next(l for l in res.lineas if l.tarea == "2.3")
    assert (l.persona, l.horas, l.coste_hora, l.coste) == ("T1 · AB", 7.5, 26.34, 197.55)
    assert l.celda.startswith("'Imputación de personal'!O")
    assert {a.pregunta for a in l.avisos} == {"P-01", "P-04", "P-05"}
    assert all(a.nivel == "supuesto" for a in l.avisos)
    assert res.estimacion and res.aviso_estimacion == AVISO_ESTIMACION


def test_horas_fuera_de_las_anualidades_se_informan(libro):
    ruta, _ = libro
    res = calcular(cargar_imputacion(ruta))
    assert res.horas_fuera_de_anualidades == {2028: 2.0}
    assert "T2 · AB" in res.personas_sin_horas and "T3" in res.personas_sin_horas


def test_anualidades_separadas_suman_lo_mismo(libro):
    ruta, _ = libro
    imp = cargar_imputacion(ruta)
    conjunta = calcular(imp)
    por_anio = [calcular(imp, anualidades=[a]) for a in (2025, 2026)]
    assert sum(r.total_coste for r in por_anio) == conjunta.total_coste
    assert por_anio[0].resumen["por_anio"] == {2025: conjunta.resumen["por_anio"][2025]}


def test_coste_acreditado_quita_los_supuestos_de_coste(libro):
    ruta, _ = libro
    res = calcular(cargar_imputacion(ruta), costes={("T1", 2025): CosteAcreditado(34_400, 1_720)})
    l25 = [l for l in res.lineas if l.anio == 2025]
    l26 = [l for l in res.lineas if l.anio == 2026]
    assert all(l.coste_hora == 20.0 and not l.coste_provisional for l in l25)
    assert {a.pregunta for l in l25 for a in l.avisos} == {"P-01"}
    assert all(l.coste_provisional for l in l26)
    assert res.resumen["por_pregunta"]["P-04"]["horas"] == 11.5
    assert res.resumen["por_anio"][2025]["coste"] == 300.0


def test_totales_cuadran_con_las_lineas(libro):
    ruta, _ = libro
    res = calcular(cargar_imputacion(ruta))
    s = res.resumen
    for nombre in ("por_anio", "por_persona_anio", "por_pt_anio", "por_tarea_anio", "por_mes"):
        assert round(sum(v["coste"] for v in s[nombre].values()), 2) == res.total_coste, nombre
        assert sum(v["horas"] for v in s[nombre].values()) == res.total_horas, nombre
    assert s["total"] == {"horas": res.total_horas, "coste": res.total_coste}


@pytest.mark.parametrize("horas, coste_hora, esperado", [
    (0.5, 26.35, 13.18),    # 13,175: Excel redondea hacia arriba; round() de Python daría 13,17
    (1, 26.34, 26.34),
    (7.5, 26.34, 197.55),
    (3, 1 / 3, 1.0),
])
def test_redondeo_como_excel(horas, coste_hora, esperado):
    assert coste_linea(horas, coste_hora) == esperado


def test_redondear_mitad_hacia_arriba():
    assert redondear(2.675) == 2.68  # round(2.675, 2) da 2,67 en Python


@pytest.mark.parametrize("kwargs, mensaje", [
    ({"anualidades": []}, "al menos una"),
    ({"anualidades": [2024]}, "fuera del período"),
    ({"costes": {("T99", 2025): CosteAcreditado(1, 1)}}, "no existe"),
    ({"costes": {("T1", 2025): CosteAcreditado(0, 1720)}}, "no positivos"),
])
def test_parametros_invalidos(libro, kwargs, mensaje):
    ruta, _ = libro
    with pytest.raises(ValueError, match=mensaje):
        calcular(cargar_imputacion(ruta), **kwargs)


# --- Excel real: importes de docs/05 (dados por buenos el 22-dic-2026) ---

real = pytest.mark.skipif(not RUTA_POR_DEFECTO.exists(), reason="Falta data/raw/imputacion_personal.xlsx")

COSTE_PERSONA = {  # docs/05: (2025, 2026)
    "T1 · EC": (1448.70, 5268.00), "T2 · MB": (1317.00, 5399.70), "T3 · JO": (1317.00, 5663.10),
    "T4 · JG": (1448.70, 5399.70), "T5 · GV": (1448.70, 5268.00), "T6 · LAC": (1448.70, 5531.40),
    "T7 · PG": (1448.70, 5268.00), "T8 · JM": (1448.70, 5531.40), "T9 · DSH": (1448.70, 5399.70),
    "T10 · KA": (1580.40, 5268.00),
}
COSTE_PT = {1: 30291.00, 2: 23179.20, 3: 14882.10}  # = «Importe solicitado» de docs/05


@pytest.fixture(scope="module")
def res_real():
    return calcular(cargar_imputacion())


@real
def test_real_totales(res_real):
    assert COSTE_HORA_PROVISIONAL == 26.34
    assert len(res_real.lineas) == 470
    assert res_real.resumen["por_anio"] == {
        2025: {"horas": 545, "coste": 14355.30}, 2026: {"horas": 2050, "coste": 53997.00}}
    assert res_real.total_coste == 68352.30
    assert res_real.horas_fuera_de_anualidades == {}
    assert res_real.personas_sin_horas == ["T11 · JGO", "T12", "T13"]
    assert res_real.avisos_origen == []


@real
def test_real_por_persona(res_real):
    s = res_real.resumen["por_persona_anio"]
    for persona, (c25, c26) in COSTE_PERSONA.items():
        assert s[(persona, 2025)]["coste"] == c25, persona
        assert s[(persona, 2026)]["coste"] == c26, persona


@real
def test_real_por_pt(res_real):
    s = res_real.resumen["por_pt_anio"]
    for pt, importe in COSTE_PT.items():
        assert round(sum(v["coste"] for (p, _), v in s.items() if p == pt), 2) == importe, pt


@real
def test_real_todo_depende_de_las_preguntas_abiertas(res_real):
    for p in ("P-01", "P-04", "P-05"):
        assert res_real.resumen["por_pregunta"][p]["coste"] == 68352.30, p
