# Informe de auditoría 0096

- **Spec**: 0096-auditoria-rendimiento
- **Commit auditado**: 435cabe9803071b5a748ac60a2975ff9005d5500
- **Commit anterior**: ninguno
- **Auditor**: Codex
- **Estado**: verificada
- **Riesgo**: funcional
- **Justificación del riesgo**: la rama modifica rutas de lectura, cachés, esquema y contratos, además de incorporar una herramienta de copia. Se revisaron las garantías de equivalencia, el aislamiento por usuario, la migración compatible y las evidencias; no se encontró riesgo crítico.
- **Nivel de auditoría**: independiente
- **Veredicto**: APROBADA CON OBSERVACIONES
- **Ciclos de corrección**: 0
- **Verificación final**: no
- **CI**: evidencia registrada en `evidencias/verificacion-global/comprobar-ci.txt`: 19/19 comprobaciones obligatorias en OK en copia limpia. No repetí la matriz completa; ejecuté 56 pruebas focalizadas en esta auditoría.
- **Fecha**: 2026-12-12

## Qué revisa el auditor

Se revisó el delta completo frente a `origin/main` (303 ficheros; 118944 inserciones y 1494 eliminaciones), la especificación, el handoff, `tasks.md`, `evidencias/`, `docs/criterios.md`, los cambios de API y esquema, los repositorios y las pruebas relacionadas. La rama local auditada coincide con `origin/chore/0096-auditoria-rendimiento` en `435cabe9803071b5a748ac60a2975ff9005d5500`.

La transferencia se ejecutó en la copia oficial y falló solo porque hay cuatro directorios ajenos y sin seguimiento: `android/`, `apk/`, `connectiq/` y `frontend/dist-offline/`. De acuerdo con el handoff, la auditoría se realizó en un clon local limpio de la rama. El validador de transferencia no puede aprobar ese clon porque comprueba que la ruta coincida con la copia oficial; los hooks `.githooks` están activos en el clon para validar esta entrega. No se leyeron `.env`, `.garmin_tokens`, `data/`, la base local real ni Garmin.

## Comprobaciones

| Comprobación | Obligatoria | Resultado | Motivo |
|---|---|---|---|
| ci | sí | superada | Evidencia versionada: `verificacion-global/comprobar-ci.txt`, 19/19 obligatorias en OK. La matriz no se repitió siguiendo el handoff; no presento esta cifra como ejecución de esta auditoría. |
| transferencia | no | fallida | En la copia oficial `comprobar.py transferencia` detectó únicamente los cuatro directorios sin seguimiento indicados arriba. En el clon limpio el mismo validador rechaza la ruta distinta de la copia oficial. |
| pruebas_focalizadas | no | superada | En el clon limpio: `test_lectura_incremental`, `test_detalle_proyectado`, `test_componer_sin_copia`, `test_propiedades`, `test_schema_detalle_compacto`, `test_dashboard` y `test_openapi`: 56 pruebas, OK, con PostgreSQL desechable y fixtures. |
| esquema_y_equivalencia | no | superada | Revisión de `schema.sql`, `garmin_data.py`, pruebas de equivalencia, relleno e idempotencia. La función SQL coincide con la expresión Python; el disparador mantiene el detalle compacto y el relleno no modifica `actualizado`. |
| contrato_y_aislamiento | no | superada | Rutas `/estado` y `/vistas/actividad/{actividad_id}`, OpenAPI y frontend concuerdan. Las lecturas del dashboard pasan por repositorios que resuelven el usuario actual y filtran por `user_id`. |
| copia_de_seguridad | no | superada | Revisión estática de `copia.py` y `test_copia.py`: se exige loopback, se rechazan destinos dentro del proyecto, `PGPASSWORD` se pasa por entorno y no se imprime la contraseña. La restauración exige base distinta y vacía. |
| privacidad | no | fallida | No encontré datos de actividad reales ni credenciales reales en fixtures/evidencias revisados. Sí aparecen rutas locales personales en tres líneas de dos evidencias; véase A-004. |
| alcance_y_documentación | no | superada | Los cierres condicionales y los enlaces P38–P44 tienen destino y motivo; las diferencias de estado entre algunas filas SC y las decisiones/verificaciones más recientes se registran en A-005. |

