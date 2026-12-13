# Especificación: Importar un PDF mensual y crear entrenamientos en Garmin

**Carpeta**: `specs/0098-importar-pdf-entrenamientos/`

**Creada**: 2026-12-12

**Estado**: cerrada

**Petición**: cargar un PDF pequeño con todos los entrenamientos del mes, leerlo completo, elegir el entrenamiento que se quiere crear (normalmente las series del miércoles) y crear ese entrenamiento en Garmin con ayuda de IA.

<!--
  Plantilla del proyecto garmin-claude (spec 0076). Todo en español.
  Estados: borrador · aprobada · en curso · cerrada · descartada · sustituida por NNNN.
  Sin la aprobación del usuario no se implementa (constitución).
  Cada cambio se valora por lo que aporta a la media maratón del plan (textos.objetivo); no copies tiempos ni ritmos.
-->

## Escenarios de uso y pruebas *(obligatorio)*

### Historia 1 - Leer el PDF mensual y elegir una sesión (Prioridad: P1)

Desde un apartado nuevo del dashboard, la persona carga un PDF mensual. La aplicación interpreta el documento completo y muestra las sesiones encontradas en una lista con fecha, deporte, nombre y resumen de sus pasos. Puede filtrar las sesiones y elegir una; las sesiones de series de los miércoles se destacan para encontrarlas rápido. La aplicación no crea nada en Garmin al cargar o leer el PDF.

**Por qué esta prioridad**: permite localizar y revisar la sesión correcta antes de escribir en Garmin; agiliza preparar los entrenamientos de series que aportan al objetivo de media maratón sin cambiar el plan aprobado.

**Prueba independiente**: cargar un PDF sintético de un mes con varias sesiones y comprobar la lista completa, sus fechas y la selección de una sesión de series del miércoles.

**Escenarios de aceptación**:

1. **Dado** un PDF mensual válido con varias sesiones, **cuando** se carga, **entonces** se muestran las sesiones encontradas con sus fechas y pasos, sin crear entrenamientos en Garmin.
2. **Dado** que el PDF contiene una sesión de series un miércoles, **cuando** la persona revisa la lista, **entonces** puede identificarla y seleccionarla sin que las demás sesiones queden seleccionadas automáticamente.
3. **Dado** un PDF dañado, protegido, ilegible o que no contiene sesiones reconocibles, **cuando** se procesa, **entonces** se informa del problema y no se crea nada en Garmin.

---

### Historia 2 - Revisar y crear en Garmin la sesión elegida (Prioridad: P1)

La persona revisa la sesión elegida en una vista previa que conserva el orden de calentamiento, series, recuperaciones y vuelta a la calma. Puede corregir los datos antes de confirmar. Al confirmar, la sesión se crea en Garmin y se programa en la fecha que figura en el PDF. La persona recibe el resultado y puede distinguir una sesión creada de una que sigue pendiente o falló.

**Por qué esta prioridad**: convierte la sesión elegida en un entrenamiento utilizable en Garmin y evita publicar interpretaciones erróneas del PDF.

**Prueba independiente**: con Garmin sustituido por un cliente simulado, confirmar una sesión y comprobar el contenido enviado, la fecha y el estado; cancelar y comprobar que no se envía ninguna escritura.

**Escenarios de aceptación**:

1. **Dado** un borrador interpretado, **cuando** la persona abre la vista previa, **entonces** puede revisar y corregir el nombre, fecha, deporte y pasos antes de publicar.
2. **Dado** un borrador revisado, **cuando** la persona confirma «Crear en Garmin», **entonces** solo esa sesión se crea y queda programada en la fecha seleccionada.
3. **Dado** que la persona cancela o vuelve a la lista, **cuando** termina la acción, **entonces** Garmin no recibe ninguna escritura.
4. **Dado** que Garmin devuelve un error o la respuesta no permite saber si se creó la sesión, **cuando** la aplicación informa del resultado, **entonces** no repite automáticamente la escritura ni afirma que se creó.

---

### Casos límite

