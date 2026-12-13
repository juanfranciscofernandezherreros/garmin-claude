# Informe de auditoría independiente

- **Spec**: 0098-importar-pdf-entrenamientos
- **Commit auditado**: 3a7986ae1a00c5744d2f7ab36d028289fd9ed142
- **Commit anterior**: ninguno
- **Auditor**: Codex
- **Estado**: corregir
- **Riesgo**: crítico
- **Justificación del riesgo**: la funcionalidad escribe y programa entrenamientos en Garmin y añade persistencia local de importaciones y publicaciones. Se revisaron las barreras de confirmación, idempotencia, aislamiento, privacidad, interpretación, interfaz y documentación.
- **Nivel de auditoría**: independiente
- **Veredicto**: BLOQUEADA
- **Ciclos de corrección**: 0
- **Verificación final**: no
- **CI**: omitida por la instrucción expresa de la spec 0098; no se ejecutó `comprobar.py ci`.
- **Fecha**: 2026-12-13

## Alcance y método

Partí de `specs/0098-importar-pdf-entrenamientos/handoff.md`. El handoff pasa `comprobar.py transferencia`; la rama es `feature/0098-importar-pdf-entrenamientos`, el árbol estaba limpio antes de esta auditoría y el `HEAD` auditado es el commit completo indicado arriba. Revisé la constitución, `AGENTS.md`, las reglas `sdd.md`, `git.md`, `privacidad.md` y `pasar-a-main.md`, `CLAUDE.md`, `specs/README.md`, los artefactos de diseño y el diff de la rama. No leí `.env`, `.garmin_tokens`, `data/`, la base real, ni contacté Ollama o Garmin reales. Solo este `audit.md` se modifica.

El handoff y la spec describen la lectura por reglas fijas para la notación habitual y Ollama como respaldo. El registro de la spec aún dice que el cambio de plan está pendiente de confirmación. El propietario aclara en esta conversación que se trata de un desarrollo dentro del diseño aprobado, no de un cambio de diseño; tomo esa aclaración como resolución de la discrepancia de alcance y dejo constancia para corregir el registro documental en la fase de cierre. El propietario también confirma que comprobó personalmente que el flujo se sincroniza con Garmin; registro esa confirmación como evidencia de SC-003, sin presentarla como una prueba repetida por el auditor.

## Comprobaciones

| Comprobación | Obligatoria | Resultado | Motivo |
|---|---|---|---|
| ci | sí | omitida | La spec 0098 excluye expresamente `comprobar.py ci` y las suites generales. La puerta de auditoría exige CI obligatoria; queda pendiente y bloquea la aprobación. |
| transferencia | no | superada | `.venv\Scripts\python.exe comprobar.py transferencia specs/0098-importar-pdf-entrenamientos/handoff.md`: `transferencia: OK`. |
| backend focalizado | no | superada | Con `PYTHONPATH=backend`: importador 22, publicación 9 y contrato API 7; 38 pruebas en OK. |
| Vitest focalizado | no | superada | `npm run test -- tests/unit/features/entrenamientos/EntrenamientosPage.test.tsx`: 14 pruebas en OK. |
| Playwright focalizado | no | omitida | Intenté `npm run test:e2e -- tests/e2e/entrenamientos-pdf.spec.ts`; Playwright no pudo abrir `127.0.0.1:5290` (`EACCES`), incluso tras solicitar ejecución elevada. No se cuenta como superada. |
| `comprobar.py specs` | no | fallida | `specs` y `reglas` dieron OK, pero `docs` informó que `docs/ingenieria-inversa.html` no está alineado con las specs y el código. `git` dio OK. |
| revisión estática | no | superada | Revisados endpoints, límites, repositorio, esquema, parser, Ollama local, serialización Garmin, publicación, UI, pruebas, documentación y tareas. No se probaron servicios reales. |
| revisión visual y axe | no | omitida | No repetí la revisión visual en esta auditoría. El handoff declara la revisión focalizada previa; el intento Playwright de esta auditoría no arrancó por EACCES. |
| SC-003 con Garmin real | no | superada | El propietario confirma en esta conversación que verificó personalmente que el flujo se sincroniza con Garmin. El auditor no repitió la operación; la spec aún conserva 0098/P4 sin actualizar en el commit auditado. |

