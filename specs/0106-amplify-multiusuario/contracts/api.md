# Contratos previstos — identidad, cuenta, planificación y datos propios

Borrador de diseño. Mantener `/api/v1` y los contratos de las 35 operaciones existentes para datos válidos del propietario. Contratos nuevos implementables tras plan aprobado; actualizar OpenAPI de FastAPI y documentar por separado rutas que resuelve Next.js, con tipos frontend y pruebas de paridad, no editar manualmente la salida generada. No se exponen URLs de Lambda ni la base. Todas las rutas de producto permanecen en la API única.

## Reglas transversales

- Mismo origen HTTPS; cookie de sesión `__Host-garmin`, `HttpOnly`, `Secure`, `SameSite=Strict`, `Path=/`, sin `Domain`. Mantener `X-Notas: 1` como defensa de origen, no como credencial. Validar `Origin` exacto en mutaciones y peticiones sensibles; protección CSRF también en login/registro/reset; prohibir CORS público comodín. Local conserva loopback y su contrato sin login cloud. No token de sesión en JavaScript, localStorage ni URL de retorno propia. Enlaces de confirmación los gestiona el proveedor y se sanitizan; no se registran querystrings de credenciales.
- Responses de usuario `Cache-Control: private, no-store`, `X-Content-Type-Options: nosniff`; no CDN de datos. ETag distinto por usuario/versión y recurso; 304 solo para formato y sesión correspondientes. Si falta o expira sesión, 401 y limpiar UI; 403 permiso, 404 recurso ausente o ajeno con misma forma/latencia razonable; 409 conflicto de versión/estado/idempotencia; 422 entrada inválida; 429 cuota con `Retry-After`; 503 servicio pausado, alta cerrada o capacidad sin acreditar. Cuerpo `ApiError` existente (`code`, `message`, `request_id`, `field_errors`), sin PII, tokens, SQL, stack traces o existencia de emails ajenos. El cliente no reintenta automáticamente 401/403/429 ni operaciones de escritura.
- Rutas de auth y cuenta validan JSON estricto (campos adicionales no admitidos, tamaño acotado y Unicode válido). No aceptar `user_id`, rol, token Garmin, identidad AWS ni indicación de propiedad de un recurso. Nunca adjuntar credenciales de Garmin/OpenAI a una ruta no expresamente permitida. `Origin` y cookie de sesión no se envían a Lambda como identidad; evento privado validado, no reflejado en respuesta.
- Controles de tamaño: mantener límites actuales de 20 000 bytes estándar, 4 MB PDF nube solo propietario, topes de respuesta Lambda. Paginar exportaciones y listas nuevas; sin descargas a S3 ni archivos temporales de salud. Mantener mismo origen en cliente móvil 0105 hasta su validación.

## Autenticación y cuenta (nube)

| Método y ruta BFF | Entrada | Salida y condiciones |
|---|---|---|
| `POST /api/v1/auth/registro` | `email`, `password`, nombre opcional, aceptación de aviso no sanitario | 202 genérico, correo de verificación del proveedor si se admite; cuenta no accede hasta verificación. Si cerrada, 503; si cupo, 429/503; duplicado sin enumeración de correo. No devuelve token ni datos de perfil del propietario. |
| `POST /api/v1/login` (existente) | `email`, `password` | `200 {"ok":true}` y cookie solo si sesión validada/verificada, identidad activa y cupo cuando procede; propietario actual compatible. 401/403 genérico sin credenciales correctas. Alta local perezosa/idempotente tras autenticar, no antes. |
| `POST /api/v1/auth/verificacion/reenviar` | `email` | 202 genérico con límite de correo e intentos. El proveedor valida su token en su flujo; no se crea endpoint que acepte un `emailVerified` del cliente. |
| `POST /api/v1/auth/recuperar` | `email` | 202 genérico; enlace de proveedor con callback permitido. |
| `POST /api/v1/auth/restablecer` | token de reset emitido por proveedor, contraseña nueva | 200/204 al confirmar; invalidar sesiones afectadas. El token es secreto transitorio, no se registra ni persiste. Si se usa página gestionada del proveedor, esta operación adapta su contrato sin duplicar implementación. |
| `POST /api/v1/auth/salir` | sin cuerpo | 204, invalidar sesión BFF y del proveedor, borrar cookie y cachés. Ante error de proveedor bloquear el token local y completar revocación mediante mecanismo seguro; no afirmar «revocado globalmente» si no está confirmado. |
| `POST /api/v1/auth/reautenticar` | contraseña actual o mecanismo reciente soportado por proveedor | 204 con elevación temporal de frescura, renovar sesión/cookie cuando proceda; no devolver contraseña, token ni aceptar un `fresh=true` del cliente. |
| `GET /api/v1/cuenta` | sesión válida | `200 PerfilCuenta`: nombre visible, correo propio si necesario, `estado`, `capacidades`, `estado_privacidad` y `ambito_sesion` opaco rotado por sesión; no expone sujeto de proveedor, filas de otras cuentas ni IDs de Garmin. |
| `PATCH /api/v1/cuenta` | `nombre` y preferencias permitidas | 200 perfil propio; cambio de email no incluido en campos, se reserva al flujo verificado del proveedor si se aprueba posteriormente. |
| `PUT /api/v1/cuenta/privacidad` | versión de aviso, decisión de tratamiento explícita válida | 200 estado propio; rechazar versión obsoleta. Permite retirar y deshabilitar nueva recogida bajo la política aprobada. |
| `POST /api/v1/cuenta/exportacion` | confirmación de solicitud con sesión reciente | 200 primera página estructurada y cursor opaco, acotado temporalmente. Exportación de datos propios, nunca secretos/tokens, sin bucket público ni envío a servicios de terceros. |
| `GET /api/v1/cuenta/exportacion?cursor=...` | cursor opaco y sesión correspondiente | 200 página siguiente; cursor expira y está vinculado a cuenta, sesión y versión de datos. Si cambió el conjunto, 409 y reiniciar exportación explícitamente; si identidad no corresponde, 404. |
| `POST /api/v1/cuenta/eliminacion` | confirmación explícita, reautenticación reciente, `Idempotency-Key` | 202 estado `borrando` o 204 si completado, revocar sesiones y bloqueo en el mismo inicio lógico; nunca aceptar un ID destino. Borrado del propietario no autoservicio (403). Ante fallo, reanudación mediante proceso operador acotado identificado por clave de operación, sin reactivar cuenta; el propietario puede cerrar servicio sin perder el procedimiento de derechos. |

