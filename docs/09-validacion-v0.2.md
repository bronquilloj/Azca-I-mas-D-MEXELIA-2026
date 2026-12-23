# 09 · Validación de la versión 0.2

Generado por `python -m validacion.validar --version 0.2 --informe` el 2026-12-23 11:24 (Madrid).
Artefactos: `artifacts/v0.2`. Origen releído: `imputacion_personal.xlsx` (hoja «Imputación de personal»).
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

Escritas el 23-dic-2026 a las 11:24.

**Qué cambia respecto a la v0.1.** La v0.2 sustituye a la v0.1 para cualquier envío (D-011, propuesta). Ninguna cifra cambia: 470 líneas, 2.595 h y 68.352,30 €, de los que 14.355,30 € son de 2025 y 53.997,00 € de 2026; sin gasto externo. Los cambios son:
- **Origen corregido por Bernardo** (D-010): el T11 pasa a «T11 · JGO» (respuesta a P-07) y la celda A20 de «Control presupuestario» queda anonimizada. La hoja de imputación solo cambia en una celda de iniciales, sin horas. Ninguna de las dos versiones llevaba el texto de A20.
- **Redondeo por línea aceptado** (D-008): el Excel ya no lo marca como «propuesta». Las cifras no cambian.
- **Preguntas con su estado del 23-dic-2026:**
  - P-01, P-06 y P-09 aplazadas;
  - P-07 cerrada;
  - nueva P-12.

**Resultado.** 0 fallos y 0 avisos.

**La v0.1 frente al origen actual.** Da 0 fallos y 2 avisos:
- I-05: la lista de personas sin horas lleva las iniciales antiguas del T11;
- O-03: los estados de las preguntas son anteriores.

No afectan a ningún importe, pero son la razón de que se envíe la v0.2. La comprobación de las personas sin horas se añadió al validador en esta sesión, con su fallo sembrado.

**Sigue pendiente**, aunque la validación esté limpia:
- **Es una estimación.** Las horas son un reparto hecho para cuadrar el presupuesto, y el aviso sigue visible. P-01 queda aplazada porque el proyecto está en revisión interna.
- **El coste es provisional:** 26,34 €/h (P-04, P-05).
- **El período sigue por confirmar** (P-02).
- **No hay gasto externo:** la pregunta sobre el diario (P-06) está aplazada.
