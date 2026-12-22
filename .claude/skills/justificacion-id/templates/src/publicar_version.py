"""Registra una versión de los artefactos en ``artifacts/``.

Genera el prototipo HTML y el Excel de revisión con la etiqueta de versión en
``artifacts/v<versión>/`` y añade una fila al registro ``artifacts/README.md``
con fecha (Madrid), commit, totales y notas. Una versión registrada no se
sobrescribe: si la carpeta existe, se para.

Uso:
    python -m src.publicar_version 0.1 "Primera versión"

Contrato con el resto de ``src/`` (adáptalo si tus módulos se llaman distinto):
    src.carga.RAIZ, src.carga.ANUALIDAD
    src.generar_html.generar(salida: Path, version: str) -> Path
    src.exportar_excel.exportar(salida: Path, version: str) -> Path
    src.calculos.totales() -> dict con "personal", "gasto_externo" y "total" (€)

Después de publicar: recalcular el Excel (scripts/recalcular_excel.py del
skill justificacion-id) y validar la versión.
"""
from __future__ import annotations

import argparse
import subprocess
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from src.calculos import totales
from src.carga import ANUALIDAD, RAIZ
from src.exportar_excel import exportar
from src.generar_html import generar

PROYECTO = "{{proyecto en minúsculas, p. ej. aquafix}}"
ARTIFACTS = RAIZ / "artifacts"
REGISTRO = ARTIFACTS / "README.md"
CABECERA_REGISTRO = """# Artefactos generados

Registro de las versiones del prototipo HTML y del Excel de revisión. Cada versión está en su carpeta `v<versión>/` y no se modifica una vez registrada: los cambios van en una versión nueva.

Para registrar una versión: `python -m src.publicar_version <versión> "<notas>"`. Después: recalcular el Excel y validar.

| Versión | Fecha (Madrid) | Commit | Personal (€) | Gasto externo (€) | Total (€) | Archivos | Notas |
|---|---|---|---:|---:|---:|---|---|
"""


def eur(v: float) -> str:
    """1234.5 -> '1.234,50'"""
    return f"{v:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")


def commit_actual() -> str:
    r = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RAIZ, capture_output=True, text=True)
    return r.stdout.strip() or "—"


def publicar(version: str, notas: str) -> Path:
    carpeta = ARTIFACTS / f"v{version}"
    if carpeta.exists():
        raise SystemExit(f"La versión {version} ya existe en {carpeta}: usa una versión nueva.")
    carpeta.mkdir(parents=True)
    html = generar(carpeta / f"{PROYECTO}-validacion-{ANUALIDAD}-v{version}.html", version)
    xlsx = exportar(carpeta / f"{PROYECTO}-justificacion-{ANUALIDAD}-v{version}.xlsx", version)

    t = totales()
    fecha = datetime.now(ZoneInfo("Europe/Madrid")).strftime("%Y-%m-%d %H:%M")
    archivos = f"[HTML](v{version}/{html.name}) · [Excel](v{version}/{xlsx.name})"
    fila = (f"| {version} | {fecha} | `{commit_actual()}` | {eur(t['personal'])} | "
            f"{eur(t['gasto_externo'])} | {eur(t['total'])} | {archivos} | {notas} |\n")
    if not REGISTRO.exists():
        REGISTRO.write_text(CABECERA_REGISTRO, encoding="utf-8")
    with open(REGISTRO, "a", encoding="utf-8") as f:
        f.write(fila)
    return carpeta


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("version", help="p. ej. 0.1")
    p.add_argument("notas", help="qué cambia respecto a la versión anterior")
    a = p.parse_args()
    print(f"Versión registrada en {publicar(a.version, a.notas)}")


if __name__ == "__main__":
    main()
