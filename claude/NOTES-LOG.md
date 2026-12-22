# NOTES-LOG · Flujo de desarrollo

Bitácora del trabajo con Claude: qué se ha decidido y hecho, y cómo seguir. Se añade una entrada cada vez que un intercambio hace avanzar el desarrollo. Horas en Europe/Madrid, con `python <skill>/scripts/hora_madrid.py`.

Origen: traspaso desde el repositorio de BIOREVIVAL (`84-Azca-I-mas-D`, carpeta `claude/handoff-MEXELIA/`, 22-dic-2026). Las lecciones de aquel proyecto están en [LECCIONES-BIOREVIVAL.md](LECCIONES-BIOREVIVAL.md).

## Estado actual y cómo seguir

- **Paso del plan:** 5, validación.
  - El validador independiente está hecho y la v0.1 validada con 0 fallos (`docs/09-validacion-v0.1.md`).
  - Faltan las respuestas de contabilidad.
  - Pasos 0, 1 y 4 hechos. El paso 3 tiene hecho el personal; el gasto externo espera al diario (P-06).
- **Versión vigente de los artefactos:** **v0.1** (`artifacts/v0.1/`, commit `38526c7`). Coste de personal de 68.352,30 € (14.355,30 € en 2025 y 53.997,00 € en 2026) y gasto externo de 0. Es una ESTIMACIÓN con coste provisional: no es una justificación. No se ha entregado a contabilidad.
- **Datos:** solo `data/raw/imputacion_personal.xlsx`, con horas **estimadas**. Totales en `docs/05-totales-control-preliminares.md`: 2.595 h (545 h en 2025 y 2.050 h en 2026); 68.352,30 € a 26,34 €/h (14.355,30 € en 2025 y 53.997,00 € en 2026).
- **Pendiente de Bernardo:**
  - revisar la v0.1 y decidir si se envía a contabilidad, sola o junto con las preguntas;
  - aceptar o descartar D-008 (redondeo por línea);
  - aprobar la redacción revisada de P-01 a P-11 y confirmar cuándo se envían (hasta entonces siguen «abiertas»);
  - conseguir un Excel de origen sin el nombre de «Control presupuestario»!A20;
  - decidir si se añade una P-12 sobre el consorcio («TOTAL SOCIO», `docs/01` lo deja por confirmar).
- **Pendiente de contabilidad:** P-01 a P-11, todas abiertas y **sin enviar**. Las que bloquean son P-01 (horas reales), P-02 (período), P-03 (presupuesto), P-04 (coste por persona) y P-06 (diario).
- **Cómo repetir lo último:**
  - `pytest`: 84 tests, uno de ellos por cada versión publicada. Los que usan el Excel real se omiten si no está `data/raw/`; los que ejecutan el HTML, sin Node; y los que recalculan el Excel, sin Excel ni LibreOffice;
  - `python -m validacion.validar --version 0.1 --informe`: 0 fallos, 0 avisos y 18 OK. Conserva las conclusiones escritas a mano;
  - una versión nueva: commit → `python -m src.publicar_version <v> "<notas>"` → `python .claude/skills/justificacion-id/scripts/recalcular_excel.py artifacts/v<v>/<libro>.xlsx` → validar con `--informe` → conclusiones → plan, bitácora y commit.
- **Siguiente paso:** depende de Bernardo.
  - Lo más útil es enviar las preguntas: preparar el correo (`docs/AA.MM.DD-preguntas.md`, un punto por pregunta, sin jerga del repositorio) con la v0.1 adjunta, si Bernardo quiere.
  - Las respuestas a P-01, P-02, P-04, P-05 y P-06 son las que pueden cambiar las cifras.
  - El gasto externo (carga del diario, reglas RC) espera a P-06.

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

