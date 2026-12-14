# Especificación: descargar y sincronizar el plan con Garmin

**Carpeta**: `specs/0100-sincronizacion-plan-garmin/`

**Creada**: 2026-12-13

**Estado**: aprobada

**Petición**: ofrecer dos operaciones separadas: descargar el plan de Garmin para consultarlo en PLAN y sincronizarlo de forma explícita, segura y reversible.

## Escenarios de uso y pruebas *(obligatorio)*

> **Vigente desde el 2026-12-14** (sustituye a las historias, requisitos y criterios de más abajo, que quedan como
> historia del cambio):
>
> - **FR-V1**: PLAN tiene un solo botón naranja, «Sincronizar». No hay descarga aparte, comparación, decisiones,
>   confirmaciones ni historial.
> - **FR-V2**: al pulsarlo, los entrenamientos del calendario de Garmin desde hoy se crean en la base y salen en el
>   Plan. En Garmin no se escribe nada.
> - **FR-V3**: la base sigue a Garmin: lo que ha cambiado allí se pone al día y lo **futuro** que ya no está se borra
>   de verdad. Lo de hoy y lo ya pasado se mantiene siempre. Si no se puede leer Garmin, no se toca nada.

### Historia 1 - Descargar el plan desde Garmin (Prioridad: P1)

Como usuario, quiero descargar el calendario de entrenamientos de Garmin y verlo en PLAN sin modificar Garmin, para disponer de una copia local actualizada y distinguir lo que ya existe en mi plan.

**Por qué esta prioridad**: permite consultar el calendario externo sin riesgo de escritura y resuelve la necesidad básica de tener ambas fuentes visibles.

**Prueba independiente**: con datos sintéticos de Garmin, descargar un intervalo y comprobar en PLAN las sesiones, fechas, pasos disponibles, origen Garmin y estado de cada elemento.

**Escenarios de aceptación**:

1. **Dado** un calendario Garmin con sesiones dentro y fuera del intervalo solicitado, **cuando** el usuario descarga el plan, **entonces** PLAN muestra solo el intervalo elegido, conserva la identidad externa y no escribe nada en Garmin.
2. **Dado** que ya existe una descarga anterior, **cuando** se vuelve a descargar el mismo intervalo, **entonces** no se duplican sesiones y los cambios detectables se muestran como actualización o diferencia.
3. **Dado** que Garmin no responde o devuelve datos incompletos, **cuando** falla la descarga, **entonces** se conserva la última copia local y se muestra un error accionable sin presentarla como recién actualizada.

---

### Historia 2 - Comparar PLAN y Garmin (Prioridad: P1)

Como usuario, quiero comparar el plan local con el calendario de Garmin antes de sincronizar, para decidir qué cambios aceptar.

**Por qué esta prioridad**: evita sobrescrituras silenciosas y hace visibles los conflictos entre el plan deportivo local y el calendario externo.

**Prueba independiente**: preparar datos sintéticos con sesiones coincidentes, solo locales, solo Garmin, modificadas, canceladas y posibles duplicados; comprobar que cada diferencia se clasifica una sola vez.

**Escenarios de aceptación**:

1. **Dado** un plan local y un calendario Garmin, **cuando** el usuario solicita comparar, **entonces** se muestran diferencias agrupadas como coincidente, solo local, solo Garmin, modificado, cancelado o posible duplicado.
2. **Dado** que una sesión tiene cambios en ambos lados desde la última comparación, **cuando** se compara, **entonces** se marca como conflicto y no se elige un ganador automáticamente.
3. **Dado** que dos sesiones parecen iguales pero no tienen identidad común suficiente, **cuando** se compara, **entonces** se muestran como posible duplicado y se exige decisión explícita.

---

### Historia 3 - Sincronizar con confirmación (Prioridad: P1)

Como usuario, quiero aplicar una selección de cambios entre PLAN y Garmin, con confirmación por operación, para mantener ambos calendarios alineados sin perder trabajo ni crear sesiones duplicadas.

**Por qué esta prioridad**: la escritura externa tiene efectos reales y debe quedar bajo control explícito del usuario.

**Prueba independiente**: seleccionar cambios de ambos sentidos con datos simulados, confirmar, interrumpir y repetir; comprobar que solo se aplican las operaciones seleccionadas y que cada resultado queda registrado.

**Escenarios de aceptación**:

