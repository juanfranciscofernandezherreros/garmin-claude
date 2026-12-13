# Guía de validación rápida

Usar únicamente datos sintéticos, PostgreSQL desechable y Garmin simulado. No leer `.env`, `.garmin_tokens`, `data/`, la base real ni Garmin real.

1. Aplicar la migración en una base efímera y cargar sesiones locales y Garmin con coincidencias, cambios, eliminaciones y posibles duplicados.
2. Descargar un intervalo: comprobar sesiones, origen, frescura, cero duplicados y cero escrituras en el doble Garmin.
3. Repetir la descarga y provocar un fallo: comprobar idempotencia y conservación de la última copia válida.
4. Comparar: comprobar una sola clasificación por diferencia y conflicto ante cambios concurrentes.
5. Seleccionar operaciones sin confirmar: comprobar cero escrituras; confirmar un subconjunto y comprobar que solo ese subconjunto se aplica.
6. Interrumpir una escritura: comprobar estado incierto, sin reenvío automático, y recuperación explícita.
7. Probar dos usuarios, escritorio, 375 px, teclado, ambos temas, consola, backend, frontend, compilación, Playwright y axe.

Comprobaciones de cierre: `comprobar.py coherencia`, `comprobar.py contrato` y `comprobar.py ci`.
