# Especificación: PLAN con varias sesiones por día y persistencia de entrenamientos publicados

**Carpeta**: `specs/0099-plan-multisesion/`

**Creada**: 2026-12-13

**Estado**: cerrada

**Petición**: guardar en PostgreSQL local cada entrenamiento confirmado desde Entrenamientos y mostrarlo en PLAN junto a las demás sesiones del día. Conservar lo que realmente se envió, incluidas las correcciones de la vista previa.

**Aporte a la media maratón**: permite consultar juntas las sesiones de calidad, volumen y fuerza sin perder la planificación original ni cambiar el objetivo semanal.

## Escenarios de uso y pruebas *(obligatorio)*

Escenarios de aceptación propuestos, sin ejecutar.

### Historia 1 - Conservar la versión confirmada (Prioridad: P1)

Al publicar desde un PDF quiero ver en PLAN la sesión que revisé, aunque la importación temporal ya haya caducado.

1. Dada fuerza prevista, cuando programo series para ese día, veo ambas sesiones y puedo abrir cada una por separado.
2. Si edito fecha, nombre o pasos, aparece la versión confirmada solo en la fecha elegida. El plan previo sigue intacto.
3. Si solo importo, selecciono o cancelo, no se incorporan sesiones al plan.
4. Si programo dos sesiones distintas con igual nombre, deporte y fecha, ambas se conservan incluso tras reiniciar.

**Prueba independiente propuesta** con un PDF sintético, edición previa, cliente simulado y posterior caducidad de la importación.

### Historia 2 - Consultar todo el día (Prioridad: P1)

Quiero distinguir lo previsto, lo publicado por la aplicación y las actividades realizadas que se han sincronizado.

1. En escritorio se ven ambos títulos y su procedencia. En móvil se ve el número de sesiones y una pulsación abre la lista completa.
2. Si hay dos actividades realizadas y ninguna sesión prevista, se puede elegir cualquiera de ellas.
3. Si hay dos sesiones previstas y solo una realizada, no se dan ambas por cumplidas.
4. Después de programar, la primera apertura de PLAN muestra el cambio sin recarga manual ni sincronización adicional.

**Prueba independiente propuesta** con fechas ficticias con cero, una y varias sesiones, incluidos deportes distintos.

### Historia 3 - Recuperar una publicación parcial (Prioridad: P1)

Si la creación funciona y falla la programación, quiero conservar los pasos y poder completar la operación sin crear otro entrenamiento.

1. La sesión queda identificada como creada sin programar en la fecha solicitada, fuera de los totales previstos.
2. Al reintentar con éxito, la misma entrada cambia a programada sin otra subida.
3. Si se desconoce el resultado de creación, se muestra la incertidumbre sin afirmar éxito ni reenviar automáticamente.

**Prueba independiente propuesta** con creación simulada, fallo de programación y reintento de la misma publicación.

### Casos límite

- Doble pulsación, peticiones concurrentes, reinicio entre llamadas, pérdida de respuesta y fallo local después de una escritura remota.
- Descanso, fecha fuera del intervalo del plan, cambio de mes o año, fecha local cerca de medianoche y sesiones sin hora.
- Repeticiones, pasos por distancia sin ritmo, títulos largos, sesiones homónimas y dos usuarios con actividad el mismo día.
- Publicaciones anteriores sin copia de las ediciones finales y limpieza de registros temporales.

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001**: admitir cero, una o varias sesiones por usuario y fecha. Cada sesión publicada tendrá identidad estable independiente del título, la fecha y su posición; la previsión base, que es como mucho una por día en el plan, se identifica por su fecha. Conservar semanas, excepciones, carreras y notas existentes.
- **FR-002**: al confirmar una publicación válida, guardar en PostgreSQL local la versión definitiva junto a la reserva de la operación antes de llamar a Garmin. Si falla el guardado, no enviar nada. Usar la misma versión para crear y programar.
- **FR-003**: preservar nombre, fecha local elegida, deporte, orden y tipo de pasos, repeticiones, condiciones de fin, unidades y ritmos. No inventar duración, hora o distancia ni sustituir lo editado por el borrador.
- **FR-004**: incorporar cada sesión programada al plan persistente como entrada adicional sin sobrescribir la sesión base. Conservar el descanso como contexto, sin contarlo como entrenamiento. Una fecha con solo sesiones añadidas será navegable aunque quede fuera de las semanas existentes.
- **FR-005**: vincular sesión local, usuario, publicación e identificador Garmin cuando exista. Una operación tendrá como máximo una entrada, incluso ante concurrencia. **No se publica ni se programa dos veces la misma sesión** (ampliación del 2026-12-13): dos confirmaciones son la misma si coinciden usuario, fecha local, deporte y contenido deportivo definitivo (tipo, condición de fin, valor, ritmo, grupos, repeticiones y orden de los pasos), aunque cambien el nombre, el PDF, la fila de origen o la clave. No deduplicar por nombre o fecha. La limpieza de 0098 no debe eliminar sesiones del plan ni romper su identidad.
- **FR-006**: aplicar los siguientes resultados en almacenamiento, backend e interfaz.

