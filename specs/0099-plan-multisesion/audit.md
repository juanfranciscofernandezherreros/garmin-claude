# Informe de auditoría 0099

## Reauditoría adicional posterior a ff045be

- **Commit auditado**: `abd7eed` (HEAD de `feature/0099-plan-multisesion`), incluyendo `23a2e57`, `4f1699d` y los cambios de verificación posteriores.
- **Alcance**: revisión estática de los cambios posteriores a `ff045be`, pruebas nuevas y documentación de transferencia. La ingeniería inversa queda fuera por instrucción expresa y no constituye hallazgo.
- **Resultado**: no se han encontrado hallazgos nuevos ni regresiones en H09 o en el cálculo de cumplimiento.
- **Veredicto de esta reauditoría**: **APROBADA**.

### Evidencia

- H09: `RevisionSesion.tsx` da prioridad a la ficha de PLAN con estado `programada` frente a un pendiente `en_progreso`; mientras no conste ese estado, conserva «Actualizar estado» y no reenvía. La prueba añadida cubre ambos caminos y pasa: **17/17**.
- Cumplimiento: `plan_semana.py` usa `suyas[0].get("activityId")`, por lo que una pareja inequívoca sin identificador no provoca `KeyError` y conserva el cumplimiento sin inventar un identificador.
- Las pruebas nuevas de integración cubren migración, aislamiento, duplicados, envíos simultáneos, reintentos, reservas abandonadas, históricos sin detalle y varias sesiones por día; la revisión de sus dobles y fixtures es coherente con el contrato actualizado.
- La rama revisada es `feature/0099-plan-multisesion`, está limpia y mantiene activos `.githooks` (`pre-commit`, `commit-msg`, `pre-push`). No se han modificado ficheros de producción.

### Comprobaciones ejecutadas

| Comprobación | Resultado | Nota |
|---|---|---|
| Revisión estática de `ff045be..HEAD` | OK | Incluye H09, `plan_semana.py` y pruebas nuevas. |
| Prueba focalizada frontend H09 | OK | Vitest: 1 fichero, 17 pruebas. |
| Pruebas backend | Pendiente | `pytest` no está instalado en `.venv`; el intento alternativo con `unittest` no resuelve el paquete `app` con esa invocación. |
| Base real, Garmin real, `.env`, `data/` | No ejecutado | Prohibido por el alcance autorizado. |
| Ingeniería inversa | No ejecutado | Pendiente a propósito; no bloquea esta auditoría. |
| Push, merge | No ejecutado | No autorizados. |

La aprobación de esta reauditoría no cierra la spec ni autoriza integrar la rama: siguen siendo necesarias las comprobaciones pendientes y el cierre documental indicado en `handoff.md`.

- **Spec**: 0099-plan-multisesion
- **Commit auditado**: ff045bec98465aae1fc7b319e54a1df58be156ad
- **Commit anterior**: d20be64802fa4cb7fdf54fcf7fe5e473fc19e8f4
- **Auditor**: Codex
- **Estado**: corregir
- **Riesgo**: crítico
- **Justificación del riesgo**: persistencia de sesiones y escrituras externas que pueden duplicarse.
- **Nivel de auditoría**: independiente
- **Veredicto**: BLOQUEADA
- **Ciclos de corrección**: 2
- **Verificación final**: sí
- **CI**: pendiente por instrucción expresa del propietario
- **Fecha**: 2026-12-13

## Qué revisa el auditor

Revisión estática de la rama `feature/0099-plan-multisesion` desde la base del traspaso `5a2a3cb`. Se contrastaron el traspaso, las aprobaciones, los requisitos, el plan, las tareas, el modelo y el contrato de vistas con la migración, la reserva, el adaptador de Garmin, la recuperación, el cumplimiento y la presentación. Los escenarios siguientes se deducen del código. No se reprodujeron en ejecución.

### Segunda reauditoría (histórico de d20be64)

