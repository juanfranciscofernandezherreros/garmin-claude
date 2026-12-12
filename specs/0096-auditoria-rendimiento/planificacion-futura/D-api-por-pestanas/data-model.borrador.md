# Modelo de datos y estados — D-api-por-pestanas

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Entidades e invariantes

Datos comunes y proyecciones por pestaña, identidad/versión de snapshot, referencia a detalle, ETag y error tipado; schema runtime coherente con OpenAPI/cliente. Toda lectura filtra usuario_actual().

PostgreSQL local es fuente única de datos; API es puerta de interfaz. Cada acceso nuevo filtra usuario_actual(); no introducir almacenamiento de salud alternativo ni copiar datos reales. Cambios de esquema/contrato requieren aprobación explícita, migración y equivalencia; si no aplica documentarlo. Fixtures y evidencias inventados, UTF-8 y sanitizados.

## Validación

API check, golden/contratos, web y escala; bytes iniciales con 500 meta ≤1 MB (compresión explícita), solicitudes, mutaciones e invalidación, diez pestañas y compatibilidad.
