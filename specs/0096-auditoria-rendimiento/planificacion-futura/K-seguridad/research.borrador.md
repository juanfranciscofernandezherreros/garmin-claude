# Investigación preliminar — K-seguridad

**Estado:** borrador auxiliar, no aprobado ni ejecutado. Referencia remota revisada: d02207495770bca457cc5ea44d6e8aba18acdc1e. Materializar bajo el número y rama reales siguiendo aprobaciones SDD.

## Decisión técnica

Modelo amenazas local: loopback, Host/Origin/cabecera, límites cuerpo, errores sanitizados. Revisar roles/RLS y aislamiento; X-Notas no es autenticación. No abrir red, no leer secretos; dependencias y permisos aprobados.

## Rutas y dependencias

backend/app/api/, config/, conexión/repositorios, backend/db/, dependencias y CI.

Origen: 0096/P5. Revalidar árbol y contratos sobre origin/main al crear la spec. Decisión definitiva y nuevas dependencias requieren aprobación del plan. Alternativa conservadora: mantener comportamiento si no se demuestra ventaja. Medir hipótesis necesarias antes de decidir, sin aplazar guardas.

## Aporte a la media maratón

Protege salud y continuidad del panel, sin cambiar objetivos.

## Evidencia y límites

Consultar informe-final.md, evidencias/indice.md y audit.md de 0096; 500 actividades por defecto, equipo Windows con carga variable, móvil emulado, 20.000 no medido. No tratar metas como hechos; no alterar evidencias históricas. Sin pruebas nuevas.
