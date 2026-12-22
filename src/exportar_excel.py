"""Genera el Excel de revisión de una versión, con fórmulas vivas.

Contabilidad puede cambiar el coste anual y las horas de convenio de cada
persona y año (hoja Personas) o el coste/hora provisional (hoja Parámetros) y
ver el efecto. Los importes salen de fórmulas sobre la hoja Horas, una fila por
celda de horas del origen. La hoja Resumen compara el total de las fórmulas con
el cálculo en Python.

openpyxl escribe las fórmulas sin valor calculado: antes de validar o enviar,
recalcula con ``scripts/recalcular_excel.py`` del skill justificacion-id.
"""
from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from src.datos import MESES_ES

EUR = '#,##0.00'
HORAS = '#,##0.##'
CH = '#,##0.0000'
NEGRITA = Font(bold=True)
TITULO = Font(bold=True, size=14)
CABECERA = PatternFill("solid", fgColor="DCE3EC")
EDITABLE = PatternFill("solid", fgColor="FFF6CC")
AVISO = PatternFill("solid", fgColor="FFE9C7")
TOTAL = PatternFill("solid", fgColor="EEF1F5")
CELDA_COSTE_HORA = "Parámetros!$B$5"


def _cabecera(ws, fila: int, titulos: list[str], anchos: list[int] | None = None) -> None:
    for c, t in enumerate(titulos, start=1):
        celda = ws.cell(fila, c, t)
        celda.font = NEGRITA
        celda.fill = CABECERA
        celda.alignment = Alignment(wrap_text=True, vertical="top")
    for c, a in enumerate(anchos or [], start=1):
        ws.column_dimensions[get_column_letter(c)].width = a


def exportar(salida: Path, datos: dict) -> Path:
    wb = Workbook()
    _leeme(wb.active, datos)
    _parametros(wb.create_sheet("Parámetros"), datos)
    n_personas = _personas(wb.create_sheet("Personas"), datos)
    n_horas = _horas(wb.create_sheet("Horas"), datos, n_personas)
    _resumen(wb.create_sheet("Resumen", 1), datos, n_horas)
    _gastos(wb.create_sheet("Gastos"), datos)
    _avisos(wb.create_sheet("Avisos"), datos)
    _preguntas(wb.create_sheet("Preguntas"), datos)
    wb.save(salida)
    return salida


def _leeme(ws, d: dict) -> None:
    ws.title = "Léeme"
    ws.column_dimensions["A"].width = 120
    lineas = [
        (f"{d['proyecto']} · Excel de revisión del coste de personal {d['etiqueta_anualidad']} · v{d['version']}", TITULO),
        (f"{d['aviso_estimacion']}. No es una justificación: es un borrador para revisar los cálculos.", Font(bold=True, color="8A4B00")),
        ("", None),
        (f"Generado el {d['generado']} (Madrid), commit {d['commit']}.", None),
        (f"Origen: {d['origen']['original']}, hoja «{d['origen']['hoja']}». Solo se imputan las filas de tarea; cada fila de la hoja Horas cita su celda de origen.", None),
        (f"Anualidades: {' y '.join(map(str, d['anualidades']))}, calculadas por separado mientras no se confirme el período (P-02).", None),
        ("", None),
        ("Cómo se usa", NEGRITA),
        ("· Parámetros: coste/hora provisional (celda amarilla). Se aplica a toda persona y año sin coste propio.", None),
        ("· Personas: rellena el coste anual imputable y las horas anuales de convenio (celdas amarillas) para usar coste/hora = coste anual ÷ horas de convenio.", None),
        ("· Horas: una fila por celda de horas del origen; coste = REDONDEAR(horas × coste/hora; 2). No hace falta tocarla.", None),
        ("· Resumen: totales por año, por paquete y por pregunta, y la comprobación con el cálculo en Python.", None),
        ("· Gastos: vacía hasta que llegue el extracto del diario (P-06).", None),
        ("· Avisos: diferencias del propio Excel de origen. Preguntas: estado de las preguntas a contabilidad al generar esta versión.", None),
        ("", None),
        ("Supuestos vigentes", NEGRITA),
        *[(f"· {texto} ({cod})", None) for cod, texto in d["supuestos"].items()],
        (f"· Gasto externo: {d['gasto_externo']['motivo']}.", None),
    ]
    for i, (texto, fuente) in enumerate(lineas, start=1):
        c = ws.cell(i, 1, texto)
        if fuente:
            c.font = fuente
    ws["A2"].fill = AVISO