## Comentario sobre qué está probado

Las pruebas en OK demuestran que los casos cubiertos funcionan con PDFs inventados, dobles de IA y Garmin, y una base efímera para el contrato. En concreto, pasaron 22 pruebas del importador, 9 de publicación, 7 de API/aislamiento y 14 de la página React. Esto verifica los flujos locales y el contenido enviado al doble de Garmin. Además, el propietario confirma que verificó personalmente el flujo con Garmin real; el auditor no repitió esa operación y la spec aún conserva 0098/P4 en el commit auditado. El handoff informa de Playwright y axe previos; en esta auditoría el intento de Playwright no arrancó, así que no lo cuento como repetido ni superado aquí.

## Hallazgos

| ID | Gravedad | Fichero y líneas | Descripción | Evidencia | Impacto | Resolución | Estado |
|---|---|---|---|---|---|---|---|
| A-001 | P2 | `specs/0098-importar-pdf-entrenamientos/spec.md:153,166`; `backend/app/services/importador_pdf_entrenamientos.py:388-397`; `backend/app/services/notacion_entrenamientos.py` | La nota de la spec dice que el cambio de lectura está pendiente de aprobación, mientras el propietario aclara que el parser de notación habitual con Ollama de respaldo es desarrollo dentro del diseño aprobado, no un cambio de diseño. | El código aplica reglas fijas a notación reconocida y reserva Ollama para el contenido no reconocido. La aclaración del propietario resuelve la discrepancia de alcance; no cambia el código ni el comportamiento auditado. | La nota pendiente de la spec y el handoff pueden inducir a pensar que falta una aprobación de diseño que el propietario ya ha aclarado. | Aceptado según la aclaración expresa del propietario; Claude debe alinear la nota de la spec en la fase documental, fuera de esta auditoría de solo `audit.md`. | aceptado |
| A-002 | P2 | `specs/0098-importar-pdf-entrenamientos/plan.md:74`; `specs/0098-importar-pdf-entrenamientos/tasks.md:T021`; `backend/app/services/publicacion_entrenamiento.py:36-45,83-90` | El plan permite reintentar únicamente la programación usando el ID ya subido si falla la programación. La implementación devuelve el estado persistido `creado_sin_programar` para una clave repetida y no vuelve a llamar a `programar`; tampoco expone una operación de reintento de programación. | `_guardado()` retorna el resultado previo; `_enviar()` solo llama a `programar()` una vez. La prueba focalizada repite la petición y confirma que no duplica la subida, pero no verifica reintento de programación. | No se puede recuperar desde la funcionalidad un fallo transitorio de programación; se deriva a programación manual en Garmin, desviándose del plan aprobado. | Añadir una acción idempotente para reintentar solo la programación del `garmin_workout_id` guardado y una prueba que demuestre que no vuelve a subir. | abierto |
| A-003 | P2 | `backend/app/services/importador_pdf_entrenamientos.py:25,58-60,348-375` | El texto de cada casilla se trunca silenciosamente a 2.000 caracteres. No se añade aviso cuando se alcanza el límite, y la sesión puede quedar publicable con los pasos extraídos solo del prefijo. | `Casilla.texto` aplica `[:MAXIMO_TEXTO_CASILLA]`; el resultado se usa para interpretar pasos y decidir `publicable`, sin detectar truncamiento. | Un entrenamiento largo puede presentarse y publicarse incompleto sin que la persona sepa que se omitió el final de la casilla. | Rechazar o marcar como ambiguas las casillas truncadas, o procesarlas completas con límites seguros; añadir una prueba con contenido que supere el límite. | abierto |
| A-004 | P2 | `backend/app/services/importador_pdf_entrenamientos.py:348-375`; `backend/app/integrations/ollama_local.py:54-62` | La validación de evidencia literal se aplica a los pasos, pero no al nombre ni a la clasificación del deporte devueltos por Ollama. | El esquema JSON requiere `nombre` y `deporte`, pero `_sesion()` copia el nombre del modelo y confía en su clasificación sin contrastarlos con evidencia. | El riesgo se limita a casillas no reconocidas por las reglas fijas y procesadas por el fallback IA. | El propietario indica que Ollama no es relevante para el cierre de esta funcionalidad; se acepta como limitación del fallback y no se añade trabajo de Ollama al ciclo de cierre. | aceptado |
| A-005 | P2 | `docs/ingenieria-inversa.html`; `comprobar.py specs` | La comprobación de documentación falla en el commit auditado: el HTML generado no coincide con las specs y el código, aunque T026 está marcada como completada. | Ejecuté `comprobar.py specs`: `docs: 1 error(es)` con la indicación de regenerar `docs/ingenieria-inversa.html`. | La documentación versionada no refleja de forma verificable el estado actual y la fase de cierre marca como verificada una tarea que ya no pasa su control. | Regenerar el artefacto con `docs/generar.py` y volver a ejecutar la comprobación de documentación; actualizar el registro de tarea según el resultado. | abierto |
| A-006 | P2 | `backend/app/integrations/garmin_entrenamientos.py:11,43-50` | Para pasos por distancia sin ritmo se calcula `estimatedDurationInSecs` suponiendo 360 segundos por kilómetro. Esa estimación no procede del PDF ni se muestra en la vista previa. | `RITMO_SUPUESTO = 360` alimenta `_segundos()` y el valor resultante se envía al `RunningWorkout` de Garmin. | Garmin recibe una duración estimada inventada que puede mostrarse como propiedad del entrenamiento, pese a que la sesión no incluya ese ritmo. | Evitar la estimación fija o hacerla explícita y revisable antes de confirmar; añadir cobertura para sesiones por distancia sin ritmo. | abierto |

