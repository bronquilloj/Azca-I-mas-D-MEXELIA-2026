# 04 · Fuentes de datos

## `imputacion_personal.xlsx`

Es la copia con nombre estable de `anom-MEXELIA_Imputacion_Formato_Plantilla.xlsx`. Se lee con `openpyxl` y `data_only=True`: el libro tiene 4.703 fórmulas en la primera hoja, todas con su valor guardado.

| Hoja | Tamaño | Uso |
|---|---|---|
| **Imputación de personal** | 446 × 51 | **Fuente de horas** (D-003) |
| Resumen | 19 × 44 | Totales por PT y mes; control |
| Control presupuestario | 66 × 12 | Presupuesto vigente y solicitado, notas y reparto estimado por persona; control. **A20 llevaba un nombre sin anonimizar; corregido en el origen del 23-dic-2026 (D-010). No se lee ni se copia (D-007)** |
| Coste persona y tarea | 341 × 11 | Tarifas por persona (todas a 26,34 €/h) y coste por tarea; estimación |
| Presupuesto por tarea | 321 × 10 | Horas × tarifa por persona y tarea; estimación |

### Hoja «Imputación de personal»

Usa la misma plantilla de cabecera que BIOREVIVAL (T-nn, GC, Titulación, Personal, Cargo, Actividad), pero con otra estructura de filas.

**Cabecera:**

- Fila 5: años (`L5` = 2025, `O5` = 2026…).
- Fila 6: primer día de cada mes, de `L6` (oct-2025) a `AR6` (jun-2028): 33 meses.
- Fila 7: `T1 | GC | Titulación | Personal | Cargo | Actividad | TOTAL | 2025 | 2026 | 2027 | 2028 | M1 … M33`.

**Columnas:**

| Columna | Contenido |
|---|---|
| A | Bloque (`T1`…`T13`), solo en la fila de cabecera del bloque |
| C | Titulación |
| D | Iniciales de la persona (en la fila del PT1). T4 es JG y T11 es JGO: en el origen anterior al 23-dic-2026 los dos eran JG (P-07) |
| E | Cargo |
| F | Etiqueta de la fila: `TOTAL MEXELIA`, `PTn · …`, `n.m · …` o `horas programadas` |
| G | Total de horas del proyecto |
| H–K | Horas por año, de 2025 a 2028 |
| L–AR | Horas por mes, de M1 a M33 |
| AT–AY | Solo junto al bloque T1: tabla resumen por PT del proyecto (control) |

**Bloques:** uno por persona, cada 34 filas. Empiezan en las filas 7, 41, 75, 109, 143, 177, 211, 245, 279, 313, 347, 381 y 415 (T1 a T13). Dentro de cada bloque (comprobado el 22-dic-2026 al recalcular los totales):

1. Una fila de cabecera propia: `Tn` en A, `Actividad` en F y los textos `M1`…`M33` en L–AR.
2. Una fila `TOTAL MEXELIA`, que es el subtotal de la persona.
3. Para cada PT, una fila `PTn · título` (subtotal) seguida de sus tareas `n.m · título`: 5 tareas en PT1, 4 en PT2, 7 en PT3, 3 en PT4 y 5 en PT5.
4. Dos filas finales que **no llevan horas**: `TOTAL PROYECTO IMPUTADAS` (etiqueta en la columna G, no en F; años en L, O…) y `horas programadas` (etiqueta en F; fechas del primer día de cada mes en L–AR). Repiten las filas 5 y 6 de cabecera para el bloque siguiente.

El bloque T13 está truncado: termina en la tarea 5.5 (fila 445), sin las dos filas finales. La hoja tiene 446 filas.

**Cómo leerla:** localiza las filas por la etiqueta de la columna F, no por desplazamientos fijos (ver `claude/LECCIONES-BIOREVIVAL.md`). En las columnas de meses hay texto (`M1`…) en la cabecera y fechas en `horas programadas`: la carga debe rechazar todo valor que no sea numérico en una fila de tarea, y no tratar esas filas como horas. Imputa solo las filas de tarea, mes a mes, conservando la celda de origen (`'Imputación de personal'!O10`). Las filas de PT y de TOTAL solo sirven para cuadrar.

**Implementado en `src/carga.py`** (`cargar_imputacion()`). Devuelve un registro por cada celda de tarea con horas (470 en el Excel actual), con su celda de origen, y los descuadres de subtotales como avisos del origen (0 en el Excel actual). La carga se detiene con `ErrorEstructura` en estos casos:

- falta una etiqueta, un PT o una tarea, o hay una que no se conoce;
- hay una tarea fuera de su PT;
- una celda de tarea tiene texto u horas negativas;
- una fila con horas no tiene etiqueta;
- un bloque con horas no tiene iniciales;
- los meses no son de oct-2025 a jun-2028;
- una fórmula no tiene valor guardado.

No abre «Control presupuestario».

**Cuadres comprobados el 22-dic-2026** (en el traspaso y, de nuevo, con un recálculo independiente en este repositorio): 0 discrepancias en las siguientes sumas:

- meses → años, en cada fila de TOTAL, PT y tarea;
- tareas → PT;
- PT → TOTAL.

## Diario contable

No disponible (P-06).
