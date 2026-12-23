"""Validador independiente: versiones publicadas y fallos sembrados.

1. Cada versión publicada en artifacts/ debe dar 0 fallos contra el origen real.
2. Se siembran errores en copias de unos artefactos sintéticos y se exige que el
   validador los detecte con la comprobación que corresponde. Si añades una
   comprobación, añade aquí el fallo que la dispara (references/validador.md).
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import openpyxl
import pytest

from tests.conftest import COL_MES0, PERSONAS_BASE, construir_libro
from validacion.validar import ARTIFACTS, ORIGEN, validar

RAIZ = Path(__file__).resolve().parent.parent
RECALCULAR = RAIZ / ".claude" / "skills" / "justificacion-id" / "scripts" / "recalcular_excel.py"
NODE = shutil.which("node")


def _fallos(res) -> set[str]:
    return {c.id for c in res if c.estado == "FALLO"}


def _recalcular(xlsx: Path) -> None:
    r = subprocess.run([sys.executable, str(RECALCULAR), str(xlsx)], capture_output=True, text=True)
    if r.returncode != 0 and "no hay" in (r.stdout + r.stderr).lower():
        pytest.skip("Sin Excel ni LibreOffice para recalcular")
    assert r.returncode == 0, r.stdout + r.stderr


# ---------- 1. Versiones publicadas ----------

PUBLICADAS = sorted(p for p in ARTIFACTS.glob("v*") if p.is_dir())


@pytest.mark.skipif(not ORIGEN.exists(), reason="Falta data/raw/imputacion_personal.xlsx")
@pytest.mark.parametrize("carpeta", PUBLICADAS, ids=[p.name for p in PUBLICADAS])
def test_version_publicada_sin_fallos(carpeta):
    res = validar(carpeta)
    assert not _fallos(res), [(c.id, c.detalle) for c in res if c.estado == "FALLO"]


# ---------- 2. Fallos sembrados ----------

@pytest.fixture(scope="module")
def base(tmp_path_factory):
    """Origen sintético y su versión publicada y recalculada (correcta)."""
    from src.calculos import calcular
    from src.carga import cargar_imputacion
    from src.datos import construir_datos
    from src.publicar_version import publicar

    d = tmp_path_factory.mktemp("base")
    origen = d / "origen.xlsx"
    filas = construir_libro(origen, PERSONAS_BASE)
    imp = cargar_imputacion(origen)
    carpeta = publicar("0.1", "Base", artifacts=d / "artifacts", datos=construir_datos("0.1", imp=imp, res=calcular(imp)))
    _recalcular(next(carpeta.glob("*.xlsx")))
    return {"origen": origen, "carpeta": carpeta, "filas": filas}


@pytest.fixture
def copia(base, tmp_path):
    carpeta = tmp_path / "v0.1"
    shutil.copytree(base["carpeta"], carpeta)
    origen = tmp_path / "origen.xlsx"
    shutil.copy(base["origen"], origen)
    return {"carpeta": carpeta, "origen": origen, "filas": base["filas"],
            "html": next(carpeta.glob("*.html")), "xlsx": next(carpeta.glob("*.xlsx"))}


def _validar(c):
    return validar(c["carpeta"], c["origen"], control=None)


def _editar_datos(html_path: Path, cambio) -> None:
    html = html_path.read_text(encoding="utf-8")
    patron = re.compile(r'(<script id="datos" type="application/json">)(.*?)(</script>)', re.S)
    datos = json.loads(patron.search(html).group(2))
    cambio(datos)
    nuevo = json.dumps(datos, ensure_ascii=False).replace("</", "<\\/")
    html_path.write_text(patron.sub(lambda m: m.group(1) + nuevo + m.group(3), html), encoding="utf-8", newline="\n")


def test_base_sin_fallos(copia):
    res = _validar(copia)
    assert not _fallos(res), [(c.id, c.detalle) for c in res if c.estado == "FALLO"]
    # El origen sintético tiene 2 h en 2028, fuera de las anualidades: aviso, no fallo.
    assert next(c for c in res if c.id == "O-04").estado == "AVISO"


@pytest.mark.parametrize("nombre, cambio, esperados", [
    ("línea perdida", lambda d: d["lineas"].pop(0), {"I-03"}),
    ("línea duplicada", lambda d: d["lineas"].append(dict(d["lineas"][0])), {"I-03"}),
    ("horas alteradas", lambda d: d["lineas"][0].update(horas=d["lineas"][0]["horas"] + 1), {"I-03", "T-01"}),
    ("mes cambiado", lambda d: d["lineas"][0].update(mes=d["lineas"][0]["mes"] % 12 + 1), {"I-03", "T-01"}),
    ("celda que apunta a otra fila", lambda d: d["lineas"][0].update(celda=d["lineas"][0]["celda"].replace("!L", "!L9")), {"I-03", "T-01"}),
    ("coste de línea erróneo", lambda d: d["lineas"][0].update(coste=d["lineas"][0]["coste"] + 1), {"C-02", "C-07"}),
    ("coste/hora distinto", lambda d: d["parametros"].update(coste_hora_provisional=30), {"C-01"}),
    ("total del resumen erróneo", lambda d: d["resumen"].update(total=1.0), {"C-03"}),
    ("gasto externo inventado", lambda d: d["resumen"].update(gasto_externo=100.0), {"C-03"}),
    ("sin aviso de estimación", lambda d: d.update(estimacion=False, aviso_estimacion=""), {"O-01"}),
    ("supuesto quitado", lambda d: d["lineas"][0].update(supuestos=["P-01"]), {"O-02"}),
    ("persona con otro cargo", lambda d: d["personas"][0].update(cargo="Otro"), {"I-05"}),
    ("versión distinta", lambda d: d.update(version="0.2"), {"O-04"}),
])
def test_html_sembrado(copia, nombre, cambio, esperados):
    _editar_datos(copia["html"], cambio)
    fallos = _fallos(_validar(copia))
    assert esperados <= fallos, f"{nombre}: se esperaban {esperados}, fallos {fallos}"


def test_persona_sin_horas_con_otro_identificador_es_aviso(copia):
    # Caso de la v0.1 tras corregir las iniciales del T11: no cambia importes, pero se avisa.
    _editar_datos(copia["html"], lambda d: d["personas_sin_horas"].__setitem__(0, "T2 · XX"))
    res = _validar(copia)
    assert next(c for c in res if c.id == "I-05").estado == "AVISO"
    assert not _fallos(res)


@pytest.mark.skipif(not NODE, reason="Falta Node")
def test_html_javascript_roto(copia):
    html = copia["html"].read_text(encoding="utf-8").replace("pintarTodo();\n</script>", "pintarTodo(;\n</script>")
    copia["html"].write_text(html, encoding="utf-8", newline="\n")
    assert "C-07" in _fallos(_validar(copia))


@pytest.mark.skipif(not NODE, reason="Falta Node")
def test_html_pinta_mal_una_cifra(copia):
    # Los datos están bien pero el JavaScript pinta otra cosa en la tarjeta.
    html = copia["html"].read_text(encoding="utf-8").replace(
        'tarj("tarjeta-personal", personal,', 'tarj("tarjeta-personal", personal + 1,')
    copia["html"].write_text(html, encoding="utf-8", newline="\n")
    assert "C-07" in _fallos(_validar(copia))


def _editar_excel(xlsx: Path, cambio, recalcular=True) -> None:
    wb = openpyxl.load_workbook(xlsx)
    cambio(wb)
    wb.save(xlsx)  # openpyxl guarda las fórmulas sin valor
    if recalcular:
        _recalcular(xlsx)


@pytest.mark.skipif(not RECALCULAR.exists(), reason="Falta el script del skill")
def test_excel_sin_recalcular(copia):
    _editar_excel(copia["xlsx"], lambda wb: None, recalcular=False)
    assert "C-05" in _fallos(_validar(copia))


@pytest.mark.skipif(not RECALCULAR.exists(), reason="Falta el script del skill")
def test_excel_horas_alteradas(copia):
    _editar_excel(copia["xlsx"], lambda wb: wb["Horas"].cell(4, 8, wb["Horas"].cell(4, 8).value + 1))
    assert {"I-04", "T-02", "C-04"} <= _fallos(_validar(copia))


@pytest.mark.skipif(not RECALCULAR.exists(), reason="Falta el script del skill")
def test_excel_formula_de_coste_sustituida(copia):
    _editar_excel(copia["xlsx"], lambda wb: wb["Horas"].cell(4, 10, 999))
    assert {"C-02", "C-06"} <= _fallos(_validar(copia))


@pytest.mark.skipif(not RECALCULAR.exists(), reason="Falta el script del skill")
def test_excel_parametro_cambiado(copia):
    _editar_excel(copia["xlsx"], lambda wb: wb["Parámetros"].cell(5, 2, 30))
    assert {"C-01", "C-02", "C-04"} <= _fallos(_validar(copia))


@pytest.mark.skipif(not RECALCULAR.exists(), reason="Falta el script del skill")
def test_excel_rango_corto(copia):
    def recortar(wb):
        ws = wb["Personas"]
        ws["J4"] = ws["J4"].value.replace(f"${ws.parent['Horas'].max_row}", f"${ws.parent['Horas'].max_row - 1}")
    _editar_excel(copia["xlsx"], recortar)
    assert "C-06" in _fallos(_validar(copia))


def test_descuadre_del_origen_es_aviso_y_no_fallo(copia):
    # Un subtotal mal en el Excel de contabilidad: el artefacto sigue siendo correcto.
    wb = openpyxl.load_workbook(copia["origen"])
    ws = wb.active
    fila_total = copia["filas"][("T1", "TOTAL")]
    ws.cell(fila_total, COL_MES0, 999)
    wb.save(copia["origen"])
    res = _validar(copia)
    assert next(c for c in res if c.id == "I-01").estado == "AVISO"
    assert not _fallos(res)
