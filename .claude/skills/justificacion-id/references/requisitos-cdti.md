# Requisitos CDTI de contabilidad separada

Resumen de lo que exige la guía del CDTI sobre contabilidad separada en proyectos financiados (también aplicable a FEDER gestionado por el CDTI). Contrasta siempre con la versión de la guía y de las bases de la convocatoria del proyecto: si difieren, mandan ellas, y la diferencia se anota en `docs/02-requisitos-cdti.md`.

## Qué exige

- **Código contable diferenciado**: un código único del proyecto o subcuentas específicas (por ejemplo, un departamento y subdepartamento propios). Es lo que permite extraer «el diario del proyecto».
- **Trazabilidad factura ↔ proyecto**: cada gasto imputado se vincula a su documento soporte.
- **Imputación parcial**: si un gasto se reparte entre proyectos, debe constar el **% de imputación** y el importe imputado.
- **Campos obligatorios por asiento**:

| Campo | Dónde suele estar | Si falta |
|---|---|---|
| Fecha del asiento | Columna Fecha del extracto | Incidencia |
| Nº de asiento | Columna Asi. | Incidencia |
| Fecha de la operación (fecha de factura) | Casi nunca está en el extracto | Incidencia y pregunta a contabilidad |
| Cuenta del PGC (subcuenta de 9 dígitos) | Columna Cuenta | Incidencia |
| Concepto | Columna Concepto | Incidencia |
| Importe (e importe imputado si es parcial) | Debe/Haber; % aparte | Supuesto del 100 % y pregunta |
| Documento soporte (nº de factura) | Dentro del concepto («S. FRA: …») | Incidencia |

- **Verificación externa**: un auditor ROAC revisa la cuenta justificativa por hito o anualidad. Revisa también la evidencia de pago (factura → pago por banco).

## Cómo se traduce en el trabajo

1. Cada apunte imputado se controla contra la tabla anterior y genera avisos (incidencia o supuesto) que remiten a una pregunta de `docs/08`.
2. Cada importe conserva su origen: fila del extracto, asiento y línea; o celda de la hoja de horas.
3. El prototipo y el Excel muestran, para cada pregunta abierta, el importe que depende de ella.
4. Lo que el extracto no trae (fecha de operación, %, pagos de otro centro de coste) se pregunta en el primer correo a contabilidad, no al final.
