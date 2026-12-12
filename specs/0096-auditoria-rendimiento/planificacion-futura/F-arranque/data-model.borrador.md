# Modelo de datos y estados — F-arranque

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Entidades e invariantes

Artefacto: huella, directorio generado, marca y estado; proceso propio puerto/readiness. Sin persistencia de salud.

PostgreSQL local es fuente única de datos; API es puerta de interfaz. Cada acceso nuevo filtra usuario_actual(); no introducir almacenamiento de salud alternativo ni copiar datos reales. Cambios de esquema/contrato requieren aprobación explícita, migración y equivalencia; si no aplica documentarlo. Fixtures y evidencias inventados, UTF-8 y sanitizados.

## Validación

arranque n equivalente y repetición; reapertura ≤1,5 s p50, contenido ≤1,2 s tentativos. Compilación aparte, puerto ocupado, cambio código, fallo y limpieza.
