"""Fecha y hora actuales en Europe/Madrid, para la bitácora y los registros.

No se fía del reloj de la shell: en Git Bash (Windows) ``TZ=Europe/Madrid date``
puede dar una hora equivocada. Python con ``zoneinfo`` sí la da bien.

Uso:
    python hora_madrid.py            # 2026-12-22 10:15   (formato de la bitácora)
    python hora_madrid.py --fecha    # 2026-12-22
    python hora_madrid.py --larga    # 22-dic-2026        (formato de los textos)
"""
from __future__ import annotations

import argparse
from datetime import datetime
from zoneinfo import ZoneInfo

MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def ahora() -> datetime:
    return datetime.now(ZoneInfo("Europe/Madrid"))


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = p.add_mutually_exclusive_group()
    g.add_argument("--fecha", action="store_true", help="solo la fecha ISO")
    g.add_argument("--larga", action="store_true", help="fecha como 22-dic-2026")
    a = p.parse_args()
    t = ahora()
    if a.fecha:
        print(t.strftime("%Y-%m-%d"))
    elif a.larga:
        print(f"{t.day}-{MESES[t.month - 1]}-{t.year}")
    else:
        print(t.strftime("%Y-%m-%d %H:%M"))


if __name__ == "__main__":
    main()
