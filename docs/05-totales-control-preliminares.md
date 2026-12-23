# 05 · Totales de control preliminares

Calculados el 22-dic-2026 durante el traspaso, leyendo la hoja «Imputación de personal» de `anom-MEXELIA_Imputacion_Formato_Plantilla.xlsx` con `openpyxl` (`data_only=True`). Todavía no hay código en `src/`.

> **Recálculo independiente (22-dic-2026, 13:17):** se han vuelto a calcular todas las cifras de este documento desde el Excel, con un script nuevo que suma las filas de tarea mes a mes y que no se ha versionado. **Coinciden todas**, sin ninguna diferencia: personas, PT, tareas, meses, coste a 26,34 €/h, los cuadres internos, Resumen y la tabla AT–AY de la hoja de imputación. También se confirma el aviso P-08. Se ha corregido la descripción de la estructura de bloques en `docs/04`, pero no cambia ninguna cifra.
> **Estado:** **dados por buenos por Bernardo el 22-dic-2026.** `tests/test_carga_totales_control.py` comprueba que `src/carga.py` los reproduce. Si cambia el Excel de origen, hay que volver a comprobarlos.
> **Las horas son estimadas** (P-01). El coste usa 26,34 €/h, la media presupuestada (supuesto, P-04).
> Cuando se confirme la anualidad (P-02), este documento pasa a llamarse `05-totales-control-<anualidad>.md`.

## Horas por persona y anualidad

| Bloque | Persona | 2025 h | 2026 h | Total h | PT1 2026 | PT2 2026 | PT3 2026 | Coste 2025 € | Coste 2026 € |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| T1 | EC | 55 | 200 | 255 | 85 | 60 | 55 | 1.448,70 | 5.268,00 |
| T2 | MB | 50 | 205 | 255 | 90 | 60 | 55 | 1.317,00 | 5.399,70 |
| T3 | JO | 50 | 215 | 265 | 90 | 65 | 60 | 1.317,00 | 5.663,10 |
| T4 | JG | 55 | 205 | 260 | 85 | 65 | 55 | 1.448,70 | 5.399,70 |
| T5 | GV | 55 | 200 | 255 | 85 | 60 | 55 | 1.448,70 | 5.268,00 |
| T6 | LAC | 55 | 210 | 265 | 85 | 65 | 60 | 1.448,70 | 5.531,40 |
| T7 | PG | 55 | 200 | 255 | 85 | 60 | 55 | 1.448,70 | 5.268,00 |
| T8 | JM | 55 | 210 | 265 | 85 | 65 | 60 | 1.448,70 | 5.531,40 |
| T9 | DSH | 55 | 205 | 260 | 85 | 65 | 55 | 1.448,70 | 5.399,70 |
| T10 | KA | 60 | 200 | 260 | 85 | 60 | 55 | 1.580,40 | 5.268,00 |
| T11 | JGO | 0 | 0 | 0 | 0 | 0 | 0 | 0,00 | 0,00 |
| **Total** | | **545** | **2.050** | **2.595** | **860** | **625** | **565** | **14.355,30** | **53.997,00** |

- Total 2025–2026: 2.595 h y **68.352,30 €**.
- T12 y T13 están vacíos.
- T4 es JG y T11 es JGO (P-07). Con el origen corregido del 23-dic-2026 solo cambian estas iniciales: los totales de este documento siguen siendo válidos y los tests los reproducen (D-010).
- En 2025 las horas son de PT1 (290 h) y PT2 (255 h); PT3 empieza en 2026.

## Horas por paquete de trabajo

| PT | 2025 | 2026 | Total |
|---|---:|---:|---:|
| PT1 | 290 | 860 | 1.150 |
| PT2 | 255 | 625 | 880 |
| PT3 | 0 | 565 | 565 |
| PT4 | 0 | 0 | 0 |
| PT5 | 0 | 0 | 0 |
| **Total** | **545** | **2.050** | **2.595** |

Coincide con la hoja Resumen y con las columnas «Horas solicitadas» de «Control presupuestario».

## Horas de 2026 por tarea

| Tarea | h | Tarea | h | Tarea | h |
|---|---:|---|---:|---|---:|
| 1.1 | 410 | 2.1 | 50 | 3.1 | 50 |
| 1.2 | 210 | 2.2 | 530 | 3.2 | 250 |
| 1.3 | 80 | 2.3 | 45 | 3.3 | 265 |
| 1.4 | 80 | 2.4 | 0 | 3.4–3.7 | 0 |
| 1.5 | 80 | | | | |

PT4 (4.1–4.3) y PT5 (5.1–5.5) están a 0.

## Horas por mes (todas las personas)

| Mes | h | Mes | h | Mes | h |
|---|---:|---|---:|---|---:|
| oct-2025 | 200 | abr-2026 | 150 | oct-2026 | 255 |
| nov-2025 | 190 | may-2026 | 150 | nov-2026 | 205 |
| dic-2025 | 155 | jun-2026 | 170 | dic-2026 | 50 |
| ene-2026 | 190 | jul-2026 | 180 | | |
| feb-2026 | 150 | ago-2026 | 190 | | |
| mar-2026 | 150 | sep-2026 | 210 | | |

Diciembre de 2026 tiene solo 50 h. Agosto tiene 190 h, por encima de los meses de primavera, lo que conviene contrastar con el calendario laboral (P-09).

## Cuadres internos

| Comprobación | Resultado |
|---|---|
| Meses → años (filas de TOTAL, PT y tarea de los 13 bloques) | 0 discrepancias |
| Tareas → PT | 0 discrepancias |
| PT → TOTAL de cada persona | 0 discrepancias |
| Hoja de imputación frente a Resumen (por PT y año) | Coincide |
| Hoja de imputación frente a «Control presupuestario», tabla «Reparto estimado por persona» | **No coincide** en las columnas PT1 h, PT2 h y PT3 h: suman 2.140, 1.760 y 1.130 (5.030 h) frente a 1.150, 880 y 565. Las columnas por año sí coinciden (545 y 2.050). En PT2 y PT3, la cifra de cada persona es exactamente el doble de la de la imputación (1.760 = 2 × 880; 1.130 = 2 × 565); en PT1 no hay una relación fija. Aviso del origen, P-08 |
| Tabla AT–AY de la hoja de imputación (por PT y tarea) frente a la suma de los bloques | Coincide |

## Presupuesto (hoja «Control presupuestario»)

| PT | Horas vigentes | Importe vigente € | Horas solicitadas | Importe solicitado € |
|---|---:|---:|---:|---:|
| PT1 | 2.000 | 50.000,00 | 1.150 | 30.291,00 |
| PT2 | 1.700 | 42.500,00 | 880 | 23.179,20 |
| PT3 | 1.050 | 26.250,00 | 565 | 14.882,10 |
| **Total** | **4.750** | **118.750,00** | **2.595** | **68.352,30** |

El presupuesto vigente va a 25,00 €/h y el solicitado, a 26,34 €/h de media. La modificación solicitada está pendiente de confirmar (P-03).
