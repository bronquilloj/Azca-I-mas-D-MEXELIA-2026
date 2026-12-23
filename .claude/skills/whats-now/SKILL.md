---
name: whats-now
description: Mantiene `claude/WHATS-NOW.md`, una nota de una pantalla con las acciones que están pendientes del responsable humano del proyecto (decidir, revisar, enviar, confirmar), separadas de lo que espera a terceros y de lo que hace el agente. Úsalo cuando el usuario pregunte qué tiene pendiente, qué le toca o qué falta por su parte, o pida «WHATS-NOW» o un resumen de sus acciones pendientes. Úsalo también, sin que lo pida, al cerrar cualquier intercambio que cambie lo que el responsable tiene que hacer: una decisión propuesta o tomada, un borrador listo, un envío confirmado, una versión publicada o una respuesta recibida.
---

# WHATS-NOW: lo que está pendiente del responsable

La bitácora (`NOTES-LOG`) sirve a quien retoma el trabajo: cuenta qué se hizo y cómo seguir. `WHATS-NOW.md` sirve al responsable humano: le dice qué tiene que hacer él, ahora, en una pantalla. Sin esta nota, las peticiones de decisión quedan enterradas al final de respuestas largas del chat y se pierden entre sesiones.

La ruta es `claude/WHATS-NOW.md`, salvo que el `CLAUDE.md` del proyecto diga otra. Quién es el responsable también sale de `CLAUDE.md`.

## Formato

Parte de `templates/WHATS-NOW.md`. Tiene tres partes:

1. **Cabecera:** título con el nombre del responsable, la fecha y hora de la situación y un enlace a la fuente de detalle (el «Estado actual» de la bitácora).
2. **Dónde estamos:** una o dos frases sobre el hito o la versión vigente, más una línea sobre lo que espera a terceros.
3. **Acciones pendientes:** lista numerada. Si no hay ninguna, se sustituye por «Nada pendiente por tu parte» y qué hacer cuando llegue lo que se espera.

## Reglas

1. **Solo acciones del responsable.** Lo que espera a terceros va en una línea de «Dónde estamos». Lo que hará el agente solo aparece si condiciona al responsable («cuando me confirmes la fecha, paso las preguntas a enviada»).
2. **Cada acción es accionable sin leer nada más:**
   - empieza con un verbo en imperativo y un objeto concreto (archivo, ID, versión);
   - si hay que decidir, da las opciones y qué cambia con cada una, incluido el coste («las cifras no cambiarían»);
   - termina con lo que el agente necesita de vuelta («confírmame la fecha»).
3. **Primero lo que bloquea.** Ordena por lo que detiene el trabajo, no por antigüedad.
4. **Estado real.** No se lista como pendiente algo que el responsable ya hizo, ni se da por hecho algo que no ha confirmado. Cuando responde, su acción sale de la nota en ese mismo intercambio.
5. **Efectos colaterales a la vista.** Si una decisión del responsable deja algo en un estado dudoso (por ejemplo, aplazar una pregunta deja otras que dependían de ella), conviértelo en una acción de decisión en vez de resolverlo en silencio.
6. **Se reescribe entera.** No es un historial: el historial está en la bitácora y en git.
7. **Corta.** Una pantalla, unas 30 líneas como mucho. El detalle se enlaza, no se copia.
8. **Hora de un reloj fiable.** Usa el script de hora del proyecto si lo tiene (p. ej. `hora_madrid.py`). Si no, usa `date` y comprueba la zona horaria.
9. **Mismos límites de datos que el resto del repositorio.** IDs, rutas y cifras agregadas, sí; nombres de terceros, credenciales o datos de origen, no.
10. **Coherente con lo demás.**
    - Lo pendiente aquí coincide con el «Pendiente de …» del «Estado actual» de la bitácora. Si el proyecto tiene las dos cosas, se actualizan en el mismo commit.
    - Si la respuesta del chat termina con una pregunta al responsable, esa pregunta está también en la nota.

## Cuándo actualizarla

- El responsable pregunta qué tiene pendiente: reescríbela y resume en el chat.
- Al cerrar un intercambio que añade, cambia o resuelve una acción del responsable, por ejemplo:
  - una decisión queda en «propuesta»;
  - hay un borrador listo para enviar;
  - una versión publicada espera su revisión;
  - llega una respuesta de un tercero que exige criterio;
  - el responsable confirma algo y su acción desaparece.
- Si el intercambio no cambia nada de eso, no la toques.

## Procedimiento

1. **Reúne el estado** de las fuentes del proyecto:
   - el «Estado actual» de la bitácora y el plan;
   - las decisiones en «propuesta»;
   - los borradores sin enviar;
   - las versiones sin revisar;
   - las respuestas recibidas sin aplicar;
   - las preguntas que el agente dejó al responsable en el chat.
2. **Toma la hora** del reloj fiable.
3. **Reescribe la nota** desde la plantilla, aplicando las reglas.
4. **Compruébala:** `python <skill>/scripts/comprobar_whats_now.py [ruta]`.
   - Comprueba la cabecera, la fecha, la longitud, los marcadores sin rellenar, los enlaces rotos y que haya acciones o «Nada pendiente».
   - Los errores se corrigen.
   - Los avisos se revisan: son rutas entre comillas invertidas que no existen.
5. **Haz commit** junto con el cambio que la motiva, si el proyecto versiona `claude/`.
6. **En el chat, en una línea:** di que la nota está al día y cuál es la primera acción.

## Con otros skills

Si el proyecto tiene un skill de método con bitácora (p. ej. `justificacion-id`, procedimiento 5), esta nota se actualiza en el mismo paso en que se cierra el intercambio en la bitácora. Ese skill manda sobre qué estados existen y cuándo cambian; este solo decide cómo se le presentan al responsable.
