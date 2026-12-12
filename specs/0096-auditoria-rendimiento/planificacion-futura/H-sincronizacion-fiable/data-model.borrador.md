# Modelo de datos y estados — H-sincronizacion-fiable

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Entidades e invariantes

Resultado sync: éxito real/parcial/fallo conforme contrato, conteos agregados y error sanitizado; sin tokens. Escritura Garmin solo por sync, identidad evita duplicados.

PostgreSQL local es fuente única de datos; API es puerta de interfaz. Cada acceso nuevo filtra usuario_actual(); no introducir almacenamiento de salud alternativo ni copiar datos reales. Cambios de esquema/contrato requieren aprobación explícita, migración y equivalencia; si no aplica documentarlo. Fixtures y evidencias inventados, UTF-8 y sanitizados.

## Validación

sync y dobles, lista fallida, fallo parcial, timeout, concurrencia, repetición y recuperación; API/UI no muestran éxito total falso. Cero llamadas Garmin real.