def _parametros(ws, d: dict) -> None:
    ws["A1"] = "Parámetros"
    ws["A1"].font = TITULO
    _cabecera(ws, 4, ["Parámetro", "Valor", "Regla / decisión", "Pregunta"], [38, 14, 40, 12])
    ws["A5"] = "Coste/hora provisional (€/h)"
    ws["B5"] = d["parametros"]["coste_hora_provisional"]
    ws["B5"].number_format = EUR
    ws["B5"].fill = EDITABLE
    ws["B5"].comment = Comment("Media presupuestada de la modificación solicitada; no es un coste acreditado. "
                               "Se sustituye por persona en la hoja Personas.", "MEXELIA")
    ws["C5"] = "RP-02 · D-005"
    ws["D5"] = "P-04, P-05"
    ws["A6"] = "Anualidades"
    ws["B6"] = d["etiqueta_anualidad"]
    ws["C6"] = "RP-07 · D-009"
    ws["D6"] = "P-02"
    ws["A7"] = "Redondeo"
    ws["B7"] = "por línea"
    ws["C7"] = "RP-06 · D-008 (propuesta)"
    ws["A9"] = "Las celdas amarillas se pueden editar."


def _personas(ws, d: dict) -> int:
    ws["A1"] = "Personas · coste/hora por persona y año"
    ws["A1"].font = TITULO
    _cabecera(ws, 3, ["Clave", "Persona", "Bloque", "Titulación", "Cargo", "Año", "Coste anual (€)",
                      "Horas convenio", "Coste/hora (€)", "Horas", "Coste (€)", "Origen del coste"],
              [10, 12, 8, 34, 34, 7, 14, 12, 13, 10, 13, 24])
    filas = [(p, int(a)) for p in d["personas"] for a, v in p["por_anio"].items() if v["horas"]]
    n = len(filas)
    ultima_horas = 3 + len(d["lineas"])
    for i, (p, anio) in enumerate(filas):
        f = 4 + i
        ws.cell(f, 1, f"{p['bloque']}|{anio}")
        ws.cell(f, 2, p["id"])
        ws.cell(f, 3, p["bloque"])
        ws.cell(f, 4, p["titulacion"])
        ws.cell(f, 5, p["cargo"])
        ws.cell(f, 6, anio)
        for c in (7, 8):
            ws.cell(f, c).fill = EDITABLE
        ws.cell(f, 7).number_format = EUR
        con_coste = f"AND(N(G{f})>0,N(H{f})>0)"
        ws.cell(f, 9, f"=IF({con_coste},G{f}/H{f},{CELDA_COSTE_HORA})").number_format = CH
        ws.cell(f, 10, f"=SUMIFS(Horas!$H$4:$H${ultima_horas},Horas!$A$4:$A${ultima_horas},A{f})").number_format = HORAS
        ws.cell(f, 11, f"=SUMIFS(Horas!$J$4:$J${ultima_horas},Horas!$A$4:$A${ultima_horas},A{f})").number_format = EUR
        ws.cell(f, 12, f'=IF({con_coste},"Coste propio","Provisional (P-04, P-05)")')
    ft = 4 + n
    ws.cell(ft, 1, "Total").font = NEGRITA
    ws.cell(ft, 10, f"=SUM(J4:J{ft - 1})").number_format = HORAS
    ws.cell(ft, 11, f"=SUM(K4:K{ft - 1})").number_format = EUR
    for c in range(1, 13):
        ws.cell(ft, c).fill = TOTAL
    ws.freeze_panes = "C4"
    return n


