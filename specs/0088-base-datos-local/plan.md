# Plan de implementación: PostgreSQL local seleccionable por entorno

**Carpeta**: `specs/0088-base-datos-local/` | **Fecha**: 2026-12-07 | **Spec**: [spec.md](spec.md)

## Resumen

Centralizar la selección de base de datos en `.env` y hacer que dashboard, plan, datos y sincronización usen PostgreSQL 19 local o Supabase con el mismo código. `pg8000` sigue siendo el cliente. TLS se desactiva solo para loopback.

## Contexto técnico

- Python del `.venv`; `pg8000` existente.
- PostgreSQL 19 local: servicio `postgresql-19`, `127.0.0.1:5432`, base `garmin`, esquema `garmin`, 13 tablas.
- Puntos de entrada: `build_dashboard.py`, `notas_local.py`, `datos_bd.py`, `plan_bd.py`, `garmin_sync.py`, `garmin_details.py`.
- Pruebas contra la base local real con lectura y escritura; nunca contra datos remotos durante la validación.
- Errores sanitizados; no se imprime la cadena de conexión.

## Comprobación de la constitución

- I: cumple; no cambia el plan.
- II: cumple; secretos fuera de Git y datos reales solo localmente.
- III: cumple; no se publica ni sincroniza sin confirmación.
- IV: cumple; documentación en español.
- V: cumple; `.env` es la fuente de selección.
- VI: no aplica a interfaz.
- VII: cumple; pruebas locales y documentación.
- VIII: cumple; rama propia y hooks.
- IX: cumple; Codex planifica y Claude Code implementa.

## Fases y ficheros

1. Resolver configuración y TLS en `datos_bd.py`/módulo común.
2. Adaptar `plan_bd.py`, `build_dashboard.py` y `notas_local.py`.
3. Adaptar `garmin_sync.py` y `garmin_details.py` para escribir en la base seleccionada.
4. Probar lectura/escritura local, errores, sanitización y regresión Supabase sin leer secretos.
5. Actualizar constitución, reglas de privacidad, memoria, arquitectura, criterios y estado del producto.

## Complejidad

El cambio de documentación de Supabase a doble backend es necesario porque el usuario confirma dos destinos seleccionables; no se añade un tercer mecanismo de configuración.