Revisión final del segundo ciclo según AGENTS.md. Se leyó el cambio de código `cc35c60b414b16b2a24818e940cae91d2aeb4edf` y el traspaso documental de `d20be64`. La marca de verificación final identifica la fase de auditoría. Las pruebas y la CI siguen pendientes. Las secciones de ciclos anteriores se conservan como historial.

- **H04 corregido.** En `backend/app/services/publicacion_entrenamiento.py:44-54,172-177`, la fase programando sin confirmación se comunica con `incierta`. Los esquemas y los títulos de RevisionSesion, EntrenamientosPage y Pendientes distinguen la incertidumbre del rechazo. El permiso de reintento ya no determina el aviso.
- **H06 corregido para los casos descritos.** En `backend/app/repositories/entrenamientos_pdf.py:130-141,158-175,276-294`, la reserva de programación vuelve a comparar el contenido normalizado dentro de la transacción, por usuario y fecha, excluyendo la propia clave y los fallos. Si dos filas equivalentes ya existen, cada una ve a la otra incluso sin huella persistida. Ninguna puede reservar. Para una misma fila permanece el control condicional por intento. Los históricos sin contenido no permiten comparar pasos.
- **H07 corregido.** En `backend/app/repositories/huella.py:9-19` se incluye el recuento por usuario de operaciones en curso caducadas. En el escenario descrito cambia la clave al siguiente acceso, incluso sin escritura. `dashboard_cache.py:67-99` reconstruye los datos y renueva la marca. Esto no implica actualización automática de una página abierta.
- **H08 corregido.** En `frontend/src/features/entrenamientos/RevisionSesion.tsx:60-65,194-210`, el enlace exige encontrar el identificador dentro de las sesiones o pendientes de la fecha. Mientras falta la ficha ofrece una recarga de lectura. El texto tras esa recarga tiene un problema distinto, H09.

### Primera reauditoría

Se revisaron las correcciones de `325672c` y la documentación de `88c3654` frente a T021–T027 y FR-005/006 ampliados. Las referencias de H01–H05 en la tabla describen el código original. «Corregido» significa que la lectura del cambio resuelve el caso señalado. Toda verificación en ejecución queda pendiente.

- **H01 corregido.** En `backend/app/integrations/garmin_entrenamientos.py:83-150` se aísla la preparación previa al envío y se valida el identificador. Un error de decodificación o una respuesta sin identificador válido ya no bastan para declarar un rechazo.
- **H02 corregido.** En `backend/app/repositories/entrenamientos_pdf.py:219-276` el cierre exige intento, fase y caducidad. Reservar un reintento incrementa el contador de forma condicional. Un cierre obsoleto pierde la carrera y el servicio detiene la operación.
- **H03 corregido.** En el mismo repositorio, líneas 164-208, una confirmación nueva bloquea y libera las reservas caducadas en fase reservada por origen o por contenido y día, dentro de la transacción. No libera envíos en curso.
- **H04 parcial.** PLAN distingue la incertidumbre en la proyección y la confirmación avisa si no cabe reintento. Persisten los rótulos contradictorios indicados en la tabla y el problema de caducidad H07.
- **H05 corregido.** En `backend/app/domain/calculations/plan_semana.py:49-72` se exige una sesión y una actividad para atribuir cumplimiento individual. Los totales se calculan aparte.

**Duplicados nuevos.** La huella normaliza deporte, pasos ordenados, condiciones, valores, ritmos y repeticiones sin usar el nombre. La reserva compara también las filas con contenido sin huella. El índice parcial por usuario, fecha y huella protege las altas concurrentes y la transacción revierte la inserción temporal del perdedor. La comparación en lectura sustituye al relleno de huellas propuesto inicialmente. Los históricos sin contenido no son comparables. H06 afecta a filas antiguas que sí conservan contenido.

**Traspaso.** El punto 3 de `handoff.md` afirma que las publicaciones anteriores sin programar conservan el reintento. La migración las deja en fase programando y el modelo exige creada para reintentar. Corregir el traspaso para que refleje esta decisión conservadora.

## Comprobaciones