- El PDF es mayor que el límite admitido, está dañado, cifrado, escaneado o no tiene texto legible.
- Hay más de una sesión en un miércoles, faltan fechas, el OCR/extractor no distingue pasos o hay texto ambiguo.
- El deporte o un paso no se puede representar como entrenamiento Garmin compatible.
- La sesión ya se creó antes, la conexión/token de Garmin caducó o Garmin rechaza la escritura.
- El usuario cancela durante la revisión o intenta confirmar varias veces la misma sesión.
- El PDF se procesa y se elimina aunque falle la interpretación; no se conserva el documento original.

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001**: El dashboard DEBE ofrecer un apartado nuevo para cargar un PDF mensual de entrenamientos.
- **FR-002**: El sistema DEBE limitar el tamaño del PDF y rechazar archivos que no sean PDF o superen el límite, con un mensaje comprensible.
- **FR-003**: El sistema DEBE interpretar el documento completo y presentar las sesiones reconocidas en una lista ordenada por fecha.
- **FR-004**: La lista DEBE permitir identificar las sesiones de series de los miércoles y seleccionar individualmente una sola sesión para crearla.
- **FR-005**: La interpretación asistida por IA DEBE conservar únicamente la información respaldada por el documento; datos ausentes o ambiguos DEBEN quedar señalados para revisión y no inventarse.
- **FR-006**: Antes de cualquier escritura en Garmin, la persona DEBE poder revisar y corregir nombre, fecha, deporte y pasos, y confirmar explícitamente la creación.
- **FR-007**: Tras la confirmación, el sistema DEBE crear en Garmin solo la sesión seleccionada y programarla en la fecha elegida; no DEBE enviar las demás sesiones del PDF.
- **FR-008**: El sistema DEBE informar si la sesión se creó, sigue pendiente de confirmar o falló; ante un resultado ambiguo, no DEBE reintentar automáticamente.
- **FR-009**: El sistema DEBE detectar una repetición de la misma acción local y evitar que una doble pulsación cree dos sesiones.
- **FR-010**: El procesamiento del PDF y sus datos DEBE permanecer en este ordenador. El PDF original DEBE eliminarse después de procesarlo y no DEBE guardarse en Git ni enviarse a servicios externos.
- **FR-011**: Las escrituras hacia Garmin DEBEN ocurrir únicamente al confirmar la acción; cargar, interpretar, seleccionar, editar o cancelar no DEBE escribir en Garmin.
- **FR-012**: El MVP DEBE admitir sesiones de carrera. Una sesión con deporte o estructura no compatible DEBE mostrarse como no publicable, sin simplificarla silenciosamente.

### Datos implicados *(si el cambio toca datos)*

- **PDF mensual**: documento que aporta el plan del mes; se procesa temporalmente y se elimina al terminar la interpretación.
- **Sesión interpretada**: fecha, deporte, nombre y pasos extraídos del PDF, junto con los avisos que necesiten revisión; se conserva localmente mientras la persona la revisa.
- **Resultado de publicación**: identificador/estado de la sesión creada en Garmin y fecha programada, para informar del resultado y prevenir duplicados.

## Aporte a la media maratón

Permite trasladar al calendario de Garmin, con revisión de la persona, las sesiones de carrera del plan que preparan la media maratón. No modifica el plan ni propone cambios de ritmos, distancias o estructura.

## Criterios de éxito *(obligatorio)*

### Resultados medibles

- **SC-001**: En un PDF sintético mensual con sesiones conocidas, la lista presenta todas las sesiones legibles con la fecha y el orden de pasos que aparecen en el documento.
- **SC-002**: La persona puede localizar y seleccionar una sesión de series de miércoles; el resto de sesiones queda sin seleccionar y sin publicar.
- **SC-003**: Tras revisar y confirmar una sesión de prueba, aparece en Garmin como entrenamiento y queda programada para la fecha elegida.
- **SC-004**: En pruebas de carga, interpretación, selección, edición y cancelación no se produce ninguna escritura a Garmin.
- **SC-005**: Un PDF ilegible, una sesión ambigua o un error de Garmin se muestran claramente y nunca se presentan como una publicación completada.
- **SC-006**: El documento original no permanece almacenado después de la interpretación ni se transmite fuera del ordenador.


## Verificación focalizada

Por instrucción expresa del propietario, para esta funcionalidad Claude ejecutará solo pruebas nuevas y focalizadas de la spec 0098; no ejecutará la batería completa del backend/frontend ni `comprobar.py ci`.

La batería de esta funcionalidad cubrirá:

- Lectura de PDFs sintéticos de varias páginas: extracción de todas las sesiones, fechas, pasos y detección de la sesión de series del miércoles.
- PDFs inválidos, cifrados, vacíos, demasiado grandes o ambiguos: mensaje claro y cero publicaciones.
- Selección de una sola sesión, edición de la vista previa, cancelar y doble confirmación: solo la sesión confirmada se procesa y no se duplica.
- Interpretación asistida con resultados controlados/ficticios: no inventar campos y señalar ambigüedades; sin enviar el PDF a servicios externos.
- Publicación con Garmin simulado: verificar el entrenamiento y la fecha enviados, errores, timeout ambiguo e idempotencia. No iniciar sesión ni escribir en Garmin real durante las pruebas.

Claude ejecutará esos tests focalizados al completar las tareas de 0098 y reportará exactamente sus resultados; no afirmará que pasó la suite general.
## Supuestos

