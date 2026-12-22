"""Registra una versión de los artefactos en ``artifacts/``.

Genera el prototipo HTML y el Excel de revisión con la etiqueta de versión en
``artifacts/v<versión>/`` y añade una fila al registro ``artifacts/README.md``
con fecha (Madrid), commit, totales y notas. Una versión registrada no se
sobrescribe: si la carpeta existe, se para.

Uso:
    python -m src.publicar_version 0.1 "Primera versión"

Haz commit del código antes de publicar, para que la fila apunte al commit que
generó la versión. Después de publicar: recalcular el Excel
(``scripts/recalcular_excel.py`` del skill justificacion-id) y validar.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

from src.datos import PROYECTO, RAIZ, construir_datos, totales
from src.exportar_excel import exportar
from src.generar_html import generar

ARTIFACTS = RAIZ / "artifacts"
CABECERA_REGISTRO = """# Artefactos generados

Registro de las versiones del prototipo HTML y del Excel de revisión. Cada versión está en su carpeta `v<versión>/` y no se modifica una vez registrada: los cambios van en una versión nueva.

Para registrar una versión: `python -m src.publicar_version <versión> "<notas>"`. Después: recalcular el Excel y validar.

| Versión | Fecha (Madrid) | Commit | Personal (€) | Gasto externo (€) | Total (€) | Archivos | Notas |
|---|---|---|---:|---:|---:|---|---|
"""


def eur(v: float) -> str:
    """1234.5 -> '1.234,50'"""
    return f"{v:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")


def nombres(version: str, anualidad: str) -> tuple[str, str]:
    return (f"{PROYECTO}-validacion-{anualidad}-v{version}.html",
            f"{PROYECTO}-justificacion-{anualidad}-v{version}.xlsx")


def publicar(version: str, notas: str, artifacts: Path = ARTIFACTS, datos: dict | None = None) -> Path:
    if not re.fullmatch(r"\d+\.\d+(\.\d+)?", version):
        raise SystemExit(f"Versión no válida: {version!r} (p. ej. 0.1)")
    if "|" in notas or "\n" in notas:
        raise SystemExit("Las notas no pueden llevar «|» ni saltos de línea (rompen la tabla del registro).")
    carpeta = artifacts / f"v{version}"
    if carpeta.exists():
        raise SystemExit(f"La versión {version} ya existe en {carpeta}: usa una versión nueva.")
    datos = datos or construir_datos(version)
    carpeta.mkdir(parents=True)
    n_html, n_xlsx = nombres(version, datos["etiqueta_anualidad"])
    html = generar(carpeta / n_html, datos)
    xlsx = exportar(carpeta / n_xlsx, datos)

    t = totales(datos)
    archivos = f"[HTML](v{version}/{html.name}) · [Excel](v{version}/{xlsx.name})"
    fila = (f"| {version} | {datos['generado']} | `{datos['commit']}` | {eur(t['personal'])} | "
            f"{eur(t['gasto_externo'])} | {eur(t['total'])} | {archivos} | {notas} |\n")
    registro = artifacts / "README.md"
    if not registro.exists():
        registro.write_text(CABECERA_REGISTRO, encoding="utf-8")
    with open(registro, "a", encoding="utf-8") as f:
        f.write(fila)
    return carpeta


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("version", help="p. ej. 0.1")
    p.add_argument("notas", help="qué cambia respecto a la versión anterior")
    a = p.parse_args()
    print(f"Versión registrada en {publicar(a.version, a.notas)}")
    print("Siguiente: recalcular el Excel y validar la versión.")


if __name__ == "__main__":
    main()