| Comprobación | Obligatoria | Resultado | Motivo |
|---|---|---|---|
| ci | sí | omitida | El propietario pidió solo lectura. Queda pendiente. |
| transferencia y auditoría automáticas | sí | omitida | Sin ejecutar validadores por petición expresa. |
| SC-001 a SC-008 | sí | omitida | Sin migración, pruebas, navegador ni acceso a servicios en esta auditoría. La demostración previa con respuestas simuladas no valida el flujo completo. |

## Hallazgos

| ID | Gravedad | Fichero y líneas | Descripción | Evidencia | Impacto | Resolución | Estado |
|---|---|---|---|---|---|---|---|
| H01 | P1 | backend/app/integrations/garmin_entrenamientos.py:81-87,107-123 y backend/app/services/publicacion_entrenamiento.py:141-166 | Un error al interpretar la respuesta se considera rechazo seguro. | Si la subida devuelve nulo, acceder a `workoutId` lanza TypeError. También un error de decodificación JSON es ValueError. Ambos pasan por `_rechazo` aunque la escritura se haya realizado. | La creación queda fallida y admite otra clave. En programación se habilita un reintento que puede duplicar la cita. FR-006/007 y SC-003. | Separar los errores locales previos al envío. Tras enviar, exigir evidencia de rechazo y conservar la incertidumbre ante respuestas ilegibles. | corregido |
| H02 | P1 | backend/app/services/publicacion_entrenamiento.py:47-52,91-114 y backend/app/repositories/entrenamientos_pdf.py:188-198,214-236 | El cierre de una operación abandonada puede sobrescribir un intento nuevo. | Dos peticiones leen la misma fila caducada en fase creada. A la cierra, vuelve a reservar y pasa a programando. B cierra con su lectura antigua porque solo se exige en_progreso. La devuelve a creada y puede reservar otra vez mientras A espera respuesta. | Dos programaciones del mismo identificador. El cierre tampoco comprueba si la actualización tuvo efecto. FR-005/007 y SC-003. | Condicionar el cierre a la versión leída, fase y caducidad en la misma transacción. Si pierde la carrera, releer y detener el reintento. Vincular las transiciones al intento que las inició. | corregido |
| H03 | P1 | backend/app/domain/calculations/publicacion.py:8-14, backend/app/services/publicacion_entrenamiento.py:68-86,116-123 y backend/db/migrations/0099_plan_sesiones.sql:22-23 | Una reserva interrumpida antes de subir puede quedar bloqueada tras recargar. | Al caducar en reservada, la lectura calcula fallido y omite la operación de pendientes. La fila sigue en_progreso en las dos tablas. Otra clave para el mismo origen choca con los índices únicos y se informa de que ya se envió. | El usuario que perdió la clave anterior no puede repetir esa sesión importada aunque conste que nunca salió. FR-006. | Al recibir una nueva confirmación explícita, resolver atómicamente la reserva caducada del mismo usuario y origen solo si sigue en reservada. Mantener las consultas sin escrituras. | corregido |
| H04 | P2 | frontend/src/features/entrenamientos/RevisionSesion.tsx:25,175-178, EntrenamientosPage.tsx:17,46-49 y Pendientes.tsx:12,41-49 | Entrenamientos aún afirma que falta programar cuando se desconoce el resultado. | El servicio devuelve creado_sin_programar con mensaje de incertidumbre para la fase programando. Los tres títulos dependen del estado y muestran «sin programar» junto al mensaje contrario. | El usuario puede interpretar que debe programarla manualmente. FR-006/012. | Exponer una señal explícita de incertidumbre y usarla en los tres rótulos. No deducirla solo de puedeReprogramar, que también se desactiva por errores de persistencia. | corregido |
| H05 | P2 | backend/app/domain/calculations/plan_semana.py:59-70 | Una sesión con varias actividades compatibles recibe cumplimiento individual. | Con una carrera prevista y dos realizadas se asigna hecho con actividadId nulo. La rama sin_asignar solo se aplica cuando hay varias sesiones. | Se afirma una correspondencia individual ambigua en la ficha. FR-011. | Separar el total diario de la atribución individual. Exigir una única candidata en ambos sentidos para marcar la ficha como hecha. | corregido |
| H06 | P1 | backend/app/repositories/entrenamientos_pdf.py:153-162,261-276 y backend/db/migrations/0099_plan_sesiones.sql:26-30 | El reintento omite la protección por contenido entre filas preexistentes. | Si antes de añadir huella existen dos orígenes con igual usuario, fecha y pasos, uno programado y otro en creada tras rechazo, ambos conservan huella nula. El segundo admite reintento por clave sin consultar al primero. Dos filas en creada también pueden reservarse en paralelo. | Se puede programar dos veces la misma sesión aunque se bloqueen altas nuevas. FR-005 y SC-003. Riesgo condicionado a esos datos previos, cuya existencia no se ha consultado. | Antes de reservar programación, serializar por grupo y bloquear el reintento si existe otra fila equivalente no fallida. Aplicar la misma normalización a contenido sin huella, conservar filas y señalar la conciliación. Cubrir ambos escenarios con cero llamadas adicionales mientras haya conflicto. | corregido |
| H07 | P2 | backend/app/repositories/training_plan.py:45-53, backend/app/services/dashboard_cache.py:67-99 y backend/app/repositories/huella.py:7-14 | La caducidad de una operación no invalida las vistas. | Si se construye la caché con una operación en programando aún activa, PLAN la excluye. Tras cinco minutos sin escrituras, pendientes recalcula su incertidumbre pero ni la fecha del día ni el recuento ni la última modificación cambian. GET de vistas puede reutilizar la proyección anterior. | PLAN y Entrenamientos discrepan hasta otra invalidación. FR-007/009/012. | Hacer que la caché venza en el próximo abandono relevante y renovar la marca sin escrituras. Verificar con reloj simulado antes y después del umbral sin modificar filas. | corregido |
| H08 | P2 | backend/app/services/publicacion_entrenamiento.py:48-60, backend/app/repositories/training_plan.py:45-52, frontend/src/features/entrenamientos/RevisionSesion.tsx:182-189 y frontend/src/features/fichas/FichaSesion.tsx:116-122 | El aviso de duplicado puede enlazar a una ficha que todavía no existe en PLAN. | Una segunda confirmación con otra clave mientras la primera sigue activa recibe en_progreso e idSesionPlan. El enlace se muestra para cualquier estado salvo fallido, pero la lectura del plan excluye en_progreso. | En una fecha sin otras entradas ni actividades no se abre ninguna ficha. Si hay otras entradas se abre el día sin la sesión solicitada. La protección frente a la doble subida sigue activa. | Mientras esté en curso, dirigir a Publicaciones pendientes y ofrecer actualizar el estado mediante lectura. Mostrar Ver en PLAN cuando la entrada esté disponible. | corregido |
| H09 | P2 | frontend/src/features/entrenamientos/RevisionSesion.tsx:63-92,209-231 y usePublicaciones.ts:15-22 | Corrección parcial. El mensaje de envío puede sobrevivir a una actualización con la ficha ya programada. | Pendientes y vistas se refrescan en paralelo. Si pendientes aún devuelve en_progreso y vistas ya devuelve programada para el mismo id, ninguna rama sustituye el mensaje inicial. | Se muestra «se está enviando» junto a «Ver en PLAN» y se oculta «Actualizar estado». FR-006/009. | Dar prioridad a la ficha programada del mismo identificador frente a un pendiente en curso. Ante lecturas inconcluyentes permitir otra consulta sin reenviar la publicación. | abierto |

