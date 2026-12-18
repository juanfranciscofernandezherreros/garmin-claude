# Auditoría inicial de riesgos — 0106

**Fecha**: 2026-12-17. **Base**: `main`, commit `583e4725ccd918b5cc602d6f45acbba8774cd2dc`.

Revisión estática focalizada de las fronteras de identidad, acceso y costes. No es la auditoría independiente del candidato final ni una comprobación de la infraestructura real. No se leen secretos, datos de producción, archivos de sesión ni registros.

| Componente | Evidencia en el código | Riesgo / obligación para el plan |
|---|---|---|
| Inicio de sesión | `app/entrar.jsx`, `app/page.jsx`, `app/api/v1/[...path]/route.js`: login de propietario; la consulta de sesión selecciona una identidad vinculada y `id=1` | Sustituir la condición monousuario por alta e identidad verificada; preservar el rol propietario, no eliminar simplemente el filtro. |
| Puente de Amplify | `app/api/v1/[...path]/route.js` construye un evento sin identidad de petición y añade secretos del propietario en rutas sensibles | Contexto de identidad de servidor, validación por operación, rechazo de usuario ausente y comprobación de permisos antes de adjuntar secretos. |
| Lambda privada | `backend/app/lambda_handler.py` conserva la aplicación en `_app` y crea el ámbito de cada petición; las credenciales de Garmin y de IA ya son contextuales | Identidad por petición con limpieza incluso ante errores; pruebas de concurrencia y reutilización caliente. Mantener invocación privada. |
| Usuario de repositorios | `backend/app/repositories/connection.py`, `usuario_actual()` selecciona `GARMIN_USUARIO` o el único usuario; `user_context.py` lo encapsula | El modo público nunca debe resolver desde una variable ambiental ni pasar a propietario al faltar identidad; adaptar el modo local sin regresión. |
| Esquema y migración | `backend/db/schema.sql`, `migrations/20261215170000_garmin.sql`: tablas con `user_id`, RLS habilitada; `actividades` tiene PK global `id` | Inventariar grants y políticas reales por rol. RLS habilitada no acredita aislamiento del rol de conexión. Revisar claves simples, foráneas, índices, conflictos y operaciones indirectas. |
| Escrituras de actividades | `backend/app/repositories/garmin_data.py`: inserción con `ON CONFLICT (id)` | Ajustar identidades y conflictos al ámbito del usuario; probar dos usuarios con el mismo identificador externo. |
| Caché de panel | `backend/app/services/dashboard_cache.py`: caché con una única clave, datos, vistas y fichas; `backend/app/repositories/huella.py` filtra recuentos por usuario | Una huella de recuentos y marcas no sustituye identidad. Probar resultados, ETag, coincidencias, invalidación y aislamiento de cachés por usuario. |
| MCP personal | `app/mcp/route.js`, `app/_lib/mcp.mjs`: token reservado al propietario y evento de solo lectura sin identidad explícita | Fijar ámbito de propietario tras validar el token; no permitir selección de usuario ni acceso al token desde cuentas públicas. |
| Frontend | `frontend/`, `app/page.jsx`: interfaz React existente, sesión y panel | Inventariar datos iniciales, supuestos de plan, almacenamiento local, reintentos y estados vacíos; comprobar cambio de cuenta y cierre de sesión. |
| Configuración y costes | `amplify.jsonc`, `package.json`, `infra/`, spec 0103: Amplify Gen 3 y Lambda privada, otros servicios AWS e IA | Verificar plan y uso vigente, límites y posibles costes por separado, pausas, registros y abusos. No abrir altas con un presupuesto meramente informativo. |
| Cliente móvil | `origin/feature/0105-android-capacitor`, spec 0105 | Ya existe un prototipo móvil independiente; revisar contratos de sesión en coordinación, sin mezclar su rama ni dar por probado su funcionamiento. |

## Documentación de AWS consultada

- Planes, límites y exceso: <https://aws.amazon.com/amplify/pricing/> y <https://docs.aws.amazon.com/amplify/latest/userguide/pricing.html>.
- Autenticación integrada, verificación y alta: <https://docs.aws.amazon.com/amplify/latest/userguide/backend-auth.html> y <https://docs.aws.amazon.com/amplify/latest/userguide/backend-auth-password.html>.
- Protección de datos y políticas: <https://docs.aws.amazon.com/amplify/latest/userguide/backend-rls.html>.
- Pausa de backend gratuito: <https://docs.aws.amazon.com/amplify/latest/userguide/deploy-backend.html>.
- Facturación separada de Lambda: <https://aws.amazon.com/lambda/pricing/>; alertas con posible retraso: <https://docs.aws.amazon.com/cost-management/latest/userguide/bcm-lite-view-budget.html>.

Basic anuncia una cuota fija de 0 USD y límites de cómputo, almacenamiento y transferencias. Eso no prueba que la cuenta AWS actual, la Lambda, los registros, el almacenamiento externo o la IA tengan gasto nulo. La compatibilidad de todos los servicios con 0 €/mes es una puerta de salida del diseño; no se abre el registro si no se acredita el modelo de coste. No se consultó facturación real.

## Pendiente antes de implementar

Inventario exhaustivo de rutas y efectos, tablas, consultas, roles de base, procesos de vida de sesión y datos, operaciones de terceros y límites. Diseño de migración, reversión, políticas de permisos, cobertura de pruebas sintéticas para toda la matriz de acceso y revisión de privacidad. Ninguna de estas comprobaciones se presenta como superada.
