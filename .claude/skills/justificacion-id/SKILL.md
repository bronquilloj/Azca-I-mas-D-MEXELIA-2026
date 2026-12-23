---
name: justificacion-id
description: Método de trabajo para proyectos de justificación de gasto de I+D (CDTI, FEDER, contabilidad separada) en los que se calcula el coste de personal y el gasto externo imputable a partir de Excel de contabilidad (imputación de horas, extracto del diario) y se entrega un prototipo o un Excel a contabilidad para validarlo. Úsalo siempre que haya que publicar o validar una versión de los artefactos, aplicar una respuesta de contabilidad, registrar una decisión de criterio o una pregunta para contabilidad, preparar el correo de preguntas, cerrar un intercambio en la bitácora (NOTES-LOG) o arrancar un proyecto nuevo de justificación, aunque no se nombre el skill. También cuando se hable de totales de control, asientos, cuentas del grupo 6, base imponible, % de imputación, trazabilidad CDTI o auditor ROAC en un repositorio con docs/decisiones.md o docs/08-preguntas-contabilidad.md.
---

# Justificación de gasto de I+D

Un proyecto de este tipo convierte dos fuentes de contabilidad (las horas del personal y el extracto del diario del centro de coste del proyecto) en un importe justificable, y lo pone delante de contabilidad para que lo valide antes de preparar la cuenta justificativa. Lo que se entrega lo revisará después un auditor (ROAC), así que cada cifra tiene que poder explicarse y rastrearse hasta su origen.

El método existe para que eso sea cierto en todo momento, también cuando el trabajo se reparte entre sesiones, personas o entornos (Claude Web, Claude Code). Sus piezas:

- **Trazabilidad**: cada importe conserva su origen (celda de horas, o asiento, línea y fila del extracto). No es una preferencia: lo exige el CDTI.
- **Criterio explícito**: ninguna regla de cálculo se aplica sin estar escrita (`docs/06`) y sin una decisión con estado (`docs/decisiones.md`). Lo que no se sabe se pregunta a contabilidad con un ID (`docs/08`) y, mientras tanto, se marca como supuesto.
- **Totales de control antes de construir**: quien conoce los datos cuadra las cifras antes de que se monte nada encima.
- **Versiones que no se tocan**: cada entrega es una versión nueva, registrada y validada por un comprobador independiente del código que la generó.
- **Memoria escrita**: una bitácora con fecha y hora, y un «Estado actual» que permite retomar el trabajo sin releer la conversación.

Lo específico de cada proyecto (rutas, nombres de archivo, anualidad, departamento, quién es el responsable) está en su `CLAUDE.md`. Léelo primero: este skill da el procedimiento y `CLAUDE.md` los datos.

## Antes de nada: estado real, no supuesto

Los estados de este método (una pregunta «enviada», una versión «registrada», una decisión «aceptada») son afirmaciones que alguien leerá como hechos. Cambia un estado solo cuando haya ocurrido lo que dice: una pregunta pasa a «enviada» cuando el responsable confirma que el correo ha salido, no cuando el texto está listo. Si no lo sabes, pregunta. Un estado falso en `docs/` se propaga a los artefactos generados desde ahí y ya no se puede corregir en una versión registrada.

## Los cinco procedimientos

Elige el que corresponde a la petición. Varios pueden encadenarse (aplicar una respuesta suele terminar en publicar una versión y cerrar el intercambio).

### 1. Arrancar un proyecto nuevo

Para un repositorio vacío o un proyecto de justificación que empieza.

