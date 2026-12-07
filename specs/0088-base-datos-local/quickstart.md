# Guía de comprobación

1. Configurar `.env` local fuera de Git con PostgreSQL 19 en `127.0.0.1:5432`.
2. Comprobar lectura y escritura controladas en las 13 tablas del esquema `garmin`.
3. Ejecutar dashboard, plan, notas y comidas y confirmar que usan local.
4. Ejecutar la sincronización de Garmin solo con confirmación explícita y confirmar destino local.
5. Repetir con Supabase seleccionado, sin ejecutar sincronización real.
6. Probar host loopback y host remoto; verificar TLS y errores sanitizados.
7. Ejecutar las comprobaciones aplicables sin leer ni mostrar la cadena.
