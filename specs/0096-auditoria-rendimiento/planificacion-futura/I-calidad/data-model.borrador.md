# Modelo de datos y estados — I-calidad

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Entidades e invariantes

Plan conserva formato y semántica; validación pura entrada→errores, adaptadores CLI/repo; eventos de logging sin stdout global ni salud. Sin nueva persistencia.

PostgreSQL local es fuente única de datos; API es puerta de interfaz. Cada acceso nuevo filtra usuario_actual(); no introducir almacenamiento de salud alternativo ni copiar datos reales. Cambios de esquema/contrato requieren aprobación explícita, migración y equivalencia; si no aplica documentarlo. Fixtures y evidencias inventados, UTF-8 y sanitizados.

## Validación

Golden, contratos, CLI, arquitectura, imports/ciclos y concurrencia, lint y tipos aprobados; equivalencia y latencia.
