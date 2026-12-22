# Lecciones de BIOREVIVAL que aplican a MEXELIA

Lo que costó aprender en BIOREVIVAL (diciembre de 2026) y conviene aplicar desde el primer día. Los procedimientos completos están en el skill `justificacion-id`; aquí solo está el porqué, con el caso concreto.

## Datos y origen

- **La forma del Excel decide el código.** La carga de BIOREVIVAL usa desplazamientos fijos dentro de cada bloque T-nn. En MEXELIA cada paquete tiene un número distinto de tareas: localiza las filas por su etiqueta (`TOTAL MEXELIA`, `PTn ·`, `n.m ·`) y comprueba la estructura, en vez de suponer posiciones.
- **Los subtotales del origen solo sirven para cuadrar.** Se imputan las filas de detalle (tareas) y los subtotales se usan como control. En BIOREVIVAL eso descubrió errores de fórmula en el Excel de contabilidad (P-11, P-12) que, de otro modo, se habrían heredado.
- **La anonimización del origen puede fallar.** En la v0.1 de BIOREVIVAL se coló el nombre de una persona física en el concepto de un asiento. Hubo que publicar una versión nueva y dejar constancia de que la anterior no debía enviarse (D-015). En MEXELIA ya hay un caso en «Control presupuestario»!A20.
- **Cada importe conserva su celda de origen** (`'Imputación de personal'!O10`) o su asiento y fila. El validador y el auditor lo comprueban.

## Estados y versiones

- **Un estado cambia solo cuando ha ocurrido lo que dice.** En BIOREVIVAL las preguntas aparecieron como «enviada» en la v0.2 sin que el correo hubiera salido. Como la v0.2 ya estaba registrada, hubo que publicar la v0.3 para corregirlo (D-018).
- **Una versión registrada no se toca** (D-013): si tiene un error, se publica otra que la sustituye y se deja una nota.
- **Commit antes de publicar**, para que la fila del registro apunte al commit que generó la versión.

## Herramientas en Windows

- **Hora de la bitácora:** usa `python <skill>/scripts/hora_madrid.py`. En Git Bash, `TZ=Europe/Madrid date` da una hora equivocada.
- **Excel generado con openpyxl:** sus fórmulas no traen valor hasta que se recalculan. Usa `scripts/recalcular_excel.py` (Excel por COM o LibreOffice) antes de validar o entregar.
- **Codificación:** algunos scripts de Python leen con cp1252 en Windows. Si sale mojibake («validaciÃ³n»), ejecuta con `PYTHONUTF8=1`. Para leer el Excel desde la consola: `PYTHONIOENCODING=utf-8`.

## Validación

- **Validador independiente** (D-014 de BIOREVIVAL): no importa nada de `src/`, relee los Excel de origen y ejecuta el JavaScript del HTML con Node. Así no repite los errores del código que comprueba. Ver `references/validador.md` del skill.
- **Totales de control antes de construir:** Bernardo los cuadra antes de que se monte nada encima. Los de `docs/05-totales-control-preliminares.md` son el punto de partida.

## Comunicación con contabilidad

- **Un punto del correo por pregunta**, con el mismo número que su ID. Agrupar preguntas rompe la correspondencia al recibir las respuestas (en BIOREVIVAL faltaron preguntas en el primer borrador del correo).
- **Las preguntas no dan por hecha la respuesta.** Mientras no llega, el cálculo usa un supuesto marcado y el prototipo muestra cuánto importe depende de cada pregunta.

## Específico de MEXELIA

- El Excel trae hojas auxiliares (Resumen, Control presupuestario, Coste persona y tarea, Presupuesto por tarea) que son **estimaciones**. La fuente de horas es solo la hoja «Imputación de personal» (D-003). Las demás sirven para contrastar, y ya muestran una discrepancia (P-08).
- La tarifa de 26,34 €/h es una **media presupuestada**, no un coste acreditado. El CDTI calcula el coste por persona con salario bruto, Seguridad Social a cargo de la empresa y horas de convenio (P-04, P-05).
