# Especificación: PostgreSQL local seleccionable por entorno

**Carpeta**: `specs/0088-base-datos-local/`

**Creada**: 2026-12-07

**Estado**: cerrada

**Petición**: hacer que el dashboard y la sincronización usen PostgreSQL 19 local o Supabase exclusivamente según `.env`, sin cambiar código.

## Clarificaciones

### Session 2026-12-07

- Q: ¿Las pruebas usarán la base local real existente en modo exclusivamente lectura, o una base PostgreSQL sintética aparte? → A: La base local real existente, con lectura y escritura.
- Q: ¿La sincronización de Garmin debe escribir también en la base PostgreSQL local cuando `.env` selecciona esa base? → A: Sí, sincronización completa hacia la base seleccionada.
- Q: ¿Qué hacemos con `.tmp-merge-0087/`? → A: Descartarla; el propietario confirmó su eliminación.

## Escenarios de uso y pruebas

### Historia 1 - Seleccionar la base por entorno (Prioridad: P1)

Como persona desarrolladora, quiero seleccionar PostgreSQL local o Supabase solo cambiando `.env`, para que el dashboard y la sincronización funcionen sin editar código.

**Aporte a la media maratón**: no cambia el plan; habilita operar el panel con la misma fuente de datos seleccionada.

**Prueba independiente**: iniciar con `.env` local y comprobar lectura y escritura en PostgreSQL 19 local, sin acceder a Supabase.

**Escenarios de aceptación**:

1. **Dado** un `.env` que apunta a `127.0.0.1:5432`, **cuando** se usa el dashboard, **entonces** `build_dashboard.py`, `notas_local.py`, `datos_bd.py` y `plan_bd.py` usan la base `garmin`, esquema `garmin`.
2. **Dado** un `.env` que apunta a Supabase, **cuando** se usa el flujo actual, **entonces** se conserva el comportamiento existente.

### Historia 2 - Sincronizar y fallar con seguridad (Prioridad: P1)

La sincronización de Garmin escribe en la base seleccionada por `.env`; los errores nunca muestran la cadena completa.

**Escenarios de aceptación**:

1. **Dado** un `.env` local válido, **cuando** se sincroniza, **entonces** `garmin_sync.py` y `garmin_details.py` escriben en local sin escribir en Supabase.
2. **Dado** un host loopback, **cuando** se conecta, **entonces** TLS puede desactivarse; para cualquier otro host se conserva TLS.
3. **Dado** una cadena inválida o una conexión inaccesible, **cuando** falla, **entonces** el diagnóstico no contiene la cadena completa.

## Requisitos

- **FR-001**: Seleccionar PostgreSQL local o Supabase exclusivamente desde `.env`, sin cambios de código.
- **FR-002**: Usar PostgreSQL 19 local: servicio `postgresql-19`, `127.0.0.1:5432`, base `garmin`, esquema `garmin` y 13 tablas.
- **FR-003**: Aplicar la selección a `build_dashboard.py`, `notas_local.py`, `datos_bd.py`, `plan_bd.py`, `garmin_sync.py` y `garmin_details.py`.
- **FR-004**: Mantener `pg8000`, sin introducir otro cliente PostgreSQL.
- **FR-005**: Desactivar TLS solo para `localhost`, `127.0.0.1` y `::1`; mantener TLS para cualquier otro host.
- **FR-006**: No mostrar, registrar, versionar ni enviar la cadena completa ni credenciales.
- **FR-007**: Permitir pruebas de lectura y escritura contra la base local real, sin acceder a Supabase ni publicar en Garmin Connect.

## Criterios de éxito

- **SC-001**: Cambiar `.env` cambia la base usada por dashboard, plan, datos y sincronización sin editar código.
- **SC-002**: Las operaciones locales de lectura y escritura funcionan contra las 13 tablas del esquema `garmin`.
- **SC-003**: TLS solo se desactiva para loopback y permanece activo para otros hosts.
- **SC-004**: Ningún error ni registro contiene la cadena completa o credenciales.

## Constitución y privacidad

La constitución y `privacidad.md` describen Supabase como almacenamiento actual (specs 0040 y 0041). Esta spec cambia ese supuesto: Supabase seguirá siendo la opción seleccionable de producción, pero el `.env` local podrá seleccionar PostgreSQL local. Deben actualizarse la constitución, `privacidad.md`, `CLAUDE.md`, `AGENTS.md`, `specs/README.md` y la documentación de arquitectura para describir ambas opciones y mantener el filtrado por usuario.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Documentar migraciones futuras del esquema local | Esta spec | baja | pendiente |

## Datos sensibles

La cadena de conexión y los datos reales permanecen en configuración local no versionada. No se leerán `.env`, `.garmin_tokens` ni `data/` durante la planificación.

## Registro de cambios de la spec

- 2026-12-07 — creada como sustituta de 0087 tras aclarar alcance, motor, TLS y sincronización.
- 2026-12-07 — el propietario aprueba la spec.
- 2026-12-07 — el propietario aprueba el plan.
- 2026-12-07 — implementación, comprobaciones y auditoría independiente terminadas; se cierra la spec.
- 2026-12-07 — cerrada.

## Revisión al cierre

- Tareas T001–T006: verificadas y marcadas en `tasks.md`.
- Criterios SC-001–SC-004: cubiertos por la prueba aislada de conexión, la CI obligatoria y la auditoría independiente aprobada.
- Privacidad: no se leyeron `.env`, `.garmin_tokens` ni `data/`; no se sincronizó Garmin durante la validación.
- Integración: rama integrada en `main` con la etiqueta `v2026.12.07-5`.
- Pendientes: P1 queda abierto como trabajo futuro y no bloquea este cierre.