1. Pregunta lo que falte para rellenar el contexto: proyecto, programa (CDTI, FEDER…), anualidad, centro de coste (departamento/subdepartamento o código del proyecto), archivos de origen disponibles, quién valida (contabilidad) y quién decide (responsable).
2. Copia las plantillas de `templates/` a su sitio (la tabla de `templates/README.md` dice dónde va cada una) y rellena los marcadores `{{…}}`. `CLAUDE.md` debe quedar corto: reglas y datos del proyecto, y una línea que remita a este skill para los procedimientos.
3. Los datos de origen no se versionan: deja `data/raw/` y `data/processed/` en `.gitignore` y un script de sincronización que los copie con nombres estables.
4. Primera entrada en la bitácora (procedimiento 5) y plan en `docs/03-plan.md` con los pasos: cargar → calcular → prototipo y Excel → validar con contabilidad.
5. Cuando llegue el paso del prototipo, construye los generadores del HTML y del Excel según `references/artefactos.md` (qué debe llevar cada uno y por qué) y copia `templates/src/publicar_version.py`, que publica cada versión en `artifacts/v<v>/`. No escribas código de carga ni de cálculo sin tener los Excel de origen: su forma decide el código.

### 2. Antes de implementar un módulo: totales de control

Antes de escribir el cálculo de un módulo nuevo (carga, personal, gasto externo…), calcula y enseña al responsable los totales que permiten cuadrarlo con lo que contabilidad ya conoce:

- horas por persona y actividad en la anualidad;
- gasto por cuenta (solo las que se van a imputar) y su total;
- el cuadre con los totales que traen los propios archivos (subtotales del Excel de horas, fila Total del extracto).

Escríbelos en `docs/05-totales-control-<anualidad>.md` y espera a que el responsable los dé por buenos antes de seguir. Si un subtotal del origen no cuadra con sus filas de detalle, no lo «arregles»: anótalo como aviso del origen y pregúntalo (procedimiento 3). Así se descubren errores de fórmula en los Excel de contabilidad que, de otro modo, se heredarían.

Las reglas contables habituales (qué cuentas se imputan, cómo se lee un asiento, qué queda fuera) están en `references/reglas-contables.md`, y los campos que exige el CDTI en `references/requisitos-cdti.md`.

### 3. Decisiones, preguntas y respuestas de contabilidad

Los formatos exactos están en `references/formatos.md`.

- **Decisión de criterio** (una fórmula, una exclusión, un supuesto): fila nueva en `docs/decisiones.md` con ID correlativo, fecha, estado (propuesta / aceptada / descartada), decisión y motivo. Si fija una regla de cálculo, llévala también a `docs/06-reglas-contabilidad.md` con su código (RC-nn, RP-nn) y su origen.
- **Pregunta para contabilidad**: fila en el resumen de `docs/08` (ID P-nn, tema, prioridad, estado «abierta») y bloque de detalle con pregunta, contexto, para qué y respuesta vacía. Mientras no haya respuesta, el cálculo usa un valor provisional marcado como supuesto en cada línea afectada, y el prototipo muestra cuánto importe depende de la pregunta.
- **Correo de preguntas**: un punto por pregunta, con el mismo número que su ID (punto 1 = P-01). Agrupar preguntas parece más limpio pero rompe la correspondencia al recibir las respuestas, y al resumir se pierden matices. Cada punto: título corto, contexto con las cifras y referencias (asiento, celda, cuenta) y la pregunta, en ese orden. Las preguntas no deben dar por hecho la respuesta. Guarda el texto en `docs/` y no cambies estados hasta que se envíe.
- **Respuesta recibida**: anótala en el detalle de la pregunta y en la columna «Respondida»; aplícala (regla en `docs/06`, decisión, código, test); pasa la pregunta a «cerrada» solo cuando el cambio está aplicado. Si cambian los totales, vuelve al procedimiento 2 antes de publicar.

### 4. Publicar y validar una versión

Toda entrega al responsable o a contabilidad es una versión nueva. Sigue los pasos en orden; los detalles del validador están en `references/validador.md`.

