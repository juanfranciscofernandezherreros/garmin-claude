# Informe de auditoría independiente

- **Spec**: 0098-importar-pdf-entrenamientos
- **Commit auditado**: f01cf877f5f4a66000bf7279a781f9a2c041ef6d
- **Commit anterior**: 31bd9f13f6a06b390343e37ec680b67999338f2d
- **Auditor**: Codex
- **Estado**: verificada
- **Riesgo**: crítico
- **Justificación del riesgo**: la funcionalidad escribe y programa entrenamientos en Garmin y añade persistencia local de importaciones y publicaciones. Se revisaron las barreras de confirmación, idempotencia, aislamiento, privacidad, interpretación, interfaz y documentación.
- **Nivel de auditoría**: independiente
- **Veredicto**: APROBADA CON OBSERVACIONES
- **Ciclos de corrección**: 2
- **Verificación final**: sí
- **CI**: omitida por instrucción expresa del propietario; el commit 887ad3f hace no obligatoria la fila `ci` si se registra omitida con motivo. No se ejecutó `comprobar.py ci`.
- **Fecha**: 2026-12-13

## Alcance y método

En el ciclo de corrección 2 revisé `149092e` (A-006) y `887ad3f` (regla de CI), con `f01cf877f5f4a66000bf7279a781f9a2c041ef6d` como commit auditado. La prueba focalizada de A-006 confirma que el payload no contiene `estimatedDurationInSecs` cuando no hay duración derivable. `upload_workout` de la biblioteca instalada recibe un diccionario JSON. La aceptación del payload por Garmin real no se comprobó y no se contactó Garmin, conforme a la instrucción del propietario.

Partí de `specs/0098-importar-pdf-entrenamientos/handoff.md`. El handoff pasa `comprobar.py transferencia`; la rama es `feature/0098-importar-pdf-entrenamientos`, el árbol estaba limpio antes de esta auditoría y el `HEAD` auditado es el commit completo indicado arriba. Revisé la constitución, `AGENTS.md`, las reglas `sdd.md`, `git.md`, `privacidad.md` y `pasar-a-main.md`, `CLAUDE.md`, `specs/README.md`, los artefactos de diseño y el delta desde el commit auditado anterior. No leí `.env`, `.garmin_tokens`, `data/`, la base real, ni contacté Garmin real. No ejecuté `comprobar.py ci`. Durante la reauditoría solo se modificó este `audit.md`; por instrucción posterior del propietario se ajustaron `comprobar.py`, su prueba aislada y el criterio FR-005 para permitir CI omitida con motivo.

El propietario acepta A-001 y A-004. SC-003 y 0098/P4 constan ahora como verificados por el propietario; no repetí la publicación en Garmin. El propietario indica que `docs/ingenieria-inversa.html` se regenera al finalizar el desarrollo; por su instrucción no lo trato como hallazgo ni bloqueo aunque pudiera estar desalineado durante los cambios intermedios. A-005 queda fuera de los hallazgos de esta reauditoría.

## Comprobaciones

| Comprobación | Obligatoria | Resultado | Motivo |
|---|---|---|---|
| ci | no | omitida | El propietario indica que no se ejecute `comprobar.py ci` en 0098; la omisión queda registrada y la integración se realizará manualmente. |
| transferencia | no | superada | `.venv\Scripts\python.exe comprobar.py transferencia specs/0098-importar-pdf-entrenamientos/handoff.md`: `transferencia: OK`, ejecutado antes de la instrucción de no ejecutar más verificaciones. |
| prueba focalizada A-006 | no | superada | `PYTHONPATH=backend .venv\Scripts\python.exe -m unittest tests.unit.test_publicacion_entrenamiento.PublicarTest.test_solo_distancias_sin_ritmo_se_envia_sin_duracion`: 1 prueba OK; ejecutada antes de la instrucción global de no ejecutar más pruebas. |
| puerta de auditoría / regla CI | no | superada | `pruebas_auditoria.py`: escenarios aislados, incluido `ci` omitida con motivo; terminó en `pruebas de auditoría: OK`, antes de la instrucción global de no ejecutar más pruebas. |
| backend focalizado | no | superada | Con `PYTHONPATH=backend`: importador 23, publicación 12 y contrato API 8; 43 pruebas en OK. |
| Vitest focalizado | no | superada | `npm run test -- tests/unit/features/entrenamientos/EntrenamientosPage.test.tsx`: 15 pruebas en OK. |
| Playwright focalizado | no | superada | `GARMIN_E2E_PUERTO=5411 npm run test:e2e -- tests/e2e/entrenamientos-pdf.spec.ts`: 9 pruebas en OK, con Garmin simulado y axe en escritorio/móvil y ambos temas. |
| contrato OpenAPI | no | superada | `.venv\Scripts\python.exe comprobar.py contrato`: 20 rutas v1, `contrato: OK`. |
| A-005 / ingeniería inversa | no | omitida | No se evalúa como hallazgo de acuerdo con la instrucción del propietario: `docs/ingenieria-inversa.html` se regenera al finalizar el desarrollo. |
| revisión estática | no | superada | Revisados aislamiento de la nueva ruta de reprogramación, transición de estados, bloqueo de casillas largas y duración calculada sin ritmo supuesto. No se probaron servicios reales. |
| SC-003 con Garmin real | no | superada | El propietario confirma que verificó el flujo con Garmin real; el auditor no repitió la operación. |

