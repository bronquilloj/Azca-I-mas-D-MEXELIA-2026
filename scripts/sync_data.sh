#!/usr/bin/env bash
# Copia los archivos fuente (anonimizados) desde la carpeta compartida del
# proyecto a data/raw/ con nombres estables. data/raw/ no se versiona (D-001).
#
# Uso: ./scripts/sync_data.sh <carpeta-con-los-originales>
set -euo pipefail
SRC="${1:?Indica la carpeta con los archivos originales}"
DST="$(cd "$(dirname "$0")/.." && pwd)/data/raw"
mkdir -p "$DST"
cp "$SRC/anom-MEXELIA_Imputacion_Formato_Plantilla.xlsx" "$DST/imputacion_personal.xlsx"
# Cuando llegue el extracto del diario del centro de coste (P-06):
# cp "$SRC/<extracto del diario>" "$DST/diario.xlsx"
ls -l "$DST"
