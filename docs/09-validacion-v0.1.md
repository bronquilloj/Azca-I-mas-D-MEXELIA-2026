# 09 · Validación de la versión 0.1

Generado por `python -m validacion.validar --version 0.1 --informe` el 2026-12-22 13:46 (Madrid).
Artefactos: `artifacts/v0.1`. Origen releído: `imputacion_personal.xlsx` (hoja «Imputación de personal»).
El validador no importa nada de `src/`: relee el origen, reescribe las reglas de `docs/06` y ejecuta el JavaScript del HTML con Node.

**Resultado: 0 fallos, 0 avisos, 18 OK.**

| ID | Bloque | Comprobación | Resultado | Detalle |
|---|---|---|---|---|
| I-01 | Integridad | El origen cuadra consigo mismo (tareas → PT → TOTAL; meses → años) | OK | — |
| I-02 | Integridad | Totales de control iguales a docs/05 | OK | — |
| I-03 | Integridad | HTML: cada celda con horas de las anualidades está una vez, sin registros inventados | OK | 470 líneas; referencia 470 |
| I-04 | Integridad | Excel (hoja Horas): cada celda con horas está una vez, sin registros inventados | OK | 470 líneas; referencia 470 |
| I-05 | Integridad | Personas con horas: las mismas en origen, HTML y Excel, con sus datos de la hoja de imputación | OK | — |
| C-01 | Cálculos | Parámetros iguales a docs/06 en HTML y Excel | OK | — |
| C-02 | Cálculos | Coste de cada línea = REDONDEAR(horas × coste/hora; 2) en HTML y Excel | OK | — |
| C-03 | Cálculos | Resumen embebido en el HTML igual a la referencia (año, PT, total) | OK | — |
| C-04 | Cálculos | Excel: Resumen, Personas e importe por pregunta iguales a la referencia | OK | — |
| C-05 | Cálculos | Excel: todas las fórmulas con valor calculado y sin errores | OK | 1058 fórmulas con valor |
| C-06 | Cálculos | Excel: fórmulas de Horas enlazadas y rangos hasta la última fila de datos | OK | — |
| C-07 | Cálculos | HTML pintado (JavaScript ejecutado): tarjetas, cuadre y tablas iguales a la referencia | OK | — |
| T-01 | Trazabilidad | HTML: cada línea apunta a una celda del origen con esas horas, ese mes y esa tarea | OK | — |
| T-02 | Trazabilidad | Excel: cada línea apunta a una celda del origen con esas horas, ese mes y esa tarea | OK | — |
| O-01 | Requisitos | Aviso de ESTIMACIÓN visible en HTML (datos y pintado) y Excel (D-004, RP-05) | OK | — |
| O-02 | Requisitos | Supuestos por línea: cada línea depende de P-01, P-04 y P-05 (coste provisional) | OK | — |
| O-03 | Requisitos | Estados de las preguntas iguales a docs/08 (HTML y Excel) | OK | — |
| O-04 | Requisitos | Versión, hojas del Excel y gasto externo coherentes | OK | — |

## Conclusiones

Escritas el 22-dic-2026 a las 13:46.

**Qué es la v0.1.** Es la primera versión y no sustituye a ninguna.
- Solo cubre el coste de personal de 2025 y 2026, calculados por separado (D-009): 470 líneas, 2.595 h y 68.352,30 €. De ellos, 14.355,30 € son de 2025 y 53.997,00 € de 2026.
- Las cifras coinciden con los totales de control de `docs/05` que Bernardo dio por buenos, y con el importe solicitado por paquete de trabajo.
- No hay gasto externo porque falta el diario (P-06).

**Resultado.** 0 fallos y 0 avisos.
- El origen cuadra consigo mismo.
- Cada celda con horas del origen está una sola vez en el HTML y en el Excel, y apunta a su celda de origen.
- Los importes embebidos, los que pinta el HTML (ejecutando su JavaScript) y los del Excel recalculado (1.058 fórmulas, sin errores) son iguales a la referencia que calcula el validador por su cuenta.

**Qué sigue pendiente aunque la validación esté limpia.** No afecta a la corrección del artefacto, pero sí a su uso:
- **Es una estimación.** Las horas son un reparto hecho para cuadrar el presupuesto (P-01, D-004), y la versión lo dice de forma visible en el HTML y en el Excel. No se puede presentar como justificación.
- **Todo el importe depende de supuestos.** El coste/hora es la media presupuestada de 26,34 €/h, no un coste acreditado (P-04, P-05). Los 68.352,30 € dependen de P-01, P-04 y P-05.
- **El período sigue por confirmar** (P-02).
- **El redondeo por línea (D-008) sigue propuesto.** Con 26,34 €/h no cambia ninguna cifra.
- **Preguntas.** Los estados de P-01 a P-11 se leyeron de `docs/08` al publicar: todas «abiertas» y sin enviar. Si después cambian allí, la comprobación O-03 de esta versión dará un aviso, que no es un fallo de la versión.

**Datos que viajan.** De cada persona solo viajan el bloque, las iniciales, la titulación y el cargo, que vienen de la hoja «Imputación de personal».
- De «Control presupuestario» solo aparece el nombre de la hoja, en el tema de P-08; no su contenido.
- El validador no abre esa hoja (D-007), así que la comprobación sobre su celda A20 es indirecta: verifica que los datos de persona de los artefactos son exactamente los de la hoja de imputación.
- Sigue pendiente conseguir un origen sin ese nombre. Mientras tanto, el Excel de origen no debe circular.