### Relectura del mismo ciclo

Se revisaron de nuevo `325672c` y `88c3654`. El segundo documenta la implementación y el traspaso. No contiene otra corrección de código, por lo que se mantiene el ciclo 1. H06 requiere filas equivalentes preexistentes con contenido y posibilidad de reintento. Los históricos de 0098 que la migración deja sin contenido y en fase programando no cumplen esa condición.

Para H08, en la futura verificación autorizada, mantener la primera publicación en curso y confirmar desde otra importación idéntica para una fecha sin previsión. La segunda debe mostrar la operación pendiente sin enlace vacío. Tras completar la primera y refrescar mediante lectura, debe abrirse la única ficha publicada. El cliente simulado debe registrar una subida y una programación en total.

## Discrepancia documental original (resuelta en 5180fb9)

FR-001 exige identidad independiente de la fecha. El contrato de vistas prescribe identidad por fecha para la base y `backend/app/services/proyeccion_vistas.py:140-141` construye `base-<fecha>`. Si se sustituye la previsión de ese día, el enlace identifica otra sesión. Aclarar si la identidad corresponde al día o a la sesión y alinear requisito y contrato antes de cerrar SC-001.

## Encargo posterior del propietario para Claude Code

**Prioridad máxima junto a H01–H03. Impedir que se publique o programe dos veces la misma sesión.** El propietario pidió esta ampliación después de la auditoría. La detección entre importaciones independientes figuraba como pendiente P2 en la spec. Registrar el cambio de alcance y actualizar FR-005, SC-003, el modelo, el contrato y las tareas antes de implementarlo. El identificador de origen y la clave de operación actuales dejan pasar dos copias con UUID distintos. Mantener ambas protecciones.

