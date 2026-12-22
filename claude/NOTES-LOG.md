# NOTES-LOG · Flujo de desarrollo

Bitácora del trabajo con Claude: qué se ha decidido y hecho, y cómo seguir. Se añade una entrada cada vez que un intercambio hace avanzar el desarrollo. Horas en Europe/Madrid, con `python <skill>/scripts/hora_madrid.py`.

Origen: traspaso desde el repositorio de BIOREVIVAL (`84-Azca-I-mas-D`, carpeta `claude/handoff-MEXELIA/`, 22-dic-2026). Las lecciones de aquel proyecto están en [LECCIONES-BIOREVIVAL.md](LECCIONES-BIOREVIVAL.md).

## Estado actual y cómo seguir

- **Paso del plan:** 3, carga y cálculos. La carga de horas está hecha (`src/carga.py`, 29 tests en verde) y faltan los cálculos (`src/calculos.py`). Bernardo dio por buenos los totales del paso 1 el 22-dic-2026.
- **Versión vigente de los artefactos:** ninguna todavía.
- **Datos:** solo `data/raw/imputacion_personal.xlsx`, con horas **estimadas**. Totales en `docs/05-totales-control-preliminares.md`: 2.595 h (545 h en 2025 y 2.050 h en 2026); 68.352,30 € a 26,34 €/h (14.355,30 € en 2025 y 53.997,00 € en 2026).
- **Pendiente de Bernardo:**
  - aceptar o descartar D-002 a D-007;
  - aprobar la redacción revisada de P-01 a P-11 y confirmar cuándo se envían (hasta entonces siguen «abiertas»);
  - conseguir un Excel de origen sin el nombre de «Control presupuestario»!A20;
  - decidir si se añade una P-12 sobre el consorcio («TOTAL SOCIO», `docs/01` lo deja por confirmar).
- **Pendiente de contabilidad:** P-01 a P-11, todas abiertas y **sin enviar**. Las que bloquean son P-01 (horas reales), P-02 (período), P-03 (presupuesto), P-04 (coste por persona) y P-06 (diario).
- **Cómo repetir lo último:**
  - `pytest`: 17 tests usan libros sintéticos y 12 usan el Excel real, que se omiten si no está `data/raw/`;
  - `python -m src.carga` da un resumen: 13 bloques, 470 celdas con horas, 2.595 h y 0 avisos.
- **Siguiente paso técnico:** `src/calculos.py`.
  - Una línea de coste por cada registro de horas: horas × coste/hora provisional de 26,34 €/h, como constante con nombre y supuesto (RP-02, D-005, P-04), conservando la celda de origen.
  - Un resumen por persona, PT y año.
  - El filtro por anualidad, que es un parámetro hasta P-02.
  - El aviso de ESTIMACIÓN (RP-05, D-004).
  - Antes de empezar, conviene que Bernardo confirme si los cálculos cubren 2025 y 2026 por separado mientras P-02 siga abierta.

## Entradas

### 2026-12-22 13:05 · Traspaso desde BIOREVIVAL
- Bernardo pidió valorar si MEXELIA se hacía en el repositorio de BIOREVIVAL o en uno propio. Se recomendó uno propio (D-002) y se preparó el traspaso en `claude/handoff-MEXELIA/` de aquel repositorio.
- Se analizó `anom-MEXELIA_Imputacion_Formato_Plantilla.xlsx`:
  - 5 hojas; la hoja de imputación tiene 13 bloques T-nn cada 34 filas y 33 meses, de oct-2025 a jun-2028;
  - 5 PT con 24 tareas;
  - 0 discrepancias internas entre meses, años, tareas, PT y totales;
  - 1 discrepancia con «Control presupuestario» (P-08).
- Avisos:
  - las horas son estimadas (P-01, D-004);
  - hay un nombre sin anonimizar en «Control presupuestario»!A20, que no se reproduce (D-007);
  - T4 y T11 tienen las mismas iniciales (P-07, D-006);
  - no hay diario (P-06).
- Archivos iniciales:
  - `CLAUDE.md` y `docs/01`, `03`, `04`, `05` (preliminar), `06`, `08` y `decisiones.md`;
  - esta bitácora y el registro `artifacts/README.md`.
- Decisiones: D-001 aceptada; D-002 a D-007 propuestas. Preguntas: P-01 a P-11 abiertas.

### 2026-12-22 13:17 · Recálculo independiente de los totales y revisión de las preguntas
- Bernardo pidió:
  - comprobar el Excel y recalcular de forma independiente los totales de `docs/05` (procedimiento 2), sin escribir código en `src/`;
  - revisar la redacción de P-01 a P-11 sin cambiar su estado;
  - registrar la sesión y hacer commit y push en `main`.
