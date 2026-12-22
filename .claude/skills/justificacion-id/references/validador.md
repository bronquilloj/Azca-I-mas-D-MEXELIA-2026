# Validador independiente

Cada versión publicada se comprueba contra los Excel de origen con un validador que **no importa nada del código que genera los artefactos**. Si reutilizara ese código, repetiría sus errores y un «0 fallos» no demostraría nada.

Implementación de referencia: `validacion/validar.py` y `validacion/ejecutar_html.js` del proyecto BIOREVIVAL. Para un proyecto nuevo, cópialos y adapta la lectura del origen y los nombres de hojas; la estructura sirve tal cual.

## Índice

1. Principios
2. Los tres bloques
3. Probar el validador: fallos sembrados
4. Interpretar el resultado
5. Uso

## 1. Principios

- **Lectura propia del origen**, sin posiciones fijas: localizar los bloques de persona por su etiqueta, los meses por la fila de fechas, las filas de detalle por su patrón («1.1», «2.3»…), la cabecera del extracto por sus títulos.
- **Reglas reescritas**, no importadas: horas anuales, coste de referencia, % por defecto y filtro de cuentas se copian de `docs/06`.
- **Comparar con todo lo que se entrega**: los datos embebidos en el HTML, las cifras que el HTML **pinta** (ejecutando su JavaScript), las celdas del Excel y los valores calculados de sus fórmulas.
- **Avisos del origen ≠ fallos del artefacto**: si el Excel de contabilidad tiene un subtotal mal, el artefacto puede ser correcto. Eso es un aviso (y una pregunta), no un fallo.
- **No reproducir datos personales** en los mensajes: si un campo no coincide y puede contener un nombre sin anonimizar, se dice que no coincide sin copiar el valor.

## 2. Los tres bloques

**Integridad** (que no falte ni sobre nada):
- el origen cuadra consigo mismo (filas de detalle frente a subtotales; líneas del extracto frente a su fila Total);
- totales de control iguales a `docs/05`;
- cada persona, cada celda con horas de la anualidad, cada línea del extracto y cada línea imputable está en el HTML y en el Excel, con los mismos valores, sin duplicados ni registros inventados;
- solo se imputan cuentas del grupo 6 (o las que diga `docs/06`).

**Cálculos**:
- parámetros (horas anuales, coste por defecto, %) iguales en HTML y Excel;
- coste de cada celda de horas, horas y coste por persona y actividad, importe e importe imputado de cada línea;
- resúmenes del Excel (por actividad, por cuenta, total, importe por pregunta, control de cuadre);
- fórmulas del Excel: todas con valor calculado, sin errores y con rangos que llegan hasta la última fila de datos;
- HTML: datos embebidos y cifras pintadas (tarjetas, tablas por actividad y por cuenta, filas por persona, total de gastos) iguales a la referencia, y el mensaje «cuadra».

**Trazabilidad**:
- cada registro de horas apunta a una celda del origen con ese valor, ese mes y esa subactividad;
- cada gasto lleva asiento, línea, fila y factura, y la fila del origen es ese apunte;
- en el Excel, las fórmulas de la hoja de gastos enlazan con la fila correcta de la hoja del diario;
- los avisos (sin acreedor, asiento incompleto, sin factura) son coherentes con el origen;
- las correcciones de nombres están anotadas y conservan el texto original;
- los pagos citan facturas que están en el extracto.

## 3. Probar el validador: fallos sembrados

Los tests del validador (`tests/test_validacion.py`) hacen dos cosas:
1. exigen 0 fallos en **cada versión publicada** (se parametrizan con las carpetas de `artifacts/`);
2. **siembran errores** en copias de los datos de los artefactos y exigen que el validador los detecte: un registro de horas perdido, horas alteradas, IVA imputado como gasto, importe imputado erróneo, línea del diario perdida, coste mal calculado en el Excel, total mal en el resumen.

Si añades una comprobación nueva, añade el fallo sembrado que la dispara.

## 4. Interpretar el resultado

| Resultado | Qué significa | Qué hacer |
|---|---|---|
| FALLO | El artefacto no cuadra con el origen | No entregar. Corregir el código o los datos y publicar otra versión |
| AVISO | Algo a revisar: a menudo un problema del propio origen | Explicarlo en las conclusiones y asegurarse de que está preguntado en `docs/08` |
| OK | Cuadra | — |

Si falla C-06 («fórmula sin valor calculado»), falta el recálculo del Excel: `scripts/recalcular_excel.py`.

## 5. Uso

```bash
python -m validacion.validar --version 0.3 --informe   # informe en docs/09-validacion-v0.3.md
python -m validacion.validar                            # última versión publicada, solo consola
pytest tests/test_validacion.py
```

Necesita los datos de origen en `data/raw/` y Node para el bloque que ejecuta el HTML (sin Node, esa comprobación queda como aviso).