1. **Dado** un conjunto de diferencias revisado, **cuando** el usuario confirma solo las operaciones elegidas, **entonces** se aplican esas operaciones, se informa del resultado individual y las no elegidas no cambian.
2. **Dado** un conflicto sin resolución, **cuando** el usuario confirma la sincronización, **entonces** el conflicto no se escribe y permanece pendiente de decisión.
3. **Dado** que una operación externa se interrumpe o su resultado es incierto, **cuando** el usuario vuelve a abrir la sincronización, **entonces** se muestra como incierta y se impide reenviarla hasta consultar o confirmar su resolución.
4. **Dado** que una operación ya fue aplicada, **cuando** el usuario repite la sincronización, **entonces** no se crea una segunda sesión equivalente.

---

### Historia 4 - Revisar el resultado y recuperar errores (Prioridad: P2)

Como usuario, quiero consultar el historial de descargas y sincronizaciones y reintentar solo los errores seguros, para saber qué ocurrió sin repetir escrituras a ciegas.

**Por qué esta prioridad**: da confianza y permite recuperarse de fallos de red o de datos sin perder la trazabilidad.

**Prueba independiente**: simular éxito, rechazo, sesión no encontrada, error de red y resultado incierto; comprobar el estado, el mensaje, la posibilidad de reintento y la ausencia de duplicados.

**Escenarios de aceptación**:

1. **Dado** un historial de operaciones, **cuando** el usuario lo consulta, **entonces** cada operación muestra fecha, dirección, sesión afectada, estado y resultado sin exponer credenciales ni payloads sensibles.
2. **Dado** un rechazo confirmado antes de escribir, **cuando** el usuario decide reintentar, **entonces** solo se reintenta esa operación y se conserva la identidad local.
3. **Dado** un resultado incierto, **cuando** el usuario lo revisa, **entonces** se ofrece comprobar el estado o resolverlo manualmente, pero no reenviar automáticamente.

### Casos límite

- Garmin no responde, responde tarde o devuelve una sesión sin pasos, sin fecha o sin identificador.
- PostgreSQL local está apagado, la descarga se interrumpe o falla al guardar una parte del resultado.
- No existe plan local, no existe calendario Garmin o el intervalo no contiene sesiones.
- Hay sesiones el mismo día, sesiones publicadas desde el dashboard y sesiones creadas directamente en Garmin.
- Una sesión fue eliminada en un lado, modificada en ambos o movida de fecha.
- El usuario intenta confirmar cambios sin resolver conflictos, repite una operación o abandona la pantalla.
- La interfaz se usa a 375 px, con teclado y en ambos temas.

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001**: El sistema DEBE ofrecer una acción independiente de «Descargar plan desde Garmin», claramente diferenciada de «Sincronizar plan».
- **FR-002**: La descarga DEBE permitir seleccionar un intervalo de fechas y conservar la identidad externa, fecha, título, deporte, pasos disponibles y estado de disponibilidad de cada sesión.
- **FR-003**: La descarga DEBE ser de solo lectura respecto a Garmin y DEBE poder repetirse sin duplicar registros locales equivalentes.
- **FR-004**: El sistema DEBE conservar la última descarga válida cuando una nueva descarga falle y DEBE indicar la fecha y el estado de actualización visibles para el usuario.
- **FR-005**: El sistema DEBE comparar el plan local y la copia descargada de Garmin por identidad externa cuando exista y, cuando no exista, solo podrá proponer equivalencia por fecha y contenido estructurado inequívocos.
- **FR-006**: El sistema DEBE clasificar cada diferencia como coincidente, solo local, solo Garmin, modificada, cancelada o posible duplicado, sin contar una diferencia dos veces.
- **FR-007**: El sistema DEBE marcar como conflicto cualquier cambio concurrente en ambos lados o cualquier equivalencia que no pueda demostrar de forma segura.
- **FR-008**: El sistema DEBE mostrar antes de escribir la dirección de cada cambio, los datos afectados, el estado actual y el resultado esperado; las operaciones permitidas son crear, actualizar y borrar. Borrar elimina físicamente la sesión del plan y de la base local (y su copia descargada si ya no está en Garmin); no se oculta ni se marca, y en Garmin Connect no se escribe nada. «Conservar ambas» guarda en el plan la sesión de Garmin que no está en él (también si es un posible duplicado) y no escribe en Garmin; una sesión borrada se puede volver a crear.
- **FR-009**: El usuario DEBE poder seleccionar individualmente qué cambios aplicar y resolver explícitamente los conflictos.
- **FR-010**: El sistema DEBE exigir confirmación explícita antes de cada grupo de escrituras en Garmin y DEBE mostrar cuántas escrituras se van a realizar; descargar y comparar no podrán escribir.
- **FR-011**: El sistema DEBE aplicar solo las diferencias seleccionadas individualmente y DEBE dejar intactas las no seleccionadas, no resueltas o posiblemente duplicadas.
- **FR-012**: El sistema DEBE registrar cada operación con identidad local, identidad externa si existe, dirección, estado, fechas y resultado resumido.
- **FR-013**: El sistema DEBE distinguir éxito, rechazo confirmado, error local, error remoto y resultado incierto; un resultado incierto NO DEBE permitir reenvío automático.
- **FR-014**: El sistema DEBE permitir reintentar un rechazo confirmado cuando la operación sea segura y DEBE conservar la misma identidad local; un resultado incierto exigirá consulta o resolución manual antes de cualquier reintento.
- **FR-015**: El sistema DEBE impedir duplicados por usuario, fecha e identidad o contenido equivalente cuando la equivalencia sea demostrable, incluso tras reiniciar o repetir la operación, y DEBE pedir confirmación ante un posible duplicado.
- **FR-016**: El sistema DEBE filtrar todas las lecturas, escrituras, comparaciones, cachés e historiales por el usuario actual.
- **FR-017**: El sistema DEBE mantener separado el plan base de la media maratón de las sesiones descargadas o importadas; descargar o sincronizar Garmin NO DEBE cambiar objetivos, ritmos, nutrición ni volumen del plan por sí solo. Vincular una sesión adicional a la previsión base requerirá acción explícita.
- **FR-018**: El sistema DEBE ofrecer una vista de estado que indique última descarga, última comparación, operaciones pendientes, conflictos y resultados inciertos.
- **FR-019**: La interfaz DEBE funcionar en escritorio y a 375 px sin desplazamiento horizontal, con teclado, foco visible, tema claro y tema oscuro.
- **FR-020**: Ante una base local apagada o una respuesta inválida, el sistema DEBE mostrar un error conectado y NO DEBE usar datos de reserva ni escribir en Garmin.

