# Modelo de datos y estados — J-pruebas-ci

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Entidades e invariantes

Cobertura herramienta/versión/módulo/ramas/exclusiones; mutantes categoría/resultado/caso; presupuesto determinista escenario/unidad/límite/versión/motivo.

PostgreSQL local es fuente única de datos; API es puerta de interfaz. Cada acceso nuevo filtra usuario_actual(); no introducir almacenamiento de salud alternativo ni copiar datos reales. Cambios de esquema/contrato requieren aprobación explícita, migración y equivalencia; si no aplica documentarlo. Fixtures y evidencias inventados, UTF-8 y sanitizados.

## Validación

CI nueva verde, regresiones deliberadas detectadas, cobertura/mutación comparable, reglas GitHub autorizadas. No declarar 0085/P1 hecho sin evidencia.
