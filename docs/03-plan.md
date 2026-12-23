# 03 · Plan de trabajo

Estado: ○ pendiente · ✱ en curso · ✓ hecho.

| # | Paso | Estado | Salida |
|---|---|---|---|
| 0 | Inicializar el repositorio a partir del traspaso de BIOREVIVAL | ✓ | Este repositorio (primer commit, 22-dic-2026) |
| 1 | Comprobar los totales de control del Excel (horas por persona, PT, tarea y anualidad) y que Bernardo los cuadre | ✓ recalculados, coinciden y Bernardo los dio por buenos (22-dic-2026) | `docs/05-totales-control-preliminares.md` → `docs/05-totales-control-<anualidad>.md` |
| 2 | Enviar las preguntas a contabilidad y recibir sus respuestas | ✱ correo enviado el 23-dic-2026 (P-02, P-03, P-04, P-05, P-08 y P-12; v0.2 adjunta); P-01, P-06, P-09, P-10 y P-11 aplazadas; esperando respuestas | Correo en `docs/`, respuestas en `docs/08` |
| 3 | Carga y cálculos: horas por tarea con celda de origen, coste por persona y, si hay diario, gasto externo | ✱ personal hecho (`src/carga.py`, `src/calculos.py`); el gasto externo espera al diario (P-06) | `src/carga.py`, `src/calculos.py`, tests |
| 4 | Prototipo HTML y Excel de revisión; publicar la v0.1 | ✓ v0.1 publicada (22-dic-2026); v0.2 vigente (23-dic-2026) | `src/generar_html.py`, `src/exportar_excel.py`, `src/publicar_version.py`, `artifacts/v0.1/` |
| 5 | Validación: validador independiente y respuestas de contabilidad | ✱ validador hecho; v0.1 y v0.2 validadas (0 fallos; `docs/09-validacion-v0.2.md`); faltan las respuestas de contabilidad | `validacion/`, `docs/09-validacion-v<v>.md` |

**Condiciones de paso:**

- El paso 3 no empieza sin el visto bueno de Bernardo a los totales del paso 1.
- No se publica ninguna versión para contabilidad con horas estimadas sin marcarla como estimación (D-004).
- Si P-01 confirma que hay horas reales en otro archivo, se vuelve al paso 1 con ese archivo.

Las preguntas para contabilidad se gestionan en [08-preguntas-contabilidad.md](08-preguntas-contabilidad.md).
