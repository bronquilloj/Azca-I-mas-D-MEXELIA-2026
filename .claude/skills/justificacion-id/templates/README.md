# Plantillas para arrancar un proyecto

Copia cada plantilla a su destino y sustituye los marcadores `{{…}}`. Lo que no se sepa todavía se deja como pregunta en `docs/08`, no se inventa.

| Plantilla | Destino | Notas |
|---|---|---|
| `CLAUDE.md` | `CLAUDE.md` | Corto: reglas y datos del proyecto. Los procedimientos están en el skill |
| `gitignore` | `.gitignore` | Datos de origen y copias de trabajo fuera del control de versiones |
| `docs/01-contexto.md` | `docs/01-contexto.md` | Proyecto, programa, anualidad, usuarios, alcance |
| `docs/03-plan.md` | `docs/03-plan.md` | Pasos con estado |
| `docs/06-reglas-contabilidad.md` | `docs/06-reglas-contabilidad.md` | Reglas de partida como **propuesta**: confirmarlas con el responsable |
| `docs/08-preguntas-contabilidad.md` | `docs/08-preguntas-contabilidad.md` | Incluye las preguntas que casi siempre hacen falta |
| `docs/decisiones.md` | `docs/decisiones.md` | Registro vacío con D-001 (datos no versionados) |
| `claude/NOTES-LOG.md` | `claude/NOTES-LOG.md` | Bitácora con «Estado actual» |
| `artifacts/README.md` | `artifacts/README.md` | Registro de versiones |
| `src/publicar_version.py` | `src/publicar_version.py` | Genérico: genera HTML y Excel en `artifacts/v<v>/` y añade la fila al registro. Ajusta `PROYECTO` y el contrato de su docstring. Se copia cuando ya existen los generadores (paso del prototipo) |

`docs/02-requisitos-cdti.md` se escribe a partir de `references/requisitos-cdti.md` y de la guía de la convocatoria; `docs/04-fuentes-de-datos.md` y `docs/05-totales-control-<anualidad>.md`, al cargar los datos (procedimiento 2).
