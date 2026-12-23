"""Comprueba la forma de claude/WHATS-NOW.md (skill whats-now).

Uso: python comprobar_whats_now.py [ruta] [--max-lineas N]

Errores (salida 1): falta el título, la línea «Situación a …», o las acciones
o «Nada pendiente»; quedan marcadores {{…}}; un enlace Markdown local está roto;
la nota pasa de N líneas.
Avisos (no bloquean): rutas entre comillas invertidas que no existen.
Solo usa la biblioteca estándar.
"""
import argparse
import re
import sys
from pathlib import Path


def comprobar(ruta: Path, max_lineas: int):
    errores, avisos = [], []
    if not ruta.is_file():
        return [f"No existe {ruta}"], avisos
    texto = re.sub(r"<!--.*?-->", "", ruta.read_text(encoding="utf-8"), flags=re.S)
    lineas = [l for l in texto.strip().splitlines()]

    if not lineas or not lineas[0].startswith("# "):
        errores.append("La primera línea debe ser el título («# Qué está pendiente de …»)")
    if not any(l.startswith("Situación a ") and re.search(r"\d{1,2}:\d{2}", l) for l in lineas):
        errores.append("Falta la línea «Situación a <fecha>, <HH:MM>.»")
    acciones = re.search(r"^## Acciones pendientes\s*\n+\s*1\. ", texto, flags=re.M)
    nada = "Nada pendiente por tu parte" in texto
    if not (acciones or nada):
        errores.append("Faltan «## Acciones pendientes» con una lista numerada o «Nada pendiente por tu parte»")
    if acciones and nada:
        errores.append("Tiene a la vez acciones pendientes y «Nada pendiente por tu parte»")
    for m in re.findall(r"\{\{[^}]*\}\}", texto):
        errores.append(f"Marcador sin rellenar: {m}")
    if len(lineas) > max_lineas:
        errores.append(f"Tiene {len(lineas)} líneas; el máximo es {max_lineas}. Enlaza el detalle en vez de copiarlo")

    for destino in re.findall(r"\]\(([^)\s]+)\)", texto):
        if re.match(r"[a-z]+:", destino) or destino.startswith("#"):
            continue
        if not (ruta.parent / destino.split("#")[0]).exists():
            errores.append(f"Enlace roto: {destino}")

    raiz = _raiz(ruta)
    for codigo in re.findall(r"`([^`\s]+)`", texto):
        if "/" in codigo and not re.match(r"[a-z]+:", codigo):
            if not ((raiz / codigo).exists() or (ruta.parent / codigo).exists()):
                avisos.append(f"Ruta citada que no existe: {codigo}")
    return errores, avisos


def _raiz(ruta: Path) -> Path:
    for d in [ruta.resolve().parent, *ruta.resolve().parents]:
        if (d / ".git").exists():
            return d
    return ruta.resolve().parent


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("ruta", nargs="?", default="claude/WHATS-NOW.md")
    ap.add_argument("--max-lineas", type=int, default=30)
    a = ap.parse_args()
    errores, avisos = comprobar(Path(a.ruta), a.max_lineas)
    for e in errores:
        print(f"[ERROR] {e}")
    for w in avisos:
        print(f"[AVISO] {w}")
    print(f"{a.ruta}: {len(errores)} errores, {len(avisos)} avisos")
    sys.exit(1 if errores else 0)


if __name__ == "__main__":
    main()