## Hallazgos

| ID | Gravedad | Fichero y líneas | Descripción | Evidencia | Impacto | Resolución | Estado |
|---|---|---|---|---|---|---|---|
| A-001 | P2 | `backend/tests/performance/auditoria/arranque.py:34`; `frontend/montaje.py:53-66` | La ruta de arranque en frío elimina `frontend/dist-react/.huella` y después recompila en el directorio real de salida, que queda fuera del temporal de medición. | `arranque.montar(..., frio=True)` invalida la marca del build compartido y `montaje.asegurar("build")` compila en `dist-react`. | Una compilación fallida puede dejar incompleto el build preexistente de esa copia; el escenario no está totalmente aislado. | Se conserva como observación histórica aceptada expresamente por el propietario; no se corrigió ni se repitió la medición. | aceptado |
| A-002 | P2 | `backend/tests/performance/auditoria/medidas.py:190-194`; `specs/0096-auditoria-rendimiento/evidencias/indice.md:7-21` | Parte de las evidencias históricas no identifica el estado del medidor al ejecutarse: registra el `HEAD` corto, pero el fichero del medidor se confirmó después. | El índice relaciona hashes anteriores a la incorporación de varios medidores; `Ejecucion` solo guardaba el `HEAD` corto. | No se puede reconstruir el código exacto de esos resultados históricos desde el commit anotado. | Se conserva como observación histórica aceptada expresamente por el propietario; las evidencias históricas no se reescribieron ni certificaron retroactivamente. | aceptado |
| A-003 | P3 | `backend/app/repositories/garmin_data.py:348-364`; `backend/tests/performance/auditoria/test_cache.py:115-118` | La lectura incremental decide si vuelve a cargar una actividad comparando solo `id` y `actualizado`. Un cambio SQL directo en `datos` o `detalle` que no toque `actualizado` deja la fila antigua en memoria; el disparador de `detalle_compacto` tampoco cambia por sí solo esa marca. | La condición `guardadas[i][0] != marca` es la única detección de cambios por fila. `test_cache` ya documenta y prueba el caso análogo para una modificación SQL directa de `pesos`; la prueba de actividades verifica escrituras por el repositorio, que sí actualiza la marca. | Una intervención manual o herramienta externa que actualice una actividad sin cambiar `actualizado` puede servir datos obsoletos hasta invalidar la caché o reiniciar el proceso. No es un camino de escritura de la aplicación. | Observación menor aceptada para este alcance: los escritores de producto actualizan `actualizado`; el comportamiento fuera de banda queda explícitamente limitado y reproducible limpiando la caché entre lecturas para contrastar. | aceptado |
| A-004 | P3 | `specs/0096-auditoria-rendimiento/evidencias/verificacion-global/backend-bateria-2.txt:9,12`; `specs/0096-auditoria-rendimiento/evidencias/verificacion-global/comprobar-ci.txt:56` | Las salidas conservadas incluyen rutas absolutas bajo el perfil local del usuario. No observé datos de actividad ni credenciales reales en esas líneas; sí incumplen el criterio de evitar rutas personales en evidencias. | Búsqueda literal de rutas `C:\Users\` en evidencias y fixtures: coincidencias en esas tres líneas; no hubo coincidencias en los fixtures. | Revela el nombre de usuario y la estructura local de directorios en artefactos versionados. | Observación menor aceptada para esta auditoría; conviene anonimizar las rutas al actualizar la evidencia documental. No edité evidencias por la restricción de alcance. | aceptado |
| A-005 | P3 | `docs/criterios.md:663,668,673` | Las justificaciones de SC-013, SC-018 y SC-023 quedaron desactualizadas frente a decisiones y resultados posteriores: SC-013 dice que P20 sigue abierto, aunque el propietario lo descartó; SC-018 dice que `coverage` no fue aprobado, aunque A3 lo aprobó y T143 informa 75 %; SC-023 afirma que faltan CI final y handoff, aunque la evidencia registra CI 19/19 y el handoff existe (la transferencia actual tropieza solo con los ficheros ajenos sin seguimiento). La auditoría y el cierre de SC-008/023 sí siguen pendientes hasta completar esta entrega y el cierre autorizado. | Contraste con `spec.md` (P20 descartado y P38–P44), `tasks.md` (T098–T100, T143–T144, T190–T191), `evidencias/verificacion.md` (A1–A8 y CI) y el handoff vigente. | La tabla de criterios no representa fielmente los estados actuales y puede inducir a error sobre decisiones aceptadas y verificaciones realizadas. | Observación menor aceptada para conciliación en el cierre T041, sin declarar SC-008/023 cumplidos antes de completar sus condiciones. | aceptado |

## Revisión de mediciones y decisiones

La corrección T201→T202 está reconocida en `evidencias/verificacion.md`: T201 medía con `tracemalloc` activo; la repetición sin él informa 5,6 s para la lectura completa, 10,6 s al recortar series al leer y 2,8 s con `detalle_compacto` guardado, a 5000 actividades sintéticas. T202 retira el recorte al leer y deja claro que la cifra para 20000 con series reales (aprox. 11 s) es extrapolada, no medida. Las comparaciones API rotuladas «frío» tras introducir lectura incremental se declaran no comparables en `verificacion-global/comparacion-final.md` y en la sección T187 de `verificacion.md`.

P38–P44 aparecen en `spec.md` como pendientes con la decisión correspondiente, en las tareas marcadas con flecha y en la conciliación T191. P38 y P41–P44 son decisiones de backlog; P39 distingue `coverage`/`hypothesis` aprobados de `ruff`, `mypy`, `pip-audit` y `mutmut` pendientes; P40 requiere acción del propietario en GitHub. Las tareas `[X]` remitidas a esas filas quedan resueltas por traslado, no se presentan como implementaciones. Los casos de «no necesario» que revisé conservan medición/justificación y la evidencia o decisión que permite cerrarlos. No encontré una tarea `[X]` de este subconjunto sin entregable o destino documentado.

Las decisiones A1–A8 se reflejan en spec y tareas: P20 descartado (A1), RLS a P38 (A2), herramientas permitidas y diferidas en P39 (A3), check de GitHub en P40 (A4), esquema/RPO/RTO en P41 (A5), conservar `/dashboard` (A6), CSP a P42 (A7), snapshots y lector de pantalla a P43 (A8). Las filas SC-008–SC-023 tienen estados parciales o no cumplidos, sin afirmar que todas las metas se alcanzaran; las discrepancias concretas pendientes están en A-005.

## Veredicto

`APROBADA CON OBSERVACIONES`: no encontré riesgo crítico ni defectos importantes que comprometan aislamiento, privacidad de datos de salud, equivalencia funcional, recuperación o validez de la medición final. Se mantienen A-001 y A-002 como observaciones históricas aceptadas por el propietario. A-003–A-005 son observaciones menores documentadas y aceptadas para el alcance de esta auditoría; las rutas personales y el desfase de criterios deben conciliarse al actualizar documentación, y los cambios SQL fuera de la aplicación deben invalidar la caché o actualizar `actualizado`. La matriz CI citada es evidencia ejecutada y registrada, no una repetición de esta auditoría. La transferencia en la copia oficial quedó afectada únicamente por los directorios sin seguimiento ajenos a la spec, según el procedimiento indicado.
