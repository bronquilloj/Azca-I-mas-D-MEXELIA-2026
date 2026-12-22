# CLAUDE.md

Proyecto: {{descripción breve: prototipo de validación de la justificación de gasto {{anualidad}} del proyecto de I+D {{nombre}} ({{programa}})}}. Usuarios finales: {{equipo de contabilidad}}. Responsable: {{nombre del responsable}}.

Los procedimientos de trabajo (totales de control, decisiones y preguntas, publicar y validar versiones, bitácora) están en el skill `justificacion-id`. Este archivo solo recoge las reglas y los datos de este proyecto.

## Reglas de trabajo

- Idioma: documentación, comentarios y UI en **español**.
- **No versionar datos** de `data/raw/` ni `data/processed/`. Para obtenerlos: `./scripts/sync_data.sh`.
- Cada cálculo debe ser **trazable** hasta su registro de origen (celda de horas o nº de asiento). Es un requisito {{CDTI}}.
- Reglas de contabilización en `docs/06-reglas-contabilidad.md`: aplicarlas y mantenerlas al día.
- Commit en `{{main}}` salvo que el responsable indique otra rama.

## Datos del proyecto

| Dato | Valor |
|---|---|
| Anualidad | {{2026}} |
| Centro de coste | {{Dep 310 / Sub 352}} |
| Horas anuales de referencia | {{1.720}} |
| Coste anual de referencia | {{34.400 €}} (hasta tener el real, P-nn) |

## Lectura de los Excel

- `{{imputacion_personal.xlsx}}` → `openpyxl` / `pandas.read_excel(engine="openpyxl")`.
- `{{diario.xls}}` (formato BIFF antiguo) → `pandas.read_excel(engine="xlrd")`.

## Comandos

```bash
pip install -r requirements.txt
./scripts/sync_data.sh
pytest
python -m src.publicar_version <v> "<notas>"
python -m validacion.validar --version <v> --informe
```
