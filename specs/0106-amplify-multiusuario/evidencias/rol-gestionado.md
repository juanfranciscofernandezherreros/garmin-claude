# T004 · Ensayo local y verificación pendiente del proveedor

2026-12-17 · Linux, Python 3.14 en entorno virtual, PostgreSQL 17.12 desechable en loopback. Con PG_BIN apuntando al directorio de binarios y PYTHONPATH=backend se ejecutó `python -m unittest -v backend.tests.integration.test_rls_multiusuario`. Una prueba superada sin omisiones.

En una tabla sintética, el propietario leyó tres filas antes de FORCE RLS y cero después sin contexto. El rol BYPASSRLS siguió viendo tres filas. El rol limitado leyó cero filas sin contexto, una de A y una de B en transacciones distintas, sin predicado de usuario en SELECT. Tras COMMIT y ROLLBACK se restableció el rol de conexión y un nuevo SET LOCAL ROLE sin identidad no devolvió filas. INSERT ajeno y cambio de propietario por UPDATE rechazados con SQLSTATE 42501. Se comprobó el contenido final.

Este ensayo cubre los mecanismos de PostgreSQL. Quedan pendientes las políticas reales de producto (T013/T019) y la capacidad del proveedor, privilegios y cierre de acceso directo en entorno sintético autorizado (T057). El registro sigue cerrado.
