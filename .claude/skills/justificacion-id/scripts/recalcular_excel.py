"""Recalcula un Excel con fórmulas y comprueba que todas tienen valor.

openpyxl escribe las fórmulas pero no sus resultados: hasta que una hoja de
cálculo abre el libro, las celdas no tienen valor, y quien lo lea con
``data_only=True`` (o un validador) verá celdas vacías. Este script:

1. Recalcula y guarda el libro con Microsoft Excel (Windows, vía PowerShell y
   COM) o, si no hay Excel, con LibreOffice en modo headless.
2. Comprueba con openpyxl que cada fórmula tiene valor calculado y que ninguno
   es un error (#REF!, #VALUE!…).

Uso:
    python recalcular_excel.py artifacts/v0.3/libro.xlsx
    python recalcular_excel.py libro.xlsx --solo-comprobar
    python recalcular_excel.py libro.xlsx --motor libreoffice

Sale con código 1 si queda alguna fórmula sin valor o con error.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PS_EXCEL = r"""
$ErrorActionPreference = 'Stop'
$x = New-Object -ComObject Excel.Application
$x.Visible = $false; $x.DisplayAlerts = $false
try { $wb = $x.Workbooks.Open('{ruta}'); $x.CalculateFull(); $wb.Save(); $wb.Close($false) }
finally { $x.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($x) }
"""


def hay_excel() -> bool:
    if sys.platform != "win32" or not shutil.which("powershell"):
        return False
    r = subprocess.run(["powershell", "-NoProfile", "-Command",
                        "try { $x = New-Object -ComObject Excel.Application; $x.Quit(); 'si' } catch { 'no' }"],
                       capture_output=True, text=True, timeout=120)
    return r.stdout.strip() == "si"


def soffice() -> str | None:
    for nombre in ("soffice", "libreoffice"):
        if shutil.which(nombre):
            return shutil.which(nombre)
    for p in (r"C:\Program Files\LibreOffice\program\soffice.exe",
              "/Applications/LibreOffice.app/Contents/MacOS/soffice"):
        if Path(p).exists():
            return p
    return None


def con_excel(ruta: Path) -> None:
    script = PS_EXCEL.replace("{ruta}", str(ruta.resolve()).replace("'", "''"))
    r = subprocess.run(["powershell", "-NoProfile", "-Command", script],
                       capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        raise RuntimeError(f"Excel no pudo recalcular el libro: {r.stderr.strip()}")


def con_libreoffice(ruta: Path, exe: str) -> None:
    # Convertir xlsx → xlsx obliga a LibreOffice a cargar, calcular y volver a escribir
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run([exe, "--headless", "--calc", "--convert-to", "xlsx", "--outdir", tmp, str(ruta)],
                           capture_output=True, text=True, timeout=600)
        salida = Path(tmp) / ruta.name
        if r.returncode != 0 or not salida.exists():
            raise RuntimeError(f"LibreOffice no pudo recalcular el libro: {r.stderr.strip() or r.stdout.strip()}")
        shutil.copyfile(salida, ruta)


def comprobar(ruta: Path) -> tuple[int, list[str]]:
    import openpyxl
    wf = openpyxl.load_workbook(ruta)
    wv = openpyxl.load_workbook(ruta, data_only=True)
    n, problemas = 0, []
    for hoja in wf.worksheets:
        for fila in hoja.iter_rows():
            for c in fila:
                if isinstance(c.value, str) and c.value.startswith("="):
                    n += 1
                    val = wv[hoja.title][c.coordinate].value
                    if val is None:
                        problemas.append(f"{hoja.title}!{c.coordinate}: sin valor calculado")
                    elif isinstance(val, str) and val.startswith("#"):
                        problemas.append(f"{hoja.title}!{c.coordinate}: error {val}")
    return n, problemas


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("libro", type=Path)
    p.add_argument("--motor", choices=["auto", "excel", "libreoffice"], default="auto")
    p.add_argument("--solo-comprobar", action="store_true", help="no recalcula; solo informa")
    a = p.parse_args()
    if not a.libro.exists():
        print(f"No existe {a.libro}")
        return 2
    if not a.solo_comprobar:
        motor = a.motor
        if motor == "auto":
            motor = "excel" if hay_excel() else ("libreoffice" if soffice() else None)
        if motor is None:
            print("No hay Excel ni LibreOffice: recalcula el libro a mano (abrir, recalcular, guardar).")
            return 2
        if motor == "excel":
            con_excel(a.libro)
        else:
            exe = soffice()
            if not exe:
                print("No se encuentra LibreOffice (soffice).")
                return 2
            con_libreoffice(a.libro, exe)
        print(f"Recalculado con {motor}: {a.libro}")
    n, problemas = comprobar(a.libro)
    print(f"{n} fórmulas; {len(problemas)} sin valor o con error")
    for x in problemas[:20]:
        print(f"  - {x}")
    if len(problemas) > 20:
        print(f"  … y {len(problemas) - 20} más")
    return 1 if problemas else 0


if __name__ == "__main__":
    raise SystemExit(main())
