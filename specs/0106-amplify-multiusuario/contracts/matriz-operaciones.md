# Matriz de autorización — API v1 existente

Inventario derivado de `docs/openapi-v1.json` en commit base `583e472`: 35 operaciones. Propuesta de 0106: todas las rutas de producto requieren identidad verificada y activa en nube salvo health. El permiso de propietario no anula el ámbito por fila ni las restricciones previas de modo; los datos de A o B nunca están bajo la identidad del propietario. El MCP personal conserva exactamente su lista de herramientas GET; no se abre el resto.

| Método | Ruta | Usuario ordinario (nube) | Propietario (nube) | MCP propietario |
|---|---|---|---|---|
| GET | `/api/v1/bascula` | Propios | Propios | Sí |
| DELETE | `/api/v1/bascula/{fecha}` | Propios | Propios | No |
| PUT | `/api/v1/bascula/{fecha}` | Propios | Propios | No |
| GET | `/api/v1/comidas` | Propias | Propias | Sí |
| POST | `/api/v1/comidas` | Propias | Propias | No |
| DELETE | `/api/v1/comidas/{comida_id}` | Propias | Propias | No |
| PATCH | `/api/v1/comidas/{comida_id}` | Propias | Propias | No |
| GET | `/api/v1/comparacion` | Dos actividades propias | Dos actividades propias | Sí |
| GET | `/api/v1/dashboard` | Propio | Propio | No |
| POST | `/api/v1/entrenamientos-pdf/interpretar` | Denegar | Previa autorización D6 | No |
| GET | `/api/v1/entrenamientos-pdf/publicaciones` | Denegar | Propias | No |
| POST | `/api/v1/entrenamientos-pdf/publicaciones` | Denegar | D7, confirmar e idempotencia | No |
| POST | `/api/v1/entrenamientos-pdf/publicaciones/{idempotencyKey}/programar` | Denegar | D7, confirmar e idempotencia | No |
| GET | `/api/v1/estado` | Propio | Propio | Sí |
| GET | `/api/v1/health` | Sin datos | Sin datos | No |
| GET | `/api/v1/notas` | Propias | Propias | Sí |
| POST | `/api/v1/notas` | Propias | Propias | No |
| DELETE | `/api/v1/notas/{nota_id}` | Propias | Propias | No |
| PATCH | `/api/v1/notas/{nota_id}` | Propias | Propias | No |
| GET | `/api/v1/peso` | Propio | Propio | Sí |
| DELETE | `/api/v1/peso/{fecha}` | Propio | Propio | No |
| PUT | `/api/v1/peso/{fecha}` | Propio | Propio | No |
| GET | `/api/v1/plan` | Propio o sin plan | Propio o sin plan | Sí |
| PATCH | `/api/v1/plan` | Propio, confirmar versión | Propio, confirmar versión | No |
| POST | `/api/v1/plan-garmin/sincronizacion` | Denegar | Solo PC según 0103 | No |
| DELETE | `/api/v1/plan/{seccion}/{clave}` | Propio, confirmar versión | Propio, confirmar versión | No |
| PUT | `/api/v1/plan/{seccion}/{clave}` | Propio, confirmar versión | Propio, confirmar versión | No |
| GET | `/api/v1/recalculo` | Propio, cálculo sin escrituras | Propio | Sí |
| POST | `/api/v1/recalculo` | Denegar | Solo PC para escrituras de plan en Garmin, según constitución II | No |
| GET | `/api/v1/seguimiento` | Propio | Propio | Sí |
| DELETE | `/api/v1/seguimiento/{fecha}` | Propio | Propio | No |
| PUT | `/api/v1/seguimiento/{fecha}` | Propio | Propio | No |
| POST | `/api/v1/sync` | Denegar | D5, petición explícita y sin borrado | No |
| POST | `/api/v1/garmin-personal/comprobacion` | Denegar | Spec 0107: comprobar la clave personal; no escribe | No |
| GET | `/api/v1/vistas` | Propias | Propias | Sí |
| GET | `/api/v1/vistas/actividad/{actividad_id}` | Propia | Propia | Sí |

