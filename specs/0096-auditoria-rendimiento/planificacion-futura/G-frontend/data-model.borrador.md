# Modelo de datos y estados — G-frontend

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Entidades e invariantes

Estado pestaña/filtros, referencia actividad, query keys ligadas a versión, gráfico mount/unmount. Fuente backend, sin copia persistente; precisión y accesibilidad.

PostgreSQL local es fuente única de datos; API es puerta de interfaz. Cada acceso nuevo filtra usuario_actual(); no introducir almacenamiento de salud alternativo ni copiar datos reales. Cambios de esquema/contrato requieren aprobación explícita, migración y equivalencia; si no aplica documentarlo. Fixtures y evidencias inventados, UTF-8 y sanitizados.

## Validación

web/escala, 10 pestañas × 3 tamaños × 2 temas × 2 modos; Forma móvil ≤800 ms, filtro ≤150, detalle ≤300, Forma escritorio ≤100, tentativos. Vitest/Playwright/axe, foco y consola.