No se crea `GET /usuarios` ni `PATCH /roles`, ni endpoints de exportación global. Los mecanismos específicos de SDK/proveedor se validan en pruebas de contrato y preview autorizado; cambios de ruta de callback se reflejan en contratos antes de implementación. La autenticación directa del proveedor no concede acceso a tablas: confirmar que las rutas de alta están cerradas por configuración cuando el interruptor lo dispone, y que un registro por fuera del BFF no omite admisión/cupo ni verificación. No se amplían roles IAM sin análisis y autorización específicos.

## Estado del panel / compatibilidad de datos

Para cuenta con datos y plan válidos, el contrato existente permanece (campos y semántica). Para nuevo usuario, propuesta de unión discriminada en los contratos generados, con rama adicional `estado_datos: "sin_datos" | "parcial"` y valores disponibles explícitos. No sustituir errores de formato, acceso o BD por estado vacío.

Ejemplo conceptual mínimo para `GET /api/v1/estado`, solo valores sintéticos:

```json
{
  "version": "1",
  "generated_at": "2026-01-01T00:00:00Z",
  "actividades": 0,
  "sync": {"ultima": null, "estado": "desconocido"},
  "capabilities": {"notas": true, "comidas": true, "sincronizar": false, "publicar_garmin": false, "interpretar_pdf": false},
  "estado_datos": "sin_datos",
  "estado_plan": "ausente"
}
```

La muestra supone tratamiento de datos permitido; si no, capacidades de recogida de salud se deshabilitan. `GET /dashboard` conserva claves compatibles de respuesta (`data: []`, `details: {}`, sincronización desconocida) y añade rama para plan ausente (`plan: null`, estado discriminante) y parcial; las métricas no disponibles son nulas o se omiten mediante esquema explícito, nunca cifras inventadas. `GET /vistas` usa rama discriminada para secciones ausentes y estados parciales con vistas disponibles tipadas; no entregar una forma incompleta pasando tipos mediante cast. `GET /plan` devuelve 404 `sin_plan` si no existe plan publicado; corrupto es un error distinto. `GET /comparacion` y detalle devuelven 404 genérico sobre recurso ausente o ajeno. Las listas de notas/comidas/seguimiento/peso/báscula devuelven sus listas vacías existentes mientras no haya datos. La UI representa «Aún no tienes actividades», «Crea tu planificación» y estados parciales, no métricas de ejemplo ni objetivos del propietario. Capacidad de `recalculo` false si no procede.

No fabricar plan con datos privados para satisfacer `plan_formato.resolver()`. Crear borrador de planificación propio únicamente tras acción del usuario. Mantener `expected_version` y errores de plan; cambios a planes publicados requieren confirmación del usuario.

## Borrador de plan (Python, detrás del BFF)

| Operación | Contrato |
|---|---|
| `GET /api/v1/plan/borrador` | 200 borrador propio `{estado,version,contenido}` o 404 `sin_borrador`. Plan publicado no se altera. |
| `PUT /api/v1/plan/borrador/{seccion}/{clave}` | Entrada parcial `datos`, `expected_version` (inicio mediante marcador vacío documentado); validar secciones existentes, esquema parcial, límite de tamaño y cambios concurrentes; 200 versión. Sin valores de propietario. |
| `DELETE /api/v1/plan/borrador` | Confirmación y versión; borra solo borrador, no plan existente. |
| `POST /api/v1/plan/borrador/publicar` | Confirmación, versión de borrador y versión esperada de plan (o ausencia); validar plan completo de usuario, promover filas en una transacción e invalidar caché propia. 422 si incompleto, 409 si conflicto. No escribe en Garmin. |