## Instrucciones para Claude Code

Claude debe leer este informe y la spec antes de corregir. En la rama actual, seguir el ciclo de corrección de la auditoría y actualizar el handoff al terminar:

- El propietario ya confirmó que probó el flujo con Garmin real; registrar SC-003 y cerrar 0098/P4 como verificados por el propietario. No afirmar que Codex repitió esa prueba.
- El propietario aclaró que el parser de notación habitual con Ollama de respaldo forma parte del diseño aprobado. Alinear la nota pendiente de confirmación en `spec.md`; no rediseñar el parser.
- No añadir Ollama como condición de cierre ni ampliar su alcance; A-004 queda aceptado por el propietario.
- Corregir A-002: permitir reintentar solo la programación del `garmin_workout_id` ya guardado; probar que el reintento no vuelve a subir el entrenamiento.
- Corregir A-003: no permitir que el límite de texto por casilla produzca una sesión publicable incompleta sin aviso; añadir una prueba focalizada.
- Corregir A-005: regenerar `docs/ingenieria-inversa.html` con `docs/generar.py` y dejar `comprobar.py specs` en OK.
- Resolver A-006 sin inventar ni ocultar la duración estimada. No asumir 360 s/km; si el DTO de Garmin exige una estimación que no puede derivarse de los pasos explícitos dentro del alcance aprobado, detenerse y pedir decisión al propietario.
- Mantener 0098/P6 (duplicados al volver a importar el mismo PDF) como pendiente fuera de alcance; no ampliar la funcionalidad sin aprobación.
- Respetar la exclusión registrada de `comprobar.py ci` y de las suites generales. No ejecutar CI ni sincronizar Garmin. Como la puerta de auditoría exige CI, no marcar el informe como aprobado mientras esa comprobación siga omitida; dejar el bloqueo señalado para decisión del propietario.
- Ejecutar únicamente las pruebas focalizadas aprobadas para 0098 y registrar con precisión qué pasó y qué quedó pendiente. No cerrar tareas sin evidencia.

## Veredicto

`BLOQUEADA`: el propietario aclaró que el parser de notación habitual con Ollama de respaldo está dentro del diseño aprobado; A-001 queda aceptado y no bloquea por alcance. Siguen abiertos hallazgos P2 y `comprobar.py specs` detecta documentación desalineada. La comprobación obligatoria `ci` no se ejecutó por la exclusión registrada en la spec 0098. Las 38 pruebas focalizadas de backend y las 14 pruebas Vitest sí pasaron; Playwright no llegó a iniciar por `EACCES` en el puerto local. El propietario confirma haber verificado Garmin real; el auditor no repitió esa operación. Este informe no autoriza integración ni publicación.