def _horas(ws, d: dict, n_personas: int) -> int:
    ws["A1"] = "Horas · una fila por celda de horas de una fila de tarea del origen"
    ws["A1"].font = TITULO
    _cabecera(ws, 3, ["Clave", "Persona", "PT", "Tarea", "Año", "Mes", "Mes (texto)", "Horas",
                      "Coste/hora (€)", "Coste (€)", "Celda de origen", "Supuestos al generar", "Coste en Python (€)"],
              [10, 12, 6, 7, 7, 5, 10, 8, 13, 12, 34, 18, 16])
    ult_p = 3 + n_personas
    for i, l in enumerate(d["lineas"]):
        f = 4 + i
        ws.cell(f, 1, f"{l['bloque']}|{l['anio']}")
        ws.cell(f, 2, l["persona"])
        ws.cell(f, 3, l["pt"])
        ws.cell(f, 4, l["tarea"])
        ws.cell(f, 5, l["anio"])
        ws.cell(f, 6, l["mes"])
        ws.cell(f, 7, f"{MESES_ES[l['mes'] - 1]}-{l['anio']}")
        ws.cell(f, 8, l["horas"]).number_format = HORAS
        ws.cell(f, 9, f"=INDEX(Personas!$I$4:$I${ult_p},MATCH(A{f},Personas!$A$4:$A${ult_p},0))").number_format = CH
        ws.cell(f, 10, f"=ROUND(H{f}*I{f},2)").number_format = EUR
        ws.cell(f, 11, l["celda"])
        ws.cell(f, 12, ", ".join(l["supuestos"]))
        ws.cell(f, 13, l["coste"]).number_format = EUR
    n = len(d["lineas"])
    ws.auto_filter.ref = f"A3:M{3 + n}"
    ws.freeze_panes = "C4"
    return n


