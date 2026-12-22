# Registro de decisiones

Formato: ID · fecha · estado (propuesta / aceptada / descartada) · decisión · motivo.

| ID | Fecha | Estado | Decisión | Motivo |
|---|---|---|---|---|
| D-001 | 2026-12-22 | aceptada | Los datos de origen no se versionan; se copian con `scripts/sync_data.sh` | Aunque estén anonimizados, son datos contables y de personal. Mismo criterio que en BIOREVIVAL |
| D-002 | 2026-12-22 | propuesta | MEXELIA se desarrolla en un repositorio propio, con el método del skill `justificacion-id`, a partir del traspaso desde BIOREVIVAL | Documentación, decisiones, preguntas y registro de versiones son por proyecto; la estructura del Excel exige otra carga |
| D-003 | 2026-12-22 | propuesta | La única fuente de horas es la hoja «Imputación de personal», en sus filas de tarea. Las hojas Resumen, Control presupuestario, Coste persona y tarea y Presupuesto por tarea solo sirven de control | Son estimaciones derivadas, y una de ellas ya no cuadra con la hoja de imputación (P-08) |
| D-004 | 2026-12-22 | propuesta | Mientras P-01 no confirme horas reales, todo artefacto lleva un aviso visible de ESTIMACIÓN y no se presenta como justificación | El Excel declara que el reparto se calculó para cuadrar el presupuesto; justificar así ante el CDTI no es válido |
| D-005 | 2026-12-22 | propuesta | Coste/hora provisional de 26,34 €/h para todas las personas, editable por persona y marcado como supuesto, con el importe que depende de él a la vista | Es la media presupuestada de la modificación, no un coste acreditado (P-04) |
| D-006 | 2026-12-22 | propuesta | Las personas se identifican por bloque (T1…T13) más iniciales, en el código, los documentos y los artefactos | T4 y T11 tienen las mismas iniciales (P-07) |
| D-007 | 2026-12-22 | propuesta | El texto de «Control presupuestario»!A20 no se copia a ningún documento, test ni artefacto, y no se leen las notas de esa hoja en el código. Se pide a Bernardo un origen corregido | Contiene un nombre y apellido sin anonimizar. En BIOREVIVAL un caso parecido obligó a sustituir una versión (D-015 de BIOREVIVAL) |
