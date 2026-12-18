# T004 · Ensayo local y verificación pendiente del proveedor

2026-12-17 · Linux, Python 3.14 en entorno virtual, PostgreSQL 17.12 desechable en loopback. Con PG_BIN apuntando al directorio de binarios y PYTHONPATH=backend se ejecutó `python -m unittest -v backend.tests.integration.test_rls_multiusuario`. Una prueba superada sin omisiones.

En una tabla sintética, el propietario leyó tres filas antes de FORCE RLS y cero después sin contexto. El rol BYPASSRLS siguió viendo tres filas. El rol limitado leyó cero filas sin contexto, una de A y una de B en transacciones distintas, sin predicado de usuario en SELECT. Tras COMMIT y ROLLBACK se restableció el rol de conexión y un nuevo SET LOCAL ROLE sin identidad no devolvió filas. INSERT ajeno y cambio de propietario por UPDATE rechazados con SQLSTATE 42501. Se comprobó el contenido final.

Este ensayo cubre los mecanismos de PostgreSQL. Quedan pendientes las políticas reales de producto (T013/T019) y la capacidad del proveedor, privilegios y cierre de acceso directo en entorno sintético autorizado (T057). El registro sigue cerrado.

## T057 · Entorno gestionado (2026-12-18)

Preview de la rama en Amplify (`pr-109-thq5--garmin-claude.amplify.app`), con datos sintéticos del propietario:

- Migraciones aplicadas por el despliegue con `amplify_admin` (sin CREATEROLE ni SET ROLE): en verde desde `2499630`.
- `select garmin.aislamiento_base()` en la base de preview: **`t`**, informado por el propietario. La RLS forzada al
  dueño (`20261217170000_rls_forzada.sql`) protege de verdad: `amplify_admin` no tiene BYPASSRLS ni es superusuario (P9).
- Alta real con correo, verificación por correo e inicio de sesión: correctos (propietario, 18/12).
- Una cuenta nueva ve «Tu cuenta todavía no está conectada a Garmin», sin errores (panel de terceros cerrado).
- La API de datos de Amplify no tiene permisos sobre `garmin` (`REVOKE` a `anon` y `authenticated` en la migración);
  no se ha probado aparte contra el preview.
