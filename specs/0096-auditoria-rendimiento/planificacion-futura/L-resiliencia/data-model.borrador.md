# Modelo de datos y estados — L-resiliencia

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Entidades e invariantes

Manifiesto sin datos: versión esquema, fecha, checksums, recuentos, resultado/duración; backup fixture temporal no versionado; migración ID/precondición/estado/recuperación. RPO/RTO solo ensayo.

PostgreSQL local es fuente única de datos; API es puerta de interfaz. Cada acceso nuevo filtra usuario_actual(); no introducir almacenamiento de salud alternativo ni copiar datos reales. Cambios de esquema/contrato requieren aprobación explícita, migración y equivalencia; si no aplica documentarlo. Fixtures y evidencias inventados, UTF-8 y sanitizados.

## Validación

Backup fixture→restore aislado→checksums/recuentos/API; migración sintética soportada, fallo y recuperación, límites/limpieza.
