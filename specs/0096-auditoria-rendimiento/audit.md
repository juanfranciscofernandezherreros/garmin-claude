# Informe de auditoría 0096

- **Spec**: 0096-auditoria-rendimiento
- **Commit auditado**: fd14bc17427af1b4bdf58f88496f765e0faefe9b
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

Esta renovación revisa exclusivamente `git diff dbb2ef3..fd14bc1`, con `HEAD` en `fd14bc17427af1b4bdf58f88496f765e0faefe9b`: cambios documentales en `CHANGELOG.md`, `docs/criterios.md`, `docs/ingenieria-inversa.html` regenerada, `spec.md`, `tasks.md`, `evidencias/verificacion.md`, `specs/README.md` y este informe. No hay cambios en código de producto ni pruebas: el diff en `backend/`, `frontend/` y `schema.sql` está vacío. La rama del clon local limpio es `chore/0096-auditoria-rendimiento` y su `HEAD` coincide con el commit auditado.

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
| renovación_de_vigencia | no | superada | El delta desde `dbb2ef3` es documental. La spec figura cerrada, T041/T042 completadas y SC-008/SC-023 como «Cumple». SC-023 conserva la desviación de auditoría funcional en vez de riesgo crítico, aceptada expresamente por el propietario el 2026-12-12. |
| alcance_y_documentación | no | superada | Los cierres condicionales y los enlaces P38–P44 tienen destino y motivo; las diferencias de estado entre algunas filas SC y las decisiones/verificaciones más recientes se registran en A-005. |

## Hallazgos

| ID | Gravedad | Fichero y líneas | Descripción | Evidencia | Impacto | Resolución | Estado |
|---|---|---|---|---|---|---|---|
| A-001 | P2 | `backend/tests/performance/auditoria/arranque.py:34`; `frontend/montaje.py:53-66` | La ruta de arranque en frío elimina `frontend/dist-react/.huella` y después recompila en el directorio real de salida, que queda fuera del temporal de medición. | `arranque.montar(..., frio=True)` invalida la marca del build compartido y `montaje.asegurar("build")` compila en `dist-react`. | Una compilación fallida puede dejar incompleto el build preexistente de esa copia; el escenario no está totalmente aislado. | Se conserva como observación histórica aceptada expresamente por el propietario; no se corrigió ni se repitió la medición. | aceptado |
| A-002 | P2 | `backend/tests/performance/auditoria/medidas.py:190-194`; `specs/0096-auditoria-rendimiento/evidencias/indice.md:7-21` | Parte de las evidencias históricas no identifica el estado del medidor al ejecutarse: registra el `HEAD` corto, pero el fichero del medidor se confirmó después. | El índice relaciona hashes anteriores a la incorporación de varios medidores; `Ejecucion` solo guardaba el `HEAD` corto. | No se puede reconstruir el código exacto de esos resultados históricos desde el commit anotado. | Se conserva como observación histórica aceptada expresamente por el propietario; las evidencias históricas no se reescribieron ni certificaron retroactivamente. | aceptado |
| A-003 | P3 | `backend/app/repositories/garmin_data.py:348-364`; `backend/tests/performance/auditoria/test_cache.py:115-118`; `specs/0096-auditoria-rendimiento/evidencias/verificacion.md:452` | La lectura incremental decide si vuelve a cargar una actividad comparando solo `id` y `actualizado`. Un cambio SQL directo en `datos` o `detalle` que no toque `actualizado` deja la fila antigua en memoria; el disparador de `detalle_compacto` tampoco cambia por sí solo esa marca. | La condición `guardadas[i][0] != marca` es la única detección de cambios por fila. `test_cache` documenta el caso análogo en `pesos`; `verificacion.md` ahora explicita que el límite también aplica a las lecturas incrementales y que `olvidar_actividades()` invalida la caché. | Una intervención manual o herramienta externa que actualice una actividad sin cambiar `actualizado` puede servir datos obsoletos hasta invalidar la caché o reiniciar el proceso. No es un camino de escritura de la aplicación. | Observación menor aceptada para este alcance; la limitación queda explícita en la evidencia y las escrituras de producto actualizan `actualizado`. | aceptado |
| A-004 | P3 | `specs/0096-auditoria-rendimiento/evidencias/verificacion-global/backend-bateria-2.txt:9,12`; `specs/0096-auditoria-rendimiento/evidencias/verificacion-global/comprobar-ci.txt:56` | Las versiones anteriores de las evidencias mostraban el nombre del usuario en tres rutas locales. | El diff desde `435cabe` sustituye únicamente el componente de usuario por `<usuario>` en esas tres líneas. Una búsqueda literal en las evidencias y fixtures actuales no encuentra rutas con nombre real. | Las rutas personales ya no se exponen en la evidencia vigente. | Corregido en el delta documental de `5a358e1`; la comparación del diff confirma que no se alteró otro contenido de esos ficheros. | corregido |
| A-005 | P3 | `docs/criterios.md:658,663,668,673` | Las filas SC-013, SC-018 y SC-023 se actualizaron según las decisiones/resultados: P20 figura como histórico y descartado; SC-018 queda parcial con `coverage`/`hypothesis` aprobados y el resto en P39/P40; SC-023 figura «Cumple» con CI 19/19 y documentación regenerada. SC-008 también figura «Cumple». | Comparación con `spec.md` (P20 descartado, cierre autorizado y estado cerrada), las decisiones finales de A1–A8 y T143/T144/T190–T191/T041–T042 en `tasks.md` y `evidencias/verificacion.md`. La nota de cierre registra que el propietario aceptó que la auditoría se clasificara como riesgo funcional, no crítico. | Los criterios reflejan el cierre y la excepción aceptada, sin ocultar la desviación. | Corregido en la renovación documental; SC-023 se da por cumplido según la decisión expresa del propietario del 2026-12-12, con la desviación de riesgo anotada. | corregido |

