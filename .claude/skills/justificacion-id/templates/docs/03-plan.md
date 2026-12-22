# 03 · Plan de trabajo

Estado: ○ pendiente · ✱ en curso · ✓ hecho.

| # | Paso | Estado | Salida |
|---|---|---|---|
| 0 | Inicializar repositorio y documentación | ✱ | Este repo |
| 1 | Cargar y normalizar los Excel de origen; mostrar totales de control | ○ | `src/carga.py`, `docs/05-totales-control-{{anualidad}}.md` |
| 2 | Definir y codificar los cálculos (personal, gastos externos, control CDTI) | ○ | `src/calculos.py` |
| 3 | Prototipo HTML y Excel de revisión con desglose hasta el origen | ○ | `src/generar_html.py`, `src/exportar_excel.py` |
| 4 | Validación: validador independiente y respuestas de contabilidad | ○ | `validacion/`, `docs/09-validacion-v<v>.md` |

Las preguntas para contabilidad se gestionan en [08-preguntas-contabilidad.md](08-preguntas-contabilidad.md).
