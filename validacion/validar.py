"""Validador independiente de una versión publicada de los artefactos de MEXELIA.

No importa nada de ``src/``: relee el Excel de origen con su propia lógica,
reescribe las reglas de ``docs/06`` y compara con todo lo que se entrega:

- los datos embebidos en el prototipo HTML;
- lo que el HTML pinta, ejecutando su JavaScript con Node (``ejecutar_html.js``);
- las celdas, fórmulas y valores calculados del Excel de revisión (recalculado).

Resultados: FALLO (el artefacto no cuadra con el origen: no entregar), AVISO
(algo a revisar, a menudo del propio origen) u OK.

Por D-007 no se abre la hoja «Control presupuestario». Los mensajes no copian
textos de persona del origen: dicen qué no coincide y dónde.

Uso:
    python -m validacion.validar --version 0.1 --informe
    python -m validacion.validar                 # última versión, solo consola
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import openpyxl
from openpyxl.utils import column_index_from_string, get_column_letter

RAIZ = Path(__file__).resolve().parent.parent
ARTIFACTS = RAIZ / "artifacts"
ORIGEN = RAIZ / "data" / "raw" / "imputacion_personal.xlsx"
DOC_PREGUNTAS = RAIZ / "docs" / "08-preguntas-contabilidad.md"
HOJA = "Imputación de personal"

# --- Reglas reescritas de docs/06 (no importadas) ---
COSTE_HORA = 26.34              # RP-02 · D-005 (provisional)
ANUALIDADES = (2025, 2026)      # RP-07 · D-009
TEXTO_ESTIMACION = "ESTIMACIÓN"  # RP-05 · D-004
SUPUESTOS_POR_LINEA = {"P-01", "P-04", "P-05"}
HOJAS_EXCEL = ["Léeme", "Resumen", "Parámetros", "Personas", "Horas", "Gastos", "Avisos", "Preguntas"]

# --- Totales de control de docs/05 (dados por buenos por Bernardo el 22-dic-2026) ---
CONTROL_DOCS05 = {
    "por_anio": {2025: 545, 2026: 2050},
    "coste_por_anio": {2025: 14355.30, 2026: 53997.00},
    "por_pt": {1: 1150, 2: 880, 3: 565, 4: 0, 5: 0},
    "por_bloque": {"T1": (55, 200), "T2": (50, 205), "T3": (50, 215), "T4": (55, 205), "T5": (55, 200),
                   "T6": (55, 210), "T7": (55, 200), "T8": (55, 210), "T9": (55, 205), "T10": (60, 200),
                   "T11": (0, 0), "T12": (0, 0), "T13": (0, 0)},
}

TOL = 0.005
MAX_DETALLE = 8


@dataclass
class Comprobacion:
    id: str
    bloque: str
    descripcion: str
    estado: str = "OK"
    detalle: list[str] = field(default_factory=list)

    def fallo(self, msg: str) -> None:
        self.estado = "FALLO"
        self.detalle.append(msg)

    def aviso(self, msg: str) -> None:
        if self.estado == "OK":
            self.estado = "AVISO"
        self.detalle.append(msg)


def r2(x) -> float:
    return float(Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def coste(horas: float, coste_hora: float) -> float:
    return float((Decimal(str(horas)) * Decimal(str(coste_hora))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def suma(vals) -> float:
    return float(sum((Decimal(str(v)) for v in vals), Decimal("0")))


def es_num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def fmt_es(x: float, dec: int = 2) -> str:
    s = f"{abs(x):,.{dec}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return ("−" if x < 0 else "") + s


# ======================================================================
# Lectura propia del origen


@dataclass
class Celda:
    bloque: str
    iniciales: str | None
    tarea: str
    anio: int
    mes: int
    horas: float
    ref: str  # «O10»


@dataclass
class Origen:
    celdas: dict[str, Celda]                  # ref -> celda (solo horas ≠ 0, todas las anualidades)
    personas: dict[str, dict]                 # bloque -> {iniciales, titulacion, cargo}
    descuadres: list[str]
    valores: dict[str, object]                # ref -> valor de cualquier celda de la hoja (para trazabilidad)
    etiquetas_fila: dict[int, str]
    mes_columna: dict[str, tuple[int, int]]   # letra -> (año, mes)


def leer_origen(ruta: Path) -> Origen:
    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb[HOJA]
    filas = list(ws.iter_rows(values_only=True))

    def v(f, c):  # 1-based
        fila = filas[f - 1]
        return fila[c - 1] if c - 1 < len(fila) else None

    inicios = [f for f in range(1, len(filas) + 1)
               if isinstance(v(f, 1), str) and re.fullmatch(r"T\d+", v(f, 1).strip())]
    cab = inicios[0]
    col = {}
    mes_cols = []
    for c in range(1, ws.max_column + 1):
        t = v(cab, c)
        if isinstance(t, str) and re.fullmatch(r"M\d+", t.strip()):
            fecha = v(cab - 1, c)
            mes_cols.append((c, fecha.year, fecha.month))
        elif isinstance(t, str):
            col.setdefault(t.strip(), c)
        elif es_num(t) and 2000 < t < 2100:
            col.setdefault(int(t), c)
    c_act, c_per, c_tit, c_car, c_tot = (col[k] for k in ("Actividad", "Personal", "Titulación", "Cargo", "TOTAL"))
    anios = sorted({a for _, a, _ in mes_cols})

    celdas, personas, descuadres = {}, {}, []
    etiquetas = {}
    for i, f0 in enumerate(inicios):
        bloque = v(f0, 1).strip()
        f1 = inicios[i + 1] - 1 if i + 1 < len(inicios) else len(filas)
        total, pts, tareas = None, {}, defaultdict(list)
        iniciales = titulacion = cargo = None
        for f in range(f0 + 1, f1 + 1):
            et = v(f, c_act)
            et = et.strip() if isinstance(et, str) else ""
            etiquetas[f] = et
            if et == "TOTAL MEXELIA":
                total = f
                titulacion = titulacion or v(f, c_tit)
            elif m := re.match(r"PT\s*(\d+)\s*·", et):
                pts[int(m.group(1))] = f
                if int(m.group(1)) == 1:
                    iniciales, cargo = v(f, c_per), v(f, c_car)
                    titulacion = v(f, c_tit) or titulacion
            elif m := re.match(r"(\d+)\.(\d+)\s*·", et):
                tareas[int(m.group(1))].append((f"{m.group(1)}.{m.group(2)}", f))
        personas[bloque] = {"iniciales": iniciales, "titulacion": titulacion, "cargo": cargo}
        for pt, lista in tareas.items():
            for tarea, f in lista:
                for c, a, mes in mes_cols:
                    h = v(f, c)
                    if es_num(h) and h:
                        ref = f"{get_column_letter(c)}{f}"
                        celdas[ref] = Celda(bloque, iniciales, tarea, a, mes, float(h), ref)
        # Cuadres del origen (avisos, no fallos)
        cols_cuadre = [c for c, _, _ in mes_cols] + [col[a] for a in anios] + [c_tot]
        num = lambda f, c: v(f, c) if es_num(v(f, c)) else 0
        for pt, fpt in pts.items():
            for c in cols_cuadre:
                s = sum(num(f, c) for _, f in tareas[pt])
                if abs(s - num(fpt, c)) > 1e-6:
                    descuadres.append(f"{bloque} PT{pt} {get_column_letter(c)}{fpt}: tareas {s:g} ≠ PT {num(fpt, c):g}")
        if total:
            for c in cols_cuadre:
                s = sum(num(f, c) for f in pts.values())
                if abs(s - num(total, c)) > 1e-6:
                    descuadres.append(f"{bloque} TOTAL {get_column_letter(c)}{total}: PT {s:g} ≠ TOTAL {num(total, c):g}")
            for f in [total, *pts.values(), *(f for l in tareas.values() for _, f in l)]:
                for a in anios:
                    s = sum(num(f, c) for c, aa, _ in mes_cols if aa == a)
                    if abs(s - num(f, col[a])) > 1e-6:
                        descuadres.append(f"{bloque} {get_column_letter(col[a])}{f}: meses {s:g} ≠ año {num(f, col[a]):g}")
    valores = {}
    for f, fila in enumerate(filas, start=1):
        for c, val in enumerate(fila, start=1):
            if val is not None:
                valores[f"{get_column_letter(c)}{f}"] = val
    wb.close()
    return Origen(celdas, personas, descuadres, valores, etiquetas,
                  {get_column_letter(c): (a, m) for c, a, m in mes_cols})


def leer_preguntas(ruta: Path) -> dict[str, dict]:
    salida = {}
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*(P-\d{2})\s*\|(.*)\|\s*$", linea.strip())
        if m:
            c = [x.strip() for x in m.group(2).split("|")]
            if len(c) == 5:
                salida[m.group(1)] = {"tema": c[0], "prioridad": c[1], "estado": c[2], "enviada": c[3], "respondida": c[4]}
    return salida


# ======================================================================
# Referencia: lo que deberían decir los artefactos


def referencia(origen: Origen) -> dict:
    lineas = {}
    for ref, c in origen.celdas.items():
        if c.anio in ANUALIDADES:
            lineas[ref] = {"bloque": c.bloque, "tarea": c.tarea, "pt": int(c.tarea.split(".")[0]), "anio": c.anio,
                           "mes": c.mes, "horas": c.horas, "coste": coste(c.horas, COSTE_HORA)}
    por = lambda clave: _agrupa(lineas.values(), clave)
    return {
        "lineas": lineas,
        "por_anio": por(lambda l: l["anio"]),
        "por_pt": por(lambda l: l["pt"]),
        "por_pt_anio": por(lambda l: (l["pt"], l["anio"])),
        "por_bloque_anio": por(lambda l: (l["bloque"], l["anio"])),
        "total": {"horas": sum(l["horas"] for l in lineas.values()), "coste": suma(l["coste"] for l in lineas.values())},
        "fuera": {c.anio for c in origen.celdas.values() if c.anio not in ANUALIDADES},
    }


def _agrupa(lineas, clave) -> dict:
    h, c = defaultdict(float), defaultdict(list)
    for l in lineas:
        k = clave(l)
        h[k] += l["horas"]
        c[k].append(l["coste"])
    return {k: {"horas": h[k], "coste": suma(c[k])} for k in h}


# ======================================================================
# Lectura de los artefactos


def localizar(carpeta: Path) -> tuple[Path, Path]:
    htmls, xlsxs = sorted(carpeta.glob("*.html")), sorted(carpeta.glob("*.xlsx"))
    if len(htmls) != 1 or len(xlsxs) != 1:
        raise SystemExit(f"{carpeta} debe tener un HTML y un Excel (hay {len(htmls)} y {len(xlsxs)})")
    return htmls[0], xlsxs[0]


def datos_html(html: str) -> dict | None:
    m = re.search(r'<script id="datos" type="application/json">(.*?)</script>', html, re.S)
    return json.loads(m.group(1)) if m else None


def pintar_html(ruta: Path) -> dict | None:
    node = shutil.which("node")
    if not node:
        return None
    r = subprocess.run([node, str(Path(__file__).with_name("ejecutar_html.js")), str(ruta)],
                       capture_output=True, text=True, encoding="utf-8", timeout=120)
    if r.returncode != 0:
        return {"error": (r.stderr or r.stdout)[-500:]}
    return json.loads(r.stdout)


def filas_hoja(ws, desde: int) -> list[tuple]:
    return [fila for fila in ws.iter_rows(min_row=desde, values_only=True)]


# ======================================================================
# Comprobaciones


def validar(carpeta: Path, ruta_origen: Path = ORIGEN, control: dict | None = CONTROL_DOCS05,
            doc_preguntas: Path = DOC_PREGUNTAS) -> list[Comprobacion]:
    html_path, xlsx_path = localizar(carpeta)
    version = carpeta.name.lstrip("v")
    origen = leer_origen(ruta_origen)
    ref = referencia(origen)
    html = html_path.read_text(encoding="utf-8")
    D = datos_html(html)
    pintado = pintar_html(html_path)
    wb_v = openpyxl.load_workbook(xlsx_path, data_only=True)
    wb_f = openpyxl.load_workbook(xlsx_path, data_only=False)
    res: list[Comprobacion] = []

    def nueva(id_, bloque, desc) -> Comprobacion:
        c = Comprobacion(id_, bloque, desc)
        res.append(c)
        return c

    def anotar(c: Comprobacion, msgs: list[str], nivel="fallo"):
        for m in msgs[:MAX_DETALLE]:
            getattr(c, nivel)(m)
        if len(msgs) > MAX_DETALLE:
            getattr(c, nivel)(f"… y {len(msgs) - MAX_DETALLE} más")

    # ---------------- Integridad ----------------
    c = nueva("I-01", "Integridad", "El origen cuadra consigo mismo (tareas → PT → TOTAL; meses → años)")
    anotar(c, origen.descuadres, "aviso")

    c = nueva("I-02", "Integridad", "Totales de control iguales a docs/05")
    if control is None:
        c.aviso("Sin totales de control para este origen (no se comprueba)")
    else:
        msgs = []
        for a, h in control["por_anio"].items():
            got = ref["por_anio"].get(a, {"horas": 0})["horas"]
            if abs(got - h) > 1e-6:
                msgs.append(f"{a}: origen {got:g} h ≠ docs/05 {h:g} h")
        for a, e in control.get("coste_por_anio", {}).items():
            got = ref["por_anio"].get(a, {"coste": 0})["coste"]
            if abs(got - e) > TOL:
                msgs.append(f"coste {a}: {got:.2f} ≠ docs/05 {e:.2f}")
        for pt, h in control["por_pt"].items():
            got = ref["por_pt"].get(pt, {"horas": 0})["horas"]
            if abs(got - h) > 1e-6:
                msgs.append(f"PT{pt}: {got:g} h ≠ docs/05 {h:g} h")
        for b, (h25, h26) in control["por_bloque"].items():
            for a, h in ((2025, h25), (2026, h26)):
                got = ref["por_bloque_anio"].get((b, a), {"horas": 0})["horas"]
                if abs(got - h) > 1e-6:
                    msgs.append(f"{b} {a}: {got:g} h ≠ docs/05 {h:g} h")
        anotar(c, msgs)

    c = nueva("I-03", "Integridad", "HTML: cada celda con horas de las anualidades está una vez, sin registros inventados")
    if D is None:
        c.fallo("El HTML no tiene el bloque de datos embebidos")
        D = {"lineas": [], "personas": [], "resumen": {}, "parametros": {}, "preguntas": []}
    _comparar_lineas(c, ref, [(l.get("celda", ""), l) for l in D["lineas"]], "HTML")

    xl_horas = _horas_excel(wb_v)
    c = nueva("I-04", "Integridad", "Excel (hoja Horas): cada celda con horas está una vez, sin registros inventados")
    _comparar_lineas(c, ref, [(l["celda"], l) for l in xl_horas], "Excel")

    c = nueva("I-05", "Integridad", "Personas con horas: las mismas en origen, HTML y Excel, con sus datos de la hoja de imputación")
    esperadas = {b for (b, _) in ref["por_bloque_anio"]}
    html_p = {p["bloque"]: p for p in D["personas"]}
    if set(html_p) != esperadas:
        c.fallo(f"HTML: bloques {sorted(html_p)} ≠ origen {sorted(esperadas)}")
    for b, p in html_p.items():
        o = origen.personas.get(b, {})
        for campo in ("iniciales", "titulacion", "cargo"):
            if (p.get(campo) or None) != (o.get(campo).strip() if isinstance(o.get(campo), str) else o.get(campo)):
                c.fallo(f"HTML {b}: el campo «{campo}» no coincide con la hoja de imputación")
        if p.get("id") != (f"{b} · {o.get('iniciales')}" if o.get("iniciales") else b):
            c.fallo(f"HTML {b}: identificador distinto de «bloque · iniciales» (D-006)")
    # Personas sin horas: no afecta a importes, pero su identificador debe ser el del origen (aviso).
    sin_horas = [b if not origen.personas[b].get("iniciales") else f"{b} · {origen.personas[b]['iniciales']}"
                 for b in origen.personas if b not in esperadas]
    if list(D.get("personas_sin_horas", [])) != sin_horas:
        c.aviso(f"HTML: personas sin horas {D.get('personas_sin_horas')} ≠ origen {sin_horas}")
    ws_p = wb_v["Personas"] if "Personas" in wb_v.sheetnames else None
    if ws_p is not None:
        claves = {fila[0] for fila in filas_hoja(ws_p, 4) if isinstance(fila[0], str) and "|" in fila[0]}
        esperadas_k = {f"{b}|{a}" for (b, a) in ref["por_bloque_anio"]}
        if claves != esperadas_k:
            c.fallo(f"Excel Personas: claves distintas del origen (sobran {sorted(claves - esperadas_k)[:5]}, "
                    f"faltan {sorted(esperadas_k - claves)[:5]})")

    # ---------------- Cálculos ----------------
    c = nueva("C-01", "Cálculos", "Parámetros iguales a docs/06 en HTML y Excel")
    if D["parametros"].get("coste_hora_provisional") != COSTE_HORA:
        c.fallo(f"HTML: coste/hora {D['parametros'].get('coste_hora_provisional')} ≠ {COSTE_HORA}")
    if list(D.get("anualidades", [])) != list(ANUALIDADES):
        c.fallo(f"HTML: anualidades {D.get('anualidades')} ≠ {list(ANUALIDADES)}")
    if "Parámetros" in wb_v.sheetnames and wb_v["Parámetros"]["B5"].value != COSTE_HORA:
        c.fallo(f"Excel Parámetros!B5 = {wb_v['Parámetros']['B5'].value} ≠ {COSTE_HORA}")

    c = nueva("C-02", "Cálculos", "Coste de cada línea = REDONDEAR(horas × coste/hora; 2) en HTML y Excel")
    msgs = []
    for l in D["lineas"]:
        e = ref["lineas"].get(_ref_corta(l.get("celda", "")))
        if e and (abs(l.get("coste", 0) - e["coste"]) > TOL or abs(l.get("coste_hora", 0) - COSTE_HORA) > 1e-9):
            msgs.append(f"HTML {l.get('celda')}: coste {l.get('coste')} ≠ {e['coste']}")
    for l in xl_horas:
        e = ref["lineas"].get(_ref_corta(l["celda"]))
        if not e:
            continue
        for campo in ("coste", "coste_python"):
            if not es_num(l[campo]) or abs(l[campo] - e["coste"]) > TOL:
                msgs.append(f"Excel fila {l['fila']} ({campo}): {l[campo]} ≠ {e['coste']}")
        if not es_num(l["coste_hora"]) or abs(l["coste_hora"] - COSTE_HORA) > 1e-9:
            msgs.append(f"Excel fila {l['fila']}: coste/hora {l['coste_hora']} ≠ {COSTE_HORA}")
    anotar(c, msgs)

    c = nueva("C-03", "Cálculos", "Resumen embebido en el HTML igual a la referencia (año, PT, total)")
    r = D.get("resumen", {})
    msgs = []
    for a, e in ref["por_anio"].items():
        got = r.get("por_anio", {}).get(str(a), {})
        if abs(got.get("horas", -1) - e["horas"]) > 1e-6 or abs(got.get("coste", -1) - e["coste"]) > TOL:
            msgs.append(f"{a}: {got} ≠ {e}")
    for item in r.get("por_pt_anio", []):
        e = ref["por_pt_anio"].get((item["pt"], item["anio"]), {"horas": 0, "coste": 0})
        if abs(item["horas"] - e["horas"]) > 1e-6 or abs(item["coste"] - e["coste"]) > TOL:
            msgs.append(f"PT{item['pt']} {item['anio']}: {item['coste']} ≠ {e['coste']}")
    for campo in ("personal", "total"):
        if abs(r.get(campo, -1) - ref["total"]["coste"]) > TOL:
            msgs.append(f"{campo}: {r.get(campo)} ≠ {ref['total']['coste']}")
    if abs(r.get("gasto_externo", -1)) > TOL:
        msgs.append(f"gasto externo {r.get('gasto_externo')} ≠ 0 (no hay diario)")
    anotar(c, msgs)

    c = nueva("C-04", "Cálculos", "Excel: Resumen, Personas e importe por pregunta iguales a la referencia")
    anotar(c, _comprobar_resumen_excel(wb_v, ref))

    c = nueva("C-05", "Cálculos", "Excel: todas las fórmulas con valor calculado y sin errores")
    msgs = []
    n_formulas = 0
    for ws in wb_f.worksheets:
        wv = wb_v[ws.title]
        for fila in ws.iter_rows():
            for celda in fila:
                if isinstance(celda.value, str) and celda.value.startswith("="):
                    n_formulas += 1
                    val = wv[celda.coordinate].value
                    if val is None:
                        msgs.append(f"{ws.title}!{celda.coordinate}: fórmula sin valor (falta recalcular)")
                    elif isinstance(val, str) and val.startswith("#"):
                        msgs.append(f"{ws.title}!{celda.coordinate}: error {val}")
    anotar(c, msgs)
    if not msgs:
        c.detalle.append(f"{n_formulas} fórmulas con valor")

    c = nueva("C-06", "Cálculos", "Excel: fórmulas de Horas enlazadas y rangos hasta la última fila de datos")
    anotar(c, _comprobar_formulas(wb_f))

    c = nueva("C-07", "Cálculos", "HTML pintado (JavaScript ejecutado): tarjetas, cuadre y tablas iguales a la referencia")
    if pintado is None:
        c.aviso("Node no está disponible: no se ha ejecutado el JavaScript del HTML")
    else:
        anotar(c, _comprobar_pintado(pintado, ref))

    # ---------------- Trazabilidad ----------------
    for id_, nombre, lineas in (("T-01", "HTML", [(l.get("celda", ""), l) for l in D["lineas"]]),
                                ("T-02", "Excel", [(l["celda"], l) for l in xl_horas])):
        c = nueva(id_, "Trazabilidad", f"{nombre}: cada línea apunta a una celda del origen con esas horas, ese mes y esa tarea")
        msgs = []
        for celda, l in lineas:
            hoja, _, corta = celda.partition("!")
            if hoja != f"'{HOJA}'":
                msgs.append(f"{nombre} {celda}: no apunta a la hoja «{HOJA}»")
                continue
            m = re.fullmatch(r"([A-Z]+)(\d+)", corta)
            if not m:
                msgs.append(f"{nombre} {celda}: referencia no válida")
                continue
            val = origen.valores.get(corta)
            if not es_num(val) or abs(val - l["horas"]) > 1e-9:
                msgs.append(f"{nombre} {celda}: el origen tiene {val!r}, la línea {l['horas']}")
            if origen.mes_columna.get(m.group(1)) != (l["anio"], l["mes"]):
                msgs.append(f"{nombre} {celda}: la columna no es el mes {l['mes']}/{l['anio']}")
            if not origen.etiquetas_fila.get(int(m.group(2)), "").startswith(f"{l['tarea']} ·"):
                msgs.append(f"{nombre} {celda}: la fila no es la tarea {l['tarea']}")
        anotar(c, msgs)

    # ---------------- Otros requisitos del proyecto ----------------
    c = nueva("O-01", "Requisitos", "Aviso de ESTIMACIÓN visible en HTML (datos y pintado) y Excel (D-004, RP-05)")
    if TEXTO_ESTIMACION not in str(D.get("aviso_estimacion", "")) or not D.get("estimacion"):
        c.fallo("HTML: los datos no marcan la versión como estimación")
    if pintado and TEXTO_ESTIMACION not in str(pintado.get("aviso") or ""):
        c.fallo("HTML: el aviso de estimación no se pinta")
    for hoja, celda in (("Léeme", "A2"), ("Resumen", "A2")):
        if hoja not in wb_v.sheetnames or TEXTO_ESTIMACION not in str(wb_v[hoja][celda].value or ""):
            c.fallo(f"Excel {hoja}!{celda}: falta el aviso de estimación")

    c = nueva("O-02", "Requisitos", "Supuestos por línea: cada línea depende de P-01, P-04 y P-05 (coste provisional)")
    msgs = [f"HTML {l.get('celda')}: supuestos {l.get('supuestos')}" for l in D["lineas"]
            if set(l.get("supuestos", [])) != SUPUESTOS_POR_LINEA]
    msgs += [f"Excel fila {l['fila']}: supuestos «{l['supuestos']}»" for l in xl_horas
             if set(s.strip() for s in str(l["supuestos"] or "").split(",")) != SUPUESTOS_POR_LINEA]
    anotar(c, msgs)

    c = nueva("O-03", "Requisitos", "Estados de las preguntas iguales a docs/08 (HTML y Excel)")
    actuales = leer_preguntas(doc_preguntas)
    html_q = {q["id"]: q for q in D.get("preguntas", [])}
    msgs = []
    if set(html_q) != set(actuales):
        msgs.append(f"HTML: preguntas {sorted(html_q)} ≠ docs/08 {sorted(actuales)}")
    for pid, q in actuales.items():
        h = html_q.get(pid)
        if h and (h.get("estado"), h.get("enviada") or "", h.get("respondida") or "") != (q["estado"], q["enviada"], q["respondida"]):
            msgs.append(f"HTML {pid}: estado «{h.get('estado')}» ≠ docs/08 «{q['estado']}»")
    if "Preguntas" in wb_v.sheetnames:
        xl_q = {f[0]: f for f in filas_hoja(wb_v["Preguntas"], 4) if isinstance(f[0], str) and f[0].startswith("P-")}
        for pid, q in actuales.items():
            f = xl_q.get(pid)
            if not f or (f[3] or "") != q["estado"]:
                msgs.append(f"Excel {pid}: estado distinto de docs/08")
    # Un estado distinto puede ser legítimo si docs/08 cambió después de publicar: aviso, no fallo.
    anotar(c, msgs, "aviso")

    c = nueva("O-04", "Requisitos", "Versión, hojas del Excel y gasto externo coherentes")
    if D.get("version") != version:
        c.fallo(f"HTML: versión {D.get('version')} ≠ carpeta v{version}")
    if f"v{version}" not in html_path.name or f"v{version}" not in xlsx_path.name:
        c.fallo("Los nombres de los archivos no llevan la versión de la carpeta")
    if wb_v.sheetnames != HOJAS_EXCEL:
        c.fallo(f"Excel: hojas {wb_v.sheetnames} ≠ {HOJAS_EXCEL}")
    if D.get("gasto_externo", {}).get("disponible") is not False:
        c.fallo("HTML: el gasto externo figura como disponible sin diario (P-06)")
    if ref["fuera"]:
        c.aviso(f"El origen tiene horas fuera de las anualidades {list(ANUALIDADES)}: {sorted(ref['fuera'])}")
    if "http://" in html or "https://" in html:
        c.fallo("El HTML carga recursos externos")
    return res


def _ref_corta(celda: str) -> str:
    return celda.partition("!")[2]


def _comparar_lineas(c: Comprobacion, ref: dict, lineas: list[tuple[str, dict]], nombre: str) -> None:
    msgs = []
    vistas = Counter(_ref_corta(celda) for celda, _ in lineas)
    for r_, n in vistas.items():
        if n > 1:
            msgs.append(f"{nombre}: la celda {r_} aparece {n} veces")
    for r_ in sorted(set(ref["lineas"]) - set(vistas)):
        msgs.append(f"{nombre}: falta la celda {r_} ({ref['lineas'][r_]['horas']:g} h)")
    for celda, l in lineas:
        corta = _ref_corta(celda)
        e = ref["lineas"].get(corta)
        if e is None:
            msgs.append(f"{nombre}: la celda {celda} no es una celda con horas de las anualidades")
            continue
        for campo in ("bloque", "tarea", "anio", "mes", "horas"):
            if l.get(campo) != e[campo] and not (campo == "horas" and es_num(l.get(campo)) and abs(l[campo] - e[campo]) < 1e-9):
                msgs.append(f"{nombre} {corta}: {campo} {l.get(campo)!r} ≠ {e[campo]!r}")
    c.detalle.append(f"{len(lineas)} líneas; referencia {len(ref['lineas'])}")
    for m in msgs[:MAX_DETALLE]:
        c.fallo(m)
    if len(msgs) > MAX_DETALLE:
        c.fallo(f"… y {len(msgs) - MAX_DETALLE} más")


def _horas_excel(wb) -> list[dict]:
    if "Horas" not in wb.sheetnames:
        return []
    salida = []
    for i, f in enumerate(filas_hoja(wb["Horas"], 4), start=4):
        if f[0] is None:
            continue
        clave = str(f[0])
        salida.append({"fila": i, "bloque": clave.split("|")[0], "pt": f[2], "tarea": f[3], "anio": f[4], "mes": f[5],
                       "horas": f[7], "coste_hora": f[8], "coste": f[9], "celda": f[10] or "", "supuestos": f[11],
                       "coste_python": f[12]})
    return salida


def _comprobar_resumen_excel(wb, ref: dict) -> list[str]:
    msgs = []
    if "Resumen" not in wb.sheetnames:
        return ["Falta la hoja Resumen"]
    ws = wb["Resumen"]
    filas = filas_hoja(ws, 1)
    por_rotulo = {f[0]: f for f in filas if f and f[0] is not None}
    for a, e in ref["por_anio"].items():
        f = por_rotulo.get(a)
        if not f or not es_num(f[2]) or not es_num(f[3]) or abs(f[2] - e["horas"]) > 1e-6 or abs(f[3] - e["coste"]) > TOL:
            msgs.append(f"Resumen año {a}: {f[2:4] if f else None} ≠ {e['horas']:g} h, {e['coste']:.2f} €")
    tot = por_rotulo.get("Total personal")
    if not tot or not es_num(tot[3]) or abs(tot[3] - ref["total"]["coste"]) > TOL:
        msgs.append(f"Resumen «Total personal»: {tot[3] if tot else None} ≠ {ref['total']['coste']:.2f}")
    for rot, esperado in (("Diferencia", 0), ("Estado", "Cuadra")):
        f = por_rotulo.get(rot)
        val = f[3] if f else None
        if (es_num(esperado) and (not es_num(val) or abs(val) > TOL)) or (not es_num(esperado) and val != esperado):
            msgs.append(f"Resumen «{rot}»: {val!r} ≠ {esperado!r}")
    # PT × año: filas cuyo rótulo es el número de PT
    cab_pt = next((i for i, f in enumerate(filas) if f and f[0] == "PT"), None)
    if cab_pt is not None:
        cab = filas[cab_pt]
        for f in filas[cab_pt + 1: cab_pt + 6]:
            for k, a in enumerate(ANUALIDADES):
                e = ref["por_pt_anio"].get((f[0], a), {"horas": 0, "coste": 0})
                h, co = f[2 + 2 * k], f[3 + 2 * k]
                if not es_num(h) or not es_num(co) or abs(h - e["horas"]) > 1e-6 or abs(co - e["coste"]) > TOL:
                    msgs.append(f"Resumen PT{f[0]} {a}: {h}, {co} ≠ {e['horas']:g}, {e['coste']:.2f}")
        del cab
    else:
        msgs.append("Resumen: no se encuentra la tabla por PT")
    for pid in sorted(SUPUESTOS_POR_LINEA):
        f = por_rotulo.get(pid)
        if not f or not es_num(f[3]) or abs(f[3] - ref["total"]["coste"]) > TOL:
            msgs.append(f"Resumen importe que depende de {pid}: {f[3] if f else None} ≠ {ref['total']['coste']:.2f}")
    if "Personas" in wb.sheetnames:
        for f in filas_hoja(wb["Personas"], 4):
            if not (isinstance(f[0], str) and "|" in f[0]):
                continue
            b, a = f[0].split("|")
            e = ref["por_bloque_anio"].get((b, int(a)))
            if not e or not es_num(f[9]) or not es_num(f[10]) or abs(f[9] - e["horas"]) > 1e-6 or abs(f[10] - e["coste"]) > TOL:
                msgs.append(f"Personas {f[0]}: {f[9]} h, {f[10]} € ≠ referencia")
            if not es_num(f[8]) or abs(f[8] - COSTE_HORA) > 1e-9:
                msgs.append(f"Personas {f[0]}: coste/hora {f[8]} ≠ {COSTE_HORA}")
    return msgs


def _comprobar_formulas(wb_f) -> list[str]:
    msgs = []
    if "Horas" not in wb_f.sheetnames or "Personas" not in wb_f.sheetnames:
        return ["Faltan las hojas Horas o Personas"]
    wh, wp = wb_f["Horas"], wb_f["Personas"]
    ultima_h = max((c.row for c in wh["A"] if c.value is not None and c.row >= 4), default=3)
    ultima_p = max((c.row for c in wp["A"] if isinstance(c.value, str) and "|" in c.value), default=3)
    for f in range(4, ultima_h + 1):
        i, j = wh[f"I{f}"].value, wh[f"J{f}"].value
        if j != f"=ROUND(H{f}*I{f},2)":
            msgs.append(f"Horas!J{f}: {str(j)[:40]!r} no es =ROUND(H{f}*I{f},2)")
        if i != f"=INDEX(Personas!$I$4:$I${ultima_p},MATCH(A{f},Personas!$A$4:$A${ultima_p},0))":
            msgs.append(f"Horas!I{f}: no enlaza con Personas por la clave de la fila hasta la fila {ultima_p}")
    for f in range(4, ultima_p + 1):
        i = str(wp[f"I{f}"].value or "")
        if "Parámetros!$B$5" not in i or f"G{f}/H{f}" not in i:
            msgs.append(f"Personas!I{f}: el coste/hora no sale de Parámetros o de coste anual ÷ horas de convenio")
        for col in "JK":
            v = str(wp[f"{col}{f}"].value or "")
            if f"$4:${'H' if col == 'J' else 'J'}${ultima_h}" not in v or f"$A$4:$A${ultima_h}" not in v:
                msgs.append(f"Personas!{col}{f}: el rango no llega a la fila {ultima_h} de Horas")
    rangos = set()
    for fila in wb_f["Resumen"].iter_rows():
        for celda in fila:
            if isinstance(celda.value, str) and "Horas!" in celda.value:
                rangos.update(re.findall(r"Horas!\$[A-Z]\$4:\$[A-Z]\$(\d+)", celda.value))
    if rangos != {str(ultima_h)}:
        msgs.append(f"Resumen: los rangos sobre Horas terminan en {sorted(rangos)}, no en la fila {ultima_h}")
    return msgs


def _comprobar_pintado(p: dict, ref: dict) -> list[str]:
    msgs = []
    if p.get("error"):
        return [f"El JavaScript falla: {p['error']}"]
    total = fmt_es(ref["total"]["coste"]) + " €"
    t = p.get("tarjetas", {})
    if t.get("personal") != total:
        msgs.append(f"Tarjeta de personal: «{t.get('personal')}» ≠ «{total}»")
    if t.get("total") != total:
        msgs.append(f"Tarjeta total: «{t.get('total')}» ≠ «{total}»")
    if t.get("gasto") != "0,00 €":
        msgs.append(f"Tarjeta de gasto externo: «{t.get('gasto')}» ≠ «0,00 €»")
    cu = p.get("cuadre") or {}
    if cu.get("clase") != "cuadre ok" or total not in (cu.get("texto") or ""):
        msgs.append(f"Mensaje de cuadre: «{cu.get('texto')}»")
    filas = p.get("tablas", {}).get("tabla-anio", [])
    por_anio = {f[0]: f for f in filas[1:]}
    for a, e in ref["por_anio"].items():
        f = por_anio.get(str(a))
        if not f or f[2] != fmt_es(e["coste"]):
            msgs.append(f"Tabla por año {a}: {f} ≠ coste {fmt_es(e['coste'])}")
    lineas = p.get("tablas", {}).get("tabla-lineas", [])[1:-1]
    if len(lineas) != len(ref["lineas"]):
        msgs.append(f"Tabla de líneas: {len(lineas)} filas pintadas ≠ {len(ref['lineas'])}")
    for f in lineas:
        corta = _ref_corta(f[7]) if len(f) > 7 else ""
        e = ref["lineas"].get(corta)
        if not e or f[6] != fmt_es(e["coste"]):
            msgs.append(f"Línea pintada {corta or f}: coste «{f[6] if len(f) > 6 else None}»")
    personas = p.get("tablas", {}).get("tabla-personas", [])[1:-1]
    for f in personas:
        b = f[0].split(" · ")[0]
        e = ref["por_bloque_anio"].get((b, int(f[3])))
        if not e or f[8] != fmt_es(e["coste"]):
            msgs.append(f"Persona pintada {f[0]} {f[3]}: coste «{f[8]}»")
    if len(personas) != len(ref["por_bloque_anio"]):
        msgs.append(f"Tabla de personas: {len(personas)} filas ≠ {len(ref['por_bloque_anio'])}")
    return msgs


# ======================================================================
# Informe


def resumen_estados(res: list[Comprobacion]) -> dict:
    return dict(Counter(c.estado for c in res))


def imprimir(res: list[Comprobacion], version: str) -> None:
    print(f"Validación de la versión {version}")
    for c in res:
        print(f"  [{c.estado:<5}] {c.id} {c.descripcion}")
        if c.estado != "OK":
            for d in c.detalle:
                print(f"           · {d}")
    e = resumen_estados(res)
    print(f"Resultado: {e.get('FALLO', 0)} fallos, {e.get('AVISO', 0)} avisos, {e.get('OK', 0)} OK")


def escribir_informe(res: list[Comprobacion], version: str, carpeta: Path, ruta_origen: Path, destino: Path) -> Path:
    from zoneinfo import ZoneInfo
    e = resumen_estados(res)
    ahora = dt.datetime.now(ZoneInfo("Europe/Madrid")).strftime("%Y-%m-%d %H:%M")
    lineas = [
        f"# 09 · Validación de la versión {version}",
        "",
        f"Generado por `python -m validacion.validar --version {version} --informe` el {ahora} (Madrid).",
        f"Artefactos: `{carpeta.relative_to(RAIZ).as_posix() if carpeta.is_relative_to(RAIZ) else carpeta}`. "
        f"Origen releído: `{ruta_origen.name}` (hoja «{HOJA}»).",
        "El validador no importa nada de `src/`: relee el origen, reescribe las reglas de `docs/06` y ejecuta el JavaScript del HTML con Node.",
        "",
        f"**Resultado: {e.get('FALLO', 0)} fallos, {e.get('AVISO', 0)} avisos, {e.get('OK', 0)} OK.**",
        "",
        "| ID | Bloque | Comprobación | Resultado | Detalle |",
        "|---|---|---|---|---|",
    ]
    for c in res:
        det = "<br>".join(d.replace("|", "\\|") for d in c.detalle) or "—"
        lineas.append(f"| {c.id} | {c.bloque} | {c.descripcion} | {c.estado} | {det} |")
    lineas += ["", "## Conclusiones", "", "_Pendiente: se escriben a mano después de revisar el resultado._", ""]
    destino.write_text("\n".join(lineas), encoding="utf-8", newline="\n")
    return destino


def ultima_version(artifacts: Path = ARTIFACTS) -> str:
    vs = [p.name[1:] for p in artifacts.glob("v*") if p.is_dir()]
    if not vs:
        raise SystemExit("No hay versiones publicadas en artifacts/")
    return max(vs, key=lambda v: tuple(int(x) for x in v.split(".")))


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--version", help="p. ej. 0.1 (por defecto, la última publicada)")
    p.add_argument("--informe", action="store_true", help="escribe docs/09-validacion-v<versión>.md")
    p.add_argument("--origen", type=Path, default=ORIGEN)
    a = p.parse_args(argv)
    version = a.version or ultima_version()
    carpeta = ARTIFACTS / f"v{version}"
    if not carpeta.is_dir():
        raise SystemExit(f"No existe {carpeta}")
    res = validar(carpeta, a.origen)
    imprimir(res, version)
    if a.informe:
        destino = RAIZ / "docs" / f"09-validacion-v{version}.md"
        if destino.exists():
            # Conservar las conclusiones escritas a mano.
            previo = destino.read_text(encoding="utf-8")
            conclusiones = previo.split("## Conclusiones", 1)[1] if "## Conclusiones" in previo else None
            escribir_informe(res, version, carpeta, a.origen, destino)
            if conclusiones and "_Pendiente" not in conclusiones:
                texto = destino.read_text(encoding="utf-8").split("## Conclusiones", 1)[0]
                destino.write_text(texto + "## Conclusiones" + conclusiones, encoding="utf-8", newline="\n")
        else:
            escribir_informe(res, version, carpeta, a.origen, destino)
        print(f"Informe: {destino.relative_to(RAIZ)}")
    return 1 if resumen_estados(res).get("FALLO") else 0


if __name__ == "__main__":
    sys.exit(main())
