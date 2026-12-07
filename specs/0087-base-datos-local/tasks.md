# Tareas: Base de datos local configurable

## Dependencias

`T001` → `T002` → historias `US1` y `US2`; `US2` depende de la configuración común de `US1`.

## Fase 1: Preparación

- [ ] T001 Revisar los puntos de acceso de configuración y documentar el contrato local en `docs/` sin leer secretos.

## Fase 2: Fundamentos

- [ ] T002 [P] Crear el lector de configuración local y la validación de presencia en el módulo de conexión previsto, cubriendo `data-model.md` `ConfiguracionLocal.connection_string` y `ConfiguracionLocal.environment`.

## Fase 3: Historia 1 — Conectar el entorno local

**Objetivo**: con una configuración válida, establecer una conexión local y realizar una lectura de prueba.

**Prueba independiente**: configuración sintética válida, base local disponible y resultado `conectada`.

- [ ] T003 [US1] Implementar la selección explícita de la conexión local en el módulo de acceso a datos, sin fallback remoto.
- [ ] T004 [US1] Añadir la comprobación de lectura con datos sintéticos y su documentación en `quickstart.md`.

## Fase 4: Historia 2 — Fallar de forma segura

**Objetivo**: diagnosticar configuraciones ausentes, inválidas o inaccesibles sin filtrar secretos.

**Prueba independiente**: ejecutar cada caso de error y revisar mensaje y salida.

- [ ] T005 [US2] Implementar estados y mensajes seguros de error en el módulo de conexión, cubriendo `data-model.md` `EstadoConexion.estado` y `EstadoConexion.mensaje`.
- [ ] T006 [US2] Añadir pruebas para configuración ausente, cadena inválida, servicio inaccesible y ausencia de datos en `comprobar.py` o pruebas aisladas del módulo.

## Fase 5: Registro y cierre

- [ ] T007 Ejecutar comprobaciones aplicables (`comprobar.py specs`, `comprobar.py reglas`, `comprobar.py git`) y revisar que no hay secretos.
- [ ] T008 Actualizar `ARQUITECTURA.md`, `CHANGELOG.md` y `docs/criterios.md` con los criterios `SC-001` a `SC-004`, regenerando la documentación si procede.
- [ ] T009 Crear `handoff.md` para Claude Code con la fase, rama, aprobaciones y comprobaciones ejecutadas.

## Paralelización

- Tras `T002`, `T003` y `T005` pueden prepararse en paralelo si no comparten fichero.
- `T004` y `T006` pueden desarrollarse en paralelo después de sus implementaciones respectivas.

## Estrategia MVP

El MVP es `T001`–`T004`: configuración externa, conexión local explícita y lectura de prueba. `T005`–`T009` completan el manejo seguro de errores y el cierre documentado.
