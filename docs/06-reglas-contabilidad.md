# 06 · Reglas de contabilización

Reglas que aplica el prototipo para decidir qué se imputa y cómo. Cada regla remite a la decisión o la pregunta que la origina ([decisiones.md](decisiones.md), [08](08-preguntas-contabilidad.md)). Si una regla cambia, se actualiza aquí y en el registro de decisiones.

> Vienen de BIOREVIVAL, adaptadas a la estructura de MEXELIA.
>
> - **Personal:** RP-01, RP-02, RP-04 y RP-05 están aceptadas, porque se aceptaron D-003 a D-006 (22-dic-2026). RP-07 también está aceptada (D-009). RP-06 sigue en propuesta hasta que se acepte o descarte D-008. RP-03 sale de la guía del CDTI.
> - **Gastos externos:** las RC siguen en **propuesta** hasta que Bernardo las confirme.

## Personal

| ID | Regla | Origen |
|---|---|---|
| RP-01 | Se imputan las horas de las **filas de tarea** (`n.m · …`) de cada persona y mes de la anualidad, en la hoja «Imputación de personal». Las filas de PT y de `TOTAL MEXELIA` solo se usan para cuadrar. | Aceptada · D-003 |
| RP-02 | **Coste/hora = coste anual imputable ÷ horas anuales de convenio**, por persona y anualidad. Mientras no se conozcan, se usa **26,34 €/h**, editable por persona y marcado como supuesto. | Aceptada · D-005 · P-04, P-05 |
| RP-03 | Coste imputado = horas × coste/hora, trazable hasta la celda de horas de origen. | Guía CDTI |
| RP-04 | Cada persona se identifica por su **bloque (T-nn) más sus iniciales**. | Aceptada · D-006 |
| RP-05 | Mientras las horas sean estimadas, todo artefacto muestra el aviso «ESTIMACIÓN: horas pendientes de contraste con partes reales». | Aceptada · D-004 · P-01 |
| RP-06 | El coste de cada línea se redondea a céntimos, mitad hacia arriba (como `ROUND` de Excel). Los totales suman líneas ya redondeadas y el coste/hora no se redondea. | Propuesta · D-008 |
| RP-07 | Se calcula por anualidad, como parámetro: hoy 2025 y 2026 por separado. Las horas que quedan fuera de las anualidades elegidas se informan. | Aceptada · D-009 · P-02 |

RP-01 a RP-07 están implementadas en `src/carga.py` (RP-01, RP-04) y `src/calculos.py` (las demás). Cada línea de coste lleva como supuestos las preguntas de las que depende: P-01 (horas), P-04 (coste) y P-05 (convenio). Los supuestos de coste y de convenio desaparecen cuando se da el coste acreditado de la persona y el año (`CosteAcreditado`).

## Gastos externos (diario)

Se aplicarán cuando llegue el extracto del centro de coste (P-06).

| ID | Regla | Origen |
|---|---|---|
| RC-01 | Se imputan **solo las cuentas del grupo 6** (empiezan por `6`). | Propuesta |
| RC-02 | El importe imputable es el **debe − haber** del apunte de grupo 6 (**base imponible**). IVA soportado (472) y retenciones de IRPF (4751) quedan fuera. | Propuesta |
| RC-03 | Proveedores y acreedores (400/410) y tesorería (572) **no se imputan**; sirven como evidencia (quién emite la factura, pago por banco). | Propuesta |
| RC-04 | Cada importe imputado lleva **nº de asiento, fila de origen y nº de factura**. Un apunte de grupo 6 sin factura o sin acreedor en su asiento es una **incidencia**. | Guía de contabilidad separada |
| RC-05 | **% de imputación: 100 % por defecto** (supuesto) hasta que contabilidad indique imputaciones parciales. | Propuesta · P-10 |