1. **Tests**: `pytest`. Si fallan, para y arréglalo o explica por qué.
2. **Publicar** con el comando del proyecto (p. ej. `python -m src.publicar_version <v> "<qué cambia>"`). Genera en `artifacts/v<v>/` el prototipo HTML y el Excel de revisión, con la etiqueta de versión, y añade una fila al registro con fecha, commit y totales. Haz commit del código antes de publicar, para que la fila apunte al commit que generó la versión. Si el proyecto aún no tiene generadores o `publicar_version`, constrúyelos primero (`references/artefactos.md`).
3. **Recalcular el Excel**: `python <skill>/scripts/recalcular_excel.py artifacts/v<v>/<libro>.xlsx`. Sin este paso las fórmulas no tienen valor y la validación falla (o, peor, contabilidad abre un libro sin cifras en algunos visores).
4. **Validar** con el validador independiente: `python -m validacion.validar --version <v> --informe`. Debe dar 0 fallos. Un aviso del origen (un error en los Excel de contabilidad) no bloquea la versión, pero tiene que estar preguntado en `docs/08`.
5. **Conclusiones** escritas a mano al final del informe `docs/09-validacion-v<v>.md`: qué ha cambiado respecto a la versión anterior, qué avisos quedan y de dónde vienen.
6. **Registrar**: plan (`docs/03`), bitácora (procedimiento 5) y commit.
7. **Revisar que no viajan datos que no deben**: los artefactos llevan datos embebidos. Si el origen se ha corregido (por ejemplo, una anonimización), la versión anterior sigue llevando el dato antiguo: dilo y, si hace falta, registra una decisión que indique qué versión sustituye a cuál.

Una versión registrada no se modifica, aunque tenga un error: se publica otra que la sustituye. Así el registro refleja exactamente lo que se entregó.

### 5. Cerrar un intercambio en la bitácora

Cada vez que un intercambio hace avanzar el proyecto (una decisión, un módulo, una versión, una respuesta), añade una entrada en la bitácora (`claude/NOTES-LOG*.md`) y actualiza su sección «Estado actual y cómo seguir».

- La hora sale de `python <skill>/scripts/hora_madrid.py`, no del reloj de la shell (en Git Bash, `TZ=… date` puede equivocarse).
- Entrada: `### AAAA-MM-DD HH:MM · Título corto`, con viñetas: qué pidió el responsable, qué se hizo (archivos, comandos, resultados con cifras) y qué decisiones o preguntas salieron, con sus IDs.
- «Estado actual» es lo primero que lee quien retoma: paso del plan, versión vigente, qué está pendiente y de quién, cómo repetir lo último y siguiente paso técnico. Reescríbelo entero si hace falta; no lo dejes desactualizado.
- Si el trabajo continúa en otro entorno (p. ej. de Claude Web a Claude Code), abre una bitácora nueva (`NOTES-LOG.2-local.md`) que remita a la anterior, y deja en la anterior solo un enlace.
- Actualiza `docs/03-plan.md` al cerrar un paso.
- Si el intercambio cambia lo que tiene que hacer el responsable, actualiza también `claude/WHATS-NOW.md` con el skill `whats-now`, en el mismo commit que la bitácora. Si el proyecto no tiene ese skill, sáltate este paso.

## Qué no hace este método sin permiso explícito

- Fusionar pull requests, reescribir el historial o borrar versiones registradas.
- Meter en `docs/` o en el código datos de origen más allá de cifras agregadas y ejemplos anonimizados.
- Copiar al repositorio nombres de personas que aparezcan en los datos, aunque vengan en el origen por error de anonimización: se señala el problema sin reproducir el dato.

## Recursos

- `references/reglas-contables.md`: grupo 6, base imponible, exclusiones (IVA, IRPF, acreedores, bancos), lectura de asientos y coste de personal. Léelo al definir o revisar reglas de cálculo.
- `references/requisitos-cdti.md`: campos obligatorios por apunte, trazabilidad e imputación parcial. Léelo al diseñar los avisos por línea.
- `references/formatos.md`: plantillas de decisión, pregunta, correo, bitácora, registro de versiones e informe. Léelo antes de escribir en cualquiera de esos documentos.
- `references/artefactos.md`: qué llevan el prototipo HTML y el Excel de revisión de cada versión, la arquitectura carga → cálculos → generadores y el contrato de `publicar_version`. Léelo al construir o cambiar los generadores.
- `references/validador.md`: cómo construir y usar el validador independiente. Léelo al crear el validador de un proyecto o al interpretar un informe.
- `templates/`: esqueletos para arrancar un proyecto (procedimiento 1), incluido `templates/src/publicar_version.py`.
- `scripts/hora_madrid.py`, `scripts/recalcular_excel.py`.
