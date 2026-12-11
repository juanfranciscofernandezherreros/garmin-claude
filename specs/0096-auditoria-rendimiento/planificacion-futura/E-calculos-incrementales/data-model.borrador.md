# Modelo de datos y estados — E-calculos-incrementales

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Entidades e invariantes

Dependencia fuente/versión/fecha/usuario/vistas; resultado derivado con clave de versión y estado válido/inválido; cambio día y concurrencia invalidan. Sin nueva tabla por defecto.

PostgreSQL local es fuente única de datos; API es puerta de interfaz. Cada acceso nuevo filtra usuario_actual(); no introducir almacenamiento de salud alternativo ni copiar datos reales. Cambios de esquema/contrato requieren aprobación explícita, migración y equivalencia; si no aplica documentarlo. Fixtures y evidencias inventados, UTF-8 y sanitizados.

## Validación

api/perfiles, mutación notas/comidas/peso/plan/actividad y cambio fecha, incremental/completo, frío/caliente, concurrencia; meta ≤250 ms para trabajo equivalente.
