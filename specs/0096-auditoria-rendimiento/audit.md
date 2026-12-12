# Informe de auditoría 0096

- **Spec**: 0096-auditoria-rendimiento
- **Commit auditado**: dbb2ef309432af0937a8bd24378641b1d145e090
- **Commit anterior**: 435cabe9803071b5a748ac60a2975ff9005d5500
- **Auditor**: Codex
- **Estado**: verificada
- **Riesgo**: funcional
- **Justificación del riesgo**: la rama modifica rutas de lectura, cachés, esquema y contratos, además de incorporar una herramienta de copia. Se revisaron las garantías de equivalencia, el aislamiento por usuario, la migración compatible y las evidencias; no se encontró riesgo crítico.
- **Nivel de auditoría**: independiente
- **Veredicto**: APROBADA CON OBSERVACIONES
- **Ciclos de corrección**: 1
- **Verificación final**: no
- **CI**: evidencia registrada en `evidencias/verificacion-global/comprobar-ci.txt`: 19/19 comprobaciones obligatorias en OK en copia limpia. No repetí la matriz completa; ejecuté 56 pruebas focalizadas en esta auditoría.
- **Fecha**: 2026-12-12

## Qué revisa el auditor

Esta renovación revisa exclusivamente `git diff 7f37550..HEAD`, con `HEAD` en `dbb2ef309432af0937a8bd24378641b1d145e090`: tres cambios documentales, en `specs/0096-auditoria-rendimiento/spec.md`, `specs/README.md` y `docs/ingenieria-inversa.html` regenerada. No hay cambios en código de producto ni pruebas: el diff en `backend/app`, `frontend/src`, `backend/tests` y `backend/db/schema.sql` está vacío. El clon local limpio está en `chore/0096-auditoria-rendimiento` y su `HEAD` coincide con el commit auditado.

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
| privacidad | no | superada | Búsqueda literal en evidencias y fixtures: no quedan rutas con un nombre de usuario real. El diff de las dos evidencias sustituye únicamente el componente de usuario por `<usuario>` en las tres líneas afectadas; no cambia el resto de su contenido. |
| renovación_de_vigencia | no | superada | El delta desde `7f37550` es solo documental. SC-008 y SC-023 siguen «Cumple en parte», la spec está en curso y T041/T042 siguen abiertas. La entrada nueva del registro indica que este commit requiere renovar la vigencia antes de cerrar. |
| alcance_y_documentación | no | superada | Los cierres condicionales y los enlaces P38–P44 tienen destino y motivo; las diferencias de estado entre algunas filas SC y las decisiones/verificaciones más recientes se registran en A-005. |

## Hallazgos

| ID | Gravedad | Fichero y líneas | Descripción | Evidencia | Impacto | Resolución | Estado |
|---|---|---|---|---|---|---|---|
| A-001 | P2 | `backend/tests/performance/auditoria/arranque.py:34`; `frontend/montaje.py:53-66` | La ruta de arranque en frío elimina `frontend/dist-react/.huella` y después recompila en el directorio real de salida, que queda fuera del temporal de medición. | `arranque.montar(..., frio=True)` invalida la marca del build compartido y `montaje.asegurar("build")` compila en `dist-react`. | Una compilación fallida puede dejar incompleto el build preexistente de esa copia; el escenario no está totalmente aislado. | Se conserva como observación histórica aceptada expresamente por el propietario; no se corrigió ni se repitió la medición. | aceptado |
| A-002 | P2 | `backend/tests/performance/auditoria/medidas.py:190-194`; `specs/0096-auditoria-rendimiento/evidencias/indice.md:7-21` | Parte de las evidencias históricas no identifica el estado del medidor al ejecutarse: registra el `HEAD` corto, pero el fichero del medidor se confirmó después. | El índice relaciona hashes anteriores a la incorporación de varios medidores; `Ejecucion` solo guardaba el `HEAD` corto. | No se puede reconstruir el código exacto de esos resultados históricos desde el commit anotado. | Se conserva como observación histórica aceptada expresamente por el propietario; las evidencias históricas no se reescribieron ni certificaron retroactivamente. | aceptado |
| A-003 | P3 | `backend/app/repositories/garmin_data.py:348-364`; `backend/tests/performance/auditoria/test_cache.py:115-118`; `specs/0096-auditoria-rendimiento/evidencias/verificacion.md:452` | La lectura incremental decide si vuelve a cargar una actividad comparando solo `id` y `actualizado`. Un cambio SQL directo en `datos` o `detalle` que no toque `actualizado` deja la fila antigua en memoria; el disparador de `detalle_compacto` tampoco cambia por sí solo esa marca. | La condición `guardadas[i][0] != marca` es la única detección de cambios por fila. `test_cache` documenta el caso análogo en `pesos`; `verificacion.md` ahora explicita que el límite también aplica a las lecturas incrementales y que `olvidar_actividades()` invalida la caché. | Una intervención manual o herramienta externa que actualice una actividad sin cambiar `actualizado` puede servir datos obsoletos hasta invalidar la caché o reiniciar el proceso. No es un camino de escritura de la aplicación. | Observación menor aceptada para este alcance; la limitación queda explícita en la evidencia y las escrituras de producto actualizan `actualizado`. | aceptado |
| A-004 | P3 | `specs/0096-auditoria-rendimiento/evidencias/verificacion-global/backend-bateria-2.txt:9,12`; `specs/0096-auditoria-rendimiento/evidencias/verificacion-global/comprobar-ci.txt:56` | Las versiones anteriores de las evidencias mostraban el nombre del usuario en tres rutas locales. | El diff desde `435cabe` sustituye únicamente el componente de usuario por `<usuario>` en esas tres líneas. Una búsqueda literal en las evidencias y fixtures actuales no encuentra rutas con nombre real. | Las rutas personales ya no se exponen en la evidencia vigente. | Corregido en el delta documental de `5a358e1`; la comparación del diff confirma que no se alteró otro contenido de esos ficheros. | corregido |
| A-005 | P3 | `docs/criterios.md:658,663,668,673` | Las filas SC-013, SC-018 y SC-023 se actualizaron según las decisiones/resultados: P20 figura como histórico y descartado; SC-018 queda parcial con `coverage`/`hypothesis` aprobados y el resto en P39/P40; SC-023 queda parcial, cita CI 19/19 y la auditoría previa, y conserva pendiente el cierre. SC-008 y SC-023 no se dan por cumplidos. | Comparación con `spec.md` (P20 descartado y P38–P44), las decisiones finales de A1–A8 y T143/T144/T190–T191 en `tasks.md` y `evidencias/verificacion.md`. Las notas anteriores que registran P20 abierto son cronológicas y quedan superadas por la decisión final expresa del propietario y el estado actual de `spec.md`. | Los criterios vuelven a reflejar los estados actuales sin anticipar el cierre aprobado. | Corregido en el delta documental de `5a358e1`; SC-008 y SC-023 siguen parciales hasta T041/T042 y la aprobación de cierre. | corregido |