### Qué se considera igual

Interpretación propuesta para concretar la petición. Comparar por usuario, fecha local elegida, deporte y contenido deportivo definitivo. El nombre es descriptivo. Cambiar solo el nombre, el PDF, la fila de origen o la clave no habilita otra subida. Conservar el nombre original confirmado. Dos sesiones con el mismo título el mismo día se permiten si sus pasos difieren. El mismo entrenamiento en otra fecha se permite con otra sesión de origen.

- En el servidor, partir de `EntrenamientoPdf` validado tras la edición. Comparar en orden cada tipo de paso, condición de fin, valor en unidades canónicas, límites del ritmo, grupos, número de repeticiones y pasos internos. Distinguir tiempo, distancia y botón de vuelta. Normalizar números equivalentes y campos opcionales ausentes o nulos. Evitar redondeos que confundan objetivos distintos.
- Para una misma clave mantener el contrato de revisión completa, incluido el nombre. Si cambia la revisión, devolver conflicto. Si coincide, recuperar el resultado o indicar que sigue en curso, sin escribir otra vez en Garmin.
- La previsión base puede describir el mismo trabajo en texto libre. No inferir igualdad por título, kilómetros o deporte. Cuando exista una equivalencia estructurada demostrable, proponer vincular la publicación a la previsión para que cuente una sola vez, conservando el plan original. Esta vinculación requiere resolver expresamente la regla aditiva de FR-004. Un histórico sin pasos tampoco permite deducir igualdad. Mostrar esta limitación sin reconstruir datos.

### Orden de implementación y recuperación

1. En `backend/app/repositories/entrenamientos_pdf.py` y la migración, proteger la reserva duradera con una restricción única parcial por usuario, fecha y huella del contenido deportivo normalizado, incluido el deporte. Calcularla en el servidor. Mantenerla mientras el estado sea distinto de fallido. No exponer la huella ni registrar pasos o datos personales. Aplicar también en `schema.sql`.
2. Reservar las dos filas en la misma transacción antes de cualquier envío. Una consulta previa por sí sola permite carreras. Ante conflicto, revertir toda reserva parcial, identificar la causa dentro del usuario actual y devolver la entrada existente o un conflicto específico. No revelar claves ajenas. Solo el ganador puede subir. No ofrecer una opción para forzar el duplicado.
3. En `backend/app/services/publicacion_entrenamiento.py`, bloquear otra creación si ya está programada, en curso, creada sin programar o con resultado desconocido. Si consta rechazo de programación, permitir únicamente programar el identificador existente. Con fase programando incierta, impedir también ese reintento. Solo liberar la reserva ante fallo seguro de creación o abandono previo al envío resuelto según H03. Aplicar H02 también al cierre y a la escritura del resultado de cada intento.
4. En `RevisionSesion.tsx` y `Pendientes.tsx`, mostrar el motivo y la acción disponible. Por ejemplo, «Ya tienes esta sesión en esa fecha. Ver en PLAN» o «Hay un envío sin confirmar. Revisa Garmin Connect antes de continuar». Si dos pestañas confirman a la vez, la segunda debe recuperar el estado del servidor. Actualizar vistas y pendientes sin repetir la petición de escritura.
5. Migrar las filas con contenido recuperable usando la misma normalización. Detectar colisiones existentes antes de crear el índice. Conservar todas las filas e identificadores, bloquear nuevas copias del grupo y documentar los conflictos que requieran conciliación. No borrar, fusionar ni reenviar históricos automáticamente. La protección debe sobrevivir a la limpieza de 0098 y al reinicio.

