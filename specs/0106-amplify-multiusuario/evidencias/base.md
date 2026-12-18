# T019 · Pruebas de la base y del contexto (fase 2)

2026-12-17 · Claude Code · Linux, Python 3.14.6 del entorno virtual, PostgreSQL 16 desechable en loopback (ejecutado
con un usuario sin privilegios: `initdb` no admite root), Node 22. Solo datos inventados; sin base real, AWS, Garmin ni IA.

## Qué se ha ejecutado

| Prueba | Resultado |
|---|---|
| `specs/0106-amplify-multiusuario/pruebas_aislamiento.py` (puerta de CI; incluye `test_migracion_0106`, `test_contexto_0106`, `test_identidades_0106`, `test_rls_multiusuario`, `test_entradas_multiusuario`, `test_plan_sesiones`, `test_repositories`) | 56 pruebas, 0 omitidas, OK |
| `backend/tests/unit/test_lambda.py` (contrato v2) | 18 OK |
| `backend/tests/unit/test_autorizacion_0106.py` (paridad con el BFF y cobertura de las operaciones de OpenAPI) | 2 OK |
| `backend/tests/unit/test_conjunto_conexiones.py` | OK |
| `node --test app/_lib/*.test.mjs` (autorización, identidades, evento v2, MCP y fixtures) | 18 OK |
| Batería completa del backend | Los mismos 36 fallos que ya había antes de empezar en esta rama (fechas de fixtures, contrato OpenAPI de seguimiento/recálculo, pruebas de rendimiento que necesitan su instancia). Ninguno nuevo. |

## Qué cubren

- **Migración** (anterior → 0106): propietario local inequívoco, vínculo histórico de la nube (`id=1`, `auth:<subject>`), vínculo ausente, ambiguo, ajeno o no válido sin cambiar nada (huella de recuentos y sumas de comprobación agregadas), no se aplica dos veces, alta y segundo propietario duplicados rechazados, dos cuentas con el mismo id de Garmin, `user_id` inmutable, FK válidas, publicación con sesión ajena rechazada, historial no regenerado al borrar, esquema nuevo = esquema migrado (columnas, restricciones y políticas), bloque común idéntico en los tres SQL, y vuelta atrás antes de altas (vuelve al esquema anterior y se puede reaplicar) y negada con altas, colisiones o datos de cuenta.
- **Políticas** con el rol `garmin_runtime` real: sin predicado de usuario solo se ve lo propio; sin usuario fijado, nada; escritura ajena rechazada por `WITH CHECK`; sin acceso a admisión, cuotas ni supresiones; sin DDL, `TRUNCATE` ni desactivar RLS; `rolbypassrls`, `rolcanlogin` y `rolsuper` falsos; todas las tablas del esquema con RLS.
- **Contexto**: cada transacción asume el rol y fija el usuario; tras `COMMIT` la conexión vuelve a su rol sin usuario; un error deshace y la conexión reutilizada vuelve limpia; en modo Lambda sin identidad se deniega y no hay vuelta al usuario de la configuración; dos hilos alternando cuentas con el mismo conjunto no se mezclan.
- **Puente de identidad**: altas cerradas por defecto, sin verificar no se crea nada, alta exactamente una vez con `ROLE_USER` y sin datos, cupo respetado con nueve altas simultáneas, cuenta existente entra con el registro cerrado, suspendida conserva su estado, suprimida no vuelve, y el rol `garmin_puente` no puede leer ninguna tabla.

## Limitaciones

- Es PostgreSQL 16 local; la base de Amplify es PostgreSQL 17 gestionado y se conecta como `amplify_admin`. Que ese rol pueda crear y asumir `garmin_runtime`/`garmin_puente` (y que el BFF pueda hacer `SET LOCAL ROLE garmin_puente`) **no está probado**: es T057 y necesita autorización. Sin esa prueba no se abre el registro.
- Pendiente la ejecución en Windows y en la CI remota.
- `POST /api/v1/recalculo` se mantiene solo para la cuenta propietaria en la nube, como hoy; si escribe en Garmin, decide el propietario (T038).
