# Artefactos de cada versión: prototipo HTML y Excel de revisión

Cada versión entrega dos archivos a contabilidad, en `artifacts/v<versión>/`:

| Archivo | Para qué | Nombre |
|---|---|---|
| Prototipo HTML | Revisar los cálculos en el navegador, con desglose hasta el origen | `<proyecto>-validacion-<anualidad>-v<versión>.html` |
| Excel de revisión | Rehacer y auditar los cálculos con fórmulas vivas | `<proyecto>-justificacion-<anualidad>-v<versión>.xlsx` |

Los dos salen de los **mismos** cálculos en Python (`src/calculos.py`) y llevan la etiqueta de versión. El generador concreto depende de la forma de los Excel de origen de cada proyecto, así que no viene en el skill: aquí está lo que debe hacer y por qué. En el primer proyecto (BIOREVIVAL) son `src/generar_html.py` + `src/plantilla.html` y `src/exportar_excel.py`; úsalos como ejemplo si están a mano.

## Arquitectura recomendada

```
data/raw/ ──► src/carga.py ──► src/calculos.py ──┬─► src/generar_html.py  (plantilla.html + datos JSON)
 (Excel)      registros con      líneas con        └─► src/exportar_excel.py (openpyxl, fórmulas)
              su origen          importe y avisos             │
                                                              ▼
                                   src/publicar_version.py ──► artifacts/v<v>/ + fila en artifacts/README.md
```

- `carga.py` devuelve registros que **conservan su origen**: celda de horas (`Hoja!O10`), o asiento, línea y fila del extracto. Todo lo demás se apoya en eso.
- `calculos.py` devuelve una línea por importe imputable, con sus avisos, y un resumen (personal, gasto externo, total). Los parámetros provisionales (horas anuales, coste anual de referencia, % de imputación) son constantes con nombre, no números sueltos.
- Los generadores **no calculan**: presentan lo que da `calculos.py`. Si el HTML o el Excel recalculan algo (coste editado, fórmulas), deben cuadrar con el resumen de Python y decirlo.
- `publicar_version.py` es genérico: copia `templates/src/publicar_version.py`.

## Prototipo HTML

Un único archivo, **sin dependencias externas** (ni CDN ni fuentes web): contabilidad lo abre con doble clic. Los datos van embebidos como JSON en la plantilla (sustituyendo una marca, p. ej. `/*__DATOS__*/null`), escapando `</` para que ningún texto cierre el `<script>`.

Debe llevar:

1. **Cabecera**: proyecto, anualidad, versión, fecha de generación, archivos de origen y un aviso visible con los supuestos provisionales vigentes.
2. **Resumen**: tarjetas con personal, gasto externo y total; tablas por actividad y por cuenta; las preguntas abiertas con el **importe que depende de cada una** (estados leídos de `docs/08`, no copiados a mano); y el cuadre «el total cuadra con el cálculo en Python».
3. **Personal**: por persona, horas por actividad y mes, coste/hora y coste. El coste anual es **editable** por persona (se guarda en el navegador, `localStorage`), con botón para restablecer. Cada importe lleva su celda de origen.
4. **Gastos externos**: una fila por línea imputable con asiento, línea, fecha, cuenta, acreedor, factura, base imponible, % de imputación, importe imputado y avisos. Al desplegar una línea se ve el **asiento completo** (todas sus líneas, también IVA, IRPF, acreedor y banco, con la razón por la que no se imputan) y si el asiento cuadra (debe = haber).
5. **Avisos por línea** en dos niveles: incidencia (falta un requisito CDTI) y supuesto (depende de una pregunta abierta), cada uno con su P-nn. Filtro para ver solo las líneas con avisos.
6. **Exportar CSV** de cada tabla.

Los identificadores (`id`) de las tablas y tarjetas deben ser estables: el validador independiente lee el HTML por ellos.

## Excel de revisión

Generado con `openpyxl`, con **fórmulas vivas** para que contabilidad pueda cambiar un parámetro y ver el efecto. Hojas:

| Hoja | Contenido |
|---|---|
| Léeme | Qué es, versión, fecha, origen, cómo se usa y qué celdas se pueden editar |
| Parámetros | Horas anuales, coste anual por defecto, % de imputación (y cualquier % parcial acordado), cada uno con su regla o decisión y su pregunta en un comentario. Celdas editables resaltadas |
| Resumen | Totales por actividad y por cuenta con `SUMIFS` sobre las hojas de detalle, y el total justificable |
| Personas | Coste anual (editable, por defecto el de Parámetros), coste/hora = coste anual ÷ horas anuales, horas y coste por actividad |
| Horas | Una fila por celda de horas: persona, actividad, mes, horas, coste/hora (`INDEX/MATCH` a Personas), coste = `ROUND(horas × coste/hora; 2)`, celda de origen |
| Gastos | Una fila por línea imputable: asiento, línea, fila, cuenta, acreedor, factura, base, % (enlazado a Parámetros), importe = `ROUND(base × %; 2)`, columnas «Depende de P-nn» y avisos |
| Diario | El extracto completo del centro de coste, con la razón de cada línea no imputada |
| Incidencias | Las líneas con avisos, para resolverlas con contabilidad |
| Preguntas | Las de `docs/08`, con su estado |

Al exportar, openpyxl escribe las fórmulas **sin valor calculado**: antes de validar o enviar, recalcula con `scripts/recalcular_excel.py` (procedimiento 4, paso 3).

## Contrato de la publicación

`python -m src.publicar_version <versión> "<qué cambia>"`:

1. Se niega si `artifacts/v<versión>/` ya existe: una versión registrada no se sobrescribe.
2. Genera los dos archivos con la etiqueta de versión en esa carpeta.
3. Añade al registro `artifacts/README.md` una fila: versión, fecha y hora de Madrid, commit corto (`git rev-parse --short HEAD`), personal, gasto externo, total, enlaces a los archivos y notas.

Haz commit del código **antes** de publicar, para que el commit de la fila sea el que generó la versión; después, commit de `artifacts/v<versión>/` y del registro. A diferencia de `prototipo/` (copia de trabajo, fuera de Git), `artifacts/` sí se versiona: es lo que se entregó. Por eso solo lleva datos anonimizados; si el origen traía algo que no debía, la versión nueva sustituye a la anterior y se registra la decisión.

## Tests mínimos

- El HTML generado contiene el total del resumen de Python y no contiene `</script>` dentro de los datos.
- El Excel tiene las hojas esperadas, sus fórmulas apuntan a Parámetros y, recalculado, da el mismo total que Python.
- `publicar_version` se niega a sobrescribir una versión existente.
