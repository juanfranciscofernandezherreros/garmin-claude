# Modelo de datos y estados — K-seguridad

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Entidades e invariantes

Roles migración/ejecución y permisos mínimos; identidad usuario_actual(); errores públicos sin DSN, registros agregados; versiones/riesgos. Si cambia esquema coordinar L.

PostgreSQL local es fuente única de datos; API es puerta de interfaz. Cada acceso nuevo filtra usuario_actual(); no introducir almacenamiento de salud alternativo ni copiar datos reales. Cambios de esquema/contrato requieren aprobación explícita, migración y equivalencia; si no aplica documentarlo. Fixtures y evidencias inventados, UTF-8 y sanitizados.

## Validación

Negativos Host/Origin, cuerpo grande, errores, permisos y aislamiento sintético; auditoría dependencias y remediaciones documentadas.
