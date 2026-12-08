# Modelo de datos y contratos internos

## Principios

- Las tablas existentes del esquema `garmin` siguen siendo la fuente de verdad.
- Las entidades y DTOs no contienen credenciales ni cadenas de conexion.
- Toda consulta/escritura se limita al usuario actual y conserva RLS, upsert e historial.
- Un snapshot es una proyeccion derivada, versionada y regenerable.

## Entidades

| Entidad | Campos relevantes | Reglas |
|---|---|---|
| ContextoUsuario | `user_id` | Se obtiene del contexto seguro; toda lectura lo filtra. |
| Actividad | id Garmin, inicio, tipo, nombre, distancia, duracion, resumen, detalle | Pertenece a un usuario; detalle puede llegar por partes. |
| Registro diario | fecha, tipo, payload Garmin | Clave por usuario/fecha/tipo; admite huecos y reintentos. |
| Metrica | nombre, fecha/periodo, payload | Upsert por usuario/nombre. |
| PesoBascula | `fecha`, `origen`, campos disponibles | Conserva precedencia y transacciones actuales. |
| Plan | `carreras`, `semanas`, `detalle`, `dias`, `textos` | Fuente unica; valida entero e historial. |
| Nota | id, fecha, texto | Limite actual; nunca se registra el contenido. |
| Comida | id, fecha, momento, texto | Limite actual; nunca se registra el contenido. |
| Sincronizacion | inicio, fin, recuentos, estado, errores agregados | Sin tokens ni payloads personales en logs. |
| Snapshot | `version`, `generated_at`, datos de vista, capacidades offline | Derivado de servicios; se invalida al cambiar contrato. |

## DTOs

- `DashboardResponse`: snapshot conectado de las diez pestanas y estado de sincronizacion.
- `PlanResponse`/`PlanChange`: plan validado; no acepta argumentos de borrado Garmin.
- `NoteCreate`/`NoteUpdate` y `MealCreate`/`MealUpdate`: limites y fechas validas.
- `SyncRequest`: solo opciones permitidas por politica y sin parametros arbitrarios.
- `ApiError`: codigo estable, mensaje seguro y detalles de validacion no sensibles.
- `OfflineSnapshot` y `WatchSnapshot`: subconjuntos versionados para apps y reloj.

## Campos canonicos citables

Las tareas deben citar estos nombres exactos cuando implementen validacion o persistencia: `ContextoUsuario.user_id`, `Plan.carreras`, `Plan.semanas`, `Plan.detalle`, `Plan.dias`, `Plan.textos`, `Nota.texto`, `Comida.texto`, `PesoBascula.fecha`, `Snapshot.version`, `Snapshot.generated_at`, `OfflineSnapshot.version` y `WatchSnapshot.version`.

## Estados

1. Sincronizacion: `solicitada -> ejecutando -> completada`, o `ejecutando -> parcial/fallida`; se conservan datos validos previos.
2. Snapshot: `no disponible -> generado -> publicado localmente -> obsoleto`; se regenera, no se edita.
3. Migracion: `fachada antigua -> paralelo -> contrato nuevo -> retirada`, con rollback entre estados.

## Validacion

Fechas ISO, identificadores acotados, textos con limites actuales y payloads compatibles. Ningun campo secreto en respuestas; errores de conexion normalizados. El plan se valida entero antes de escribir.