### 2026-12-22 13:28 · Cálculo del coste de personal
- Bernardo aprobó («Adelante») hacer los cálculos con 2025 y 2026 por separado mientras P-02 siga abierta.
- `src/calculos.py` (`calcular()`):
  - una línea de coste por cada registro de horas, con persona (bloque e iniciales), PT, tarea, mes, horas, coste/hora, coste y celda de origen;
  - avisos de tipo «supuesto» por línea: P-01 (horas estimadas), P-04 (coste provisional) y P-05 (convenio);
  - un resumen por año, persona, PT, tarea y mes, y el importe que depende de cada pregunta;
  - las horas fuera de las anualidades se informan;
  - lista de las personas sin horas;
  - los avisos del origen pasan tal cual;
  - aviso de ESTIMACIÓN (RP-05).
  - Coste/hora: 26,34 €/h provisional (`COSTE_HORA_PROVISIONAL`, D-005). Con `CosteAcreditado(coste_anual, horas_convenio)` por bloque y año se aplica RP-02 y se quitan los supuestos P-04 y P-05.
- Resultado con el Excel real:
  - 470 líneas;
  - 2025: 545 h y 14.355,30 €; 2026: 2.050 h y 53.997,00 €; total 68.352,30 €;
  - el coste por persona y por PT coincide con `docs/05`;
  - los 68.352,30 € dependen de P-01, P-04 y P-05;
  - sin horas: T11 · JG, T12 y T13.
- Tests: `tests/test_calculos.py`, 18 nuevos (47 en total, en verde). Cubren:
  - el origen de cada línea y sus supuestos;
  - las anualidades por separado, que suman lo mismo que juntas;
  - el coste acreditado;
  - el cuadre de cada resumen con las líneas;
  - el redondeo como Excel (0,5 h × 26,35 = 13,18);
  - los parámetros no válidos;
  - los importes de `docs/05` con el Excel real.
- Decisiones:
  - D-008, propuesta: redondeo por línea, mitad hacia arriba, sin redondear el coste/hora (RP-06);
  - D-009, aceptada por Bernardo: anualidad como parámetro, 2025 y 2026 por separado (RP-07).
- `docs/06`: RP-06 y RP-07, y nota de qué reglas están implementadas.
- Plan: paso 3 con el personal hecho; el gasto externo espera a P-06.

### 2026-12-22 13:30 · D-002 a D-007 aceptadas
- La sesión de BIOREVIVAL comunicó que Bernardo había aprobado allí D-002 a D-007 a las 13:25. No se aplicó hasta que Bernardo lo confirmó en esta sesión («Confirmado»).
- `docs/decisiones.md`: D-002 a D-007 pasan a «aceptada (22-dic-2026)». D-008 sigue propuesta.
- `docs/06`:
  - RP-01, RP-02, RP-04, RP-05 y RP-07 pasan a «Aceptada»;
  - RP-06 sigue propuesta (D-008);
  - las RC siguen propuestas;
  - se ajusta la nota de cabecera.
- Con D-007 aceptada sigue pendiente conseguir un Excel de origen sin el nombre de «Control presupuestario»!A20.

### 2026-12-22 13:38 · Generadores del prototipo HTML y del Excel de revisión
- Bernardo aprobó («Adelante») construir el prototipo y el Excel de revisión.
- Archivos (arquitectura de `references/artefactos.md`):
  - `src/datos.py`: datos comunes, construidos una vez desde `calculos.py`. Solo llevan bloque, iniciales, titulación y cargo de la hoja de imputación; nada de «Control presupuestario» (D-007).
  - `src/preguntas.py`: lee los estados de `docs/08`, en lugar de copiarlos a mano.
  - `src/plantilla.html` y `src/generar_html.py`, el prototipo: un archivo sin dependencias externas, con los datos en JSON y `</` escapado. Lleva:
    - aviso de ESTIMACIÓN y supuestos vigentes;
    - tarjetas y cuadre con Python;
    - tablas por año, PT, tarea y pregunta (importe dependiente);
    - personal con coste anual y horas de convenio editables por persona y año (RP-02, guardados en `localStorage`);
    - líneas con su celda de origen y filtros;
    - gastos externos vacíos hasta P-06;
    - avisos del origen;
    - CSV de cada tabla.
  - `src/exportar_excel.py`, el Excel con fórmulas vivas:
    - Léeme y Parámetros, con el coste/hora provisional editable;
    - Personas: coste anual y horas de convenio editables, coste/hora con `IF` a Parámetros y horas y coste con `SUMIFS`;
    - Horas: una fila por celda de origen, `INDEX/MATCH` y `ROUND(horas×coste/hora;2)`;
    - Resumen: año, PT, gasto externo, total, comprobación con Python e importe por pregunta;
    - Gastos, Avisos y Preguntas.
  - `src/publicar_version.py`, adaptado de la plantilla del skill. No sobrescribe una versión existente y rechaza versiones o notas que rompan el registro.
