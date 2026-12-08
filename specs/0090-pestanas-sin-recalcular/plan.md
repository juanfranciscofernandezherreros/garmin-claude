# Plan de implementación: Cambiar de pestaña sin recalcular cuando nada ha cambiado

**Carpeta**: `specs/0090-pestanas-sin-recalcular/` | **Fecha**: 2026-12-08 | **Spec**: [spec.md](spec.md)

**Estado**: aprobado por el propietario el 2026-12-08

## Resumen

`notas_local.py` pone una **marca de versión** a cada lectura que guarda en memoria, calcula las vistas **una vez por versión** y, si la página dice que ya tiene esa versión, responde `304` sin cuerpo. Solo cambian el programa local, el script que inyecta en la página y la descripción de la API.

## Contexto técnico (Technical Context)

**Lenguaje/versión**: Python del `.venv`; JavaScript del script `ACTUALIZACION_WEB` de `notas_local.py`

**Dependencias principales**: ninguna nueva

**Almacenamiento**: sin cambios; solo la memoria del programa

**Pruebas**: prueba nueva en `backend/tests/unit/` con datos inventados (la ejecuta `comprobar.py ci`), `comprobar.py servidor` y `ci`, y revisión en el navegador

**Plataforma**: Windows 11; `notas_local.py` en `127.0.0.1:5182`

**Objetivos de rendimiento**: sin cambios en los datos, respuesta sin cuerpo y 0,5 s menos por cambio de pestaña (SC-001, SC-003)

**Restricciones**: sin cambiar las defensas ni qué se considera un cambio (`huella()`); sin sincronizar

**Alcance**: las diez pestañas del dashboard de siempre. Ni la página como fichero, ni las apps, ni la web conectada (P2).

## Diseño

**Servidor**

- `_cache` guarda además `version` (texto aleatorio, `secrets.token_hex`) y `vistas`. Cada vez que se vuelven a leer los datos, versión nueva y `vistas` vacías. La marca no se deriva de los datos (privacidad) y cambia al reiniciar el programa.
- `GET /api/datos`: se mantienen `Host`, `Origin` y `X-Notas`, y la consulta a `huella()`. Respuesta con `ETag: "<version>"`. Si `If-None-Match` coincide y no es `?fresco=1`: `304` sin cuerpo y sin calcular nada. Si no: `200` como ahora, calculando las vistas solo si aún no están. Datos, vistas y versión se toman juntos bajo el cerrojo.

**Página** (`ACTUALIZACION_WEB`)

- Recuerda la versión **solo después de aplicar** los datos y la envía en `If-None-Match`.
- Con `304`: pinta con lo que tiene. En Actividad vuelve a pintar también los filtros, por si los datos nuevos llegaron estando en otra pestaña.
- El botón de recargar pide `api/datos?fresco=1` sin marca.
- La primera consulta tras abrir la página sigue trayéndolo todo, como hoy: la página aún no conoce su versión.

**Matiz aceptado**: las vistas llevan la hora en que se calcularon; sin cambios en los datos ya no se renueva en cada pestaña. El día sí: `huella()` incluye la fecha.

**Vuelta atrás**: revertir el cambio; no hay datos ni formatos que migrar.

## Comprobación de la constitución (Constitution Check)

| Principio | Resultado |
|---|---|
| I. La media maratón manda | Cumple: hace más cómodo consultar el plan; no lo cambia |
| II. Privacidad | Cumple: mismo recorrido local y defensas; la marca es aleatoria; sin registros nuevos |
| III. Decide el usuario | Cumple: spec aprobada; plan pendiente |
| IV. En español | Cumple |
| V. Un solo sitio para cada dato | Cumple: no duplica datos ni cálculos |
| VI. Una interfaz, todas las salidas | No aplica: afecta a cómo se refresca la web local, no a lo que enseña |
| VII. Verificado y documentado | Cumple: prueba nueva, comprobaciones y registro |
| VIII. Git | Cumple: rama `fix/0090-pestanas-sin-recalcular` |
| IX. Colaboración entre agentes | Cumple: Claude Code hace todo el flujo a petición del usuario. Auditoría: riesgo **funcional** propuesto (no cambia datos, defensas ni sincronización), con comprobaciones automáticas |

## Estructura

```text
notas_local.py                              # versión, vistas en memoria, 304 y script de la página
docs/openapi.json                           # /api/datos: If-None-Match, ETag y 304
backend/tests/unit/test_pestanas.py         # prueba nueva
.claude/rules/python.md, docs/fuente/       # registro del fichero nuevo
ARQUITECTURA.md, CHANGELOG.md, docs/criterios.md, specs/README.md
```

## Análisis de coherencia (2026-12-08)

- Cada FR y SC tiene tarea. SC-003 y la parte de SC-005 con datos reales solo se pueden medir tras el «pásalo» (T009).
- Las notas y las comidas (historia 2) no pasan por `api/datos`: sus pestañas las piden a `api/notas` y `api/comidas`. Este cambio no las toca; T006 comprueba que siguen apareciendo.
- Sin contradicciones con la constitución ni marcas por aclarar.
