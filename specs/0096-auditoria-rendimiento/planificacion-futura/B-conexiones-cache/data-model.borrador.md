# Modelo de datos y estados — B-conexiones-cache

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Entidades e invariantes

Conexión disponible/prestada/descartada/cerrada; transacción commit/rollback antes de devolución. Huella por usuario, fecha y versión; señal de código y ETag coherentes. No secretos en métricas, sin cambio de esquema por defecto.

PostgreSQL local es fuente única de datos; API es puerta de interfaz. Cada acceso nuevo filtra usuario_actual(); no introducir almacenamiento de salud alternativo ni copiar datos reales. Cambios de esquema/contrato requieren aprobación explícita, migración y equivalencia; si no aplica documentarlo. Fixtures y evidencias inventados, UTF-8 y sanitizados.

## Validación

Capas api/sql/perfiles; p95 caliente y 304, invalidación, conexiones, rollback, concurrencia, aislamiento usuarios ficticios, agotamiento, shutdown y desconexión. Meta conjunta ≤60 ms p95 tentativa.
