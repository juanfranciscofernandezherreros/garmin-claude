# Modelo de datos y estados — M-diseno-accesibilidad

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Entidades e invariantes

Matriz vista/viewport/tema/estado con snapshot sintético, tolerancias, resultado y revisión. Sin datos reales ni cambio contrato.

PostgreSQL local es fuente única de datos; API es puerta de interfaz. Cada acceso nuevo filtra usuario_actual(); no introducir almacenamiento de salud alternativo ni copiar datos reales. Cambios de esquema/contrato requieren aprobación explícita, migración y equivalencia; si no aplica documentarlo. Fixtures y evidencias inventados, UTF-8 y sanitizados.

## Validación

Playwright/axe, snapshots, teclado, contraste, escritorio/tableta/móvil y temas; latencia, contenido y revisión manual registrada.
