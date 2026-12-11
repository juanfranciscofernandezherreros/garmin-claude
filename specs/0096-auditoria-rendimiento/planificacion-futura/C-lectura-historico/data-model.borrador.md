# Modelo de datos y estados — C-lectura-historico

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Entidades e invariantes

Actividad: identidad, fecha, resumen; detalle referenciado por identidad/usuario; proyección por cálculo, versión consistente; JSON conserva nulos, fechas, precisión y orden. Sin nueva tabla por defecto.

PostgreSQL local es fuente única de datos; API es puerta de interfaz. Cada acceso nuevo filtra usuario_actual(); no introducir almacenamiento de salud alternativo ni copiar datos reales. Cambios de esquema/contrato requieren aprobación explícita, migración y equivalencia; si no aplica documentarlo. Fixtures y evidencias inventados, UTF-8 y sanitizados.

## Validación

api/perfiles/escala, 100/500/2500/5000/20000 o límite; golden campo a campo, detalle ausente y vacío, memoria y bytes; reconstrucción ≤600 ms p50 con 500 tentativa.
