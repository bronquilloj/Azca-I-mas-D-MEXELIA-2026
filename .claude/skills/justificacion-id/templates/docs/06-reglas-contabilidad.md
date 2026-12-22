# 06 · Reglas de contabilización

Reglas que aplica el prototipo para decidir qué se imputa y cómo. Cada regla remite a la decisión que la origina en [decisiones.md](decisiones.md). Si una regla cambia, se actualiza aquí y en el registro de decisiones.

> Reglas de partida, en estado **propuesta** hasta que el responsable las confirme.

## Gastos externos (diario)

| ID | Regla | Origen |
|---|---|---|
| RC-01 | Se imputan **solo las cuentas del grupo 6** (empiezan por `6`). | Propuesta |
| RC-02 | El importe imputable es el **debe − haber** del apunte de grupo 6 (**base imponible**). IVA soportado (472) y retenciones de IRPF (4751) quedan fuera. | Propuesta |
| RC-03 | Proveedores y acreedores (400/410) y tesorería (572) **no se imputan**; sirven como evidencia (quién emite la factura, pago por banco). | Propuesta |
| RC-04 | Cada importe imputado lleva **nº de asiento, fila de origen y nº de factura**. Un apunte de grupo 6 sin factura o sin acreedor en su asiento es una **incidencia**. | Guía de contabilidad separada |
| RC-05 | Los nombres de acreedor se homogeneizan por cuenta de acreedor, conservando el texto original y anotando la corrección. | Propuesta |
| RC-06 | **% de imputación: 100 % por defecto** (supuesto) hasta que contabilidad indique imputaciones parciales. | Propuesta · P-03 |

## Personal

| ID | Regla | Origen |
|---|---|---|
| RP-01 | Se imputan las horas de las **filas de detalle** (subactividad) de cada persona y mes de la anualidad. Los subtotales del Excel solo se usan para cuadrar. | Propuesta |
| RP-02 | **Coste/hora = coste anual ÷ {{1.720}} h.** El coste anual es editable por persona, con **{{34.400 €}}** por defecto hasta tener el real. | Propuesta · P-05 |
| RP-03 | Coste imputado = horas × coste/hora, trazable hasta la celda de horas de origen. | Guía de contabilidad separada |