### Datos implicados *(si el cambio toca datos)*

- **Sesión del plan local**: previsión o sesión publicada que forma parte del plan local y conserva su identidad interna.
- **Sesión Garmin descargada**: representación local de una sesión del calendario externo, con identidad Garmin, fecha de consulta y disponibilidad del detalle.
- **Instantánea de comparación**: conjunto de datos usado para saber qué versión local y externa se compararon, sin guardar respuestas completas de Garmin.
- **Diferencia**: relación entre una sesión local y una externa, su clasificación, contenido resumido y decisión del usuario.
- **Operación de sincronización**: intento de aplicar un cambio, dirección, estado, identidad, resultado resumido y marca de tiempo necesarios para recuperación e idempotencia.
- **Estado de descarga**: última descarga válida, intervalo, resultado y fecha, para no presentar datos antiguos como actuales.

## Criterios de éxito *(obligatorio)*

### Resultados medibles

- **SC-001**: El usuario puede descargar un intervalo y ver en PLAN el 100 % de las sesiones sintéticas devueltas por Garmin, sin que la descarga produzca ninguna escritura externa.
- **SC-002**: Repetir dos veces la misma descarga produce cero duplicados y conserva una identidad estable para cada sesión.
- **SC-003**: En un conjunto sintético con al menos una coincidencia, una sesión solo local, una solo Garmin, una modificación, una cancelación y un posible duplicado, cada diferencia aparece exactamente una vez con la categoría correcta.
- **SC-004**: Ninguna escritura en Garmin se realiza antes de una confirmación explícita; una confirmación parcial aplica únicamente las operaciones seleccionadas.
- **SC-005**: Repetir una sincronización ya aplicada produce cero sesiones duplicadas y cero escrituras equivalentes adicionales.
- **SC-006**: El 100 % de los resultados inciertos queda visible, no se reenvía automáticamente y puede resolverse o consultarse sin perder la identidad local.
- **SC-007**: Un usuario no puede ver ni modificar sesiones, diferencias u operaciones de otro usuario en las pruebas de aislamiento.
- **SC-008**: Tras un fallo de descarga o sincronización, la última copia válida sigue disponible y se identifica como no actualizada.
- **SC-009**: Las operaciones pendientes, conflictos y resultados inciertos se pueden encontrar en menos de tres acciones desde la interfaz principal.
- **SC-010**: La interfaz completa se puede usar a 375 px sin desplazamiento horizontal y con teclado, en tema claro y oscuro, sin errores de consola.
- **SC-011**: `comprobar.py coherencia`, `comprobar.py contrato`, las pruebas del backend con dobles, las pruebas del frontend, la compilación, Playwright y accesibilidad terminan en OK con datos sintéticos.