def _resumen(ws, d: dict, n_horas: int) -> None:
    u = 3 + n_horas
    H, J, C, E, L = (f"Horas!${c}$4:${c}${u}" for c in "HJCEL")
    ws["A1"] = f"Resumen · {d['proyecto']} · v{d['version']}"
    ws["A1"].font = TITULO
    ws["A2"] = d["aviso_estimacion"]
    ws["A2"].font = Font(bold=True, color="8A4B00")
    ws["A2"].fill = AVISO
    for col, ancho in zip("ABCDEFGH", [26, 60, 12, 14, 12, 14, 12, 14]):
        ws.column_dimensions[col].width = ancho

    f = 4
    _cabecera(ws, f, ["Año", "", "Horas", "Coste (€)"])
    primera = f + 1
    for a in d["anualidades"]:
        f += 1
        ws.cell(f, 1, a)
        ws.cell(f, 3, f"=SUMIFS({H},{E},A{f})").number_format = HORAS
        ws.cell(f, 4, f"=SUMIFS({J},{E},A{f})").number_format = EUR
    f += 1
    fila_total_personal = f
    ws.cell(f, 1, "Total personal").font = NEGRITA
    ws.cell(f, 3, f"=SUM(C{primera}:C{f - 1})").number_format = HORAS
    ws.cell(f, 4, f"=SUM(D{primera}:D{f - 1})").number_format = EUR
    for c in range(1, 5):
        ws.cell(f, c).fill = TOTAL

    f += 2
    tit = ["PT", "Título"]
    for a in d["anualidades"]:
        tit += [f"Horas {a}", f"Coste {a} (€)"]
    _cabecera(ws, f, tit)
    fila_anios = f
    for pt, titulo in d["titulos_pt"].items():
        f += 1
        ws.cell(f, 1, int(pt))
        ws.cell(f, 2, titulo)
        for k, a in enumerate(d["anualidades"]):
            ch, cc = 3 + 2 * k, 4 + 2 * k
            ws.cell(f, ch, f"=SUMIFS({H},{C},$A{f},{E},{a})").number_format = HORAS
            ws.cell(f, cc, f"=SUMIFS({J},{C},$A{f},{E},{a})").number_format = EUR
    del fila_anios

    f += 2
    ws.cell(f, 1, "Gasto externo").font = NEGRITA
    ws.cell(f, 4, d["gasto_externo"]["total"]).number_format = EUR
    ws.cell(f, 2, d["gasto_externo"]["motivo"])
    fila_gasto = f
    f += 1
    ws.cell(f, 1, "Total").font = NEGRITA
    ws.cell(f, 4, f"=D{fila_total_personal}+D{fila_gasto}").number_format = EUR
    ws.cell(f, 4).font = NEGRITA

    f += 2
    _cabecera(ws, f, ["Comprobación", "", "", "Valor"])
    f += 1
    ws.cell(f, 1, "Coste de personal (fórmulas)")
    ws.cell(f, 4, f"=D{fila_total_personal}").number_format = EUR
    f += 1
    ws.cell(f, 1, "Coste de personal (cálculo en Python)")
    ws.cell(f, 4, d["resumen"]["personal"]).number_format = EUR
    f += 1
    ws.cell(f, 1, "Diferencia")
    ws.cell(f, 4, f"=ROUND(D{f - 2}-D{f - 1},2)").number_format = EUR
    f += 1
    ws.cell(f, 1, "Estado").font = NEGRITA
    ws.cell(f, 4, f'=IF(D{f - 1}=0,"Cuadra","No cuadra: revisa los costes editados")').font = NEGRITA

    f += 2
    _cabecera(ws, f, ["Pregunta", "Tema", "Estado", "Importe que depende (€)", "Líneas"])
    for q in d["preguntas"]:
        f += 1
        ws.cell(f, 1, q["id"])
        ws.cell(f, 2, q["tema"])
        ws.cell(f, 3, q["estado"])
        if q["importe_dependiente"] is not None:
            ws.cell(f, 4, f'=SUMIFS({J},{L},"*{q["id"]}*")').number_format = EUR
            ws.cell(f, 5, f'=COUNTIFS({L},"*{q["id"]}*")')
        else:
            ws.cell(f, 4, "—")
    ws.freeze_panes = "A4"


def _gastos(ws, d: dict) -> None:
    ws["A1"] = "Gastos externos"
    ws["A1"].font = TITULO
    ws["A3"] = f"Sin datos en esta versión: {d['gasto_externo']['motivo']}."
    ws["A4"] = "Cuando llegue el extracto se aplicarán las reglas RC-01 a RC-05 de docs/06 (en propuesta)."
    ws.column_dimensions["A"].width = 100


def _avisos(ws, d: dict) -> None:
    ws["A1"] = "Avisos del origen"
    ws["A1"].font = TITULO
    ws["A2"] = "Diferencias entre subtotales y filas de detalle en el propio Excel de origen. No se corrigen: se preguntan."
    _cabecera(ws, 4, ["Bloque", "Tipo", "Celda", "Suma del detalle", "Valor en el Excel"], [8, 14, 34, 16, 16])
    if not d["avisos_origen"]:
        ws["A5"] = "Sin avisos: todos los subtotales cuadran con sus filas de detalle."
    for i, a in enumerate(d["avisos_origen"]):
        for c, v in enumerate([a["bloque"], a["tipo"], a["celda"], a["esperado"], a["encontrado"]], start=1):
            ws.cell(5 + i, c, v)


def _preguntas(ws, d: dict) -> None:
    ws["A1"] = "Preguntas a contabilidad (estado en docs/08 al generar esta versión)"
    ws["A1"].font = TITULO
    _cabecera(ws, 3, ["ID", "Tema", "Prioridad", "Estado", "Enviada", "Respondida"], [8, 55, 10, 12, 12, 12])
    for i, q in enumerate(d["preguntas"]):
        for c, k in enumerate(["id", "tema", "prioridad", "estado", "enviada", "respondida"], start=1):
            ws.cell(4 + i, c, q[k] or None)