## Revisión de mediciones y decisiones

La corrección T201→T202 está reconocida en `evidencias/verificacion.md`: T201 medía con `tracemalloc` activo; la repetición sin él informa 5,6 s para la lectura completa, 10,6 s al recortar series al leer y 2,8 s con `detalle_compacto` guardado, a 5000 actividades sintéticas. T202 retira el recorte al leer y deja claro que la cifra para 20000 con series reales (aprox. 11 s) es extrapolada, no medida. Las comparaciones API rotuladas «frío» tras introducir lectura incremental se declaran no comparables en `verificacion-global/comparacion-final.md` y en la sección T187 de `verificacion.md`.

P38–P44 aparecen en `spec.md` como pendientes con la decisión correspondiente, en las tareas marcadas con flecha y en la conciliación T191. P38 y P41–P44 son decisiones de backlog; P39 distingue `coverage`/`hypothesis` aprobados de `ruff`, `mypy`, `pip-audit` y `mutmut` pendientes; P40 requiere acción del propietario en GitHub. Las tareas `[X]` remitidas a esas filas quedan resueltas por traslado, no se presentan como implementaciones. Los casos de «no necesario» que revisé conservan medición/justificación y la evidencia o decisión que permite cerrarlos. No encontré una tarea `[X]` de este subconjunto sin entregable o destino documentado.

En la renovación anterior, A-004 quedó corregida: el diff sustituye únicamente las tres rutas y la búsqueda literal no encuentra nombres reales en evidencias ni fixtures. A-005 quedó corregida en las filas referidas. En este HEAD, SC-008 y SC-023 continúan «Cumple en parte», la spec sigue en curso, T040 está marcada `[X]` y T041/T042 siguen `[ ]`. La entrada nueva del registro de `spec.md` declara expresamente que la vigencia debe renovarse antes del cierre; `specs/README.md` mantiene la 0096 como trabajo sin cerrar.

Las decisiones A1–A8 se reflejan en spec y tareas: P20 descartado (A1), RLS a P38 (A2), herramientas permitidas y diferidas en P39 (A3), check de GitHub en P40 (A4), esquema/RPO/RTO en P41 (A5), conservar `/dashboard` (A6), CSP a P42 (A7), snapshots y lector de pantalla a P43 (A8). Las filas SC-008–SC-023 tienen estados parciales o no cumplidos, sin afirmar que todas las metas se alcanzaran; las discrepancias concretas pendientes están en A-005.

## Veredicto

`APROBADA CON OBSERVACIONES`: el delta desde `7f37550` solo añade el registro de auditoría pendiente, actualiza el estado de producto y regenera documentación; no cambia código de producto ni pruebas. A-001 y A-002 se mantienen como observaciones históricas aceptadas por el propietario; A-003 sigue como observación aceptada; A-004 y A-005 continúan corregidas. SC-008 y SC-023 siguen parciales y T041/T042 abiertas, así que esta renovación no declara cerrada la spec. La CI 19/19 sigue sustentada por evidencia registrada; no se repitió. La comprobación de transferencia original conserva la limitación de los directorios sin seguimiento ajenos a la spec.