### Casos de aceptación para la fase de verificación autorizada

Usar PostgreSQL aislado, datos sintéticos y un cliente simulado que cuente subidas y programaciones. Comprobar filas duraderas y temporales, respuestas de ambas peticiones y fichas visibles. No basta con ocultar una tarjeta en React.

| Caso | Resultado exigido |
|---|---|
| Doble clic, dos pestañas o dos importaciones con claves y orígenes diferentes, mismo contenido y día | Una subida, una programación en el caso exitoso y una sola sesión publicada. Ninguna reserva huérfana. |
| Cambiar solo nombre, formato numérico o procedencia y repetir tras reinicio y limpieza | Cero envíos adicionales. Acceso a la misma entrada. |
| Mismo nombre, fecha y deporte, pero 6 frente a 8 repeticiones, otro ritmo o distinto orden | Ambas sesiones se pueden publicar y abrir por separado. |
| Mismos pasos en otra fecha o con otro usuario y origen independiente | Se admiten por separado. Ningún dato de otro usuario aparece en la respuesta. |
| Dos borradores distintos editados hasta quedar iguales, o iguales editados hasta diferir | Decide la revisión final. Bloquear solo el primer par por contenido. |
| Respuesta ilegible tras creación o programación, seguida de otra importación idéntica | Cero escrituras adicionales. PLAN y Entrenamientos muestran la incertidumbre correspondiente. |
| Rechazo seguro de programación y dos reintentos concurrentes | Una única programación adicional con el mismo identificador y ninguna subida nueva. |
| Interrupción en reservada antes de enviar y pérdida de la clave | Tras caducar, una nueva confirmación explícita puede continuar una sola vez. Una lectura nunca envía. |
| Una sesión y dos actividades compatibles, o dos sesiones y una actividad compatible | Sin atribución individual ambigua. Actividades accesibles y kilómetros contados una vez. |

## Veredicto anterior de d20be64

`BLOQUEADA`. H01–H08 quedan corregidos por lectura. H09 queda abierto. Para su verificación futura, simular dos confirmaciones iguales, terminar la primera con éxito y repetir el escenario con rechazo. En ambos casos, actualizar desde la segunda sin más escrituras y comprobar que desaparece el mensaje de envío activo. Siguen pendientes SC-001–008, CI y la decisión sobre FR-001. Agotados los dos ciclos, corresponde al propietario decidir cómo proceder con H09. No se autoriza integración.

## Anotaciones de Claude Code (implementación) tras la segunda reauditoría

No forman parte del dictamen de Codex: el veredicto de arriba no se ha cambiado. Fecha: 2026-12-13.

### Cambios posteriores al commit auditado (`d20be64`)

| Commit | Qué hace | Auditado |
|---|---|---|
| `4797167` | H09: el aviso de una sesión repetida en envío sigue al estado leído; si desaparece de pendientes y de PLAN, se dice que no se puede confirmar, sin inferir éxito ni fallo. | no |
| `b842a8d` | Documenta H09 (changelog, tareas, registro de la spec y traspaso). | no |
| `5180fb9` | FR-001: la previsión base se identifica por su fecha, aprobado por el propietario. Resuelve la «Discrepancia documental». | no |

