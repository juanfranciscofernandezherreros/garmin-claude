# Tareas: PostgreSQL local seleccionable por entorno

## Dependencias

T001 → T002 → T003/T004 → T005 → T006.

- [ ] T001 Documentar la configuración `.env` y actualizar la matriz de destinos en `CLAUDE.md` y `privacidad.md`.
- [ ] T002 [P] Implementar selección y sanitización de conexión, incluyendo TLS loopback, en `datos_bd.py`.
- [ ] T003 [US1] Adaptar `plan_bd.py`, `build_dashboard.py` y `notas_local.py` al destino seleccionado por `.env`.
- [ ] T004 [US1] Adaptar `garmin_sync.py` y `garmin_details.py` para escribir en el destino seleccionado.
- [ ] T005 [US2] Añadir comprobaciones de lectura/escritura local, errores sin cadena y regresión de selección Supabase.
- [ ] T006 Actualizar constitución, documentación de arquitectura, criterios, estado del producto y crear `handoff.md`.

## Cierre

Antes de marcar tareas: ejecutar comprobaciones aplicables, documentar las omitidas y no tocar Garmin Connect sin `--ejecutar` confirmado.