Si la validación existente requiere campos de objetivos de carrera o peso, no rellenarlos automáticamente ni exigirlos para registrarse; adaptar el estado parcial y definir campos obligatorios de publicación en el trabajo de implementación conforme a la constitución y reglas de plan.

## Frontera privada BFF → Lambda

Contrato interno v2, no HTTP de terceros. Campos propuestos: `version_evento: 2`, `request_id`, `method`, `path` canónico, `query` validada, `headers` de la allowlist y `body` base64/null; `contexto` asignado por BFF con `{user_id, rol, canal: "web"|"mcp"}` y estado/capacidades derivados de servidor; Lambda vuelve a validar el vínculo, estado y rol permitido para operación dentro de base. La autorización del evento proviene del invocador IAM restringido; no se pretende que el JSON por sí solo sea una firma criptográfica. Toda identidad ausente/inválida se rechaza; no se admite formato antiguo para peticiones públicas. En transición, registrar el formato v1 solo si un camino monousuario aislado y cerrado expresamente lo requiere y no pasa por la versión pública; preferencia: migrar BFF y Lambda de forma coordinada y mantener el alias previo exclusivamente para rollback controlado, no aceptar fallback a propietario en código público.

Los secretos existentes se añaden solo tras autenticar al propietario y comprobar método/ruta permitidos, nunca a alias público ni eventos MCP; la Lambda vuelve a verificar esa coincidencia y rechaza secretos inesperados. Los errores no reproducen evento/cookie/payload; el evento no se registra. `MCP` fija el propietario por un vínculo inequívoco y lista de herramientas de solo lectura existente, sin selección de usuario. Ambos pasos comparten admisión de gasto; las peticiones negadas no llegan a Lambda.

## Verificación de contrato

Generar OpenAPI desde FastAPI tras implementar, sincronizar `docs/openapi-v1.json` y tipos de `frontend/`; contrato BFF propio adicional documentado con pruebas Node, no fuente paralela de lógica de producto. Acreditar 35 operaciones existentes con matriz y todas las nuevas, cada estado HTTP, entradas omitidas/falsas, `user_id` en cabecera/query/body, token de otra cuenta, puentes directos, errores de sesión y ETag intercuenta. Las rutas del BFF no se anuncian como rutas locales inexistentes; distinguir modos en contratos y capacidades.

## Implementación (T055)

Las rutas de Python están en `docs/openapi-v1.json` (regenerado con `comprobar.py contrato actualizar`) y sus tipos en
`frontend/src/api/generated/schema.d.ts` (`npm run api:types`). Diferencias con este borrador:

- `POST /cuenta/eliminacion` responde **200** con `{estado: "borrando", fase}` desde la Lambda (la convención del
  contrato es 200 para el éxito); el BFF completa la fase del proveedor y responde 200 `{estado: "eliminada"}` o 202
  `{estado: "borrando", fase: "proveedor_pendiente"}`, quitando la cookie en ambos casos. Si queda pendiente, la
  siguiente entrada con la contraseña la termina (410 `eliminada`).
- Exportación: `POST /cuenta/exportacion` con `{confirmar: true}` da la primera página; `GET /cuenta/exportacion?cursor=`
  las siguientes. Página `{tabla, filas, cursor, total_tablas, tabla_numero}`. El cursor está ligado a la cuenta, a la
  versión de los datos y a 15 minutos (no a la sesión del proveedor).
- Reautenticación: el BFF exige una sesión creada en los últimos 10 minutos para exportar y eliminar; si no, 401
  `reautenticar`.
- Borrador: `PUT /plan/borrador/{seccion}/{clave}` con `{expected_version, datos}` (0 para empezar), `DELETE` con
  `?expected_version=`; `POST /plan/borrador/publicar` con `{confirmar: true, version_borrador, expected_version?}`.
  Un borrador incompleto da 400 `regla` sin escribir nada.
- `GET /plan` sin plan: 404 `sin_plan`. `/dashboard` y `/estado` añaden `estado_datos` y `estado_plan`; `/vistas`,
  `views: null` con esos estados.
- Privacidad: `PUT /cuenta/privacidad` con `{finalidad: "cuenta"|"salud", aceptada, version_aviso}`. Sin `salud`
  aceptada, una cuenta ordinaria no guarda peso, báscula ni seguimiento (400 `regla`).
- Errores del BFF: 401 `sin_sesion`/`reautenticar`/`credenciales`, 403 `prohibido`/`sin_verificar`, 410 `eliminada`,
  422 `validacion`/`enlace`, 429 `demasiadas` y 503 `alta_cerrada`/`cerrado`/`sin_autenticacion`/`sin_base`.
