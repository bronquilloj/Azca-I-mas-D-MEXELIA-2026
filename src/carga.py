"""Carga de la hoja «Imputación de personal» de MEXELIA.

Devuelve un registro por cada celda de horas de una fila de tarea (``n.m · …``),
con su celda de origen (``'Imputación de personal'!O10``), como exige la
trazabilidad del CDTI. Las filas ``TOTAL MEXELIA`` y ``PTn · …`` y las columnas
de total y de año no se imputan: solo sirven para cuadrar (RP-01, D-003), y sus
diferencias se devuelven como avisos del origen, sin corregirlas.

Las filas se localizan por su etiqueta, nunca por desplazamientos fijos: la
estructura de la hoja está descrita en ``docs/04-fuentes-de-datos.md``. Si la
hoja no tiene la forma esperada, la carga se detiene con ``ErrorEstructura`` en
lugar de devolver cifras dudosas.

Solo se lee la hoja «Imputación de personal». Las hojas auxiliares, en
particular «Control presupuestario», no se abren (D-003, D-007).

Las horas del Excel actual son una ESTIMACIÓN pendiente de contraste con horas
reales (P-01, D-004). La carga no filtra por anualidad: eso corresponde al
cálculo, cuando se confirme el período (P-02).
"""
from __future__ import annotations

import datetime as dt
import re
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Hashable, Iterable

import openpyxl
from openpyxl.utils import get_column_letter

HOJA = "Imputación de personal"
RUTA_POR_DEFECTO = Path(__file__).resolve().parent.parent / "data" / "raw" / "imputacion_personal.xlsx"

#: Número de tareas de cada paquete de trabajo, según la plantilla.
TAREAS_POR_PT = {1: 5, 2: 4, 3: 7, 4: 3, 5: 5}
#: Período del proyecto: oct-2025 a jun-2028 (M1–M33).
PRIMER_MES = (2025, 10)
NUM_MESES = 33

ETIQUETA_TOTAL = "TOTAL MEXELIA"
ETIQUETA_CABECERA = "Actividad"
ETIQUETA_PROGRAMADAS = "horas programadas"
RE_BLOQUE = re.compile(r"^T(\d+)$")
RE_PT = re.compile(r"^PT\s*(\d+)\s*·\s*(.*)$", re.S)
RE_TAREA = re.compile(r"^(\d+)\.(\d+)\s*·\s*(.*)$", re.S)

TOLERANCIA = 1e-6


class ErrorEstructura(ValueError):
    """La hoja no tiene la estructura esperada; no se devuelven cifras."""


@dataclass(frozen=True)
class Persona:
    bloque: str            # «T1»…«T13»
    iniciales: str | None  # puede repetirse entre bloques (D-006)
    titulacion: str | None
    cargo: str | None
    fila_cabecera: int

    @property
    def id(self) -> str:
        """Identificador estable: bloque más iniciales (RP-04, D-006)."""
        return f"{self.bloque} · {self.iniciales}" if self.iniciales else self.bloque


@dataclass(frozen=True)
class RegistroHoras:
    bloque: str
    iniciales: str | None
    pt: int
    tarea: str          # «1.1»
    anio: int
    mes: int
    horas: float
    celda: str          # «'Imputación de personal'!O10»
    fila: int
    columna: str


@dataclass(frozen=True)
class Aviso:
    """Discrepancia en el propio Excel (aviso del origen): no se corrige, se pregunta."""
    bloque: str
    tipo: str           # «meses→año», «años→total», «tareas→PT», «PT→total»
    celda: str
    esperado: float     # suma de las celdas de detalle
    encontrado: float   # valor del subtotal en el Excel


@dataclass
class Imputacion:
    ruta: Path
    meses: list[tuple[int, int]]
    personas: list[Persona]
    registros: list[RegistroHoras]
    titulos_pt: dict[int, str]
    titulos_tarea: dict[str, str]
    avisos: list[Aviso] = field(default_factory=list)

    @property
    def total_horas(self) -> float:
        return sum(r.horas for r in self.registros)

    def persona(self, bloque: str) -> Persona:
        for p in self.personas:
            if p.bloque == bloque:
                return p
        raise KeyError(bloque)


