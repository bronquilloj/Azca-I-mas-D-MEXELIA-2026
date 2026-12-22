# Reglas contables habituales

Reglas de partida para calcular el gasto justificable. Son las que se aplicaron en el primer proyecto (BIOREVIVAL, CDTI/FEDER 2026) y sirven como propuesta inicial: en cada proyecto se confirman con el responsable y se escriben en `docs/06-reglas-contabilidad.md` con su código y su decisión de origen. Si un proyecto decide otra cosa, manda su `docs/06`.

## Índice

1. Gastos externos (diario contable)
2. Cómo se lee un asiento
3. Coste de personal
4. Avisos por línea
5. Trampas conocidas

## 1. Gastos externos (diario contable)

| Código | Regla | Por qué |
|---|---|---|
| RC-01 | Se imputan **solo las cuentas del grupo 6** del PGC (empiezan por 6: 607, 623, 629…). | Son las cuentas de gasto. Lo demás del asiento son impuestos, deudas o pagos. |
| RC-02 | El importe imputable es **debe − haber** del apunte de grupo 6, es decir, la **base imponible**. | El IVA soportado (472) se recupera; la retención de IRPF (4751) es un pago a Hacienda por cuenta del profesional. Ninguno es coste del proyecto. |
| RC-03 | Proveedores y acreedores (400/410) y tesorería (572) **no se imputan**, pero se usan como evidencia: el acreedor vincula las líneas del asiento con quien emite la factura y el apunte de banco acredita el pago. | La trazabilidad factura → pago la revisa el auditor. |
| RC-04 | Cada importe imputado lleva **nº de asiento, línea, fila de origen y nº de factura**. Un apunte sin factura o sin acreedor en su asiento es una incidencia. | Requisito CDTI de documento soporte. |
| RC-05 | Los nombres de acreedor se homogeneizan por cuenta de acreedor, conservando el texto original y anotando la corrección. | Los extractos anonimizados traen variantes del mismo nombre. |
| RC-06 | **% de imputación: 100 % por defecto**, marcado como supuesto, hasta que contabilidad indique imputaciones parciales. | El extracto no suele traer el %; la guía CDTI exige reflejarlo si es parcial. |

Lo que decide si una línea entra es su **cuenta**, no su posición dentro del asiento.

Comprueba siempre el cuadre del extracto: la suma de debe y haber de las líneas leídas debe coincidir con la fila Total. Si el extracto descuadra, busca el asiento cuyo saldo explica la diferencia: suele ser un asiento con líneas en otro centro de coste (incompleto en el extracto).

## 2. Cómo se lee un asiento

Un asiento registra una operación (recibir una factura, pagarla). Sus líneas (columna `Ord`) cargan importes al debe o al haber; en cada asiento, debe = haber.

Factura de un profesional con retención (patrón más frecuente):

| Ord | Cuenta | Qué es | Debe | Haber | ¿Se imputa? |
|---:|---|---|---:|---:|---|
| 1 | 410xxxxxx | Acreedor: lo que se le debe pagar (total − retención) | | 1.023,44 | No |
| 2 | 472000000 | IVA soportado (21 %) | 202,76 | | No |
| 3 | 623000001 | Gasto: servicios profesionales (base imponible) | 965,51 | | **Sí** |
| 4 | 475100001 | Retención de IRPF (15 %) | | 144,83 | No |

Base + IVA − IRPF = importe a pagar al acreedor.

Un asiento puede tener varias líneas de gasto (se imputan todas las de grupo 6) o una línea de gasto sin IVA ni retención (posible suplido o concepto exento: imputarla y preguntar). El orden de las líneas lo pone el programa contable y no es fijo.

Cuentas que suelen aparecer: 400/410 proveedores/acreedores, 472 IVA soportado, 4751 retenciones IRPF, 572 bancos, 607 trabajos realizados por otras empresas, 623 servicios profesionales (consultoras, auditoría, notaría), 629 otros servicios (suscripciones…).

## 3. Coste de personal

| Código | Regla | Por qué |
|---|---|---|
| RP-01 | Se imputan las horas de las **filas de detalle** (subactividad) de cada persona y mes de la anualidad. Los subtotales del Excel solo se usan para cuadrar. | Los subtotales de los Excel de imputación tienen a veces fórmulas que apuntan a filas de otra persona; leyendo el detalle, el error no se hereda. |
| RP-02 | **Coste/hora = coste anual ÷ horas anuales de referencia** (1.720 h en el primer proyecto). El coste anual es editable por persona, con un valor de referencia mientras contabilidad no dé el real. | El coste real (salario bruto + Seguridad Social a cargo de la empresa) llega tarde; el prototipo debe funcionar antes. |
| RP-03 | Coste imputado = horas × coste/hora, trazable hasta la celda de horas. | Requisito CDTI. |

Pregunta siempre qué conceptos incluye el coste anual y confirma las horas anuales de referencia (dependen del convenio y de las bases de la convocatoria).

## 4. Avisos por línea

Dos niveles, para que contabilidad vea qué depende de cada pregunta:

- **incidencia**: falta un requisito CDTI o de trazabilidad (fecha de operación, factura, acreedor, asiento incompleto). La línea no se puede justificar así.
- **supuesto**: el cálculo usa un valor provisional (% de imputación por defecto, coste de referencia).

Cada aviso remite a su pregunta de `docs/08`, y el prototipo suma el importe que depende de cada una (una línea puede depender de varias: esos importes no se suman entre sí).

## 5. Trampas conocidas

- **Subtotales con fórmulas erróneas** en el Excel de horas: compara cada subtotal mensual con la suma de sus filas de detalle; si no cuadran, es un aviso del origen y una pregunta.
- **Restos de anonimización** (un nombre completo donde deberían ir iniciales): homogeneiza sin copiar el nombre real al código ni a `docs/`, y avisa de que el origen debe corregirse. Las versiones ya publicadas siguen llevando el dato.
- **Pagos que citan una factura que no está en el extracto**: el pago puede corresponder a otra factura o el concepto estar mal. No cambia el importe imputado (los pagos no se imputan), pero rompe la evidencia de pago.
- **Asientos incompletos**: un asiento con líneas en otro centro de coste aparece solo en parte; su saldo no es cero y suele explicar el descuadre del extracto.
- **Fechas**: el extracto trae la fecha del asiento, no la de la factura (fecha de operación), que el CDTI exige.
- **Extracto parcial**: si el último apunte es anterior al cierre del ejercicio, los totales no son definitivos.