| Estado | Presentación y recuperación |
|---|---|
| en_progreso | Mostrar operación pendiente en Entrenamientos e impedir otra creación para la misma acción. |
| programado | Mostrar en PLAN con fecha confirmada, procedencia y ficha propia. |
| creado_sin_programar | Mostrar aviso en la fecha solicitada. Si consta que no se programó, reintentar únicamente la programación del identificador guardado; si no se sabe, mostrar la incertidumbre sin ofrecer reintento. |
| resultado_desconocido | Mostrar incertidumbre en Entrenamientos y en PLAN, fuera de lo previsto. No declarar programación ni repetir la subida automáticamente. |
| fallido | Mostrar el rechazo confirmado sin añadir una sesión programada. Permitir un nuevo intento explícito según 0098. |

- **FR-007**: si Garmin responde pero falla la actualización local, conservar la reserva y el último estado conocido. Informar de la falta de confirmación local. Recuperar la entrada existente cuando haya evidencia suficiente sin repetir escrituras inciertas.
- **FR-008**: entregar en `GET /api/v1/vistas` todas las sesiones por fecha con identidad, origen, estado y detalle. Mantener las actividades realizadas en una colección separada. Orden estable por hora conocida y después por orden de incorporación para las sesiones sin hora.
- **FR-009**: renovar la caché del servidor y los datos del frontend tras publicar o reintentar. Al reiniciar, recuperar desde PostgreSQL. Leer PLAN nunca debe crear, programar ni sincronizar con Garmin.
- **FR-010**: mostrar el recuento y dar acceso a todas las sesiones y actividades, también las que carecen de kilómetros. Cada elemento abrirá su detalle. Conservar mes al volver, enlaces anteriores por fecha, teclado, foco visible, ambos temas y uso a 375 px sin desplazamiento horizontal.
- **FR-011**: diferenciar días entrenados y número de sesiones. Mantener los objetivos semanales y sumar una sola vez cada carrera realizada. Publicar no acredita realización. No asignar una actividad a dos sesiones. Ante coincidencia ambigua, mostrar las actividades sin atribuir cumplimiento individual.
- **FR-012**: mantener coherentes PLAN, Hoy, Agenda, fichas y cumplimiento. No adelantar Hoy a mañana mientras queden sesiones previstas sin completar. Conservar el plan deportivo y nutricional original sin recalcularlo por publicar una sesión.
- **FR-013**: mostrar una sola vez cada publicación histórica programada que conserve fecha e identidad. Si faltan los datos finales, indicar «Detalle original no disponible». No presentar el borrador como versión confirmada, reconstruir registros eliminados ni reenviar nada durante la migración.

### Datos implicados *(si el cambio toca datos)*

La revisión estática identifica estos puntos de intervención.

| Área | Situación actual | Cambio requerido |
|---|---|---|
| `backend/db/schema.sql`, `training_plan.py`, `entrenamientos_pdf.py` | `garmin.plan` contiene el plan base. `sesiones_pdf` depende de una importación temporal. `publicaciones_pdf` registra identificadores, fecha y estado sin el contenido final editado | Conservar la sesión definitiva como parte duradera del plan, independiente de la limpieza temporal |
| `publicacion_entrenamiento.py` | La reserva recibe clave, sesión y fecha. Crear y programar son operaciones separadas | Guardar la revisión definitiva y reflejar ambos resultados y el reintento |
| `plan_diario.py`, `plan_semana.py` | Una sesión por fecha y cumplimiento por día | Combinar plan base y sesiones añadidas sin perder entradas ni duplicar totales |
| `proyeccion_vistas.py`, `huella.py`, `dashboard_cache.py` | La agenda proyecta una sesión por fecha. Las realizadas ya se agrupan en listas. La huella no incluye publicaciones PDF | Incorporar las sesiones persistentes, actualizar contrato y renovar la vista |
| `Calendario.tsx`, `FichaSesion.tsx`, `useFicha.ts` | Mapa por fecha, búsqueda de la primera sesión y acceso a la primera actividad si falta plan | Selección individual y lista completa del día |

El plan técnico concretará el esquema físico, la migración reversible y la compatibilidad del contrato y de los tipos del frontend tras aprobar esta especificación.

## Criterios de éxito *(obligatorio)*

### Resultados medibles