### Estado de los hallazgos según quien implementa

H01–H08 constan como corregidos en la auditoría. H09 está corregido en `4797167`, pendiente de revisión.

### Verificación: sin resultados

- No hay ningún resultado de pruebas, comprobaciones, compilación ni navegador de esta spec.
- El 2026-12-13 se lanzó `comprobar.py ci` y el propietario lo interrumpió. No se conserva su salida: no cuenta ni como superado ni como fallido.
- Solo se ejecutaron los generadores del contrato (`docs/openapi-v1.json`) y de los tipos del frontend.

### Pendiente antes de integrar

1. Verificar SC-001–008 con los casos de aceptación de este informe, incluidos los de H09.
2. Probar la migración en una base aislada y aplicarla a la real tras una copia verificada. Sin ella, el dashboard no puede leer los datos con este código.
3. Actualizar las pruebas existentes que cambian de contrato (lista en `handoff.md`).
4. Regenerar la ingeniería inversa, solo cuando el propietario lo pida, y completar `docs/criterios.md` y `docs/fuente/historial.json`.
5. «Pásalo» del propietario. No hay push, PR ni merge.

### Límites conocidos

- No se reconoce como repetida una publicación equivalente a la previsión base ni a un histórico sin pasos (0099/P3).
- Los cambios hechos directamente en Garmin Connect no se importan (0099/P1).
- Un envío de más de 5 minutos que otra petición dé por abandonado queda como incierto y su resultado no se guarda.

## Veredicto

**BLOQUEADA. H09 sigue abierto parcialmente. FR-001 queda resuelto.** Revisión adicional solicitada expresamente por el propietario tras los dos ciclos ordinarios. Alcance limitado a los cambios posteriores a `d20be64` hasta `ff045be`, incluidas las anotaciones anteriores de Claude Code, que se conservan como historial. Solo lectura estática, sin ejecución de comprobaciones ni acceso a Garmin o a la base.

### H09 en 4797167

La respuesta inicial se contrasta ahora con pendientes y PLAN por `idSesionPlan`. Con lecturas coherentes se muestra el resultado pendiente actualizado, se reconoce la programación confirmada o se informa de que no se conoce el desenlace si la entrada desaparece de ambas consultas. La lista invita a abrir la sesión sin afirmar que continúa el envío.

Queda una secuencia posible incluso si ambas consultas terminan correctamente.

1. La segunda confirmación recibe un duplicado en curso. Al actualizar, `useRecarga` solicita pendientes y vistas en paralelo.
2. Pendientes lee la operación todavía activa. La primera publicación termina y vistas lee la ficha ya programada.
3. En `RevisionSesion`, el pendiente existe y sigue en curso. No se entra en la rama del pendiente resuelto ni en la que exige su ausencia. El mensaje original permanece. Al mismo tiempo, la ficha activa el enlace y oculta el botón de actualización.

La consecuencia es un mensaje contradictorio. No se identifica una segunda escritura en este recorrido. La corrección mínima consiste en consultar primero si la ficha del mismo identificador ya figura como programada. La mera desaparición de pendientes debe seguir sin considerarse éxito.

### FR-001 en 5180fb9 y alcance de regresión

La aclaración aprobada distingue la previsión base por fecha de la publicación con identidad persistente. Coincide con `contracts/vistas.md` y `backend/app/services/proyeccion_vistas.py:131-155`. La mención de FR-001 como bloqueo en el traspaso ha quedado desactualizada.

No se identifican regresiones de H01–H08 en el cambio revisado. H01–H03 y H06 conservan las mismas rutas de envío, reserva y reintento. H04 mantiene la señal de incertidumbre y el mensaje del pendiente resuelto. H05 y H07 no cambian sus cálculos ni la invalidación del servidor. H08 sigue condicionando el enlace a una ficha del mismo identificador en la fecha solicitada. El problema residual de H09 afecta al texto y a la posibilidad de refrescar, no a la existencia de la ficha. La revisión no autoriza la integración.