- Prueba con el Excel real, en el scratchpad, sin publicar:
  - Excel recalculado con `recalcular_excel.py`: 1.058 fórmulas sin errores, total 68.352,30 € y «Cuadra»;
  - HTML ejecutado con Node: tarjetas de 68.352,30 € y «cuadra con el cálculo en Python»;
  - captura con Chrome headless revisada.
  - Al revisarla se corrigió el texto del supuesto de P-04 («26,34» con coma decimal), y el HTML se escribe con saltos `\n`.
- Tests: `tests/test_artefactos.py` y `tests/pintar_html.js`, 14 nuevos (61 en total, en verde, ninguno omitido). Cubren:
  - los datos comunes, sin texto de hojas auxiliares;
  - los ids estables y la ausencia de dependencias externas;
  - el escape de `</script>`;
  - el HTML pintado: totales, coste editado y descuadre detectado;
  - las hojas y fórmulas del Excel, y el Excel recalculado igual que Python;
  - que `publicar` no sobrescribe.
- La v0.1 no se ha publicado: se propone construir antes el validador independiente.

### 2026-12-22 13:46 · Validador independiente y v0.1
- Bernardo aprobó («Adelante») construir el validador y, después, publicar y validar la v0.1.
- `validacion/validar.py` y `validacion/ejecutar_html.js` (`references/validador.md`):
  - no importa nada de `src/`: relee el origen con su propia lógica de etiquetas y reescribe las reglas de `docs/06` y los totales de `docs/05`;
  - compara los datos embebidos en el HTML, lo que pinta su JavaScript (ejecutado con Node y un DOM mínimo propio) y el Excel recalculado.
  - 18 comprobaciones:
    - integridad (I-01 a I-05);
    - cálculos (C-01 a C-07, incluidas las fórmulas sin valor y los rangos hasta la última fila);
    - trazabilidad (T-01 y T-02: celda, mes y tarea de cada línea);
    - requisitos (O-01 a O-04: aviso de estimación, supuestos por línea, estados de `docs/08`, versión y hojas).
  - No abre «Control presupuestario» (D-007). La comprobación de la celda A20 es indirecta: los datos de persona deben ser exactamente los de la hoja de imputación.
- `tests/test_validacion.py`: 0 fallos en cada versión publicada, y 21 fallos sembrados que el validador detecta cada uno con su comprobación:
  - 13 en los datos del HTML;
  - JavaScript roto y una cifra mal pintada;
  - Excel sin recalcular, horas alteradas, fórmula sustituida, parámetro cambiado y rango corto;
  - un descuadre del origen da AVISO y no FALLO.
- Commit del código (`38526c7`) antes de publicar.
- Después:
  - `python -m src.publicar_version 0.1 "…"`;
  - `recalcular_excel.py` con Excel: 1.058 fórmulas, 0 sin valor;
  - `python -m validacion.validar --version 0.1 --informe`: **0 fallos, 0 avisos y 18 OK**.
- Resultado de la v0.1: 470 líneas, 2.595 h, 68.352,30 € (14.355,30 € en 2025 y 53.997,00 € en 2026) y gasto externo de 0. Registrada en `artifacts/README.md` con el commit `38526c7`.
- `docs/09-validacion-v0.1.md`: conclusiones escritas. Es una estimación con todo el importe dependiente de P-01, P-04 y P-05; el período está por confirmar (P-02) y D-008 sigue propuesta.
- Paso 7 del procedimiento, datos que viajan:
  - de cada persona solo viajan bloque, iniciales, titulación y cargo;
  - «Control presupuestario» solo aparece como nombre de hoja en el tema de P-08;
  - no sustituye a ninguna versión anterior.
- Pytest: 84 tests en verde.
- Plan: paso 4 ✓ y paso 5 ✱. La v0.1 **no se ha enviado** a contabilidad.