- `data/raw/imputacion_personal.xlsx` existe (230.838 bytes). Se leyó con `openpyxl` 3.1.5 y `data_only=True` mediante un script nuevo, fuera del repositorio, que localiza los bloques por la etiqueta de la columna A y las filas por la etiqueta de la F.
- Resultado: **coinciden todas las cifras del traspaso**.
  - Por persona: T1–T10 suman 545 h en 2025 y 2.050 h en 2026; T11–T13 tienen 0 h; 2027 y 2028 también tienen 0 h.
  - Por PT: 1.150 / 880 / 565 / 0 / 0 h.
  - Las 24 tareas y los 15 meses con horas coinciden.
  - Coste a 26,34 €/h: 14.355,30 € + 53.997,00 € = 68.352,30 €.
  - Cuadres: 0 discrepancias en meses → años → G, tareas → PT y PT → TOTAL, mes a mes, en los 13 bloques. Resumen y la tabla AT–AY coinciden.
- Aviso P-08 confirmado. Se añade un dato: en «Control presupuestario», las columnas PT2 y PT3 son exactamente el doble de la imputación para cada persona; PT1 no sigue esa relación.
- La descripción de la estructura en `docs/04` estaba incompleta y se ha corregido:
  - cada bloque empieza con su propia fila de cabecera (`M1`…`M33` en texto);
  - cada bloque termina con dos filas sin horas: `TOTAL PROYECTO IMPUTADAS`, con la etiqueta en la columna G, y `horas programadas`, con fechas;
  - el T13 está truncado y no tiene esas dos filas.
  - No cambia ninguna cifra, pero sí afecta a la carga.
- Anonimización: no se leyó ni se volcó «Control presupuestario»!A20 (D-007).
- `docs/08`: se revisó la redacción, sin cambiar ningún estado.
  - P-02: se pregunta también por la fecha límite.
  - P-04: se pide el coste por año y por bloque, y se citan los dos importes anuales.
  - P-05: se pide por año y la cifra de BIOREVIVAL ya no se da por hecha.
  - P-06 y P-11: se completan los campos que faltaban.
  - P-08: deja de presuponer la respuesta y se añade el contexto del «doble».
  - P-09: se explica por qué importan agosto y diciembre.
  - P-10: se quita la referencia interna «P-06».
- Plan: paso 0 ✓ y paso 1 ✱, a la espera del visto bueno de Bernardo.
- Primer commit del repositorio.

### 2026-12-22 13:24 · Carga de la hoja «Imputación de personal»
- Bernardo dio por buenos los totales de `docs/05` («Adelante») y pidió construir la carga.
- `src/carga.py` (`cargar_imputacion()`):
  - localiza bloques, columnas, PT y tareas por su etiqueta, sin desplazamientos fijos;
  - devuelve personas, identificadas por bloque e iniciales (RP-04);
  - devuelve un registro por cada celda de tarea con horas, con su celda de origen (RP-01);
  - devuelve los descuadres de subtotales como avisos del origen, sin corregirlos;
  - con una estructura inesperada se detiene con `ErrorEstructura`, en lugar de devolver cifras;
  - no abre «Control presupuestario» (D-007).
- Comprobación previa: las horas de las tareas están escritas a mano y las filas de PT, TOTAL, años y G son fórmulas con valor guardado. La carga se detiene si una fórmula no tiene valor, porque un libro sin recalcular daría 0 h sin avisar.
- Resultado con el Excel real: 13 bloques, 470 celdas con horas, 2.595 h y 0 avisos.
- Tests: `pytest`, 29 en verde.
  - `tests/test_carga_estructura.py` (17) usa libros sintéticos de `tests/conftest.py`: origen de cada registro, avisos de descuadre y cada caso de error.
  - `tests/test_carga_totales_control.py` (12) reproduce todas las tablas de `docs/05` y comprueba que cada registro apunta a una celda con esas horas.
- Al escribir los tests apareció un caso no cubierto: una fila con horas que pierde su etiqueta se habría saltado sin avisar. Ahora detiene la carga.
- Docs:
  - `docs/05`, dados por buenos;
  - `docs/04`, nota de la implementación;
  - plan: paso 1 ✓ y paso 3 ✱.
- No se han cambiado decisiones ni preguntas: D-002 a D-007 siguen propuestas y P-01 a P-11, abiertas y sin enviar.