def agregar(registros: Iterable[RegistroHoras], clave: Callable[[RegistroHoras], Hashable]) -> dict:
    """Suma las horas de los registros agrupadas por ``clave(registro)``."""
    acumulado: dict = defaultdict(float)
    for r in registros:
        acumulado[clave(r)] += r.horas
    return dict(acumulado)


# --------------------------------------------------------------------------
# Lectura


def _ref(fila: int, col: int) -> str:
    return f"'{HOJA}'!{get_column_letter(col)}{fila}"


def _texto(v) -> str | None:
    if v is None:
        return None
    s = str(v).strip()
    return s or None


def _es_numero(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _meses_esperados() -> list[tuple[int, int]]:
    anio, mes = PRIMER_MES
    salida = []
    for _ in range(NUM_MESES):
        salida.append((anio, mes))
        mes += 1
        if mes == 13:
            anio, mes = anio + 1, 1
    return salida


def _comprobar_valores_guardados(ruta: Path, ws_valores) -> None:
    """Un libro guardado sin recalcular tiene fórmulas sin valor: se leerían como 0 h."""
    wb_f = openpyxl.load_workbook(ruta, data_only=False, read_only=True)
    try:
        ws_f = wb_f[HOJA]
        for fila_f in ws_f.iter_rows():
            for cf in fila_f:
                if (isinstance(cf.value, str) and cf.value.startswith("=")
                        and ws_valores.cell(cf.row, cf.column).value is None):
                    raise ErrorEstructura(
                        f"{_ref(cf.row, cf.column)} tiene una fórmula sin valor guardado. "
                        "Abre y guarda el libro en Excel (o recalcúlalo) antes de cargarlo."
                    )
    finally:
        wb_f.close()


def _columnas_cabecera(ws, fila: int) -> dict:
    """Localiza las columnas por la etiqueta de la fila de cabecera de un bloque."""
    cols: dict = {"anios": {}, "meses": []}
    for c in range(1, ws.max_column + 1):
        v = ws.cell(fila, c).value
        t = _texto(v)
        if t in ("Titulación", "Personal", "Cargo", ETIQUETA_CABECERA, "TOTAL"):
            cols.setdefault(t, c)
        elif _es_numero(v) and 2000 < v < 2100 and not cols["meses"]:
            cols["anios"][int(v)] = c
        elif t and re.fullmatch(r"M\d+", t):
            cols["meses"].append((int(t[1:]), c))
    faltan = [k for k in ("Titulación", "Personal", "Cargo", ETIQUETA_CABECERA, "TOTAL") if k not in cols]
    if faltan:
        raise ErrorEstructura(f"La cabecera de la fila {fila} no tiene las columnas {faltan}")
    numeros = [n for n, _ in cols["meses"]]
    if numeros != list(range(1, NUM_MESES + 1)):
        raise ErrorEstructura(f"La cabecera de la fila {fila} no tiene M1…M{NUM_MESES} en orden: {numeros}")
    return cols


def cargar_imputacion(ruta: str | Path = RUTA_POR_DEFECTO) -> Imputacion:
    ruta = Path(ruta)
    if not ruta.exists():
        raise FileNotFoundError(f"No existe {ruta}. Cópialo con ./scripts/sync_data.sh")
    wb = openpyxl.load_workbook(ruta, data_only=True)
    if HOJA not in wb.sheetnames:
        raise ErrorEstructura(f"El libro no tiene la hoja «{HOJA}»: {wb.sheetnames}")
    ws = wb[HOJA]
    _comprobar_valores_guardados(ruta, ws)

    # Bloques: «Tn» en la columna A con «Actividad» en la misma fila.
    bloques: list[tuple[str, int]] = []
    for f in range(1, ws.max_row + 1):
        t = _texto(ws.cell(f, 1).value)
        if t and RE_BLOQUE.match(t):
            bloques.append((t, f))
    if not bloques:
        raise ErrorEstructura("No se encuentra ningún bloque T-nn en la columna A")
    nombres = [b for b, _ in bloques]
    if len(set(nombres)) != len(nombres):
        raise ErrorEstructura(f"Bloques repetidos: {nombres}")

    cols = _columnas_cabecera(ws, bloques[0][1])
    col_meses = [c for _, c in cols["meses"]]

    # Meses: la fila inmediatamente superior a la cabecera del primer bloque trae fechas.
    fila_fechas = bloques[0][1] - 1
    meses = []
    for c in col_meses:
        v = ws.cell(fila_fechas, c).value
        if not isinstance(v, (dt.datetime, dt.date)):
            raise ErrorEstructura(f"{_ref(fila_fechas, c)} debería ser una fecha de mes y es {v!r}")
        meses.append((v.year, v.month))
    if meses != _meses_esperados():
        raise ErrorEstructura(f"Los meses de la fila {fila_fechas} no son oct-2025…jun-2028: {meses[0]}…{meses[-1]}")
    anios_meses = sorted({a for a, _ in meses})
    if sorted(cols["anios"]) != anios_meses:
        raise ErrorEstructura(f"Columnas de año {sorted(cols['anios'])} distintas de los años de los meses {anios_meses}")

    c_act, c_tot = cols[ETIQUETA_CABECERA], cols["TOTAL"]
    personas: list[Persona] = []
    registros: list[RegistroHoras] = []
    avisos: list[Aviso] = []
    titulos_pt: dict[int, str] = {}
    titulos_tarea: dict[str, str] = {}

    def num(f: int, c: int, permitir_vacio: bool = True) -> float:
        v = ws.cell(f, c).value
        if v is None and permitir_vacio:
            return 0.0
        if not _es_numero(v):
            raise ErrorEstructura(f"{_ref(f, c)} debería ser un número y es {v!r}")
        return float(v)

    def avisar(bloque, tipo, f, c, esperado, encontrado):
        if abs(esperado - encontrado) > TOLERANCIA:
            avisos.append(Aviso(bloque, tipo, _ref(f, c), esperado, encontrado))

    for i, (bloque, f0) in enumerate(bloques):
        f1 = bloques[i + 1][1] - 1 if i + 1 < len(bloques) else ws.max_row
        if i > 0 and _columnas_cabecera(ws, f0) != cols:
            raise ErrorEstructura(f"La cabecera del bloque {bloque} (fila {f0}) no coincide con la del primero")

        fila_total: int | None = None
        filas_pt: dict[int, int] = {}
        filas_tarea: dict[int, list[tuple[str, int]]] = defaultdict(list)
        pt_actual: int | None = None
        for f in range(f0 + 1, f1 + 1):
            etiqueta = _texto(ws.cell(f, c_act).value)
            if etiqueta == ETIQUETA_PROGRAMADAS:
                continue  # fechas de cabecera para el bloque siguiente, no horas
            if etiqueta is None:
                con_numeros = [c for c in col_meses if _es_numero(ws.cell(f, c).value) and ws.cell(f, c).value]
                if con_numeros and ws.cell(f, c_tot).value != "TOTAL PROYECTO IMPUTADAS":
                    raise ErrorEstructura(f"{bloque}: fila {f} sin etiqueta en la columna F y con horas "
                                          f"(p. ej. {_ref(f, con_numeros[0])})")
                continue
            if etiqueta == ETIQUETA_TOTAL:
                if fila_total is not None or filas_pt:
                    raise ErrorEstructura(f"{bloque}: «{ETIQUETA_TOTAL}» repetido o fuera de lugar (fila {f})")
                fila_total = f
            elif m := RE_PT.match(etiqueta):
                pt_actual = int(m.group(1))
                if pt_actual in filas_pt or pt_actual not in TAREAS_POR_PT:
                    raise ErrorEstructura(f"{bloque}: PT{pt_actual} repetido o desconocido (fila {f})")
                filas_pt[pt_actual] = f
                titulos_pt.setdefault(pt_actual, m.group(2).strip())
            elif m := RE_TAREA.match(etiqueta):
                pt = int(m.group(1))
                tarea = f"{pt}.{int(m.group(2))}"
                if pt != pt_actual:
                    raise ErrorEstructura(f"{bloque}: la tarea {tarea} (fila {f}) no está bajo su PT{pt}")
                if any(t == tarea for t, _ in filas_tarea[pt]):
                    raise ErrorEstructura(f"{bloque}: tarea {tarea} repetida (fila {f})")
                filas_tarea[pt].append((tarea, f))
                titulos_tarea.setdefault(tarea, m.group(3).strip())
            else:
                raise ErrorEstructura(f"{bloque}: etiqueta desconocida en {_ref(f, c_act)}: {etiqueta[:40]!r}")

        if fila_total is None:
            raise ErrorEstructura(f"{bloque}: falta la fila «{ETIQUETA_TOTAL}»")
        if sorted(filas_pt) != sorted(TAREAS_POR_PT):
            raise ErrorEstructura(f"{bloque}: PT encontrados {sorted(filas_pt)}, esperados {sorted(TAREAS_POR_PT)}")
        for pt, n in TAREAS_POR_PT.items():
            esperadas = [f"{pt}.{k}" for k in range(1, n + 1)]
            if [t for t, _ in filas_tarea[pt]] != esperadas:
                raise ErrorEstructura(f"{bloque}: tareas de PT{pt} {[t for t, _ in filas_tarea[pt]]}, esperadas {esperadas}")

        # Persona: iniciales y cargo en la fila del PT1 (celdas combinadas: valor arriba).
        f_pt1 = filas_pt[1]
        iniciales = _texto(ws.cell(f_pt1, cols["Personal"]).value)
        persona = Persona(
            bloque=bloque,
            iniciales=iniciales,
            titulacion=_texto(ws.cell(f_pt1, cols["Titulación"]).value)
            or _texto(ws.cell(fila_total, cols["Titulación"]).value),
            cargo=_texto(ws.cell(f_pt1, cols["Cargo"]).value),
            fila_cabecera=f0,
        )
        personas.append(persona)

        # Registros: solo celdas de mes de las filas de tarea.
        horas_bloque = 0.0
        for pt in TAREAS_POR_PT:
            for tarea, f in filas_tarea[pt]:
                for (anio, mes), c in zip(meses, col_meses):
                    h = num(f, c)
                    if h < 0:
                        raise ErrorEstructura(f"{_ref(f, c)} tiene horas negativas: {h}")
                    if h:
                        horas_bloque += h
                        registros.append(RegistroHoras(
                            bloque=bloque, iniciales=iniciales, pt=pt, tarea=tarea,
                            anio=anio, mes=mes, horas=h, celda=_ref(f, c),
                            fila=f, columna=get_column_letter(c),
                        ))
        if horas_bloque and not iniciales:
            raise ErrorEstructura(f"{bloque}: tiene {horas_bloque} h y no tiene iniciales en {_ref(f_pt1, cols['Personal'])}")

        # Cuadres (avisos del origen): meses→año→total en cada fila; tareas→PT; PT→total.
        filas_cuadre = [fila_total, *filas_pt.values(), *(f for v in filas_tarea.values() for _, f in v)]
        for f in filas_cuadre:
            suma_anios = 0.0
            for anio, c_anio in cols["anios"].items():
                suma_meses = sum(num(f, c) for (a, _), c in zip(meses, col_meses) if a == anio)
                v_anio = num(f, c_anio)
                avisar(bloque, "meses→año", f, c_anio, suma_meses, v_anio)
                suma_anios += v_anio
            avisar(bloque, "años→total", f, c_tot, suma_anios, num(f, c_tot))
        columnas_cuadre = [*col_meses, *cols["anios"].values(), c_tot]
        for pt, f_pt in filas_pt.items():
            for c in columnas_cuadre:
                avisar(bloque, "tareas→PT", f_pt, c, sum(num(f, c) for _, f in filas_tarea[pt]), num(f_pt, c))
        for c in columnas_cuadre:
            avisar(bloque, "PT→total", fila_total, c, sum(num(f, c) for f in filas_pt.values()), num(fila_total, c))

    wb.close()
    return Imputacion(
        ruta=ruta, meses=meses, personas=personas, registros=registros,
        titulos_pt=titulos_pt, titulos_tarea=titulos_tarea, avisos=avisos,
    )


if __name__ == "__main__":  # resumen rápido para comprobar a mano
    imp = cargar_imputacion()
    print(f"{len(imp.personas)} bloques, {len(imp.registros)} celdas con horas, {imp.total_horas:g} h, "
          f"{len(imp.avisos)} avisos del origen")
    for (bloque, anio), h in sorted(agregar(imp.registros, lambda r: (r.bloque, r.anio)).items(),
                                    key=lambda kv: (int(kv[0][0][1:]), kv[0][1])):
        print(f"  {imp.persona(bloque).id:<10} {anio}: {h:g} h")