- **SC-001**: una sesión base y dos publicaciones distintas en la misma fecha producen tres fichas con identidades estables antes y después de reiniciar.
- **SC-002**: el detalle coincide con todos los campos revisados incluso tras limpiar las importaciones y publicaciones temporales.
- **SC-003**: una doble confirmación de la misma acción produce una sola subida y una sola sesión. Reintentar la programación no genera otra subida. Dos confirmaciones del mismo contenido y fecha desde claves u orígenes distintos, también a la vez o tras reiniciar y limpiar, producen una sola subida y una sola sesión; pasos distintos u otra fecha se admiten por separado.
- **SC-004**: los cinco estados de FR-006 se distinguen sin presentar errores o resultados inciertos como sesiones programadas.
- **SC-005**: la primera apertura de PLAN tras programar muestra el cambio sin recarga manual. En escritorio y a 375 px se puede abrir cada entrada del día.
- **SC-006**: dos actividades realizadas son accesibles aunque falte plan. Cada distancia de carrera suma una vez y los objetivos permanecen intactos.
- **SC-007**: ningún usuario accede a sesiones ajenas. Consultar el calendario y migrar datos generan cero escrituras en Garmin.
- **SC-008**: una publicación histórica sin versión definitiva se identifica como incompleta. Los días con una sola sesión conservan sus datos y enlaces.

## Supuestos

- Se propone añadir por defecto la sesión publicada, incluso si ya existe una previsión similar. Sustituir una sesión base requeriría una decisión explícita.
- Se incluyen publicaciones desde esta aplicación y actividades realizadas ya sincronizadas. La lectura del calendario externo de Garmin se separa como P1.
- Las sesiones incorporadas siguen la retención del plan. Borradores e intentos temporales conservan las reglas de 0098.

## Datos sensibles *(obligatorio)*

Guardar solo los campos deportivos necesarios y referencias internas en PostgreSQL local. Filtrar lecturas, escrituras, referencias y caché por usuario. No conservar el PDF, texto íntegro, credenciales ni respuestas completas de Garmin en el plan. No registrar contenido personal en logs, documentación o ejemplos. Las escrituras externas requieren confirmación expresa.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Incorporar altas, cambios y cancelaciones realizados directamente en Garmin Connect | Análisis de sincronización | media | pendiente |
| P2 | Detectar duplicados entre importaciones independientes del mismo PDF | 0098/P6 | media | hecho (spec 0099, T024) |
| P3 | Vincular una publicación con la previsión base equivalente para que cuente una sola vez (la base es texto libre; choca con la regla aditiva de FR-004) | Auditoría 0099 | media | pendiente |

## Registro de cambios de la spec

- 2026-12-13 — Borrador inicial para revisión del propietario.
- 2026-12-13 — El propietario da el visto bueno a la especificación y solicita continuar con Spec Kit. El plan técnico queda pendiente de aprobación.
- 2026-12-13 — El propietario aprueba el plan técnico y las 20 tareas T001–T020. Autoriza a Claude Code a implementar. Por orden global del propietario, no crear ni ejecutar pruebas, CI o validadores sin petición expresa. Véase [handoff.md](handoff.md).
- 2026-12-13 — Claude Code implementa T001–T020 en local, sin pruebas ni comprobaciones por orden del propietario. La spec sigue `en curso`: no se cierra hasta verificar SC-001–008 y la auditoría independiente.
- 2026-12-13 — Auditoría de Codex: `BLOQUEADA` (H01–H05, véase [audit.md](audit.md)). El propietario pide corregirlos y **amplía el alcance** con la prevención de sesiones duplicadas (FR-005, SC-003, FR-006; tareas T021–T027). Sigue vigente la orden de no probar. Queda por aclarar la identidad de la previsión base (FR-001 frente al contrato).
- 2026-12-13 — Claude Code implementa T021–T027 (H01–H05 y duplicados), sin pruebas ni comprobaciones por orden del propietario. Pendiente la reauditoría.
- 2026-12-13 — Reauditoría de Codex `BLOQUEADA` (H04, H06–H08). El propietario pide corregirlos; Claude Code implementa T028–T031, sin probar.
- 2026-12-13 — Agotados los dos ciclos de auditoría, el propietario decide corregir H09. Claude Code implementa T032, sin probar; esta corrección no está auditada.
- 2026-12-13 — El propietario aprueba aclarar FR-001 (la previsión base se identifica por su fecha; resuelve la discrepancia que señaló la auditoría) y ordena probar lo implementado, sin Garmin real, sin tocar la base real, sin push ni merge.
- 2026-12-13 — La revisión adicional deja H09 abierto parcialmente. El propietario pide corregirlo; Claude Code implementa T033, sin probar ni auditar.
- 2026-12-13 — El propietario pide verificar. Claude Code pasa las pruebas en local y corrige lo que falla (T034). Siguen pendientes la reauditoría, la ingeniería inversa y el cierre.
- 2026-12-13 — Constancia para la transferencia: el propietario aprueba la especificación (el visto bueno de la segunda entrada de este registro).
- 2026-12-13 — El propietario pide pasar el cambio sin regenerar la ingeniería inversa: amplía el alcance para que su comprobación avise sin bloquear.
- 2026-12-13 — cerrada: verificada en local (T034), reauditoría adicional de Codex `APROBADA` sobre abd7eed y «pásalo» del propietario. P1 y P3 quedan pendientes; la migración se aplica a la base real aparte.
