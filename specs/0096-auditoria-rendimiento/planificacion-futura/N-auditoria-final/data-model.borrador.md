# Modelo de datos y estados — N-auditoria-final

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Entidades e invariantes

Registro pendiente→spec/tarea/commit/evidencia/estado; comparación runs/criterio/comparabilidad/límites. Sin nueva persistencia.

PostgreSQL local es fuente única de datos; API es puerta de interfaz. Cada acceso nuevo filtra usuario_actual(); no introducir almacenamiento de salud alternativo ni copiar datos reales. Cambios de esquema/contrato requieren aprobación explícita, migración y equivalencia; si no aplica documentarlo. Fixtures y evidencias inventados, UTF-8 y sanitizados.

## Validación

Matriz final escala/API/SQL/UI, golden/contratos/CI/docs/arquitectura, auditoría independiente; P1/P2 no cerrar incompletos.
