# Modelo de datos — Importar PDF mensual

Este modelo complementa `spec.md`. Los datos son locales; las entidades nuevas persisten en PostgreSQL bajo `garmin`. No se guarda el PDF original ni el texto completo extraído.

## Importacion (importación)

Representa una carga ya interpretada. Se crea después de leer y procesar todas las páginas.

| Campo | Tipo/regla | Descripción |
|---|---|---|
| `id` | UUID, requerido, único | Identificador aleatorio no adivinable de importación. |
| `user_id` | BIGINT requerido, FK a `garmin.users.id` | Propietario derivado de `connection.usuario_actual()`; nunca de la petición. |
| `creada_en` | timestamp UTC, requerido | Momento de procesado. |
| `expira_en` | timestamp UTC, requerido; posterior a `creada_en` | Borrado del borrador y sus sesiones al caducar. Propuesta: 24 horas desde interpretación. |
| `estado` | `lista`, `sin_sesiones`, `expirada` | Estado de ciclo de vida; se marca `lista` solo si terminó la interpretación. |

La tabla de importación contiene solo metadatos. No guardar nombre original del archivo, contenido binario, texto extraído, prompt ni respuesta bruta del modelo.

## SesionInterpretada (sesión interpretada)

Hija de una importación. Es la representación revisable antes de crear.

| Campo | Tipo/regla | Descripción |
|---|---|---|
| `id` | UUID, requerido, único | ID opaco para seleccionar la sesión. |
| `importacion_id` | UUID, requerido, FK a importación | Importación de origen. |
| `user_id` | BIGINT requerido, FK a `garmin.users.id` | Repite el propietario para aplicar aislamiento en cada consulta. Debe coincidir con `Importacion.user_id`. |
| `posicion` | entero, requerido, >= 0 | Orden en que se reconoció en el PDF. |
| `fecha` | fecha ISO, opcional | Fecha que el modelo encontró respaldada en el documento. Ausente significa que la persona debe indicar fecha antes de publicar. |
| `deporte` | enum; `carrera` en MVP | Deporte reconocido. Los incompatibles se conservan como no publicables y con aviso, sin conversión silenciosa. |
| `pagina_origen` | entero, requerido, >= 1 | Página donde está la celda del calendario. |
| `fila_calendario` | entero, requerido, >= 1 | Fila semanal del calendario que contiene la sesión. |
| `columna_dia` | enum `L`, `M`, `X`, `J`, `V`, `S`, `D`, requerido | Día de la semana de la celda; `X` corresponde a miércoles. |
| `nombre` | texto UTF-8, requerido, 1–120 caracteres | Nombre propuesto; editable antes de publicar. |
| `pasos` | JSON array validado, requerido, 1–100 pasos | Secuencia ordenada con tipo, objetivo y valor/unidad admitidos por Garmin; conserva calentamiento, series, recuperación y vuelta a la calma. |
| `evidencias` | JSON array, requerido | Extractos cortos y literales del texto extraído vinculados a los campos que sustentan. No incluye texto completo de páginas. |
| `avisos` | JSON array de códigos/textos permitidos | Fecha ausente, texto ambiguo, estructura no compatible u otra revisión necesaria. |
| `publicable` | booleano, requerido | Solo `true` si fecha, deporte y pasos validan; una edición se valida de nuevo en el backend. |

Los pasos y evidencias se limitan por esquema y longitud en el servidor. No aceptar claves desconocidas. La fecha, nombre, deporte y pasos corregidos por la persona se envían en la confirmación y vuelven a validarse contra el modelo Garmin permitido.

## IntentoPublicacion (intento de publicación)

Registra idempotencia y el resultado externo, con el mínimo de información para no repetir escrituras.

| Campo | Tipo/regla | Descripción |
|---|---|---|
| `idempotency_key` | UUID requerido, clave única junto con `user_id` | Generado al abrir la confirmación; reutilizado por reintentos de la misma petición. |
| `user_id` | BIGINT requerido, FK a `garmin.users.id` | Propietario actual; filtro obligatorio en cada lectura/escritura. |
| `sesion_id` | UUID requerido | Sesión elegida. No se crea una fila si la sesión pertenece a otro usuario o importación expirada. |
| `estado` | `en_progreso`, `programado`, `creado_sin_programar`, `resultado_desconocido`, `fallido` | Estado monotónico; un estado incierto o en progreso recuperado tras reinicio no vuelve a invocar la subida. |
| `garmin_workout_id` | entero/texto nullable | ID devuelto por Garmin al subir; nunca se inventa. Se exige para reintentar únicamente programación. |
| `fecha_programada` | fecha ISO nullable | Fecha final confirmada por la persona. |
| `creado_en`, `actualizado_en` | timestamps UTC requeridos | Auditoría técnica sin guardar el cuerpo de la petición. |

La solicitud de creación no contiene PDF ni texto libre arbitrario en su registro. Los errores se convierten en códigos y mensajes de estado permitidos; no persistir respuesta HTTP bruta, tokens, nombres de usuario, stacks ni payloads.

## Relaciones y caducidad

```text
Usuario local (connection.usuario_actual())
  └── Importacion 1 ── N SesionInterpretada
                           └── 0 ── N IntentoPublicacion
```

- Toda consulta aplica `user_id = connection.usuario_actual(con)` incluso si el ID es UUID.
- Importaciones y sesiones no publicadas caducan a las 24 horas (propuesta del plan); un trabajo de limpieza elimina filas vencidas. La caducidad no elimina estados de publicación mínimos en curso, programados o inciertos.
- Retención propuesta de estados terminales de publicación: 180 días; tras ese plazo se purga el identificador de Garmin y queda únicamente la clave/resultado mínimo necesario si la política de idempotencia lo requiere. Esta decisión debe confirmarse al aprobar el plan.
- Ninguna entidad conserva el archivo original ni el texto de todas sus páginas.