## Revisión de mediciones y decisiones

La corrección T201→T202 está reconocida en `evidencias/verificacion.md`: T201 medía con `tracemalloc` activo; la repetición sin él informa 5,6 s para la lectura completa, 10,6 s al recortar series al leer y 2,8 s con `detalle_compacto` guardado, a 5000 actividades sintéticas. T202 retira el recorte al leer y deja claro que la cifra para 20000 con series reales (aprox. 11 s) es extrapolada, no medida. Las comparaciones API rotuladas «frío» tras introducir lectura incremental se declaran no comparables en `verificacion-global/comparacion-final.md` y en la sección T187 de `verificacion.md`.

P38–P44 aparecen en `spec.md` como pendientes con la decisión correspondiente, en las tareas marcadas con flecha y en la conciliación T191. P38 y P41–P44 son decisiones de backlog; P39 distingue `coverage`/`hypothesis` aprobados de `ruff`, `mypy`, `pip-audit` y `mutmut` pendientes; P40 requiere acción del propietario en GitHub. Las tareas `[X]` remitidas a esas filas quedan resueltas por traslado, no se presentan como implementaciones. Los casos de «no necesario» que revisé conservan medición/justificación y la evidencia o decisión que permite cerrarlos. No encontré una tarea `[X]` de este subconjunto sin entregable o destino documentado.

En la renovación anterior, A-004 quedó corregida: el diff sustituyó únicamente las tres rutas y la búsqueda literal no encontró nombres reales en evidencias ni fixtures. A-005 quedó corregida en las filas referidas. En este HEAD, `spec.md` y `specs/README.md` declaran la spec cerrada, T041/T042 están marcadas `[X]` y SC-008/SC-023 figuran «Cumple». La desviación que conserva SC-023 (auditoría de riesgo funcional, no crítico) fue aceptada expresamente por el propietario.

Las decisiones A1–A8 se reflejan en spec y tareas: P20 descartado (A1), RLS a P38 (A2), herramientas permitidas y diferidas en P39 (A3), check de GitHub en P40 (A4), esquema/RPO/RTO en P41 (A5), conservar `/dashboard` (A6), CSP a P42 (A7), snapshots y lector de pantalla a P43 (A8). Los criterios conservan estados parciales cuando quedan tareas diferidas; SC-008 y SC-023 figuran «Cumple» tras el cierre, y SC-023 mantiene explícita la desviación funcional aceptada por el propietario.

## Veredicto

`APROBADA CON OBSERVACIONES`: el delta desde `dbb2ef3` es documental y no introduce cambios de producto ni pruebas. A-001 y A-002 se mantienen como observaciones históricas aceptadas por el propietario; A-003 sigue aceptada; A-004 y A-005 continúan corregidas. SC-008 y SC-023 constan como «Cumple», con la desviación de riesgo funcional de SC-023 aceptada por el propietario. La spec está cerrada y T041/T042 completadas. La CI 19/19 sigue sustentada por evidencia registrada; no se repitió. La comprobación de transferencia original conserva la limitación de los directorios sin seguimiento ajenos a la spec.
