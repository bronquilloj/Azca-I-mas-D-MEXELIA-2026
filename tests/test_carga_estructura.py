"""Carga sobre libros sintéticos: registros con origen, avisos y errores de estructura."""
import openpyxl
import pytest

from src.carga import HOJA, ErrorEstructura, agregar, cargar_imputacion
from tests.conftest import COL_MES0, PERSONAS_BASE, construir_libro


def _alterar(ruta, fila, col, valor):
    wb = openpyxl.load_workbook(ruta)
    wb[HOJA].cell(fila, col).value = valor  # cell(f, c, None) no borraría la celda
    wb.save(ruta)


def test_registros_conservan_celda_de_origen(libro):
    ruta, filas = libro
    imp = cargar_imputacion(ruta)
    assert imp.total_horas == 28.5
    assert len(imp.registros) == 5
    r = next(r for r in imp.registros if r.tarea == "2.3")
    assert (r.bloque, r.pt, r.anio, r.mes, r.horas) == ("T1", 2, 2026, 1, 7.5)
    assert r.celda == f"'Imputación de personal'!O{filas[('T1', '2.3')]}"
    # La celda citada contiene exactamente las horas del registro.
    ws = openpyxl.load_workbook(ruta, data_only=True)[HOJA]
    for reg in imp.registros:
        assert ws[reg.celda.split("!")[1]].value == reg.horas
    assert imp.avisos == []


def test_solo_se_imputan_filas_de_tarea(libro):
    ruta, _ = libro
    imp = cargar_imputacion(ruta)
    # Ni TOTAL, ni PT, ni las fechas de «horas programadas» generan registros.
    assert {r.tarea for r in imp.registros} == {"1.1", "2.3", "3.7", "5.5"}
    assert agregar(imp.registros, lambda r: r.anio) == {2025: 15.0, 2026: 11.5, 2028: 2.0}


def test_personas_por_bloque_aunque_repitan_iniciales(libro):
    ruta, _ = libro
    imp = cargar_imputacion(ruta)
    assert [p.id for p in imp.personas] == ["T1 · AB", "T2 · AB", "T3"]
    assert imp.persona("T1").cargo == "Cargo de prueba"
    assert imp.persona("T3").iniciales is None


def test_ultimo_bloque_completo_tambien_se_lee(tmp_path):
    ruta = tmp_path / "completo.xlsx"
    construir_libro(ruta, PERSONAS_BASE, truncar_ultimo=False)
    assert cargar_imputacion(ruta).total_horas == 28.5


def test_subtotal_que_no_cuadra_es_aviso_y_no_cambia_las_horas(libro):
    ruta, filas = libro
    _alterar(ruta, filas[("T1", "TOTAL")], COL_MES0, 999)  # TOTAL de oct-2025
    imp = cargar_imputacion(ruta)
    assert imp.total_horas == 28.5
    tipos = {(a.tipo, a.celda) for a in imp.avisos}
    fila = filas[("T1", "TOTAL")]
    assert ("PT→total", f"'Imputación de personal'!L{fila}") in tipos
    assert ("meses→año", f"'Imputación de personal'!H{fila}") in tipos
    aviso = next(a for a in imp.avisos if a.tipo == "PT→total")
    assert (aviso.esperado, aviso.encontrado) == (10, 999)


def test_tarea_que_no_cuadra_con_su_pt(libro):
    ruta, filas = libro
    _alterar(ruta, filas[("T2", "5.5")], COL_MES0, 3)  # horas sin reflejo en PT5
    imp = cargar_imputacion(ruta)
    assert any(a.tipo == "tareas→PT" and a.bloque == "T2" for a in imp.avisos)
    assert imp.total_horas == 31.5


@pytest.mark.parametrize("valor", ["10 h", "x"])
def test_texto_en_celda_de_tarea_detiene_la_carga(libro, valor):
    ruta, filas = libro
    _alterar(ruta, filas[("T1", "1.2")], COL_MES0 + 2, valor)
    with pytest.raises(ErrorEstructura, match=r"'Imputación de personal'!N\d+"):
        cargar_imputacion(ruta)


def test_horas_negativas_detienen_la_carga(libro):
    ruta, filas = libro
    _alterar(ruta, filas[("T1", "1.2")], COL_MES0, -5)
    with pytest.raises(ErrorEstructura, match="negativas"):
        cargar_imputacion(ruta)


def test_falta_una_tarea(libro):
    ruta, filas = libro
    _alterar(ruta, filas[("T2", "3.4")], 6, None)
    with pytest.raises(ErrorEstructura, match="tareas de PT3"):
        cargar_imputacion(ruta)


def test_fila_sin_etiqueta_con_horas(libro):
    # Si una fila con horas pierde su etiqueta, no puede saltarse en silencio.
    ruta, filas = libro
    _alterar(ruta, filas[("T1", "1.1")], 6, None)
    with pytest.raises(ErrorEstructura, match="sin etiqueta"):
        cargar_imputacion(ruta)


def test_etiqueta_desconocida(libro):
    ruta, filas = libro
    _alterar(ruta, filas[("T2", "3.4")], 6, "Otra cosa")
    with pytest.raises(ErrorEstructura, match="etiqueta desconocida"):
        cargar_imputacion(ruta)


def test_tarea_bajo_otro_pt(libro):
    ruta, filas = libro
    _alterar(ruta, filas[("T1", "2.1")], 6, "1.6 · Tarea fuera de sitio")
    with pytest.raises(ErrorEstructura, match="no está bajo su PT1"):
        cargar_imputacion(ruta)


def test_horas_sin_iniciales(libro):
    ruta, filas = libro
    _alterar(ruta, filas[("T3", "1.1")], COL_MES0, 8)
    with pytest.raises(ErrorEstructura, match="no tiene iniciales"):
        cargar_imputacion(ruta)


def test_formula_sin_valor_guardado(libro):
    # Un libro guardado sin recalcular leería 0 h en silencio: debe detenerse.
    ruta, filas = libro
    _alterar(ruta, filas[("T1", "TOTAL")], 7, "=SUM(H8:K8)")
    with pytest.raises(ErrorEstructura, match="fórmula sin valor"):
        cargar_imputacion(ruta)


def test_meses_fuera_del_periodo(libro):
    import datetime as dt
    ruta, _ = libro
    _alterar(ruta, 6, COL_MES0, dt.datetime(2025, 9, 1))
    with pytest.raises(ErrorEstructura, match="oct-2025"):
        cargar_imputacion(ruta)


def test_falta_la_hoja(tmp_path):
    ruta = tmp_path / "vacio.xlsx"
    openpyxl.Workbook().save(ruta)
    with pytest.raises(ErrorEstructura, match="no tiene la hoja"):
        cargar_imputacion(ruta)


def test_falta_el_archivo(tmp_path):
    with pytest.raises(FileNotFoundError, match="sync_data"):
        cargar_imputacion(tmp_path / "no-existe.xlsx")