- El MVP procesa un PDF cada vez, correspondiente a un mes, de hasta 10 MB.
- Se admiten PDFs con texto legible; OCR para documentos escaneados queda fuera del MVP y se informa como no compatible.
- Se muestra el contenido de todas las sesiones, pero la persona crea una sola por acción; los miércoles de series se destacan como ayuda, no se seleccionan automáticamente.
- Si el PDF contiene una fecha, se usa como fecha propuesta de programación; la persona puede corregirla antes de confirmar.
- La IA se ejecuta localmente; no se envía el PDF a un proveedor remoto.
- El MVP crea sesiones de carrera y las programa en Garmin Connect. Enviar el entrenamiento directamente al reloj es una acción separada y queda fuera de alcance.

## Datos sensibles *(obligatorio)*

El PDF puede contener información personal y de entrenamiento. Se procesa localmente, no sale del ordenador, no se incluye en logs ni fixtures reales y no se guarda en Git. Las pruebas usan PDFs inventados. El original se elimina al terminar la interpretación. La autenticación de Garmin sigue siendo exclusiva del backend y sus tokens no se exponen a la web.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Interpretar PDFs escaneados mediante OCR | Alcance MVP | media | pendiente |
| P2 | Crear de una vez todas las sesiones del mes | Alcance MVP | baja | pendiente |
| P3 | Enviar automáticamente la sesión creada al reloj | Alcance MVP | baja | pendiente |
| P4 | Verificar SC-003 con Garmin real, con una sesión confirmada por el propietario | Implementación | alta | hecho (spec 0098) |
| P5 | Medir el modelo local real con PDF inventados | Implementación | alta | pendiente |
| P6 | Avisar si una sesión igual (fecha y pasos) ya se creó en una importación anterior | Implementación | media | hecho (spec 0099, T024) |

## Veredictos y limitaciones (2026-12-13)

Todo con PDF inventados, IA y Garmin simulados.

| Criterio | Veredicto | Evidencia |
|---|---|---|
| SC-001 | Cumple (IA simulada) | `test_importador_pdf_entrenamientos.py`: fechas por casilla, varias páginas, orden de los pasos |
| SC-002 | Cumple | `EntrenamientosPage.test.tsx` y `entrenamientos-pdf.spec.ts`: destaque sin selección automática y una sola publicación |
| SC-003 | Cumple (comprobado por el propietario) | Sesiones confirmadas creadas y programadas en Garmin Connect; antes, con Garmin simulado |
| SC-004 | Cumple | Sin confirmación no se llama a Garmin (backend, Vitest y Playwright) |
| SC-005 | Cumple | PDF no válidos, avisos de ambigüedad y estados `fallido`, `creado_sin_programar` y `resultado_desconocido` |
| SC-006 | Cumple | El PDF se trata en memoria; la IA solo admite loopback y recibe texto |

Limitaciones:

- El modelo local `qwen3.5:4b`, probado con un PDF real, interpreta mal los pasos; por eso la notación habitual se lee con reglas fijas y el modelo solo ve lo que no reconozcan.
- La protección contra duplicados vale dentro de una importación. Cargar otra vez el mismo PDF crea sesiones nuevas y permite volver a crear la misma en Garmin.
- Al salir de la pestaña se pierde la lista cargada.
- Antes de usarlo: auditoría independiente (cambio `crítico`, escribe en Garmin), aplicar `schema.sql` a la base local y reiniciar el dashboard.

## Registro de cambios de la spec

- 2026-12-12 — creada como borrador desde `main`; pendiente de revisión y aprobación del propietario.
- 2026-12-12 — el propietario limita las pruebas de esta funcionalidad a la batería focalizada descrita aquí; no ejecutar la suite general.
- 2026-12-12 — el propietario aprueba la spec; revisión de claridad completada sin preguntas pendientes. Se autoriza continuar con el plan.
- 2026-12-13 — el propietario aprueba el plan y las tareas, con retención de 24 horas para importaciones y sesiones y de 180 días para el estado de publicación.
- 2026-12-13 — el propietario autoriza que Claude Code prepare el `handoff.md` en lugar de Codex (transferencia de la spec 0084) antes de implementar.
- 2026-12-13 — implementación terminada (T001–T029) y verificada solo con pruebas focalizadas; la spec sigue `en curso` hasta la auditoría independiente.
- 2026-12-13 — probando con un PDF real, la lectura se rehace por posición y con reglas fijas para la notación habitual, con la IA local solo como respaldo (el propietario aclara a la auditoría que es desarrollo dentro del diseño aprobado).
- 2026-12-13 — auditoría de Codex `BLOQUEADA` (A-001 y A-004 aceptados por el propietario; A-002, A-003, A-005 y A-006 abiertos). El propietario decide: reintento de la programación, no inventar la duración y no ejecutar `comprobar.py ci`. Corregidos en T030–T034.
- 2026-12-13 — cerrada: auditoría de Codex `APROBADA` sobre f01cf87 (CI local omitida por decisión del propietario) y «pásalo» del propietario. P1, P2, P3, P5 y P6 quedan pendientes.
