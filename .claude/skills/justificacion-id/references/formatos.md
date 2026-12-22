# Formatos de los documentos del proyecto

Todos en español. Las fechas de los registros en ISO (`2026-12-22`); en el texto, `22-dic-2026`. Las horas, en Europe/Madrid (`scripts/hora_madrid.py`).

## Índice

1. Decisión (`docs/decisiones.md`)
2. Regla (`docs/06-reglas-contabilidad.md`)
3. Pregunta (`docs/08-preguntas-contabilidad.md`)
4. Correo de preguntas
5. Bitácora (`claude/NOTES-LOG*.md`)
6. Registro de versiones (`artifacts/README.md`)
7. Informe de validación (`docs/09-validacion-v<v>.md`)
8. Mensajes de commit

## 1. Decisión

Una fila por decisión, con ID correlativo que nunca se reutiliza:

```markdown
| ID | Fecha | Estado | Decisión | Motivo |
|---|---|---|---|---|
| D-005 | 2026-12-18 | aceptada | Gasto externo = solo cuentas del grupo 6 (hoy 607, 623 y 629). Regla RC-01 | Regla fijada por el responsable: «coger solo las cuentas del grupo 6» |
```

Estados: **propuesta** (la propone Claude y espera al responsable), **aceptada**, **descartada**. Al aceptar o descartar, cambia el estado y deja la fecha original; si conviene, añade la fecha del cambio: `aceptada (22-dic-2026)`. Una decisión descartada no se borra.

## 2. Regla

```markdown
| ID | Regla | Origen |
|---|---|---|
| RC-01 | **Coger solo las cuentas del grupo 6.** … | Responsable, 18-dic-2026 · D-005 |
```

RC-nn para gastos externos, RP-nn para personal. Cada regla remite a su decisión. Si una regla cambia, se actualizan la regla y la decisión.

## 3. Pregunta

Resumen (una fila por pregunta) y detalle (un bloque por pregunta):

```markdown
| ID | Tema | Prioridad | Estado | Enviada | Respondida |
|---|---|---|---|---|---|
| P-04 | % de imputación parcial | alta | abierta | | |

### P-04 · % de imputación parcial
- **Pregunta:** ¿Se imputa al proyecto el 100 % de todos los gastos del grupo 6? Si alguno es parcial, ¿cuál, con qué % y dónde consta?
- **Contexto:** la guía CDTI exige reflejar el % exacto; el extracto no tiene esa columna.
- **Para qué:** el importe imputable. Mientras tanto se supone el 100 %.
- **Respuesta:**
```

Prioridad: **alta** (bloquea el siguiente paso), **media** (necesaria antes de validar), **baja** (mejora). Estados: **abierta** → **enviada** (con fecha, cuando el correo ha salido de verdad) → **respondida** (con fecha y la respuesta en el detalle) → **cerrada** (la respuesta ya está aplicada en código o documentación).

## 4. Correo de preguntas

Archivo en `docs/` (p. ej. `docs/AA.MM.DD-preguntas.md`), con una cabecera que diga si está enviado y cómo se corresponde con `docs/08`, y luego la lista:

```markdown
1. **Totales de control.** ¿Cuadran con vuestras cifras las 3.735 h de personal de 2026 (832 en la actividad 1, …) y los 33.328,69 € de gasto en cuentas del grupo 6 del Dep 310 / Sub 352?
2. **Asiento 5394 incompleto.** Del asiento 5394 (15-oct-2026, PB, factura 29-2026), en el extracto solo aparece la línea 3 (607, 10.612,50 € al debe), y el extracto descuadra exactamente en ese importe. ¿Sus otras líneas están en otro departamento? ¿Podéis enviarnos el asiento completo?
```

Reglas: el punto *n* es la pregunta P-*n*; primero el contexto con cifras y referencias, después la pregunta; preguntas abiertas que no presupongan la respuesta; sin jerga del repositorio (contabilidad no conoce «RC-01» ni «D-005»). Si se adjunta un artefacto, que sea la versión vigente.

## 5. Bitácora

```markdown
# NOTES-LOG · <título de la sesión o del hilo>

<Qué es la bitácora, de qué hilo o sesión, horas en Europe/Madrid.>

## Estado actual y cómo seguir

- **Paso del plan:** …
- **Versión vigente de los artefactos:** …
- **Pendiente del responsable:** …
- **Pendiente de contabilidad:** …
- **Para repetir lo último:** comandos.
- **Siguiente paso técnico:** …

## Entradas

### 2026-12-22 09:36 · Fusión y v0.2
- Responsable: <qué pidió, en una frase>.
- <Qué se hizo: archivos, comandos, resultados con cifras.>
- <Decisiones (D-nn) o preguntas (P-nn) que salieron.>
```

Las entradas van en orden cronológico, al final. Si una entrada anterior resultó incorrecta, no la reescribas: añade una nueva que lo corrija y diga qué cambia.

## 6. Registro de versiones

```markdown
| Versión | Fecha (Madrid) | Commit | Personal (€) | Gasto externo (€) | Total (€) | Archivos | Notas |
|---|---|---|---:|---:|---:|---|---|
| 0.2 | 2026-12-22 09:37 | `e5d0940` | 74.700,00 | 33.328,69 | 108.028,69 | [HTML](v0.2/…) · [Excel](v0.2/…) | Qué cambia respecto a la anterior |
```

La genera el script de publicación. Las notas dicen qué cambia y, si sustituye a otra versión, a cuál y por qué.

## 7. Informe de validación

Generado por el validador (`--informe`): resultado (OK · avisos · fallos), cifras de referencia recalculadas y una tabla por bloque con el detalle. Tras la marca `<!-- Fin de la parte generada… -->` van las conclusiones escritas a mano, que se conservan al regenerar:

```markdown
## Conclusiones (22-dic-2026)

**<Veredicto en una frase.>** <Qué cuadra, con cifras.>

**Avisos:** <uno por aviso: qué es, si afecta o no al artefacto, pregunta asociada.>

**Acciones:**
- [ ] <Acción, responsable.>
```

## 8. Mensajes de commit

Primera línea en español, en imperativo o nominal, que diga qué cambia («Artefactos v0.2 desde el origen corregido»). Después, viñetas por archivo o grupo de archivos. Termina con las líneas de atribución que indique el entorno.
