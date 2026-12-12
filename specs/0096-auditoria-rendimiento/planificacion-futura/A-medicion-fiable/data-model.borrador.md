# Modelo de datos y estados — A-medicion-fiable

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Entidades e invariantes

Ejecución: schema_version, run_id, fecha, SHA completo, dirty, hash SHA-256 de archivos rastreados permitidos ordenados y fixtures, semilla, entorno sanitizado, escenarios/métricas. No diffs ni rutas privadas. Build: destino propio, huella y estado, procesos propios y limpieza; no tablas ni contratos de producto.

PostgreSQL local es fuente única de datos; API es puerta de interfaz. Cada acceso nuevo filtra usuario_actual(); no introducir almacenamiento de salud alternativo ni copiar datos reales. Cambios de esquema/contrato requieren aprobación explícita, migración y equivalencia; si no aplica documentarlo. Fixtures y evidencias inventados, UTF-8 y sanitizados.

## Validación

test_medidas/test_arranque/test_aislamiento, smoke; benchmark histórico `node frontend/tests/performance/benchmark.cjs --json <salida-temporal>` solo tras aislar también compilación. Navegador ausente, puertos ocupados, fallo build, JSON, hashes de artefactos preexistentes idénticos. Capa arranque y repetición nueva; no repetir evidencia histórica.