## Supuestos

- La descarga inicial será de solo lectura y no resolverá por sí sola el conflicto entre el plan base y una sesión equivalente de Garmin.
- El usuario seguirá siendo la autoridad para resolver conflictos; no habrá una política automática de «Garmin siempre manda» ni de «PLAN siempre manda».
- Las sesiones descargadas no sustituirán ni borrarán el plan base. La vinculación con una previsión equivalente se hará solo si la identidad es demostrable y la regla aditiva de 0099 lo permite.
- La sincronización podrá operar por grupos, pero cada grupo mostrará antes su alcance y requerirá confirmación explícita.
- Las operaciones permitidas son crear, actualizar y borrar (FR-008); nada se borra sin que el usuario lo elija y lo confirme.
- La desaparición en un lado se mostrará como diferencia y requerirá decisión explícita.
- Las sesiones descargadas podrán editarse localmente; si tienen identidad Garmin, la edición podrá proponerse como actualización externa.
- La sincronización se ejecutará por diferencias seleccionadas, no por todo el intervalo por defecto.
- Los datos que Garmin no entregue no se reconstruirán a partir del título ni de suposiciones.
- Las escrituras de entrenamientos en Garmin seguirán protegidas por confirmación expresa y por la separación entre consulta, comparación y aplicación.
- La funcionalidad se diseñará para contribuir a la media maratón mediante sesiones y actividades coherentes con el plan, sin convertir carreras intermedias en objetivos ni recalcular el plan deportivo.

## Datos sensibles *(obligatorio)*

- El calendario y las sesiones de entrenamiento son datos personales de salud y rendimiento. Permanecerán en el PostgreSQL local y no se enviarán a servicios externos salvo las llamadas necesarias a Garmin ya autorizadas por la operación confirmada.
- No se guardarán PDFs, respuestas completas de Garmin, credenciales, contraseñas, cadenas de conexión ni textos personales en la comparación, historial, logs, specs o fixtures.
- Las claves, identificadores y datos de cada operación se filtrarán por el usuario actual y no se mostrarán en mensajes de error ni en documentación.
- Las pruebas usarán exclusivamente datos sintéticos; no se leerán `.env`, `.garmin_tokens`, `data/`, la base real ni Garmin real durante el desarrollo o la verificación.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Resolver automáticamente equivalencias semánticas entre textos libres del plan base y sesiones Garmin | 0099/P3 | media | pendiente |
| P2 | Sincronizar actividades realizadas con el calendario como sustitución de sesiones previstas | Nueva decisión de alcance | media | pendiente |
| P3 | Importar entrenamientos históricos anteriores al intervalo descargado | Alcance inicial | baja | pendiente |
| P4 | Detectar y corregir cambios hechos simultáneamente desde varias instalaciones del dashboard | Futuro multiinstancia | baja | pendiente |
| P5 | Sincronizar objetivos, nutrición, peso o notas con Garmin | Fuera del calendario de entrenamientos | baja | pendiente |

## Registro de cambios de la spec

- 2026-12-13 — creada a partir de la necesidad de separar descarga de plan y sincronización explícita con Garmin.
- 2026-12-13 — el propietario aprueba la especificación y el plan técnico; se autoriza generar las tareas.
- 2026-12-13 — el propietario aprueba el plan técnico de la spec 0100 y autoriza la implementación posterior a través de Claude Code.
- 2026-12-14 — el propietario manda integrar en main sin terminar la verificación (decisión expresa); las tareas siguen en [ ] y la spec no se cierra.
- 2026-12-14 — el propietario cambia FR-008: borrar es borrar, no ocultar ni marcar; en el dashboard y la base de datos, sin escribir en Garmin. Aprueba borrar las 6 sesiones ya marcadas como canceladas (T044).
- 2026-12-14 — el propietario aprueba que «Conservar ambas» guarde en el plan la sesión de Garmin (T045).
- 2026-12-14 — el propietario pide un solo botón «Sincronizar» en PLAN y borrar el resto (FR-V1 a FR-V3, T046).
