# CLAUDE.md

Proyecto: validación de la justificación de gasto de personal (y, cuando llegue el diario, de gasto externo) del proyecto de I+D **MEXELIA** (CDTI). Usuarios finales: equipo de contabilidad. Responsable: Bernardo.

Los procedimientos de trabajo (totales de control, decisiones y preguntas, publicar y validar versiones, bitácora) están en el skill `justificacion-id`. Este archivo solo recoge las reglas y los datos de este proyecto. El proyecto sale de un traspaso desde el repositorio de BIOREVIVAL (ver `claude/NOTES-LOG.md`).

## Reglas de trabajo

- Idioma: documentación, comentarios y UI en **español**.
- **No versionar datos** de `data/raw/` ni `data/processed/`. Para obtenerlos: `./scripts/sync_data.sh`.
- Cada cálculo debe ser **trazable** hasta su registro de origen (celda de horas o nº de asiento). Es un requisito del CDTI.
- Las horas del Excel actual son una **estimación** («reparto calculado para cuadrar el presupuesto»). No se presenta nada como horas reales hasta que contabilidad lo confirme (P-01, D-004).
- **Anonimización:** la hoja «Control presupuestario», celda A20, traía un nombre sin anonimizar. Bernardo corrigió el origen el 23-dic-2026 (D-010), pero la regla sigue: ese texto no se copia a documentos, código ni artefactos, y el código no lee las notas de esa hoja (D-007). Las copias antiguas del origen siguen llevando el nombre: no deben circular.
- Las personas se identifican por su bloque (T1…T13) además de por sus iniciales (D-006). T4 es JG y T11 es JGO (P-07, 23-dic-2026).
- Reglas de contabilización en `docs/06-reglas-contabilidad.md`: aplicarlas y mantenerlas al día.
- Commit y push directamente en `main` salvo que Bernardo indique otra rama.

## Datos del proyecto

| Dato | Valor |
|---|---|
| Período del proyecto | oct-2025 a jun-2028 (33 meses, M1–M33) |
| Anualidad a justificar | por confirmar: 2025 (oct–dic) y 2026 tienen horas (P-02) |
| Paquetes de trabajo | PT1 a PT5; solo PT1, PT2 y PT3 tienen horas en 2025–2026 |
| Centro de coste | por confirmar (P-06) |
| Horas anuales de referencia | por confirmar (P-05) |
| Coste/hora provisional | 26,34 €/h, media presupuestada de la modificación (supuesto, P-04) |

## Lectura de los Excel

- `data/raw/imputacion_personal.xlsx` (copia de `anom-MEXELIA_Imputacion_Formato_Plantilla.xlsx`) → `openpyxl` con `data_only=True`. La única fuente de horas es la hoja «Imputación de personal» (D-003). Su estructura está en `docs/04-fuentes-de-datos.md`.
- Diario contable: todavía no disponible (P-06).

## Comandos

```bash
pip install -r requirements.txt
./scripts/sync_data.sh <carpeta-con-los-originales>
pytest
python -m src.publicar_version <v> "<notas>"
python -m validacion.validar --version <v> --informe
```
