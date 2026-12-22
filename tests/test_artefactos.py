"""Generadores del prototipo HTML y del Excel de revisión, y publicación de versiones.

Usan el libro sintético de conftest (no hace falta data/raw/). Las pruebas que
ejecutan el JavaScript necesitan Node y las que recalculan el Excel, Excel o
LibreOffice; sin ellos se omiten.
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import openpyxl
import pytest

from src.calculos import calcular
from src.carga import cargar_imputacion
from src.datos import construir_datos
from src.exportar_excel import exportar
from src.generar_html import MARCA, PLANTILLA, generar, incrustar
from src.publicar_version import publicar

RAIZ = Path(__file__).resolve().parent.parent
RECALCULAR = RAIZ / ".claude" / "skills" / "justificacion-id" / "scripts" / "recalcular_excel.py"
NODE = shutil.which("node")


@pytest.fixture
def datos(libro):
    ruta, _ = libro
    imp = cargar_imputacion(ruta)
    return construir_datos("9.9", imp=imp, res=calcular(imp))


def _datos_embebidos(html: str) -> dict:
    m = re.search(r'<script id="datos" type="application/json">(.*?)</script>', html, re.S)
    return json.loads(m.group(1))


# ---------- Datos comunes ----------

def test_datos(datos):
    assert datos["version"] == "9.9"
    assert datos["etiqueta_anualidad"] == "2025-2026"
    assert datos["resumen"]["personal"] == datos["resumen"]["total"] == round(26.5 * 26.34, 2)
    assert [p["id"] for p in datos["personas"]] == ["T1 · AB"]
    assert datos["estimacion"] and "ESTIMACIÓN" in datos["aviso_estimacion"]
    assert datos["gasto_externo"]["disponible"] is False
    # Estados leídos de docs/08, no copiados a mano.
    ids = [q["id"] for q in datos["preguntas"]]
    assert ids[0] == "P-01" and len(ids) == len(set(ids))
    p04 = next(q for q in datos["preguntas"] if q["id"] == "P-04")
    assert p04["importe_dependiente"] == datos["resumen"]["personal"]


def test_datos_sin_texto_de_control_presupuestario(datos):
    # D-007: nada de las hojas auxiliares viaja en los artefactos. El nombre de la hoja
    # solo aparece en el tema de una pregunta de docs/08 (P-08), no su contenido.
    sin_preguntas = {k: v for k, v in datos.items() if k != "preguntas"}
    assert "Control presupuestario" not in json.dumps(sin_preguntas, ensure_ascii=False)


# ---------- HTML ----------

def test_plantilla_tiene_una_marca_y_ids_estables():
    p = PLANTILLA.read_text(encoding="utf-8")
    assert p.count(MARCA) == 1
    for id_ in ("tarjeta-personal", "tarjeta-gasto-externo", "tarjeta-total", "cuadre", "tabla-anio",
                "tabla-pt", "tabla-tarea", "tabla-preguntas", "tabla-personas", "tabla-lineas",
                "aviso-estimacion", "datos"):
        assert f'id="{id_}"' in p, id_
    assert "http://" not in p and "https://" not in p  # sin dependencias externas


def test_html_embebe_los_datos(datos, tmp_path):
    html = generar(tmp_path / "p.html", datos).read_text(encoding="utf-8")
    assert _datos_embebidos(html) == json.loads(json.dumps(datos))
    assert "\r\n" not in html


def test_html_escapa_cierre_de_script(datos):
    datos["personas"][0]["cargo"] = "</script><script>alert(1)</script>"
    html = incrustar(datos)
    bloque = re.search(r'<script id="datos" type="application/json">(.*?)</script>', html, re.S).group(1)
    assert "</script" not in bloque
    assert _datos_embebidos(html)["personas"][0]["cargo"] == "</script><script>alert(1)</script>"


def _pintar(html_path: Path, ediciones: dict | None = None) -> dict:
    args = [NODE, str(RAIZ / "tests" / "pintar_html.js"), str(html_path)]
    if ediciones is not None:
        args.append(json.dumps(ediciones))
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(r.stdout)


@pytest.mark.skipif(not NODE, reason="Falta Node")
def test_html_pinta_los_totales_de_python(datos, tmp_path):
    p = _pintar(generar(tmp_path / "p.html", datos))
    assert p["personal"] == p["total"] == "698,01 €"   # 26,5 h × 26,34 €/h
    assert p["gasto"] == "0,00 €"
    assert p["cuadreClase"] == "cuadre ok" and "cuadra con el cálculo en Python" in p["cuadre"]
    assert "ESTIMACIÓN" in p["aviso"]
    assert p["filasLineas"] == len(datos["lineas"]) + 2      # cabecera y pie
    assert p["filasPersonas"] == 2 + 2                      # T1 en 2025 y 2026, cabecera y pie
    assert "v9.9" in p["titulo"]


@pytest.mark.skipif(not NODE, reason="Falta Node")
def test_html_coste_editado(datos, tmp_path):
    # T1 en 2025: 34.400 € / 1.720 h = 20 €/h -> 15 h × 20 = 300 €; 2026 sigue a 26,34: 11,5 h = 302,91 €.
    p = _pintar(generar(tmp_path / "p.html", datos), {"T1|2025": {"coste_anual": 34400, "horas_convenio": 1720}})
    assert p["personal"] == "602,91 €"
    assert p["cuadreClase"] == "cuadre editado" and "−95,10 €" in p["cuadre"]


@pytest.mark.skipif(not NODE, reason="Falta Node")
def test_html_detecta_lineas_que_no_cuadran(datos, tmp_path):
    datos["lineas"][0]["coste"] += 1
    p = _pintar(generar(tmp_path / "p.html", datos))
    assert p["cuadreClase"] == "cuadre mal"


# ---------- Excel ----------

def test_excel_hojas_y_formulas(datos, tmp_path):
    wb = openpyxl.load_workbook(exportar(tmp_path / "p.xlsx", datos))
    assert wb.sheetnames == ["Léeme", "Resumen", "Parámetros", "Personas", "Horas", "Gastos", "Avisos", "Preguntas"]
    assert wb["Parámetros"]["B5"].value == 26.34
    personas, horas = wb["Personas"], wb["Horas"]
    assert "Parámetros!$B$5" in personas["I4"].value
    n = len(datos["lineas"])
    assert horas.max_row == 3 + n
    for f in range(4, 4 + n):
        assert horas[f"J{f}"].value == f"=ROUND(H{f}*I{f},2)"
        assert horas[f"I{f}"].value.startswith("=INDEX(Personas!")
        assert horas[f"K{f}"].value.startswith("'Imputación de personal'!")
    # Los rangos de las fórmulas llegan hasta la última fila de Horas.
    assert f"$H${3 + n}" in personas["J4"].value


def _recalcular(xlsx: Path) -> None:
    r = subprocess.run([sys.executable, str(RECALCULAR), str(xlsx)], capture_output=True, text=True)
    if r.returncode != 0 and "no hay" in (r.stdout + r.stderr).lower():
        pytest.skip("Sin Excel ni LibreOffice para recalcular")
    assert r.returncode == 0, r.stdout + r.stderr


@pytest.mark.skipif(not RECALCULAR.exists(), reason="Falta el script del skill")
def test_excel_recalculado_da_el_total_de_python(datos, tmp_path):
    xlsx = exportar(tmp_path / "p.xlsx", datos)
    _recalcular(xlsx)
    ws = openpyxl.load_workbook(xlsx, data_only=True)["Resumen"]
    valores = {ws.cell(f, 1).value: ws.cell(f, 4).value for f in range(1, ws.max_row + 1)}
    assert round(valores["Total personal"], 2) == datos["resumen"]["personal"]
    assert valores["Diferencia"] == 0 and valores["Estado"] == "Cuadra"


# ---------- Publicación ----------

def test_publicar_y_no_sobrescribir(datos, tmp_path):
    carpeta = publicar("9.9", "Prueba", artifacts=tmp_path, datos=datos)
    archivos = sorted(p.name for p in carpeta.iterdir())
    assert archivos == ["mexelia-justificacion-2025-2026-v9.9.xlsx", "mexelia-validacion-2025-2026-v9.9.html"]
    registro = (tmp_path / "README.md").read_text(encoding="utf-8")
    assert "| 9.9 |" in registro and "| 698,01 | 0,00 | 698,01 |" in registro
    with pytest.raises(SystemExit, match="ya existe"):
        publicar("9.9", "Otra vez", artifacts=tmp_path, datos=datos)
    assert registro == (tmp_path / "README.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("version, notas", [("v1", "x"), ("0.1", "a | b"), ("0.1", "a\nb")])
def test_publicar_rechaza_entradas_no_validas(datos, tmp_path, version, notas):
    destino = tmp_path / "artifacts"
    destino.mkdir()
    with pytest.raises(SystemExit):
        publicar(version, notas, artifacts=destino, datos=datos)
    assert not any(destino.iterdir())