## Comentario sobre qué está probado

Pasaron 43 pruebas focalizadas del backend, 15 de Vitest y 9 de Playwright; estas últimas prueban Garmin simulado y axe, no Garmin real. SC-003 figura actualizado según la confirmación del propietario. No se ejecutó la matriz CI por instrucción expresa.

## Hallazgos

| ID | Gravedad | Fichero y líneas | Descripción | Evidencia | Impacto | Resolución | Estado |
|---|---|---|---|---|---|---|---|
| A-001 | P2 | `specs/0098-importar-pdf-entrenamientos/spec.md:153,166`; `backend/app/services/importador_pdf_entrenamientos.py:388-397`; `backend/app/services/notacion_entrenamientos.py` | La nota de la spec dice que el cambio de lectura está pendiente de aprobación, mientras el propietario aclara que el parser de notación habitual con Ollama de respaldo es desarrollo dentro del diseño aprobado, no un cambio de diseño. | El código aplica reglas fijas a notación reconocida y reserva Ollama para el contenido no reconocido. La aclaración del propietario resuelve la discrepancia de alcance; no cambia el código ni el comportamiento auditado. | La nota pendiente de la spec y el handoff pueden inducir a pensar que falta una aprobación de diseño que el propietario ya ha aclarado. | Aceptado expresamente por el propietario; se conserva como observación y no requiere trabajo para esta auditoría. | aceptado |
| A-002 | P2 | `backend/app/api/v1/entrenamientos_pdf.py:57-63`; `backend/app/services/publicacion_entrenamiento.py:71-94`; `backend/app/repositories/entrenamientos_pdf.py:127-135`; pruebas focalizadas | Corregido en el ciclo 1: la API ofrece reintentar solo la programación de una publicación `creado_sin_programar` con la clave y el ID de Garmin guardados. La reserva es atómica y queda filtrada por usuario. | 12 pruebas de publicación incluyen fallo repetido de programación, idempotencia, clave ausente y resultado incierto; 8 de contrato cubren el reintento con PostgreSQL efímero, aislamiento de otro usuario y ausencia de segunda subida; Vitest confirma que la UI no vuelve a llamar `publicarSesion`. | El reintento recupera el caso de fallo transitorio sin duplicar la creación. | Implementado y verificado en `b1fb35a` y commits siguientes; no vuelve a subir. | corregido |
| A-003 | P2 | `backend/app/services/importador_pdf_entrenamientos.py:25,58-65,360-365,400-404`; `backend/tests/unit/test_importador_pdf_entrenamientos.py:197-204` | Corregido en el ciclo 1: el texto completo ya no se trunca antes de interpretarse. Si supera los 2.000 caracteres, se muestra un aviso y la sesión queda no compatible/no publicable; si la notación no es reconocida, no se envía un prefijo a Ollama. | La prueba focalizada `test_una_casilla_demasiado_larga_no_se_puede_crear` pasa dentro de las 23 pruebas del importador. | El límite ya no permite publicar silenciosamente solo el prefijo del entrenamiento. | Implementado y verificado en `b1fb35a` y commits siguientes. | corregido |
| A-004 | P2 | `backend/app/services/importador_pdf_entrenamientos.py:348-375`; `backend/app/integrations/ollama_local.py:54-62` | La validación de evidencia literal se aplica a los pasos, pero no al nombre ni a la clasificación del deporte devueltos por Ollama. | El esquema JSON requiere `nombre` y `deporte`, pero `_sesion()` copia el nombre del modelo y confía en su clasificación sin contrastarlos con evidencia. | El riesgo se limita a casillas no reconocidas por las reglas fijas y procesadas por el fallback IA. | El propietario indica que Ollama no es relevante para el cierre de esta funcionalidad; se acepta como limitación del fallback y no se añade trabajo de Ollama al ciclo de cierre. | aceptado |
| A-006 | P2 | `backend/app/integrations/garmin_entrenamientos.py:75-96`; `backend/tests/unit/test_publicacion_entrenamiento.py:133-138` | Corregido en el ciclo 2: si los pasos no permiten derivar tiempo, el cuerpo de subida elimina `estimatedDurationInSecs` en vez de enviar 0 o inventar 1 segundo. | La prueba focalizada con un grupo de repeticiones formado solo por pasos de distancia sin ritmo confirma que el diccionario enviado no contiene el campo. La subida de producción usa `upload_workout(dict)`, cuyo método acepta un cuerpo JSON. | Se respeta FR-005: no se inventa una duración ausente en el PDF. La aceptación por Garmin real de este payload no se probó por instrucción del propietario. | Implementado en `149092e`; la prueba focalizada pasó antes de la instrucción global de no ejecutar más pruebas. Sin cambios pendientes para A-006. | corregido |

