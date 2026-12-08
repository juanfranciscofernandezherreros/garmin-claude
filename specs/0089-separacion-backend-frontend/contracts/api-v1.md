# Contrato HTTP `/api/v1/`

El OpenAPI ejecutable se generara desde los esquemas del backend y se comprobara contra este inventario y las rutas de compatibilidad.

## Convenciones

- Base local durante la transicion: `http://127.0.0.1:5182`.
- JSON UTF-8, fechas ISO y errores `ApiError`.
- Ninguna respuesta contiene cadena de conexion, token, contrasena ni texto sensible en logs.
- Se mantienen proteccion local y autorizacion por contexto de usuario.

## Esquemas normativos

`GET /api/v1/health` devuelve exactamente:

```json
{"status":"ok","api_version":"v1"}
```

`GET /api/v1/dashboard` devuelve exactamente estas claves de primer nivel:

```json
{
  "version": "string",
  "generated_at": "datetime ISO-8601",
  "data": "objeto D equivalente a api/datos",
  "details": "objeto X equivalente a api/datos",
  "plan": "objeto PL equivalente a api/datos",
  "sync": "estado y recuentos agregados",
  "capabilities": "capacidades del cliente"
}
```

Las respuestas de notas y comidas tienen la forma `{ "items": [...] }`. Cada elemento conserva los campos actuales: nota (`id`, `fecha`, `texto`) y comida (`id`, `fecha`, `momento`, `texto`). Las mutaciones devuelven el recurso afectado.

Todos los errores tienen exactamente esta forma:

```json
{
  "code": "string",
  "message": "mensaje seguro en espanol",
  "request_id": "string o null",
  "field_errors": "objeto o null"
}
```

El plan usa `expected_version` en las modificaciones y devuelve `409` si la version recibida no coincide. La sincronizacion no acepta tokens, comandos, fechas arbitrarias ni la opcion de borrado masivo.

## Recursos

| Metodo | Ruta | Uso | Sustituye |
|---|---|---|---|
| GET | `/api/v1/dashboard` | Snapshot conectado de diez pestanas | `/api/datos` |
| GET | `/api/v1/plan` | Leer plan resuelto/validado | Lectura interna de `plan_bd.py` |
| PATCH | `/api/v1/plan` | Cambio limitado y validado | CLI/fachada de `plan_bd.py` |
| GET/POST | `/api/v1/notas` | Listar/crear notas | `/api/notas` |
| PATCH/DELETE | `/api/v1/notas/{id}` | Cambiar/borrar nota | `/api/notas/{id}` |
| GET/POST | `/api/v1/comidas` | Listar/crear comidas | `/api/comidas` |
| PATCH/DELETE | `/api/v1/comidas/{id}` | Cambiar/borrar comida | `/api/comidas/{id}` |
| POST | `/api/v1/sync` | Lanzar sincronizacion centralizada | `/api/sincronizar` |
| GET | `/api/v1/health` | Estado sin datos personales | Nuevo |
| GET | `/api/v1/openapi.json` | Contrato generado | `/api/openapi.json` |
| GET | `/api/v1/docs` | Swagger local | `/api/docs` |

## Compatibilidad y errores

Las rutas antiguas delegaran en los mismos casos de uso hasta completar equivalencia y rollback. Errores minimos: `400` payload, `403` origen/contexto, `404` recurso, `409` conflicto, `422` validacion, `500` interno normalizado y `503` dependencia no disponible. Ninguno incluye excepciones de conexion sin sanear.

## Fuera del contrato

No hay endpoint para credenciales Garmin, SQL arbitrario, acceso directo a tablas, borrado masivo, escritura Garmin sin confirmacion ni datos Connect IQ en tiempo real.

## Propuesta T056: vistas calculadas (PENDIENTE DE APROBACION; no implementada)

Nada de esta seccion forma parte del contrato hasta que el propietario la apruebe; al aprobarla, sus rutas pasan a «Recursos».

| Metodo | Ruta | Uso |
|---|---|---|
| GET | `/api/v1/vistas` | Resultados calculados de las pestanas, para que la pagina solo pinte |
| GET | `/api/v1/comparacion?a={id}&b={id}` | Comparar dos actividades (spec 0081) |

`/api/v1/vistas` no admite parametros y usa la fecha del ordenador. Devuelve exactamente `version`, `generated_at`, `today` y `views`. `views` es la misma estructura que `OfflineSnapshot` (misma `version`, mismo codigo: `services/snapshot_service.py`) mas lo que solo tiene la web:

| Clave | Pestana | Sustituye a (`ui/*.js`) | Ya en la instantanea |
|---|---|---|---|
| `salud` | Hoy y Resumen | `recuperacionDatos`, `sincronizacionDatos`, `pasosDatos`, `nivelSueno` | si |
| `agenda`, `hechas`, `kmSemanas` | Resumen y Plan | `dayPlan`, `steps`, `tarjetaHoy`, `kmPlanSemana`, `carrerasPorDia`, `hechasDelDia`, `textoHecha`, `subtituloFase`, `wkTag`, `esClub`, `kmAKm` | si |
| `planPestana` | Plan | `semanaActualPlan`, `cumplimientoDatos`, textos del plan | si |
| `agendaDias` | Agenda | `agendaDatos`, `agendaSemana`, `lineaActividad`, `saludDia` | si |
| `forma` | Forma y Resumen | `umbralDatos`, `zapatillasDatos`, `estadoDatos`, `equilibrioDatos`, `vo2Datos`, `predDatos`, `carrerasSeries`, `marcasDatos` | si |
| `actividad` | Actividad y ficha | `filtrarActividades`, `tiposPeriodo`, `totalesActividades`, `volumenSemanalAct`, `porTipoAct`, `calendarioAct`, `opacidadCal`, `ordenarActividades`, `kpisActividad`, `ritmoDetalle`, `RUN` | si |
| `nutricion`, `comidaHoy`, `calendarioComidas` | Nutricion y Resumen | `nutricionVista`, `comidaDeHoy`, `calendarioNutricion`, `nutDay` | si |
| `resumen` | Resumen | `volBarras` | si |
| `peso` | Peso | `basculaDatos` | no |
| `articulos` | Articulos | `articulos`, `articuloVista` | no |
| `coherencia` | aviso de cabecera | `coherencia` | no |

Todas esas funciones tienen ya su equivalente probado en `backend/app/domain/calculations/`; T057 las compone, no escribe calculos nuevos.

Los filtros de Actividad no necesitan consulta: `actividad` trae calculada cada combinacion de periodo, tipo y orden.

`/api/v1/comparacion` devuelve las filas por metrica, los avisos, el resumen por reglas y el texto para copiar, como `compararActividades`, `resumenComparacion`, `textoParaClaude` y `avisoComparar`. `404` si una actividad no existe; `422` si faltan o son la misma. No escribe nada ni llama a servicios externos.

### Lo que sigue en el frontend, por ser presentacion

Formato de numeros, fechas y ritmos (`ui/formato.js`); nombre, icono y color de cada tipo; escalas de graficas; busqueda por texto; seleccion de las dos actividades a comparar (`marcarComparar`); agrupar y ordenar las notas y comidas que apunta el usuario (`agruparNotas` y funciones de `ui/comidas.js`); y, a partir de la fecha del dispositivo, dias que faltan, proxima carrera, semana en curso y que dia ya calculado se ensena (igual que la app nativa tras T037).

