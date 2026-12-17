# Contrato de la API local de producto

## Frontera

Base: http://127.0.0.1:5182/api/v1. La API solo escucha en loopback. Valida Host, Origin permitido y X-Notas: 1 en rutas de datos. No hay acceso remoto ni autenticación web; el contexto de usuario lo resuelve el backend desde GARMIN_USUARIO o el único usuario local. El cliente nunca elige user_id.

JSON UTF-8. Fechas ISO. Los routers validan y delegan en servicios; no ejecutan SQL, procesos arbitrarios ni llamadas Garmin directamente. Los repositorios solo acceden a PostgreSQL local.

Los errores usan el formato ApiError existente: código estable, mensaje en español saneado, identificador de solicitud opcional y errores de campo. No incluyen cadena de conexión, tokens, texto de notas/comidas ni payload Garmin.

## Rutas de lectura existentes

| Método | Ruta | Uso |
|---|---|---|
| GET | /health | Estado de proceso y versión de API, sin datos personales. |
| GET | /dashboard | Actividades, detalles, plan, sincronización y capacidades para el dashboard. |
| GET | /estado | Spec 0096 (P17): versión, fecha, número de actividades, sincronización y capacidades, sin el cuerpo de /dashboard. Misma marca ETag. |
| GET | /vistas | Cálculos de pestañas compuestos por el backend. |
| GET | /vistas/actividad/{id} | Spec 0096 (P33): la ficha de una actividad (parciales, zonas, series, ejercicios), pedida al abrirla. `/vistas` ya no lleva `actividad.detalle`. Misma marca ETag. 404 si no existe. |
| GET | /comparacion | Comparación de actividades que consume el dashboard conectado. |
| GET | /plan | Plan validado y su versión. |
| GET | /notas | Notas del usuario local. |
| GET | /comidas | Comidas apuntadas por el usuario local. |
| GET | /peso | Historial de peso permitido para la pestaña Peso. |
| GET | /bascula | Mediciones de composición corporal. |
| GET | /seguimiento | Registro diario del usuario (spec 0102). |
| GET | /recalculo | Propuesta de recálculo, sin escritura (spec 0103). |
| GET | /docs y /openapi.json | Documentación generada desde rutas y esquemas. |

Las rutas de /dashboard y /vistas siguen siendo la fuente de las pestañas agregadas; no se exponen tablas ni SQL.

## Operaciones de escritura

| Método | Ruta | Cuerpo/efecto | Regla |
|---|---|---|---|
| POST | /notas | fecha, texto | Validar fecha y texto; inserta en garmin.notas. |
| PATCH | /notas/{id} | texto | Cambia nota existente del usuario. |
| DELETE | /notas/{id} | ninguno | Borra solo nota del usuario. |
| POST | /comidas | fecha, momento, texto | Fecha no futura y momento 1–6. |
| PATCH | /comidas/{id} | momento, texto | Cambia apunte existente. |
| DELETE | /comidas/{id} | ninguno | Borra solo apunte del usuario. |
| PATCH | /plan | seccion, clave, datos, expected_version | Mantiene contrato actual y valida el plan completo. |
| PUT | /plan/{seccion}/{clave} | datos y expected_version | Crea o reemplaza entrada validada del plan. |
| DELETE | /plan/{seccion}/{clave} | expected_version | Borra entrada y conserva historial. |
| PUT | /peso/{fecha} | kg | Alta/corrección de pesaje manual dentro de límites actuales. |
| DELETE | /peso/{fecha} | ninguno | Borra únicamente el pesaje manual de esa fecha. |
| PUT | /bascula/{fecha} | campos medidos | Alta/corrección validada; los campos omitidos conservan el valor actual. |
| DELETE | /bascula/{fecha} | ninguno | Borra medición; conserva el pesaje manual asociado según regla actual. |
| PUT | /seguimiento/{fecha} | Registro diario | Guarda solo el registro propio, con permiso de salud cuando proceda. |
| DELETE | /seguimiento/{fecha} | ninguno | Borra solo el registro propio. |
| POST | /recalculo | sin cuerpo | Aplica el recálculo con los permisos vigentes. |
| POST | /sync | sin comandos ni opciones arbitrarias | Ejecuta el flujo fijo, importa de Garmin y persiste en PostgreSQL local. |

Las mutaciones devuelven el recurso afectado o un resultado agregado saneado. Las escrituras de plan usan control de versión y devuelven 409 ante conflicto, sin cambios parciales.

## Sincronización Garmin

POST /sync conserva el flujo fijo de sincronización del dashboard. No acepta tokens, rutas, comandos, --since, --days ni borrado de actividades desaparecidas. Un fallo de Garmin no cambia la base de destino ni borra datos válidos.

La autenticación Garmin y el backfill histórico requieren entrada local y se ejecutan mediante comandos backend; no son endpoints HTTP. Las operaciones que escriben en Garmin Connect continúan siendo herramientas explícitas con --ejecutar, fuera de esta API.

## Notas y comidas: camino único

Las rutas versionadas llaman a una instancia de servicio y un repositorio por recurso. La compatibilidad HTTP antigua solo puede mantenerse como adaptación temporal a esos mismos servicios; nunca tiene SQL ni validación propia. Al retirar notas_local.py, la web queda servida como frontend estático y todas las operaciones de Notas usan /api/v1/notas.

## Compatibilidad y códigos

- 400: regla de negocio o payload inválido según contrato.
- 403: host, origen o cabecera local no permitidos.
- 404: recurso del usuario inexistente.
- 409: conflicto de versión o sincronización ya activa.
- 422: esquema de entrada inválido.
- 500: error interno saneado.
- 503: PostgreSQL local o integración requerida no disponible.
- El fallo de PostgreSQL local no dispara un fallback ni modifica el destino.

## Cambios de contrato

La generación de OpenAPI debe reflejar todas las rutas activas. La prueba contractual debe comprobar éxito, validación, privacidad, seguridad local y ausencia de endpoints de SQL arbitrario, credenciales, destino remoto o escritura implícita a Garmin.