## Instrucciones para Claude Code

Claude debe leer este informe y la spec antes de continuar. Resultado de la reauditoría del ciclo 2: A-006 está corregido y el commit `887ad3f` hace opcional la fila `ci` cuando se omite con motivo. Los P2 A-001 y A-004 siguen aceptados por el propietario; A-002 y A-003 están corregidos; A-005 queda excluido por decisión del propietario.

**Ciclo 2 completado:** A-006 se corrige omitiendo `estimatedDurationInSecs` del payload cuando no hay tiempo derivable. Se auditó también `887ad3f`: CI puede declararse omitida con motivo y ya no bloquea esta puerta. No se repitió ni se añadió ninguna prueba después de la instrucción global del propietario de no ejecutar pruebas sin autorización manual.

- El propietario ya confirmó que probó el flujo con Garmin real; registrar SC-003 y cerrar 0098/P4 como verificados por el propietario. No afirmar que Codex repitió esa prueba.
- El propietario aclaró que el parser de notación habitual con Ollama de respaldo forma parte del diseño aprobado; A-001 queda aceptado y no requiere trabajo de cierre.
- No añadir Ollama como condición de cierre ni ampliar su alcance; A-004 queda aceptado por el propietario.
- A-002 y A-003 están corregidos en el ciclo 1, con pruebas focalizadas superadas.
- A-005 no es hallazgo ni bloqueo por decisión del propietario; regenerar `docs/ingenieria-inversa.html` al finalizar el desarrollo.
- A-006 queda corregido en `149092e`; la prueba focalizada correspondiente pasó antes de la instrucción global del propietario.
- Mantener 0098/P6 (duplicados al volver a importar el mismo PDF) como pendiente fuera de alcance; no ampliar la funcionalidad sin aprobación.
- No ejecutar `comprobar.py ci`, suites generales ni Garmin real. La CI omitida con motivo no bloquea la auditoría; el propietario integrará manualmente cuando finalice el desarrollo.
- Ejecutar únicamente las pruebas focalizadas aprobadas para 0098 y registrar con precisión qué pasó y qué quedó pendiente. No cerrar tareas sin evidencia.

## Veredicto

`APROBADA CON OBSERVACIONES`: A-001 y A-004 son P2 aceptados por el propietario; A-002, A-003 y A-006 están corregidos; A-005 no se considera hallazgo por decisión del propietario. La regla de CI de `887ad3f` permite registrar CI omitida con motivo y se probó con el validador aislado; no se ejecutó `comprobar.py ci`. La prueba focalizada de A-006 pasó antes de la instrucción global de no ejecutar más pruebas. No se probó en Garmin real el payload sin duración. La integración manual sigue dependiendo del «pásalo» del propietario.
