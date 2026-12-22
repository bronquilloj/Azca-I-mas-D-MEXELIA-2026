"""Cálculo del coste de personal de MEXELIA a partir de la carga de horas.

Una línea de coste por cada registro de horas de ``src.carga``, con su celda de
origen (RP-03), y un resumen por persona, PT, tarea, mes y año. Los generadores
del prototipo y del Excel presentan lo que sale de aquí, sin recalcular.

Reglas que aplica (``docs/06-reglas-contabilidad.md``):

- RP-01: solo horas de filas de tarea (lo garantiza la carga).
- RP-02: coste/hora = coste anual ÷ horas anuales de convenio, por persona y año.
  Mientras no se conozcan (P-04, P-05), se usa ``COSTE_HORA_PROVISIONAL`` y cada
  línea lleva el supuesto marcado.
- RP-03 y RP-06: coste de cada línea = horas × coste/hora, redondeado a céntimos
  con la regla de Excel (mitad hacia arriba). Los totales suman líneas ya
  redondeadas (D-008).
- RP-05: las horas son una ESTIMACIÓN (P-01, D-004).

Las anualidades son un parámetro: mientras P-02 siga abierta se calculan 2025 y
2026, cada una por separado (D-009).
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from typing import Iterable, Mapping

from src.carga import Aviso, Imputacion

#: Media presupuestada de la modificación solicitada; no es un coste acreditado (D-005).
COSTE_HORA_PROVISIONAL = 26.34
#: Anualidades que se calculan mientras no se confirme el período (P-02, D-009).
ANUALIDADES_POR_DEFECTO = (2025, 2026)

AVISO_ESTIMACION = "ESTIMACIÓN: horas pendientes de contraste con partes reales"  # RP-05

SUPUESTO_HORAS = ("P-01", "Horas estimadas, sin contrastar con partes reales")
SUPUESTO_COSTE = ("P-04", f"Coste/hora provisional de {COSTE_HORA_PROVISIONAL:.2f} €/h (media presupuestada)".replace(".", ",", 1))
SUPUESTO_CONVENIO = ("P-05", "Horas anuales de convenio sin confirmar")


@dataclass(frozen=True)
class AvisoLinea:
    nivel: str      # «supuesto» (depende de una pregunta abierta) o «incidencia» (falta un requisito)
    pregunta: str   # «P-04»
    texto: str


@dataclass(frozen=True)
class CosteAcreditado:
    """Coste anual imputable y horas de convenio de una persona y año (RP-02)."""
    coste_anual: float
    horas_convenio: float

    @property
    def coste_hora(self) -> float:
        return self.coste_anual / self.horas_convenio


@dataclass(frozen=True)
class LineaPersonal:
    bloque: str
    persona: str        # «T4 · JG» (RP-04)
    pt: int
    tarea: str
    anio: int
    mes: int
    horas: float
    coste_hora: float
    coste: float
    celda: str
    avisos: tuple[AvisoLinea, ...]

    @property
    def coste_provisional(self) -> bool:
        return any(a.pregunta == SUPUESTO_COSTE[0] for a in self.avisos)


@dataclass
class Resultado:
    anualidades: tuple[int, ...]
    lineas: list[LineaPersonal]
    horas_fuera_de_anualidades: dict[int, float]
    personas_sin_horas: list[str]
    avisos_origen: list[Aviso]
    estimacion: bool = True
    aviso_estimacion: str = AVISO_ESTIMACION
    resumen: dict = field(default_factory=dict)

    @property
    def total_horas(self) -> float:
        return sum(l.horas for l in self.lineas)

    @property
    def total_coste(self) -> float:
        return _sumar(l.coste for l in self.lineas)


def redondear(valor: Decimal | float) -> float:
    """Redondeo a céntimos, mitad hacia arriba, como ROUND de Excel (RP-06)."""
    return float(Decimal(str(valor)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def coste_linea(horas: float, coste_hora: float) -> float:
    return redondear(Decimal(str(horas)) * Decimal(repr(coste_hora)))


def _sumar(importes: Iterable[float]) -> float:
    return float(sum((Decimal(str(i)) for i in importes), Decimal("0")))


def calcular(
    imp: Imputacion,
    anualidades: Iterable[int] = ANUALIDADES_POR_DEFECTO,
    costes: Mapping[tuple[str, int], CosteAcreditado] | None = None,
) -> Resultado:
    """Coste de personal de las anualidades indicadas.

    ``costes``: coste acreditado por (bloque, año). Las personas y años que no
    estén usan ``COSTE_HORA_PROVISIONAL``, marcado como supuesto.
    """
    anualidades = tuple(sorted(set(anualidades)))
    if not anualidades:
        raise ValueError("Indica al menos una anualidad")
    fuera_periodo = [a for a in anualidades if a not in {a for a, _ in imp.meses}]
    if fuera_periodo:
        raise ValueError(f"Anualidades fuera del período del proyecto: {fuera_periodo}")
    costes = dict(costes or {})
    bloques = {p.bloque: p for p in imp.personas}
    for (bloque, anio), c in costes.items():
        if bloque not in bloques:
            raise ValueError(f"Coste para un bloque que no existe: {bloque}")
        if c.coste_anual <= 0 or c.horas_convenio <= 0:
            raise ValueError(f"Coste o horas de convenio no positivos para {bloque} {anio}")

    lineas: list[LineaPersonal] = []
    fuera: dict[int, float] = defaultdict(float)
    for r in imp.registros:
        if r.anio not in anualidades:
            fuera[r.anio] += r.horas
            continue
        avisos = [AvisoLinea("supuesto", *SUPUESTO_HORAS)]
        acreditado = costes.get((r.bloque, r.anio))
        if acreditado:
            coste_hora = acreditado.coste_hora
        else:
            coste_hora = COSTE_HORA_PROVISIONAL
            avisos += [AvisoLinea("supuesto", *SUPUESTO_COSTE), AvisoLinea("supuesto", *SUPUESTO_CONVENIO)]
        lineas.append(LineaPersonal(
            bloque=r.bloque, persona=bloques[r.bloque].id, pt=r.pt, tarea=r.tarea,
            anio=r.anio, mes=r.mes, horas=r.horas, coste_hora=coste_hora,
            coste=coste_linea(r.horas, coste_hora), celda=r.celda, avisos=tuple(avisos),
        ))

    con_horas = {l.bloque for l in lineas}
    resultado = Resultado(
        anualidades=anualidades,
        lineas=lineas,
        horas_fuera_de_anualidades=dict(fuera),
        personas_sin_horas=[p.id for p in imp.personas if p.bloque not in con_horas],
        avisos_origen=list(imp.avisos),
    )
    resultado.resumen = resumir(resultado.lineas)
    return resultado


def _agrupar(lineas: list[LineaPersonal], clave) -> dict:
    horas: dict = defaultdict(float)
    coste: dict = defaultdict(lambda: Decimal("0"))
    for l in lineas:
        k = clave(l)
        horas[k] += l.horas
        coste[k] += Decimal(str(l.coste))
    return {k: {"horas": horas[k], "coste": float(coste[k])} for k in horas}


def resumir(lineas: list[LineaPersonal]) -> dict:
    """Totales por año, persona, PT, tarea y mes, y el importe que depende de cada pregunta."""
    depende: dict = defaultdict(list)
    for l in lineas:
        for a in {a.pregunta for a in l.avisos}:
            depende[a].append(l)
    return {
        "por_anio": _agrupar(lineas, lambda l: l.anio),
        "por_persona_anio": _agrupar(lineas, lambda l: (l.persona, l.anio)),
        "por_pt_anio": _agrupar(lineas, lambda l: (l.pt, l.anio)),
        "por_tarea_anio": _agrupar(lineas, lambda l: (l.tarea, l.anio)),
        "por_mes": _agrupar(lineas, lambda l: (l.anio, l.mes)),
        "por_pregunta": {p: {"horas": sum(l.horas for l in ls), "coste": _sumar(l.coste for l in ls),
                             "lineas": len(ls)} for p, ls in sorted(depende.items())},
        "total": {"horas": sum(l.horas for l in lineas), "coste": _sumar(l.coste for l in lineas)},
    }


if __name__ == "__main__":  # resumen rápido para comprobar a mano
    from src.carga import cargar_imputacion

    res = calcular(cargar_imputacion())
    print(res.aviso_estimacion)
    print(f"Anualidades {res.anualidades}: {len(res.lineas)} líneas, {res.total_horas:g} h, {res.total_coste:,.2f} €")
    for anio, v in res.resumen["por_anio"].items():
        print(f"  {anio}: {v['horas']:g} h, {v['coste']:,.2f} €")
    for p, v in res.resumen["por_pregunta"].items():
        print(f"  Depende de {p}: {v['coste']:,.2f} € ({v['lineas']} líneas)")
    print(f"  Fuera de las anualidades: {res.horas_fuera_de_anualidades or 'nada'}")
    print(f"  Sin horas: {', '.join(res.personas_sin_horas)}")