**Anónimo / cuenta no verificada / revocada:** `GET /health` estático y sin acceso a BD/Lambda; el resto denegado antes de invocar el servicio. Sin excepción por parámetro, `GET` o existencia de recurso. Los recursos de salud requieren el estado de tratamiento aplicable aprobado. Las capacidades de interfaz no son un permiso; comprobar doblemente BFF y Lambda/servicio.

**Caso importante detectado:** `backend/app/services/recalculo_service.py::aplicar` escribe plan y Garmin; `settings.RUTAS_SOLO_PC` solo incluye `/api/v1/plan-garmin`. Aunque el contrato actual enumera `POST /recalculo`, la constitución vigente dice que las escrituras de plan en Garmin permanecen solo en el PC. El plan debe comprobar y cerrar ese desajuste cloud sin autorizar nuevas escrituras ni alterar la ejecución local; documentar con el propietario cualquier diferencia de comportamiento previo que se confirme. No se toca la ruta en esta fase.

**Otras superficies**: `GET /api/v1/openapi.json`, los tres assets de Swagger de `/api/v1/docs` conservan exposición local autorizada; en nube no se abre Swagger directo anónimo ni se permite proxificar rutas arbitrarias. `POST /api/v1/login` ya vive en el BFF y no está en el OpenAPI FastAPI. `POST /mcp` conserva token propietario, lectura y lista existente sin elegir usuario; `GET/DELETE /mcp` se mantienen no admitidos. Nuevas rutas de auth/cuenta y borrador se enumeran en [api.md](api.md). Todos los demás métodos, paths, alias, encoded separators, esquemas, host/origen o rutas no canónicas fallan cerrado; no ejecutar un prefijo de ruta como sustituto de lista positiva.

**Matriz de pruebas mínima:** propietario P, usuario A, usuario B, anónimo, no verificado, revocado, propietario por token MCP, identidad ausente en evento y permiso manipulado. Para cada operación se verificará estado HTTP, cuerpo sanitizado, efectos en las dos cuentas y llamada externa esperada (cero para denegaciones). Comparar inventario automáticamente contra OpenAPI generado y vigilar cambios; una ruta nueva sin decisión queda denegada.

## Implementación (T018, T055)

La lista positiva está en `app/_lib/autorizacion.mjs` y `backend/app/api/security.py` (idénticas: lo comprueba
`backend/tests/unit/test_autorizacion_0106.py`, que además exige que toda operación del OpenAPI tenga decisión).
Diferencias con la tabla de arriba, todas en el sentido más restrictivo o pendientes de decisión:

| Método | Ruta | Usuario ordinario | Propietario | MCP | Nota |
|---|---|---|---|---|---|
| POST | `/api/v1/recalculo` | Denegar | Propio (como hoy) | No | T038: pregunta abierta al propietario sobre pasarlo a solo PC |
| POST | `/api/v1/plan-garmin/sincronizacion` | Denegar | Denegar en la nube | No | Solo PC (`RUTAS_SOLO_PC`); la lista lo deniega antes |
| GET | `/api/v1/dashboard` | Propio | Propio | No | El MCP no la tiene (su lista es la de 0104) |

Operaciones nuevas de 0106 (Python, detrás del BFF), todas para cualquier cuenta activa y siempre sobre la propia:
`GET/PATCH /cuenta`, `PUT /cuenta/privacidad`, `POST/GET /cuenta/exportacion` y `POST /cuenta/eliminacion` (estas
tres con reautenticación reciente en el BFF), `GET/DELETE /plan/borrador`, `PUT/DELETE /plan/borrador/{seccion}/{clave}`
y `POST /plan/borrador/publicar`. Rutas del BFF (no llegan a la Lambda): `POST /login` y `POST /auth/{registro,
verificacion/reenviar, recuperar, restablecer, salir, reautenticar}`. `GET /health` lo responde el BFF sin base.
Cada cuenta ordinaria pasa además por la admisión de cuotas (`app/_lib/cuotas.mjs`) antes de invocar la Lambda.
