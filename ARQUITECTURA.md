# Arquitectura del proyecto garmin-claude

Documentación completa del proyecto: qué hace cada fichero, de dónde salen los datos, cómo se transforman y cómo se pinta el dashboard.

> **Regla del proyecto:** cada cambio en el código (scripts, plan, pestañas, reglas del entrenador) debe reflejarse en este documento en la misma sesión.

---

## 1. Visión general

```
                 ┌─────────────────────────┐
 Garmin Connect ─┤ garmin_login.py  (1 vez)│ → .garmin_tokens
                 └─────────────────────────┘
                              │
     ┌────────────────────────┼─────────────────────────────┐
     ▼                        ▼                             ▼
 garmin_sync.py        garmin_details.py            scripts/entrenamientos/ · scripts/material/
 (a mano)              (tras el sync)               (manuales: escriben en Garmin)
     │                        │
     ▼                        ▼
 Base elegida en .env, esquema garmin  ◄── datos_bd.py · plan_bd.py (también el plan)
 (Supabase o PostgreSQL 19 local; spec 0088)
     │
     ▼
 build_dashboard.py ──importa──► coach.py
     │  (lee de la base elegida, arma rows + DET + PLAN, incrusta todo)
     ▼
 dashboard.html  (un solo fichero, sin internet)
     │
     ▼
 serve.py (opcional, http://127.0.0.1:5180)  o doble clic en el .html
```

El dashboard de siempre **no necesita servidor de datos**: todo se calcula en Python y se incrusta en el HTML. El navegador solo pinta y filtra.

### 1.1 Backend y frontend separados (spec 0089)

| Parte | Qué hace |
|---|---|
| `backend/app/domain/` | Todos los cálculos (`calculations/`), la forma del plan y los puertos. Sin SQL, HTTP ni Garmin. |
| `backend/app/services/` | Casos de uso: dashboard, vistas, plan, apuntes, sincronización e instantáneas de las apps. |
| `backend/app/repositories/` y `integrations/` | La base (siempre filtrando por usuario), Garmin Connect, tokens y ficheros de las apps. `datos_bd.py`, `plan_bd.py`, `garmin_sync.py` y `garmin_details.py` delegan aquí. |
| `backend/app/api/` | API local FastAPI en `127.0.0.1:5182`: `/api/v1/` (health, dashboard, vistas, comparacion, plan, notas, comidas, sync, docs y openapi.json) y las rutas de siempre en `compat.py`. Contrato generado: `docs/openapi-v1.json`. |
| `frontend/src/` | La página: marcado, estilos, componentes y pestañas. `frontend/ensamblar.py` la monta. No calcula: pinta las vistas. |
| `ui/*.js` | En la página solo `formato`, `tipos`, `notas`, `comidas` y `comparar`. El resto de cálculos siguen aquí para `ui/exportar_app.js` y las comprobaciones hasta retirarlos. |

Capas: `api → services → domain/ports`. `comprobar.py topologia` impide que el frontend toque la base o Garmin o vuelva a calcular; `comprobar.py contrato` comprueba el OpenAPI.

**Vistas.** `services/vistas_service.py` compone lo que pinta cada pestaña (la instantánea de las apps más Peso, Artículos y coherencia). La página de siempre y la de la APK las llevan dentro (`build_dashboard.vistas_pagina()`), `api/datos` las devuelve en `V` y la web conectada las pide a `/api/v1/vistas`. Son las de la fecha en que se calculan: abierta otro día, la página escribe la fecha en lugar de «hoy». Sin conexión, comparar dos actividades se hace con `ui/comparar.js`.

**Cambiar de pestaña (spec 0090).** `notas_local.py` pone a cada lectura una marca al azar y calcula las vistas una sola vez por lectura (`respuesta_datos()`). `api/datos` la devuelve en `ETag`; la página la envía en `If-None-Match` y, si sigue vigente, recibe `304` sin cuerpo y pinta con lo que tiene. Cambia la marca cuando cambia `huella()` (datos o día), con `?fresco=1` (botón de recargar), tras sincronizar y al reiniciar el programa.

**Dos caminos.** Por defecto, el de siempre (`notas_local.py`, `datos_dashboard.construir()` y, para la app nativa, Node con `ui/exportar_app.js`). Con `GARMIN_LEGACY_DASHBOARD=0`, los datos y las instantáneas los compone el backend, y `notas_local.py` arranca la API (5182) y el frontend conectado (5180, `frontend/dist/`, ignorado por git). La vuelta atrás es quitar la variable; la de los cálculos de la página (T058), volver a la etiqueta anterior.

**Variables:** `GARMIN_LEGACY_DASHBOARD`, `GARMIN_API_ORIGIN` (solo loopback) y `GARMIN_API_LOG`.

**Pruebas:** `backend/tests/` (`python -m unittest discover -s tests -t .` desde `backend/`, con la raíz y `backend/` en `PYTHONPATH`) y `frontend/tests/`, todas con datos inventados.

---

## 2. Inventario de ficheros

### 2.1 Descarga desde Garmin

| Fichero | Función | Cuándo se ejecuta |
|---|---|---|
| `garmin_login.py` | Pide email, contraseña y MFA en la terminal y guarda **solo los tokens** en `.garmin_tokens`. La contraseña no se guarda. | Una vez, o cuando caduquen los tokens. |
| `garmin_sync.py` | Guarda en la base elegida en `.env` (Supabase o local, spec 0088) los datos diarios desde el último día guardado hasta hoy (y rellena huecos), las actividades nuevas y cambiadas, el perfil, la báscula, el umbral de lactato, el VO2 máx. y las predicciones de carrera. | A mano, cuando lo pides. |
| `garmin_details.py` | Descarga el detalle de las actividades (vueltas, zonas de FC, series, gráficas, series de gimnasio, clima): solo los apartados que falten. | Justo después de `garmin_sync.py`. |
| `backfill_stats.py` | Rellena histórico de `stats`, `sleep` o `hrv` en la base elegida desde una fecha. Salta los días ya guardados, salvo los 3 últimos. | Manual, para rellenar huecos. |

#### `garmin_sync.py` en detalle

- **Modo incremental (spec 0025):** `BD.ultimo_dia()` busca en la base elegida el último día con `stats` y `dias_a_sincronizar()` calcula los días desde ese día hasta hoy, con un mínimo de **7** (Garmin completa los datos tarde; spec 0051). Si no hay datos, baja **90 días**. Así no quedan huecos aunque pasen días sin sincronizar. Si son más de 3 días, hace una pausa de 0,3 s entre días. La salida y `sync.log` dicen desde qué fecha sincroniza y cuántos registros ha guardado. `--days N`, `--since FECHA` y `--activities-only` mandan sobre el cálculo automático.
- **Datos diarios** (tabla `garmin.diario`, una fila por fecha y tipo, con la respuesta completa en `jsonb`):

  | Tipo | Método de la API |
  |---|---|
  | `stats` | `get_stats` |
  | `sleep` | `get_sleep_data` |
  | `heart_rate` | `get_heart_rates` |
  | `stress` | `get_all_day_stress` |
  | `body_battery` | `get_body_battery` |
  | `hrv` | `get_hrv_data` |
  | `spo2` | `get_spo2_data` |
  | `respiration` | `get_respiration_data` |
  | `steps` | `get_steps_data` |
  | `training_readiness` | `get_training_readiness` |

- **Conexión primero:** si la base elegida (Supabase o local) no responde, se para antes de pedir nada a Garmin. Ningún dato pasa por ficheros.
- **Huecos (spec 0051):** `huecos()` busca los pares día y tipo sin fila en los últimos **90 días**, desde el primer día guardado de cada tipo y antes de los días que ya se repasan, y los vuelve a pedir con una pausa de 0,3 s. Una respuesta vacía ya guardada no es un hueco. `--activities-only` no los busca.
- **Actividades:** tabla `garmin.actividades`, una fila por actividad. Cada una lleva un campo `_details` con la respuesta de `get_activity`. `sincronizar_actividades()` pide una sola lista de los últimos **30 días** como mínimo (spec 0051):
  - **Nuevas:** se guardan.
  - **Cambiadas:** `cambios()` compara nombre, tipo, inicio, distancia (al metro) y duración (al segundo). Se mezcla lo nuevo sobre lo guardado. Si cambia algo más que el nombre, antes se vuelve a bajar el detalle; lo que falle conserva el valor anterior.
  - **Repasadas (spec 0069):** las ya guardadas de los últimos **7 días** (`VENTANA_REPASO`) se vuelven a bajar enteras, resumen y detalle, aunque no hayan cambiado, porque Garmin recalcula después VO2, carga o efecto aeróbico. Se cuentan como «repasadas» en el resumen; si una falla, conserva lo guardado.
  - **Borradas en Garmin:** solo se avisa, con el número y la fecha. Se borran de la base únicamente con `--borrar-eliminadas`. El primer día del periodo no se mira.
  - Si la lista falla o llega vacía, no se marca ni se borra nada.
- **Métricas** (tabla `garmin.metricas`, una fila por nombre): `perfil`, `dispositivos`, `composicion` (báscula, último año), `lactato` (dos años en tramos de 364 días; la API no admite más de 366), `vo2max` (diario, último año; spec 0068) y `predicciones` (diarias del último año + la de hoy; spec 0068).
- **Pesos** (tabla `garmin.pesos`): salen de `composicion`. En el periodo que cubre la respuesta manda Garmin; lo anterior y lo apuntado a mano se conservan.
- **Registro:** escribe en `sync.log` (`logging`). Cada fallo se registra como `WARNING` y no detiene el proceso.

#### `garmin_details.py` en detalle

- Pide a la base qué apartados tiene cada detalle (`BD.claves_detalle()`) y, de las actividades a las que les falta alguno (`incompletos()`), llama solo a los que faltan (spec 0051):
  - `splits` → vueltas (`lapDTOs`)
  - `hr_zones` → tiempo por zona de FC
  - `exercise_sets` → series de gimnasio (solo si el tipo contiene «strength»)
  - `series` → muestras de ritmo, FC, cadencia, potencia y elevación (`maxchart=300`)
  - `weather` → temperatura, humedad y viento
- Pausa de 0,3 s entre llamadas (`bajar_detalle()`). Un fallo no interrumpe: queda en el log, el resto se guarda (`BD.guardar_detalle()` conserva lo que ya había) y lo que falta se reintenta en la siguiente ejecución.

### 2.2 Escritura en Garmin

#### Scripts de entrenamientos (referencia): `scripts/entrenamientos/`

Ejemplos reales que **crean entrenamientos en Garmin Connect**, los programan y los envían al reloj. Están versionados y se usan como **plantilla** para sesiones nuevas (spec 0002). Su [README](scripts/entrenamientos/README.md) explica el patrón de cada uno.

- **Protección:** ninguno toca Garmin salvo que se ejecute con `--ejecutar`. Sin esa opción, muestra su descripción y sale.
- **Módulo común:** `garmin_comun.py` (spec 0012) tiene lo que todos repetían: `proteger(doc, fichero)` (la protección `--ejecutar`), `conectar()` (login con `ROOT / ".garmin_tokens"`, con `ROOT = Path(__file__).resolve().parents[2]`), `PACE`, `RUN`, `ritmo(lento, rapido)` y `rango(m, s, d=5)` (ritmo objetivo), `borrar(api, ids)` y `subir(api, nombre, fecha, pasos, duracion)` (crea, sube, programa y envía al reloj). Los scripts lo importan con `from garmin_comun import …`; funciona porque Python añade la carpeta del script a la ruta de búsqueda. Un script nuevo solo describe el entrenamiento.
- **Fechas e IDs:** son de entrenamientos pasados. Los IDs que borran están marcados como `OBSOLETO`.

| Fichero | Patrón | Ejemplo original |
|---|---|---|
| `garmin_comun.py` | Módulo común, no es un entrenamiento. | — |
| `arnes.py` | Prueba sin Garmin (spec 0020): bloquea la red, sustituye `garminconnect.Garmin` por un falso que anota las llamadas y ejecuta un script con `--ejecutar`. Imprime solo la huella. | — |
| `huellas.json` | Huella de lo que envía cada script; la compara `comprobar.py entrenamientos`. | — |
| `create_workout_10x400.py` | Grupo de repetición sin ritmo objetivo. | «10x400 m» (30/11). |
| `create_workout_300_800.py` | Dos distancias con ritmo objetivo por paso; borra una versión anterior. | «4x(300+800) suave» (18/11). |
| `create_club_november.py` | Varias sesiones en una ejecución, con una función `sesion()` que pone calentamiento y enfriamiento. | 5x(300+500) (18/11) y 5x1000 (25/11). |
| `create_club_5x1000_progresivo.py` | Pasos en bucle con ritmo que baja serie a serie. | 5x1000 de 6:00 a 5:20 /km (25/11). |
| `create_zara_race.py` | Un paso por km con descripción y final abierto (`lap.button`). | Zara 10K km a km (22/11). |
| `create_pista_diciembre.py` | Varias sesiones con calentamiento (la técnica va dentro, sin paso propio) y enfriamiento hasta pulsar LAP; series en grupos de repetición con ritmo ±5 s/km y el tiempo de cada repetición en la descripción; pasos numerados correlativos con la clase `Pasos`. | Pista de diciembre: 2, 9, 16, 23 (test VAM) y 30/12. |
| `create_pista_9_12_suave.py` | Sustituye una sesión ya enviada (`ANTERIOR`) por su versión suave con los ritmos del plan (`ritmo(lento, rápido)`), con la misma clase `Pasos`, calentamiento y enfriamiento hasta LAP. Ejecutado el 3/12 para la pista del 9/12. |

#### Material: `scripts/material/`

| Fichero | Qué hace |
|---|---|
| `scripts/material/assign_novablast.py` | Crea la zapatilla «ASICS Novablast 4» (límite 800 km) si no existe, la asigna a todas las carreras desde el 20/05/2026 y la pone por defecto. Con protección `--ejecutar` y en git desde la spec 0021 (antes estaba en la raíz y fuera de git). Ver su [README](scripts/material/README.md). |

### 2.3 Dashboard

| Fichero | Función |
|---|---|
| `build_dashboard.py` | Plantilla y generación (spec 0049): `pagina(datos)` devuelve el HTML completo; al ejecutarlo escribe `dashboard.html`, `apk/www/index.html` y los datos de la app nativa, y lanza las comprobaciones. Los datos salen de `datos_dashboard.py`. |
| `datos_dashboard.py` | `construir()`: lee la base elegida en `.env` (`datos_bd.leer_todo()` y `plan_bd.leer()`), valida el plan, construye `rows`, `DET` y `PL`, llama a `coach.py` y devuelve `{D, X, PL, leido}`. Los errores se lanzan como `ErrorDatos`. |
| `plan_bd.py` | **El plan de entrenamiento** en la base elegida (spec 0040, ver §6) y **la conexión de todo el proyecto** (spec 0088: `url_base()`, `es_loopback()`, `parametros_conexion()`, `destino()` y `conectar()`): `leer()` (sin copia local: necesita conexión), `poner()` y `borrar()` (validan el plan entero antes de escribir) y la forma del plan (`SECCIONES`, `TEXTOS`). CLI: `ver`, `poner`, `borrar`. |
| `db/esquema_supabase.sql` | Esquema `garmin` para una instalación nueva, en Supabase o en el PostgreSQL local (spec 0088): usuarios y roles, tablas de Garmin, `plan`, `plan_historial` y su disparador. RLS sin políticas. |
| `db/0060_bascula.sql` | Migración de la spec 0060: tabla `bascula` con RLS y sin permisos para la clave pública. Idempotente; ya aplicada. |
| `db/0064_comidas.sql` | Migración de la spec 0064: tabla `comidas` (agenda de comidas) con RLS y sin permisos para la clave pública. Idempotente; ya aplicada. |
| `ui/comparar.js` | Comparar entrenamientos (spec 0081): `compararActividades(a, b)` (referencia = la más antigua; filas con `ref`, `nueva`, `dif`, `pct`, `sentido`, `color`, `sinDatos` y `barra`), `familiaComparar()` y `metricasComparar()` (métricas por deporte: ritmo, velocidad, natación, sin distancia u otros), `condicionesComparar()` (condiciones parecidas y avisos de cautela; umbrales en `CMP_U`), `resumenComparacion()` (3–5 frases por reglas, solo con las cifras de la comparación), `textoParaClaude()` (sin nombre, fecha ni lugar), `marcarComparar()` y `avisoComparar()`. Formatos: `fmtValorCmp`, `fmtDifCmp`, `fmtPctCmp`. Sin DOM y sin red; marca `/*__COMPARAR_JS__*/`, después de `ui/actividad.js`. |
| `ui/comparar_pruebas.js` | Casos de prueba de `ui/comparar.js` con Node (spec 0081); lo lanza `comprobar.py comparar`. |
| `ui/peso.js` | Pestaña Peso (spec 0060): `basculaDatos()` (última medición, diferencia de cada valor con la anterior y si mejora o empeora según `CAMPOS_PESO`, series, historial) y `proximaRevision()` (el lunes siguiente a la última medición, nunca antes de hoy). Sin DOM. |
| `db/0057_usuarios.sql`, `db/0057_deshacer.sql` | Migración de la spec 0057 (usuarios, roles y `user_id`) sobre una base anterior, y vuelta atrás (solo con un usuario). Se aplican una vez, dentro de una transacción. |
| `coach.py` | Motor del **Resumen**: calcula veredicto, mensajes, KPI, volumen semanal y acciones. Devuelve solo datos ya redactados. |
| `dashboard.html` | Resultado. Ignorado por git (`.gitignore`). |
| `frontend/src/styles/mobile.css` | Estilos para móvil. Se incrusta en el HTML. |
| `frontend/src/components/mobile.js` | Tablas desplazables, gráficos al ancho real, calendario, cajón lateral y color del tema. Se incrusta en el HTML. |
| `serve.py` | Servidor HTTP local sin caché (`no-store`). Uso: `python serve.py [puerto] [carpeta]`. |
| `comprobar.py` | Comprobaciones automáticas (specs 0005, 0010, 0016, 0020 y 0023). `docs`: `docs/ingenieria-inversa.html` menciona cada fichero de git, modo, pestaña, skill, regla, sección y parte del plan, hueco y spec cerrada (en el historial y en la auditoría), y no carga nada externo; `specs` lo ejecuta al final, después de `reglas`. `reglas`: cada `.py` y `.bat` del proyecto está en `paths:` de `python.md`/`lanzadores.md`, ningún patrón coge ficheros de `.venv` y aviso si un patrón no coincide con nada; `specs` lo ejecuta al final. `entrenamientos [actualizar]`: ejecuta cada `scripts/entrenamientos/create_*.py` en `arnes.py` y compara con `huellas.json`. `plan`: valida el formato de `plan.json` (ver §6.1). `dashboard`: pasa el JavaScript de `dashboard.html` por `node --check` (cada bloque y todos unidos, para detectar declaraciones duplicadas también entre bloques), valida el JSON incrustado y comprueba que cada pestaña tiene contenedor y función en `setTab()`. `specs`: en cada spec cerrada, criterios marcados, tareas hechas, «Revisión al cierre» y estado `hecho` de los ítems de backlog resueltos; desde la spec 0076 reconoce también las de Spec Kit (`plan.md` y `tasks.md`: ninguna tarea sin `[X]`, ningún `[NEEDS CLARIFICATION]`, línea de cierre en el registro y pendientes `NNNN/Bn` o `NNNN/Pn` citados en `hecho`), exige 4 cifras en cada carpeta y avisa si `create-new-feature.ps1` vuelve a numerar con menos. Desde la spec 0077, a una spec de Spec Kit a medio hacer solo le pide `spec.md` (`plan.md` y `tasks.md`, al cerrarla), y `reglas` deja fuera `.claude/worktrees/` (las copias de trabajo de las sesiones de Claude), así que también sale en OK desde la carpeta principal; `docs` reconoce las specs cerradas de los dos formatos (`**Estado:** cerrada` y `**Estado**: cerrada`). `navegador` (spec 0016): busca Edge o Chrome, lo arranca sin ventana con un puerto de depuración libre y un perfil temporal, ejecuta `comprobar_navegador.js` y siempre cierra el navegador (con todos sus procesos) y borra el perfil. Sale con código 1 si algo falla. No imprime datos. Si `node` no está en el PATH, avisa y omite la parte de JavaScript; si falta Edge/Chrome o Node, `navegador` avisa y sale con 0. `COMPROBAR_NAVEGADOR` fija la ruta del navegador (o `ninguno`, para probar el caso sin navegador). `connectiq` (spec 0059): la app del reloj, ver §2.9. `servidor` (spec 0058): arranca `notas_local.py` en un puerto libre con `_ejecutar` cambiado por uno falso (no llama a Garmin ni a la base) y comprueba que `api/sincronizar` responde 403 sin `X-Notas`, con otro `Host` o con otro `Origin`, 405 con GET, 200 con solo `ok` y `resumen`, 200 y 409 con dos a la vez, y 502 sin tokens con el aviso de `garmin_login.py` y sin la salida de error; también que `SCRIPTS_SYNC` son los dos scripts y que no se pasa `--borrar-eliminadas` ni `--since`. Desde la spec 0075, además, que un cliente que corta mientras el dashboard se «genera» (una página falsa y lenta, sin base) no deja ninguna traza en la salida de errores y que el servidor sigue respondiendo. `git` (spec 0080): `core.hooksPath` = `.githooks` con sus tres hooks, las expresiones de `.githooks/comun.sh` iguales a las de `git.md` (`RAMA_CAMBIO`, `RAMA_ERRATA`, `MENSAJE`), el bloqueo de Claude Code registrado, la rama activa (de cambio si tiene commits sobre `origin/main`) con sus mensajes y el número de la rama, y una etiqueta `vAAAA.MM.DD-N` en cada merge de primer nivel de `main` desde `v2026.12.06-1`; `specs` lo ejecuta al final. `transferencia <handoff.md>` (spec 0084): solo lectura; valida el handoff entre agentes contra la copia en la que está `comprobar.py`: los 13 campos obligatorios completos, estado de fase conocido (`análisis`, `plan aprobado`, `tareas preparadas`, `implementación`, `verificación`, `cierre`, `bloqueada`), rama activa y copia oficial iguales a las del handoff, copia limpia, `core.hooksPath` = `.githooks` con sus tres hooks, commit base existente y antecesor de HEAD (aviso si después cambian otros ficheros además del handoff), spec existente en `aprobada` o `en curso` con la aprobación de la spec y la del plan en su registro (según la fase), siguiente tarea igual a la primera sin `[X]` de `tasks.md` y ninguna otra copia de trabajo en la misma rama. Sus 26 escenarios están en `specs/0084-flujo-handoff/pruebas_transferencia.py`, que trabaja en un clon temporal con la subida desactivada. Desde la spec 0085 también funciona con HEAD suelto (clona el commit, no la rama). `ci` (spec 0085): la matriz de CI, la misma en local y en GitHub Actions (`.github/workflows/ci.yml`). Cada entrada tiene identificador, obligatoriedad y requisitos (programa, módulo o fichero), que se miran **antes** de ejecutar: algunos modos salen con 0 y un aviso sin Node, y eso no puede contar como superado. Obligatorias: `sintaxis-python` (`compile()` de cada `.py` de git), `sintaxis-js` (`node --check` de cada `.js` de git), `specs` (sin encadenar las demás), `reglas`, `docs`, `git`, `comparar`, `entrenamientos` (necesita `garminconnect`, de `ci/requirements.txt`), `servidor`, `coherencia` con `ci/plan_ficticio.json`, `transferencia` (la batería de la spec 0084) y `contrato-ci` (siete matrices sintéticas que fijan el contrato). Opcionales, siempre omitidas con su motivo: `dashboard`, `plan`, `navegador`, `apk`, `android` y `connectiq` (necesitan la base, el dashboard generado o los datos del usuario). Cada una termina en `OK`, `ERROR` (salida distinta de 0 o excepción) u `OMITIDA`; sale con 0 solo si todas las obligatorias están en `OK`. `COMPROBAR_CI_SIMULAR="fallo:<id>,omision:<id>"` fuerza un fallo o una omisión sin ejecutarla, y con `GITHUB_STEP_SUMMARY` escribe allí la tabla. Con HEAD suelto (checkout de una PR), `git` toma la rama de `GITHUB_HEAD_REF`. Sus pruebas negativas: `specs/0085-ci-calidad-automatica/pruebas_ci.py`. Desde la spec 0086 la matriz tiene además `auditoria` (13 obligatorias). `auditoria <audit.md> [commit]` (spec 0086): puerta de integración de la auditoría independiente, solo lectura; sale con 0 solo si el informe es válido, vigente y aprueba. Exige los 13 campos, `spec.md`, `plan.md`, `tasks.md` y `handoff.md` de la spec, las tablas de comprobaciones (`superada`, `fallida` u `omitida` con motivo; la fila `ci` es obligatoria) y de hallazgos (ID, gravedad P0–P3, fichero y líneas, descripción, evidencia, impacto, resolución y estado), el riesgo con su nivel y el límite de dos correcciones más una verificación final. Deduce el veredicto: P0/P1 sin corregir, P2/P3 sin aceptar o una obligatoria sin superar dan `BLOQUEADA`; solo P2/P3 aceptados, `APROBADA CON OBSERVACIONES`; si no, `APROBADA`. El informe queda obsoleto si después del commit auditado cambia (confirmado o no, aunque se deshaga) algo que no sea el `audit.md` o el `handoff.md` de esa spec. Plantilla en `specs/0086-auditoria-independiente/audit.md` y casos en `pruebas_auditoria.py`, en un repositorio temporal. |
| `.github/workflows/ci.yml` | Workflow de GitHub Actions (spec 0085), «CI»: en cada PR contra `main` y a mano (`workflow_dispatch`). Ubuntu, Python 3.14 y Node 22, `ci/requirements.txt`, `core.hooksPath` = `.githooks` y `comprobar.py ci`. `permissions: contents: read`, checkout completo (`fetch-depth: 0`, para `origin/main` y las etiquetas) y sin credenciales guardadas; una ejecución nueva de la misma PR cancela la anterior. Sin secretos: `.env`, `.garmin_tokens` y `data/` no están en git. El job se llama «calidad obligatoria»: el check estable **CI / calidad obligatoria**, preparado para el ruleset de `main` sin activarlo (0085/P1). |
| `ci/requirements.txt` | Dependencias de la matriz de CI con versiones exactas (spec 0085): `garminconnect` y `pydantic` con las suyas, para `entrenamientos` (el arnés bloquea la red: ni cuenta ni conexión). Sin `pg8000`. |
| `ci/plan_ficticio.json` | Plan inventado (spec 0085) para `coherencia` en CI: dos semanas de 2099, una tirada larga y una carrera ficticia, objetivo y peso inventados. Cuadra con la semana tipo de `ui/plan.js`; un día cambiado, un objetivo distinto o una carrera retirada en un texto la hacen fallar (`pruebas_ci.py`). |
| `comprobar_navegador.js` | Script de Node sin dependencias (usa `fetch` y `WebSocket` de Node 22+) que maneja el navegador por su protocolo de depuración (spec 0016). Abre `dashboard.html` como fichero local en escritorio (1280 px) y en móvil (375 px), pulsa cada pestaña como un usuario y abre la ficha de hoy desde el calendario. Tres pasadas: escritorio, móvil y escritorio con tema oscuro (spec 0020; ahí el fondo de la página debe ser oscuro y el texto claro). Error si hay una excepción o un `console.error`, una pestaña sin contenido (menos de 100 caracteres), un `div` con `id` vacío dentro de una tarjeta (gráfica sin dibujar; se miran solo `div` porque dentro de los SVG hay elementos con id vacíos a propósito), `undefined`, `NaN` o `[object Object]` en el texto visible (sin distinguir mayúsculas: los títulos van en mayúsculas por CSS), scroll horizontal en móvil (comparado con el ancho fijo de 375 px, porque la emulación móvil amplía `innerWidth` si algo desborda), una ficha sin «Qué hacer» o el botón «Sincronizar con Garmin» visible en el fichero suelto (spec 0058). Límite de 30 s. Devuelve un JSON con errores y avisos; solo copia unas pocas palabras de contexto de la página. |
| `.claude/launch.json` | Configuraciones para el panel de previsualización: `dashboard` (puerto 5180) y `apk-www` (puerto 5181, carpeta `apk/www`, el HTML de la APK; spec 0032). |

### 2.4 Lanzadores (.bat)

| Fichero | Uso |
|---|---|
| `run_sync.bat` | Levanta la base de datos y ejecuta sync, details, carga en la base de datos, dashboard, APK y app nativa sin ventana ni pausa. Ya no está programado; la salida va a `sync_output.log`. |
| `Actualizar dashboard.bat` | **Doble clic.** Ejecuta los cinco pasos con mensajes (sync, detalles, dashboard, APK y app nativa), abre el dashboard y se cierra a los 5 s. Si hay un error, se queda abierta. |
| `dashboard_al_dia.py` | Los pasos del skill `dashboard-al-dia` en un solo comando (spec 0073), ver §9.4. No compila las apps. |

### 2.5 Base de datos (spec 0031)

| Fichero | Descripción |
|---|---|
| `datos_bd.py` | **Los datos de Garmin** en la base elegida en `.env` (specs 0041 y 0088): `BD` (escritura *upsert*; rehace la conexión si se cae), `leer_todo()` (una foto de todas las tablas para el generador) y los pesajes a mano (`peso`, `quitar-peso`, `pesos`) y de la báscula (`bascula AAAA-MM-DD campo=valor …`, `basculas`, `quitar-bascula`; spec 0060). `BASCULA` fija los campos y sus rangos (los mismos que la tabla); `poner_bascula()` copia el peso como pesaje a mano en la misma transacción. Driver `pg8000`, Python puro. |
| `notas_local.py` | Programa del ordenador (specs 0042 y 0049): en `127.0.0.1:5182` sirve el dashboard **calculado en ese momento** (`/`), `api/datos` (los mismos datos en JSON) y `api/notas` (GET, POST, PATCH, DELETE) sobre `garmin.notas`. Guarda el último cálculo en memoria y solo lo repite si cambia la huella de las tablas (filas y última modificación) o el día; `?fresco=1` lo fuerza. Si la base elegida no responde, devuelve una página de error. Comprueba `Host` y `Origin` y exige `X-Notas` en las API. Desde la spec 0050 sirve también `api/openapi.json` (con el servidor de la propia dirección) y `api/docs` (Swagger UI, `PAGINA_DOCS`), y sus dos ficheros desde `FICHEROS_DOCS`, siempre con rutas fijas. Desde la spec 0058, `POST api/sincronizar` (con `X-Notas`): `sincronizar()` ejecuta `SCRIPTS_SYNC` (`garmin_sync.py` y después `garmin_details.py`) con el mismo Python, sin ventana y **sin argumentos** (`_ejecutar()`), una sola vez a la vez (cerrojo `_sync`; la segunda recibe 409) y en `LIMITE_SYNC` (10 min; si se pasa, 504). Solo devuelve `{ok, resumen}` con la línea «Sync OK (…)» de recuentos; un fallo se traduce en `_motivo()` a un mensaje fijo (sin sesión o sesión caducada: ejecutar `garmin_login.py`; sin conexión con la base; Garmin no responde) y nunca se envía la salida de error. Al terminar vacía la huella para que la siguiente lectura sea fresca. `RUTAS` lista todo lo que atiende. Desde la spec 0075, si el navegador corta mientras se le contesta (recargar, cambiar de página), `_responder` cierra la conexión sin intentar un 500 (`CORTADA`: `ConnectionAbortedError`, `ConnectionResetError` y `BrokenPipeError`) y `Servidor.handle_error` no imprime traza para esos tres; cualquier otro error sigue igual. |
| `Abrir dashboard.bat` | Arranca `notas_local.py --abrir`. |
| `docs/openapi.json` | Descripción OpenAPI 3.1 de la API local (spec 0050): rutas, cabecera `X-Notas`, esquemas `Nota`, `Datos`, `Sincronizacion` (spec 0058) y `Error`, y respuestas de error. Se escribe a mano; `comprobar.py docs` (`rutas_openapi()`) exige que coincida con `notas_local.RUTAS`. |
| `ui/vendor/swagger-ui/` | Swagger UI 5.17.14 del paquete oficial de npm (`swagger-ui-bundle.js`, `swagger-ui.css`, licencia y `README.md` con su integridad y SHA-256). Solo lo usa `api/docs`; no entra en el dashboard. `.gitattributes` lo deja sin cambiar los finales de línea, para que su SHA-256 siga valiendo. |
| `ui/comprobar_coherencia.js` | Spec 0063: ejecuta con Node `coherencia()` de `ui/plan.js` sobre el plan que recibe y escribe la lista de contradicciones. Lo usa `comprobar.py coherencia`. |
| `ui/notas.js` | `agruparNotas()`: orden de la agenda de notas, sin DOM. |
| `ui/comidas.js` | Agenda de comidas (spec 0064): `MOMENTOS_COMIDA`, `comidasDelDia()`, `diasConComidas()`, `momentoPropuesto()` y `comidasApi()` (pide `api/comidas`). Sin DOM. |
| `ui/articulos.js` | Pestaña Artículos (spec 0065): `articulos()`, `diasQueEncajan()` y `articuloVista()`, que pone en cada bloque «fechas» los días del calendario cuyo título encaja. Sin DOM. |
| `ui/NotasPantalla.kt` | Pestaña Notas de la app nativa: explica que las notas se usan en el ordenador. |
| `.env.example` | Ejemplo de `SUPABASE_DB_URL` y, opcional, de `GARMIN_DB_URL` (spec 0088). Las cadenas reales van en `.env`, ignorado por git. |

**Qué base se usa (spec 0088).** `plan_bd.url_base()` toma `GARMIN_DB_URL` (entorno o `.env`) y, si no está, `SUPABASE_DB_URL`; todo (`plan_bd.py`, `datos_bd.py`, `notas_local.py`, `build_dashboard.py`, `garmin_sync.py`, `garmin_details.py`) pasa por `conectar()`, así que cambiar `.env` cambia la base sin tocar código. Puede ser Supabase o el PostgreSQL 19 local (`127.0.0.1:5432`, base `garmin`, mismo esquema `garmin` y las mismas 13 tablas). `parametros_conexion()` quita el TLS solo si el host es `localhost`, `127.0.0.1` o `::1` (`es_loopback()`); con cualquier otro, TLS como siempre. Si falla, no prueba otra base. `destino()` dice «local» o «Supabase» para el pie del dashboard («leídos de la base local» o «de Supabase») y los errores, que nunca llevan la cadena. Pruebas: `specs/0088-base-datos-local/pruebas_conexion.py` (aisladas, en la matriz de CI como `conexion`; con `--local`, lectura de las 13 tablas y escritura en una transacción que se deshace).

Hasta la spec 0041 los datos pasaban por ficheros en `data/` y una PostgreSQL local en Docker (spec 0031); las dos cosas se retiraron. Desde la spec 0088 se puede volver a usar una PostgreSQL local (instalada, no en Docker) eligiéndola en `.env`; no hay copia automática entre las dos bases.

### 2.6 APK de Android (spec 0032)

| Fichero | Descripción |
|---|---|
| `apk/config.xml` | Proyecto Cordova «Mis entrenamientos», id `com.misentrenamientos.dashboard` (el mismo que la APK antigua, así se instala encima). Abre `www/index.html`, sin conexión. |
| `apk/package.json`, `apk/package-lock.json` | `cordova` 12 y `cordova-android` 15, con versiones fijas. |
| `apk/res/` | Icono adaptable (pulso blanco sobre `#2563EB`) y `build-extras.gradle` (la APK se llama `GarminAPK.apk`). |
| `apk/compilar.ps1` | 1) Comprueba Node, Java y el SDK de Android (si falta algo, sale con 3 y no compila); 2) `npm install` solo la primera vez; 3) `comprobar.py apk`; 4) `cordova platform add` la primera vez y `cordova build android`; 5) copia a `apk/dist/GarminAPK.apk`; 6) en cada dispositivo que vea `adb devices` (móvil o emulador), `adb -s <serie> install -r`. Opción `-SinInstalar`. |
| `apk/www/index.html` | **No está en git** (lleva tus datos). Lo escribe `build_dashboard.py` en cada generación: `dashboard.html` + `<script src="cordova.js">` (`html_apk()` de `comprobar.py`). |

Así la web y la APK son siempre el mismo HTML: cualquier cambio de interfaz o de plan llega a las dos con solo regenerar, y el lanzador compila la app con él. `node_modules/`, `platforms/`, `plugins/` y `dist/` se regeneran y están en `.gitignore`. La carpeta antigua `C:\Develop\garmin-apk` ya no se usa (0032/B1).

### 2.7 App nativa en Kotlin (spec 0033)

Segunda app, «Entrenamientos» (`com.misentrenamientos.nativa`), con pantallas nativas en Jetpack Compose y Material 3. Convive con la de Cordova (ids distintos).

| Fichero | Descripción |
|---|---|
| `ui/plan.js` | Lógica del plan sacada de `build_dashboard.py`: `dayPlan()`, `steps()`, `nutDay()`, `COL`, `ICO`, `TX`/`TS`/`TF`, `FR`, `TPL`, `NUT`, `RACEWK`. `build_dashboard.py` la incrusta donde estaba (marca `/*__PLAN_JS__*/`), así el dashboard no cambia. Necesita `PL` e `iso()` y no usa el DOM. `comprobar.py plan` la lee junto con `build_dashboard.py` (`_texto_codigo()`). |
| `ui/exportar_app.js` | `node ui/exportar_app.js entrada.json salida.json`: ejecuta `plan.js` en un contexto aislado (`vm`) y escribe `datos.json`. |
| `android/app/src/main/assets/datos.json` | **No está en git.** `version`, `generado`, `hoy`, `agenda` (cada día: fecha, tipo, título, km, semana, fase, color, icono, club, pendiente, pasos, comida), `hechas` (actividades por fecha), `semanas`, `carreras` y `resumen` (veredicto, frases y KPI de `coach.py`). |
| `android/` (Gradle) | AGP 8.10.1, Kotlin 2.1.21, Gradle 8.14.2 (wrapper), Compose BOM 2025.05.01, `minSdk 26`, `compileSdk`/`targetSdk 36`. |
| `android/app/src/main/java/.../datos/Datos.kt` | Modelos `@Serializable` y `cargarDatos()`. Si `version` ≠ `VERSION_DATOS`, la app muestra un aviso en vez de fallar. |
| `.../ui/App.kt` y pantallas | `NavigationBar` con Hoy, Agenda y Plan (estado con `rememberSaveable`, sin librería de navegación); `FichaDia` a pantalla completa; `BackHandler` cierra la ficha y vuelve a Hoy. La fecha de referencia es la del móvil (`LocalDate.now()`), no la de la generación. |
| `android/compilar.ps1` | Igual que `apk/compilar.ps1`, con `gradlew assembleDebug` → `android/dist/Entrenamientos.apk`. |

**Igualdad con la de Cordova (spec 0034).** `android/paridad.json` lista las tarjetas del dashboard (cada `<h2>` de texto fijo, por función: `tarjetas_dashboard()` de `comprobar.py`) con su sección y su estado. `comprobar.py android` da error si el dashboard tiene una tarjeta que no está en la lista o si una `hecha` no aparece en su fichero Kotlin, y aviso por cada `pendiente`. Hechas: Hoy (valoración, «Cómo estás» y pasos) y Resumen (todas sus tarjetas; `ui/resumen.js` con `volBarras()`, marca `/*__RESUMEN_JS__*/`; gráfica nativa `Barras` en `Graficas.kt`) y Forma (`ui/forma.js`, marca `/*__FORMA_JS__*/`: umbral, VO2 máx., predicción, series de carrera, marcas y color del sueño; gráfica nativa `Lineas`) y Actividad (`ui/actividad.js`, marca `/*__ACTIVIDAD_JS__*/`, y `ui/tipos.js`, marca `/*__TIPOS_JS__*/`; `datos.json` lleva cada periodo × tipo ya calculado y el detalle de cada actividad). Agenda y Plan (`ui/agenda.js`, marca `/*__AGENDA_JS__*/`, y más funciones en `ui/plan.js`; la Agenda nativa se rehízo como la del dashboard y el calendario mensual pasó al Plan). Nutrición (`ui/nutricion.js`, marca `/*__NUTRICION_JS__*/`: `nutricionVista()` devuelve los textos ya formateados). Resultado: las siete secciones en la app nativa y `paridad.json` con 42 de 42 tarjetas. El formato y las fechas están en `ui/formato.js` (marca `/*__FORMATO_JS__*/`, al principio del script). La app navega con una barra inferior (spec 0035): Hoy, Agenda, Forma, Actividad y «Más», que abre Resumen, Plan y Nutrición en una hoja inferior; las fichas se pintan encima de la sección. `exportar_app.js` carga primero `ui/formato.js` (sin copias) y da a todos `PL` y `D`. Los números que calcula el JavaScript se sacan a `ui/` (`ui/salud.js`: `recuperacionDatos()` y `pasosDatos()`, incrustado en el HTML en la marca `/*__SALUD_JS__*/`); el dashboard solo pinta (`recovery()`, `daily()`), y `datos.json` (versión 7) lleva los apartados `salud`, `nutricion`, `agendaDias`, `planPestana`, `actividad` (`tipos`, `periodos` con sus `combos`, `lista`, `detalle`), `forma` (`umbral`, `vo2`, `pred`, `series`, `marcas`, `records`, `salud30`, `pasos30`) y `resumen` completo (`prioridades`, `bien`, `vigilar`, `notas`, `volumen`).

Flujo: `build_dashboard.py` → `exportar_app.js` (Node) → `datos.json` → `gradlew` → APK. Un cambio de **plan o de datos** llega solo a la web, a la APK de Cordova y a la nativa. Un cambio de **pantallas** del dashboard no: hay que llevarlo a Kotlin (regla `interfaz.md`) o apuntarlo en el backlog de la 0033. Si cambia el formato de `datos.json`, se sube `VERSION` en `exportar_app.js` y `VERSION_DATOS` en `Datos.kt` a la vez (`comprobar.py android` lo exige).

### 2.8 Otros

| Fichero | Descripción |
|---|---|
| `.gitignore` | Excluye `.venv/`, `.garmin_tokens/`, `data/`, logs, `dashboard.html`, `.claude/settings.local.json`, `.env`, lo de `apk/` que lleva datos o se regenera y, de `connectiq/`, los datos (`resources/jsonData/`), los compilados (`bin/`, `*.prg`, `*.iq`) y la clave (`*.der`, `*.pem`), spec 0059. Los scripts de `scripts/entrenamientos/` y `scripts/material/` sí están versionados. También la caché de las extensiones de Spec Kit (`.specify/extensions/.cache/`, spec 0080) y la del catálogo de integraciones (`.specify/integrations/.cache/`, spec 0082). |
| `README.md` | Instalación, uso diario, estructura y advertencias de privacidad, para personas. |
| `docs/generar.py` | Genera `docs/ingenieria-inversa.html` desde el repositorio (spec 0024): mapa de ficheros de git, historial, criterios con su veredicto y auditoría del SDD. Determinista: con el mismo repositorio da el mismo fichero. `comprobar.py docs` lo regenera y lo compara. Desde la spec 0036 añade la sección «Histórico de cambios en git» (commits con hash, fecha, título, specs y tamaño; sin autor) hasta una referencia determinista: el generador usa `HEAD` y `comprobar.py docs` usa `ref_historico()` (HEAD si el HTML tiene cambios sin subir; si no, el anterior al último commit que lo tocó), así la comprobación no falla tras cada commit. La auditoría busca el código también en `ui/*.js` y reconoce «specs NNNN y NNNN» en los commits. Desde la spec 0076 reconoce las specs de Spec Kit (`**Estado**:`, `plan.md` y `tasks.md`; sus criterios son los `SC-`) y describe solos los ficheros de serie de `.specify/` (los que cambia el proyecto van en `docs/fuente/ficheros.json`). |
| `docs/fuente/` | Lo que escribe a mano el documento: `cuerpo.html` (texto), `diagramas.svg` (diagramas), `ficheros.json` (descripción de cada fichero), `historial.json` (resumen de cada spec), `reglas.json` y `pestanas.json`. |
| `docs/criterios.md` | Registro vivo: el veredicto y la prueba de cada criterio de cada spec cerrada (spec 0024). Cada spec nueva añade los suyos al cerrar. |
| `docs/ingenieria-inversa.html` | Este documento en versión visual (spec 0022): un único HTML sin recursos externos, con tema claro/oscuro, índice, cinco diagramas (ciclo diario, flujo de datos, plan, comprobaciones y SDD), mapa de todos los ficheros de git y la **auditoría del SDD** (cada spec cruzada con su changelog, commit, documentación y una prueba en el código). Se genera con `python docs/generar.py` (spec 0024): no se edita a mano. Al cerrar cada spec se regenera, y `comprobar.py specs` falla si no coincide con el código. |
| `CLAUDE.md` | Memoria técnica de Claude, de una pantalla (spec 0079): qué es la app, stack, cómo se arranca y se prueba, convenciones y dónde viven las reglas de producto (la constitución) y el estado del producto (`specs/README.md`). Desde la spec 0082, el rol de Claude Code (implementar y verificar, con spec y plan aprobados) y la referencia a `AGENTS.md`. Lo que antes tenía (objetivo, rutina manual, lo que no se toca sin preguntar, entorno) está en la constitución; la tabla de reglas, en la fila de `.claude/rules/`. |
| `AGENTS.md` | Contrato común de los agentes (spec 0082 y 0084) y entrada de Codex: qué leer y qué manda (la constitución por encima de todo; las reglas de `.claude/rules/` valen para los dos), roles (Codex analiza, especifica y planifica sin implementar; Claude Code implementa, verifica y cierra; el usuario aprueba), proceso SDD único, transferencia manual mediante `handoff.md` y `comprobar.py transferencia`, desde la spec 0086 el ciclo de auditoría independiente de Codex en solo lectura con `audit.md` y `comprobar.py auditoria`, Git y privacidad por referencia a sus reglas, qué controles son técnicos (hooks de Git y comprobaciones comunes; el bloqueo de `.claude/hooks/` es solo de Claude) y cómo contar lo verificado. No copia la constitución ni los requisitos. |
| `.agents/skills/` | Skills de Spec Kit para Codex (spec 0082), generados por `specify integration install codex --script ps`: los nueve `speckit-*` (Codex usa `$speckit-specify`, `clarify`, `plan`, `tasks` y `analyze`; `implement` no es de su rol) y los cinco `speckit-git-*` de la extensión `git`, registrados para Codex con `specify integration use codex` y vuelta a `use claude` (en 1.4.6 una extensión solo se registra para la integración activa). No se editan a mano y no son skills propios del proyecto (principio III). |
| `.claude/skills/dashboard-al-dia/` | El único skill (spec 0046): trae el código, sincroniza Garmin, regenera, comprueba y abre el dashboard. Desde la spec 0073 lo hace ejecutando `dashboard_al_dia.py` y explicando su resumen. |
| `.claude/rules/` | Reglas por tema del proyecto: `privacidad.md` y `sdd.md` (siempre), `python.md` (los `.py` de la raíz por nombre y `scripts/**/*.py`), `plan.md` (`plan_bd.py`, `build_dashboard.py`), `interfaz.md` (`ui/**`, `build_dashboard.py`), `resumen.md` (`coach.py`), `lanzadores.md` (los `.bat` y los `compilar.ps1` por nombre) `connectiq.md` (`connectiq/**`, spec 0059) `peso.md` (siempre, spec 0061: cómo se apunta el peso o la báscula con `datos_bd.py bascula`) `coherencia.md` (siempre, spec 0063: un solo sitio para cada dato y comprobación tras cada cambio) `revision-media.md` (siempre, spec 0066: cómo se revisa el objetivo de la media cuando se pide), `revision-pestanas.md` (siempre, spec 0071: «revisa todas las pestañas», con cruces fijos y sin cambiar nada) `pasar-a-main.md` (siempre, spec 0071: «pásalo», del commit a la PR mezclada, la carpeta principal al día, la etiqueta y el dashboard reiniciado) y `git.md` (siempre, spec 0078: rama por cambio desde `main` antes de tocar nada, commits con Conventional Commits, autorización para integrar, etiquetas `vAAAA.MM.DD-N` y sin comandos destructivos). Ver spec 0001. |
| `.githooks/` | Hooks de Git versionados (spec 0080), activos con `git config core.hooksPath .githooks` (configuración del repositorio, común a la carpeta principal y a las copias de trabajo): `pre-commit` (solo en una rama de cambio), `commit-msg` (`tipo(NNNN): descripción`, con el número de la rama; sin ámbito en las erratas; los `Merge …` pasan) y `pre-push` (nada a `main` ni `master`). Las expresiones están en `comun.sh`. En `sh` porque las copias de trabajo no tienen `.venv`. |
| `.claude/hooks/rama-del-cambio.sh` y `.claude/settings.json` | Bloqueo de Claude Code (spec 0080): hook `PreToolUse` de `Edit`, `Write` y `NotebookEdit`. Si el fichero está en un checkout de este repositorio (mismo `git-common-dir`) y no lo ignora git, exige que la rama de ese checkout sea de cambio (con `comun.sh`); si no, sale con 2 y Claude Code no escribe. Los ficheros de fuera (memoria, carpeta temporal) pasan. Se carga al abrir la sesión. |
| `specs/` | Una carpeta por cambio (`NNNN-nombre/`, 4 cifras). Desde la spec 0077, con Spec Kit (spec 0076): `spec.md` (historias, `FR-`, `SC-`, estado, datos sensibles, pendientes fuera de alcance y registro), `plan.md` y `tasks.md`, y lo que añadan `/speckit-plan` y `/speckit-checklist`. Las 0001–0076, con `spec.md` (SDD), `backlog.md` (con el estado de cada ítem) y `tareas.md` (con el ítem de backlog que resuelve cada tarea); su plantilla está en `specs/_plantilla/`. No hay backlog global. Proceso en `specs/README.md` y en la regla `sdd.md`. |
| `.specify/` | Spec Kit 1.4.6 (spec 0076), instalado con `specify init --integration claude --script ps` sin los skills (se usan los `/speckit-*` del usuario). Lo propio del proyecto: las plantillas en español de `templates/overrides/` (spec, plan, tasks y checklist; Spec Kit las usa antes que las suyas y una actualización no las pisa), la constitución en español de `memory/constitution.md` (las reglas de producto, que mandan sobre `CLAUDE.md` y las reglas desde la spec 0079, versión 2.1.0 desde la spec 0080, sin valores del plan ni personales) y la numeración de 4 cifras (`{0:0000}`) en `scripts/powershell/create-new-feature.ps1`. `feature.json` (la spec en curso) queda fuera de git por su `.gitignore`. `comprobar.py reglas` no mira sus scripts (son de terceros). Desde la spec 0080, la extensión `git` de Spec Kit (`extensions/git/`, `extensions.yml`, `extensions/.registry`): crea la rama al empezar `/speckit-specify` con el nombre exacto de `GIT_BRANCH_NAME` (sin él, su script bash crea `NNN-nombre`, que los hooks rechazan). Hasta la spec 0082 hacía commits automáticos tras specify, plan, tasks e implement; desde la 0082 están desactivados en `git-config.yml` porque sus scripts (bash, PowerShell y Python) hacen `git add .`, y los commits los hace el agente fichero a fichero. Sus cinco skills `speckit-git-*` están con los del usuario; su caché (`extensions/.cache/`), fuera de git. Desde la spec 0082 hay dos integraciones instaladas, `claude` (por defecto, la que da forma a las plantillas compartidas) y `codex` (`integrations/codex.manifest.json`, skills en `.agents/skills/`), y la constitución va por la 2.2.0, con el principio IX de colaboración entre agentes. `specify integration status` da ERROR desde antes por los skills de Claude que no están en el repositorio y por `create-new-feature.ps1`, ambos a propósito. |
| `CHANGELOG.md` | Registro de todos los cambios, con spec, ficheros, verificación y commit. |
| `.claude/launch.json` | Configuración de previsualización (ver arriba). |
| `.venv/` | Entorno virtual de Python. Python 3.14. |
| `sync.log` | Registro de `garmin_sync.py`, `garmin_details.py` y `build_dashboard.py`. |
| `sync_output.log` | Salida de consola de `run_sync.bat`. |
| `data/` | Ficheros de antes de la spec 0041. Ya no se leen ni se escriben (borrarlos es 0041/B1). |

### 2.9 App del reloj en Connect IQ (spec 0059)

App «Plan» en Monkey C para el **Forerunner 255** (`fr255` y `fr255m`), en `connectiq/`. Watch-app con vista rápida (glance), sin permisos: no usa la red, no graba actividades y no escribe nada en Garmin Connect. El uso, los requisitos y la instalación están en `connectiq/README.md`.

| Fichero | Descripción |
|---|---|
| `connectiq/manifest.xml` | watch-app, `fr255` y `fr255m`, `minApiLevel` 3.2.0, `<iq:permissions/>` vacío, español. |
| `connectiq/monkey.jungle` | Proyecto para `monkeyc`. |
| `connectiq/compilar.ps1` | A mano (nunca desde los lanzadores): busca el SDK (`%APPDATA%\Garmin\ConnectIQ\current-sdk.cfg` o `$env:CIQ_SDK`), Java y la clave (`%USERPROFILE%\.connectiq\developer_key.der` o `$env:CIQ_CLAVE`), comprueba que están los JSON y compila a `connectiq/bin/Plan.prg` (log en `bin/compilar.log`). `-Probar` abre el simulador; `-Producto fr255m`. Sale con 3 si falta algo y con 1 si falla la compilación. |
| `connectiq/resources/datos.xml` | Declara `Hoy` (alcance de vista rápida), `Reloj` y `Sem0`…`Sem4`. |
| `connectiq/resources/jsonData/` | **No está en git.** Lo escribe `datos_reloj()` (ver abajo). |
| `connectiq/source/App.mc` | `PlanApp`: `getInitialView()` (menú principal) y `getGlanceView()`. |
| `connectiq/source/Datos.mc` | `reloj()` (carga `reloj.json` una vez), `semana(s)`, `semanaDe(fecha)`, `dia(fecha)` y los lectores `txt`, `lista`, `dic` y `entero`. |
| `connectiq/source/Fechas.mc` | `hoy()` con la hora local del reloj, `entre(a, b)` en días y `corta()` («Lu 01/12»). Marcado `(:glance)`. |
| `connectiq/source/Pantallas.mc` | `menuPrincipal()` (Hoy, Resumen, Semana, Carreras, Forma), `abrirDia()`, `abrirResumen()`, `menuSemana(s)` (días de la semana y «Semana siguiente»), `abrirCarreras()` y `abrirForma()`; delegados `MenuDelegate` y `SemanaDelegate`. |
| `connectiq/source/VistaRapida.mc` | Vista rápida: la sesión de hoy desde `hoy.json`, con su color y si está hecha. |
| `connectiq/source/VistaTexto.mc` | Texto por bloques `[texto, estilo, color]` partido en líneas para la franja central de la pantalla redonda, con desplazamiento arriba/abajo. |

**Datos (`datos_reloj()` en `build_dashboard.py`).** Tras exportar `datos.json` de la app nativa, si existe `connectiq/manifest.xml`, lo recorta en `connectiq/resources/jsonData/`:

- `hoy.json`: `l` (lunes de la semana actual) y `d` (`[fecha, título, km, color, hecho]` por día), para la vista rápida.
- `sem0.json`…`sem4.json`: `lunes` y `dias` (`f`, `t`, `ti`, `km`, `w`, `fa`, `h`, `c` y `p` con los pasos).
- `reloj.json`: `v`, `gen` («DD/MM HH:MM»), `l`, `res` (Resumen: `ti`, `c`, `fr`, `kpi`, `pr`, `vi`), `sem` (cumplimiento de la semana), `car` (carreras futuras) y `forma` (`rec`, `pasos`, `sueno` de 7 días, `vo2` y `pred`).

Los números van ya con coma (`_num_reloj()`), los textos sin emojis (`_texto_reloj()`), los colores como enteros (`_color_reloj()`) y sin claves nulas (`_sin_nulos()`). Sin peso ni actividades. Si un fichero pasa de `RELOJ_MAX_BYTES` (24 KB, en `comprobar.py`), avisa.

**Comprobación.** `comprobar.py connectiq`: ficheros, manifiesto (watch-app, `fr255`/`fr255m`, sin permisos), código sin `Communications`, `makeWebRequest`, `ActivityRecording` ni `Fit`, formato y tamaño de los JSON, sin nulos ni claves de peso o actividades, y nada de `jsonData/`, `bin/`, `*.prg`, `*.der`, `*.pem` ni `*.iq` en git. No compila: el SDK no está en todas las máquinas.

Flujo: `build_dashboard.py` → `exportar_app.js` → `datos.json` → `datos_reloj()` → `connectiq/resources/jsonData/` → `compilar.ps1` → `Plan.prg` → USB (`GARMIN\APPS`). El reloj enseña los datos del día en que se generaron («Datos del DD/MM»). Lo que no entra (entrenamiento nativo de Garmin, red, otros relojes) está en el backlog de la 0059.

---

## 3. Datos (esquema `garmin`, en Supabase o en la base local que elija `.env`)

Proyecto `garmin-claude`. Las respuestas de Garmin se guardan completas en columnas `jsonb`. RLS activado en todas las tablas, sin políticas y sin permisos para la clave pública; el esquema no está expuesto en la API. Definición en `db/esquema_supabase.sql`.

**De quién es cada dato (spec 0057).** `users` (`id`, `username`), `roles` (`id`, `name`: `ROLE_USER` y `ROLE_RUNNER`) y `users_roles` (qué roles tiene cada usuario). Las ocho tablas de abajo (y `bascula`, spec 0060) tienen `user_id`, obligatorio y sin valor por defecto, y las claves de `diario`, `pesos`, `metricas` y `plan` empiezan por él. Todavía no hay inicio de sesión: `usuario_actual()` de `plan_bd.py` dice quién es (`GARMIN_USUARIO` del entorno o de `.env`; si no está, el único usuario que haya; con varios, se para) y `plan_bd.py`, `datos_bd.py` y `notas_local.py` filtran todas sus lecturas y escrituras por él. Una escritura nueva en estas tablas tiene que llevar `user_id`. Los roles se guardan, pero **nada los comprueba**. `python datos_bd.py usuario` los muestra.

| Tabla | Una fila por | Contenido |
|---|---|---|
| `actividades` | actividad | `id`, `inicio`, `tipo`, `nombre`, distancia, duración, FC media, calorías, la respuesta de Garmin (`datos`, con `activityType.typeKey`) y `detalle` (`splits`, `hr_zones`, `exercise_sets`, `series`, `weather`). |
| `diario` | fecha y tipo | `stats` (pasos, calorías, estrés, Body Battery, FC en reposo), `sleep` (`dailySleepDTO`), `hrv` (`hrvSummary`) y `heart_rate`, `stress`, `body_battery`, `spo2`, `respiration`, `steps`, `training_readiness` (aún no se usan en el dashboard). |
| `pesos` | fecha y origen | `garmin` o `manual`; el manual manda sobre Garmin el mismo día. |
| `metricas` | nombre | `perfil` (peso en gramos, umbral de FC), `dispositivos`, `composicion`, `lactato` (`speed` en décimas de m/s, `heart_rate`, `power`), `vo2max`, `predicciones`, `material`, `estado_entrenamiento` y `equilibrio_carga` (spec 0055). |
| `bascula` | fecha | Mediciones de la báscula, apuntadas a mano con `datos_bd.py bascula` (spec 0060): `peso` (kg), `puntuacion`, `grasa` (%), `grasa_perder` (kg), `agua` (%), `visceral`, `osea` (kg), `musculo` (kg), `proteina` (%), `basal` (kcal) y `edad`. Un campo sin medir queda nulo. |
| `cargas` | sincronización | Cuántos registros se guardaron, cuánto tardó y cuándo (`fecha`). La última sale en Hoy (spec 0052); `huella()` de `notas_local.py` también la mira. |
| `plan` y `plan_historial` | entrada del plan | Ver §6. |
| `notas` | nota | Las de la pestaña Notas (spec 0042): `fecha` y `texto`. Las lee y escribe `notas_local.py`. |
| `comidas` | apunte | La agenda de comidas de la pestaña Nutrición (spec 0064): `fecha`, `momento` (1 desayuno, 2 media mañana, 3 comida, 4 merienda, 5 cena, 6 otro) y `texto`. La leen y escriben `api/comidas` de `notas_local.py` (`GET`, `POST`, `PATCH`, `DELETE`, con las mismas defensas que las notas y sin fechas futuras al crear). No forma parte de los datos generados. La pintan `cargarComidas()` y `pintarComidas()`. |

> **Nota:** `build_dashboard.py` usa las fechas de `stats` como índice de días para construir `PL.health`.

---

### Pestaña Notas (`no`, spec 0042)

**Pie y botón de sincronizar.** Servida por `notas_local.py`, el pie muestra «Volver a leer» (`?fresco=1`). Además aparece el botón flotante «Sincronizar con Garmin» (`#sincro`, spec 0058): redondo, azul, abajo a la derecha y en todas las pestañas. Hace `POST api/sincronizar`, se desactiva y gira mientras tanto, guarda el resumen en `sessionStorage` y vuelve a cargar con `?fresco=1`; el resumen sale 12 s en el globo `#sincmsg`, encima del botón (se cierra al pulsarlo). Si falla, el globo enseña el mensaje y la página se queda como estaba. Con el botón visible, `body.con-sincro` da sitio debajo del pie. Solo se ve con `http:` y puerto: en el fichero suelto y en la APK de Cordova (`https://localhost`, sin puerto) no aparece.

La pinta `renderNo()` en el navegador; no sale de los datos generados. Pide `api/notas` a `notas_local.py` (`notasApi`), y cada día lo pinta `notasDia`. Hoy y próximos van primero y después los pasados. Con el fichero suelto o sin ese programa (la APK), muestra un aviso. Para usarla se abre el dashboard con `Abrir dashboard.bat`.

---

### Primera tarjeta de Hoy (spec 0043)

Con el entrenamiento de hoy hecho (`sesionHecha()`), `tarjetaHoy()` hace que enseñe la sesión de mañana, y debajo salen todas las actividades de hoy (`hechasDelDia()`, `textoHecha()`) con un enlace al plan de hoy. La regla está en `ui/plan.js`; la app nativa la recibe como `hecho` en cada día de `datos.json` (formato 9).

---

### Hoy: de cuándo son los datos (spec 0052)

- **`PL.sync`:** la última fila de `garmin.cargas`, en hora local (`AAAA-MM-DDTHH:MM`) o nulo. `sincronizacionDatos()` de `ui/salud.js` da el texto y el aviso (no es de hoy, o faltan los datos del día); lo pinta `syncLinea()`.
- **Recuperación:** solo cuentan las señales con fecha de hoy (sueño, VFC, pulso en reposo y Body Battery al despertar). Sin ninguna, `recuperacionDatos()` devuelve `nivel` −1, estado `neutral` y «Sin datos de hoy». Con parte, `faltan` nombra las que no están. Cada dato lleva `fecha` y `fresca`; si no es de hoy se pinta su fecha.
- **Pasos y calorías:** `pasosDatos()` da `textoKcal` y `enCurso`, que solo dicen «hoy» si la fila es de hoy.
- **Qué hacer:** tarjeta de `hero()` con los pasos (`steps()`) de la sesión que enseña la tarjeta Hoy; `pasosSesion()` los pinta igual que en la ficha del día.
- En la app nativa, «hoy» es el día de la generación (`datos.json`, formato 10).

---

### Hoy: qué comer (spec 0053)

`comidaDeHoy()` de `ui/nutricion.js` (que usa `comidaDelDia()`) da el tipo de día de `nutDay()`, calorías, carbohidratos, proteína, grasa, el menú de ejemplo de ese tipo (`MENUS_NUT`: `hard`, `mid`, `easy`; cada uno con desayuno, media mañana —spec 0067—, comida y el resto), la línea de los días sin déficit y el aviso. La tarjeta «Qué comer hoy» de `hero()` es siempre la de hoy y enlaza a Nutrición con `irA()`. En la app nativa llega como `comidaHoy` (`datos.json`, formato 11) y solo sale el día de la generación.

**Coherencia de textos (spec 0070):** en Nutrición, el objetivo y el ritmo de peso del plan (`textos.objetivo.peso_plazo` y `peso_ritmo`) salen como «Plan: …» junto a la previsión que calcula `nutricionVista()` (fecha según Garmin y pérdida semanal). En la Agenda, el consejo del día siguiente no dice «Hoy toca» si hoy ya hay actividad (`agVerdict()` de `ui/agenda.js`).

---

### Nutrición: calendario de comidas (spec 0054)

`calendarioNutricion()` de `ui/nutricion.js` da los meses del plan de lunes a domingo, el detalle de cada día (`comidaDelDia()`, la misma de Hoy), la leyenda y el día elegido al abrir (hoy; si no está en el plan, el siguiente o el último). Lo pinta `pintarCalNu()`; el día y el mes elegidos están en `st.nd` y `st.nm`. Sustituye a las tarjetas «Hoy» y «Esta semana» de Nutrición. En la app nativa llega como `calendarioComidas` (`datos.json`, formato 12), sin textos que digan «hoy».

---

### Zapatillas, estado de entrenamiento y técnica (spec 0055)

- **Sincronización:** `guardar_material_y_estado()` de `garmin_sync.py`, solo con consultas de lectura. `material()` guarda las zapatillas en uso (nombre, km, actividades y límite de Garmin); `entrenamiento()` busca el estado y el equilibrio de carga de hoy y, si faltan, de los 7 días anteriores, con el reloj principal. No se guarda ningún identificador. Lo que falla o llega vacío no sustituye a lo guardado.
- **Dashboard:** `PL.material`, `PL.estado` y `PL.equilibrio`. `zapatillasDatos()`, `estadoDatos()` y `equilibrioDatos()` de `ui/forma.js` calculan y traducen; `garminCards()` pinta las tres tarjetas al principio de Forma, cada una con su fecha. Aviso de zapatillas desde el 80 % del límite y otro al 100 %.
- **Traducciones:** un código que no esté en las tablas sale como «Sin traducción (código)». Solo `PRODUCTIVE`, `BALANCED` y `OPTIMAL` se han visto en respuestas reales; el resto de las tablas son los nombres habituales de Garmin, sin verificar. La tendencia de forma llega como número sin documentar: no se interpreta ni se enseña (spec 0070).
- **Técnica de carrera:** `avgStrideLength` (cm), `avgGroundContactTime` (ms), `avgVerticalOscillation` (cm) y `avgVerticalRatio` (%) de cada actividad, en la ficha (`kpisActividad()`).
- En la app nativa llegan en `forma` (`datos.json`, formato 13).

---

### Peso: báscula y revisión de los lunes (spec 0060)

- **Datos:** el usuario dicta en el chat lo que marca la báscula; se apunta con `python datos_bd.py bascula AAAA-MM-DD peso=… grasa=… …` (coma o punto; los campos que no se dan se conservan) y se regenera. No hay nada programado.
- **Pestaña Peso (`ps`, `renderPs`):** «Última medición» (fecha, número de mediciones y próxima revisión), una tarjeta por valor con ▲/▼ y la diferencia con la medición anterior que tenga ese valor, en `var(--ok)` si mejora y `var(--bad)` si empeora (metabolismo basal, neutro); «Evolución del peso» (peso y músculo) y «Grasa y agua», cada línea con su escala, desde dos mediciones; «Historial de la báscula», de la más nueva a la más antigua.
- **Peso en el resto del dashboard:** el peso de la báscula se guarda también en `pesos` como pesaje a mano, así que Nutrición y Forma lo usan.
- **App nativa:** sus cuatro tarjetas están `pendiente` en `android/paridad.json` (backlog 0060/B2).

---

### Frases que miran el calendario y fecha de referencia del Resumen (spec 0056)

- **Huecos:** `steps(p, wk, fecha, M)` de `ui/plan.js` llama a `pasosBase()` y rellena `{manana}`, `{miercoles}`, `{jueves}` y `{sabado}` con la etiqueta de ese día en `dayPlan()` (`huecosDelCalendario()`). Una frase del plan que anuncie otro día debe usar un hueco, no escribir la sesión a mano.
- **Resumen (`coach.py`):** la semana de referencia es la de hoy; un domingo sin carrera ni tirada larga, la siguiente. Las prioridades solo incluyen el miércoles y la tirada si no han pasado. La próxima larga es la primera con fecha igual o posterior (`_fecha_larga()`: el día marcado como `l` en `dias` o el sábado). Objetivo de la media: `OBJETIVO_MEDIA` (2:10); meta de peso: `META_PESO` (69,5 kg), la misma de Nutrición.

---

### Km previstos de la semana (spec 0045)

En todas las pestañas y en la app nativa son el total semanal del plan (`semanas[].km`), con `kmPlanSemana()` de `ui/plan.js`; el Resumen (`coach.py`) ya usaba ese valor. Los km de cada sesión solo se muestran en su día. Fuera de las semanas del plan se suman los días.

---

## 4. Generación del dashboard (`datos_dashboard.py` y `build_dashboard.py`)

Desde la spec 0049, el cálculo está en `datos_dashboard.construir()` y la página en `build_dashboard.pagina()`. Hay dos formas de usarlas: `notas_local.py` las llama al abrir la página, para verla al día sin generar nada, y `build_dashboard.py` escribe el HTML estático, la APK y los datos de la app nativa. Los pasos de abajo son los de `construir()`.

El script sigue este orden:

1. **Actividades → `rows`.** Pide todo a la base elegida de una vez (`datos_bd.leer_todo()`); si no puede, se para sin tocar el dashboard anterior. Por cada actividad guarda:
   - Campos: `activityId`, `activityName`, `startTimeLocal`, `distance`, `duration`, `calories`, `averageHR`, `maxHR`, `elevationGain`, `averageSpeed`, `aerobicTrainingEffect`, `vO2MaxValue`, `activityTrainingLoad`, `locationName`.
   - `type` = `activityType.typeKey`.
   - `fs` = mejores parciales de 1 km, 1 milla y 5 km (segundos).
   - Ordenadas de la más reciente a la más antigua.
2. **Detalle → `DET`.** Por cada actividad con detalle:
   - `laps`: `[distancia, duración, FC media, FC máx, velocidad, desnivel, cadencia, potencia]`.
   - `zones`: `[zona, segundos, límite inferior]`.
   - `wx`: `[°C, humedad, viento]` (la temperatura llega en °F y se convierte).
   - `s`: series reducidas a como máximo 160 puntos (`t`, `hr`, `sp`, `el`, `cad`, `pw`).
   - `sets`: `[ejercicio, repeticiones, peso, duración]` (solo series activas).
3. **Plan.** Lo lee de la base elegida con `plan_bd.leer()` y valida su formato con `comprobar.plan()`; si hay errores se para aquí, antes de leer el resto de datos: `PL.races`, `PL.detail`, `PL.weeks`, `PL.dias` y `PL.textos` (ver §6).
4. **Peso → `PL.weight`.** `series` de Garmin + `manual.json` (manual gana), como objetos `{fecha, kg}`. `profile` = peso del perfil.
5. **Umbral de lactato → `PL.lt`.** Objetos `{fecha, velocidad (m/s), fc, potencia}`.
6. **Pasos → `PL.stats`.** Un objeto por día: `{fecha, pasos, objetivo, kcal, kcal_activas}` (ver §4.1).
7. **Recuperación → `PL.health`.** Un objeto por día con sueño, VFC, pulso, Body Battery y estrés (ver §4.1).
8. **Rendimiento.** `PL.vo2` = `{fecha, valor}`. `PL.pred` = `{fecha, t5k, t10k, media, maraton}` (segundos).
9. **Resumen.** `PL.coach = coach(rows, DET, PL, lthr=…)`. Si falla, se escribe `None` y el dashboard se genera igualmente con un aviso.
10. **Plantilla.** Reemplaza en `TEMPLATE`:
    - `__BUILT__` → fecha y hora de generación.
    - `__NACT__` → número de actividades.
    - `__DATA__` → `rows`.
    - `__DET__` → `DET`.
    - `__PLAN__` → `PL`.
    - `__VISTAS__` → `VISTAS`, los resultados calculados en Python (spec 0089).
11. **Móvil.** Inserta `styles/mobile.css` antes de `</style></head>` e inserta `components/mobile.js` al final.
12. **Escribe** `dashboard.html`, `apk/www/index.html`, `datos.json` de la app nativa y, con él, los datos del reloj en `connectiq/resources/jsonData/` (`datos_reloj()`, spec 0059; ver §2.9).
13. **Comprueba** el HTML con `comprobar.py dashboard` y, si pasa, en un navegador sin ventana con `comprobar.py navegador` (spec 0016, unos 4–5 s) y después las defensas de `api/sincronizar` con `comprobar.py servidor` (spec 0058, sin llamar a Garmin). Sale con su código: 0 si está bien, 1 si hay un error. Así `Actualizar dashboard.bat` se para y lo enseña.

**Convención de `js()`:** la serialización sustituye `</` por `<\/` para que el JSON no cierre la etiqueta `<script>` antes de tiempo.

### 4.1 Forma de los datos de `PL`

**Objetos con nombre** (spec 0007). Se leen por nombre: `h.bb_despertar`, `s.kcal`.

| Lista | Campos de cada fila |
|---|---|
| `PL.health` | `fecha` · `sueno_h` (horas) · `sueno_pts` (puntuación) · `profundo_h` · `rem_h` · `vfc` (noche, ms) · `vfc_7d` · `vfc_estado` (`BALANCED`, `UNBALANCED`, `LOW`, `POOR`) · `vfc_baja` / `vfc_alta` (tu rango) · `fc_reposo` · `bb_despertar` · `bb_max` · `bb_min` · `estres` (medio) |
| `PL.stats` | `fecha` · `pasos` · `objetivo` · `kcal` (totales) · `kcal_activas` |
| `PL.weeks` | `n` nº de semana · `lunes` · `fase` · `km` · `larga` tirada larga en km · `clave` sesión clave · `cuestas` cuestas/fuerza · `carrera` (spec 0014) · `calidad`, opcional: km de la sesión del miércoles (spec 0048) |
| `PL.races` | `fecha` · `nombre` · `distancia` (texto, p. ej. `"10,5K"`) · `provisional` (1/0) (spec 0014) |
| `PL.lt` | `fecha` · `velocidad` (m/s) · `fc` · `potencia` (W) (spec 0015) |
| `PL.vo2` | `fecha` · `valor` (spec 0015) |
| `PL.pred` | `fecha` · `t5k` · `t10k` · `media` · `maraton`, en segundos (spec 0015) |
| `PL.weight.series` | `fecha` · `kg` (spec 0015), de la tabla `pesos`. |
| `PL.bascula` | `fecha` · `peso` · `puntuacion` · `grasa` · `grasa_perder` · `agua` · `visceral` · `osea` · `musculo` · `proteina` · `basal` · `edad` (spec 0060), de la tabla `bascula`, de la más antigua a la más nueva; `null` si no se midió. No va a la app nativa ni al reloj. |

**Ya no quedan listas por posición** en `PL` (specs 0007, 0014 y 0015). Un dato nuevo se añade como objeto con nombre.

| Otros bloques | Contenido |
|---|---|
| `PL.coach` | `vol`, `date`, `verdict`, `msg`, `msg_partes`, `good`, `watch`, `info`, `actions`, `kpi`, `days_since_run` |

---

## 5. Motor del Resumen (`coach.py`)

`coach(rows, det, plan, today, lthr)` devuelve un diccionario. No pinta nada: el HTML lo renderiza `renderRs()`.

### 5.1 Qué calcula

| Bloque | Lógica |
|---|---|
| **Semana del plan** | `cur` = semana que contiene hoy; `plan4` = media de km de las próximas 4 semanas del plan; `next_long` = próxima semana con tirada larga. |
| **Volumen** | `km_week` (desde el lunes), `avg4` (28 días / 4), `km_prev` (media de hace 1–3 meses). Vigila si `avg4 < 70 %` o `< 90 %` del plan. |
| **Constancia** | Salidas a correr en 14 días: ≥5 bien, ≤3 aviso. |
| **Fuerza** | Sesiones de fuerza, HIIT, pilates, yoga o indoor cardio en 14 días: ≥2 bien, 0 aviso. |
| **Tirada larga** | Lo más largo en 21 días frente a la próxima larga del plan (aviso si faltan más de 3 km). |
| **Intensidad** | Tiempo en Z1–Z2 frente a total en 28 días. Aviso si `< 60 %`. |
| **Sueño** | Media de 14 días. Aviso si `< 6,5 h`. Info si faltan 3 o más noches de datos. |
| **VFC** | Estado del último día con dato. `BALANCED` = bien; cualquier otro = aviso. |
| **FC en reposo** | Media de 7 días frente a la de los 28 anteriores. Aviso si sube 3 ppm o más. |
| **VO2 máx** | Cambio en 8 semanas. |
| **Predicción de media** | Última predicción de Garmin. Compara con la de hace 90 días o anterior, igual que Forma (spec 0070). |
| **Última carrera** | Busca una carrera del plan en los últimos 10 días. Compara con la predicción de Garmin y comprueba si es el 10K más rápido. Si la FC media está por debajo del 85 % del umbral, avisa de un posible fallo del sensor. |
| **Peso** | Objetivo < 70 kg. Tendencia de 21 días. |
| **Prioridades** | Sesión clave, tirada larga, carrera y dos consejos derivados de los avisos de sueño, intensidad o volumen. |
| **Veredicto** | 0–1 avisos → «En buen camino». 2–3 → «Bien, con cosas que ajustar». 4 o más → «Toca reajustar». |

### 5.2 Salida

| Campo | Contenido |
|---|---|
| `verdict` | `[color, texto]` |
| `msg` | Párrafo de resumen en texto. |
| `msg_partes` | Las mismas frases de `msg`, por separado. El Resumen las pinta como lista: 3 a la vista y el resto en «Ver análisis completo» (spec 0030). |
| `good`, `watch`, `info` | Listas de `[icono, título, texto]`. |
| `actions` | Lista de `[icono, título, texto]` para la semana. |
| `kpi` | Seis tarjetas `[valor, etiqueta]`. |
| `vol` | 12 semanas: 8 reales + 4 del plan, `[lunes, km reales, km plan]`. |
| `days_since_run` | Días desde la última carrera. |

### 5.3 Umbrales que conviene conocer

- Volumen: `< 70 %` aviso · `< 90 %` info · si no, bien.
- Sueño: media `< 6,5 h` aviso.
- Intensidad: Z1–Z2 `< 60 %` aviso.
- Pulso en reposo: +3 ppm frente a la base aviso.
- Peso objetivo: `70 kg`.
- Predicción de media: 2 h (`HALF_GOAL_S`).

---

## 6. Plan de entrenamiento

Los **datos** del plan están en la base elegida en `.env` (Supabase, proyecto `garmin-claude`, o el PostgreSQL local; spec 0088), tabla `garmin.plan` (spec 0040; antes, en un fichero JSON del repositorio): una fila por día, semana, carrera, número de detalle y parte de textos (`seccion`, `clave`, `datos`). Se cambian con `plan_bd.py`, sin tocar código; un disparador guarda el valor anterior en `garmin.plan_historial`. La conexión sale de `SUPABASE_DB_URL` en `.env`; va cifrada y solo verifica el certificado del servidor si existe `certs/supabase-ca.crt`. La **semana tipo** es lógica y sigue en `dayPlan()`.

### 6.1 Estructura del plan

| Sección | Qué es | Dentro del programa |
|---|---|---|
| `carreras` | Carreras, como objetos (spec 0014). Ej.: `{"fecha": "2027-04-04", "nombre": "Media Maratón de Madrid", "distancia": "21,1K", "provisional": 0}`. | `PLAN["races"]` / `PL.races` |
| `semanas` | Un objeto por semana (spec 0014), desde el lunes 16/11/2026 hasta la semana de la media. Campos en §4.1. | `PLAN["weeks"]` / `PL.weeks` |
| `detalle` | Por número de semana, pasos `[paso, texto]` de la sesión de calidad (calentamiento, series, ritmos, enfriamiento, «Ojo», «Garmin»). Las claves se guardan como texto y se convierten a número al cargar, porque `coach.py` las busca por número. | `PLAN["detail"]` / `PL.detail` |
| `dias` | Sesión concreta de una fecha (`t`, `label`, `km`, `w`, `st`, `fv`), que sustituye a la de la semana tipo. `nota` es un comentario interno que no llega al calendario. | `PL.dias` |
| `textos` | Lo que dice cada sesión (spec 0013): `fuerza_casa` y `gimnasio` (`A`, `B`, `L`) como `[ejercicio, series]`; `carreras` (estrategia por nombre); `zara_km` (`[ritmo, acumulado, tramo]`); `sesiones` (17 bloques fijos de la ficha «Qué hacer», por nombre); `ritmos`, `ritmos_nota` y `claves` (tarjetas «Ritmos de referencia» y «Cuestas y bajadas» de la pestaña Plan, spec 0018); 17 plantillas más en `sesiones` y 6 `frases` con huecos `{km}`, `{rutina}`… que rellena `steps()` (spec 0019). | `PL.textos` → en el JS, `TX` y `TS` (= `TX.sesiones`) |

`plan_bd.leer()` monta el plan a partir de las filas y comprueba que están las cinco secciones. Después, `comprobar.plan()` valida el formato de cada entrada (spec 0010), igual que antes de cada escritura:

| Sección | Errores (paran la generación) |
|---|---|
| `carreras` | Objeto (una lista en el formato antiguo da error); `fecha` válida; `nombre` no vacío; `distancia` en texto; `provisional` 0/1. |
| `semanas` | Objeto con los 8 campos y su tipo (una lista en el formato antiguo da error, sin arrastrarlo a las semanas siguientes); números consecutivos desde 0 (comparados con la semana anterior, para que un hueco se informe una vez); lunes que cae en lunes y a 7 días del anterior. |
| `detalle` | Clave de una semana existente; pasos `[texto, texto]`. |
| `dias` | Fecha válida; `t` en las claves de `COL`; `label` no vacío; `km` número; `w` semana existente; `st` pasos `[texto, texto]`; `fv` en `VARIANTES_FV`; `nota` texto. |
| `textos` | Las trece partes presentes (`objetivo`, `bloques`, `semana_tipo` y `sin_deficit` con su formato, spec 0063; también `ritmos`, `ritmos_nota` y `claves`, spec 0018, y `frases`, spec 0019); cada `TF.nombre` del código existe en `frases`; los huecos `{x}` están en `HUECOS` (spec 0019); pasos `[texto, texto]`; rutinas `A`, `B` y `L`; `zara_km` de tres textos; **cada `TS.nombre` que usa el código existe en `sesiones`** (se leen de `build_dashboard.py` con una expresión regular, como `COL`). |

**Coherencia entre pestañas (spec 0063).** El objetivo de la media y la meta de peso (`textos.objetivo`), los bloques (`textos.bloques`), la semana tipo (`textos.semana_tipo`) y los periodos sin déficit (`textos.sin_deficit`) viven en el plan. `plan_bd.resolver()` rellena en todo el plan los huecos `{objetivo_media}`, `{ritmo_media}`, `{peso_meta}` y `{peso_limite}`; lo usan `datos_dashboard.py` y la comprobación. `nutDay()` quita el déficit a toda semana con una carrera de `carreras` y en esos periodos; `semanas[].fase` es la fase y los bloques se nombran como bloques; los meses del calendario (`MESES_PLAN`) y la previsión de peso salen de las semanas y la media; el Resumen titula la sesión clave con su día. `coherencia()` de `ui/plan.js` comprueba: carreras sin déficit, días que suman la semana, tirada larga, color de cada fase, bloques sin huecos y textos que nombran una carrera retirada u otro objetivo de media (kilómetros y días, desde la semana en curso). La pasan `comprobar.py coherencia` y cada generación (la enseña sin parar), y el dashboard del ordenador muestra un aviso desplegable. Además, `notas_local.py` avisa en la página si sus ficheros han cambiado desde que se abrió.

**Avisos** (no paran): campo desconocido en `dias`, `semanas` o `carreras`, y fecha fuera del rango de las semanas.

### 6.2 Semana tipo (`dayPlan()` en el front)

| Día | Sesión |
|---|---|
| Lunes | Funcional suave (spec 0048), tren superior o descanso según la semana |
| Martes | Rodaje fácil + rectas |
| Miércoles | Sesión de calidad del plan (la de `semana.clave` y su `detalle`), con los km de `semana.calidad` (spec 0048). Si va al club, su sesión se apunta en `dias`. |
| Jueves | Funcional de fuerza (A/B) o descanso |
| Viernes | De la semana 6 a la 18 sin carrera, rodaje corto (Pilates opcional); el resto, Pilates |
| Sábado | Tirada larga si la semana la tiene (si no, cycling/DIF o descanso); activación si el domingo hay carrera |
| Domingo | Carrera si hay una, descanso o libre |

Después de la semana tipo, `dayPlan()` aplica las **sesiones por fecha** de `dias` (en el plan) (sin su `nota`). Van después para que sustituyan a la semana tipo. Son las que más cambian; hay que revisarlas al cambiar de semana.

### 6.3 Tipos de día (`t`)

| `t` | Significado | Color | Icono |
|---|---|---|---|
| `q` | Calidad (series) | naranja | ⚡ |
| `e` | Rodaje | verde azulado | 🏃 |
| `l` | Tirada larga | índigo | 🛣️ |
| `r` | Carrera | rojo | 🏁 |
| `hx` | Funcional / clase | amarillo | 🔥 |
| `gym` | Fuerza en casa (A/B/L) | morado | 💪 |
| `px` | Pilates | rosa | 🧘 |
| `bk` | Cycling / DIF | verde | 🚴 |
| `x` | Libre (senderismo, bici, descanso) | azul cielo | 🥾 |
| `end` | Endurance (DIF) | rosa intenso | 🫀 |
| `str` | Fuerza | violeta | 🏋️ |
| `rest` | Descanso | gris | — |

### 6.4 Sesiones con detalle propio

`steps(p, wk)` decide qué «Qué hacer» muestra cada día:

1. Si el día tiene `st` (pasos a mano), usa esos.
2. Si es gimnasio, usa `textos.gimnasio[A|B|L]` (con versión «lite» en semanas de carrera).
3. Si es de calidad, usa `PLAN.detail[n]`. Los días sin detalle muestran la etiqueta.
4. Si es rodaje, añade ritmo, FC (Z2) y rectas según la semana.
5. Si es tirada larga, añade bloque final a ritmo de media o terreno, según el texto de `key`.
6. Si es carrera, usa `textos.carreras[nombre]`; la ficha de Zara añade la tabla `textos.zara_km`.
7. Los demás tipos (Pilates, cycling, libre, activación, regenerativo, clases DIF con `fv`, club pendiente, descanso) devuelven un bloque fijo de `textos.sesiones` (`TS.nombre`). Los que llevan datos (rodaje, tirada larga, gimnasio, funcional suave y completo, «Esta semana» de fuerza) usan plantillas: `TPL(TS.nombre, {km: …})` rellena los huecos y `FR(TF.nombre, {…})` las frases cortas (spec 0019). En `steps()` solo quedan las condiciones.

### 6.5 Constantes del front

| Constante | Uso |
|---|---|
| `T` | Nombre, icono y color de cada `typeKey` de Garmin. |
| `COL`, `ICO` | Color e icono de cada `t` del plan. |
| `TX`, `TS` | `PL.textos` y `PL.textos.sesiones`: los textos de las sesiones (antes `GYM`, `STR`, `ZARA` y `RACE` en el código; spec 0013). |
| `NUT` | Calorías y carbohidratos por tipo de día (`hard`, `mid`, `easy`). |
| `RACEWK` | Semanas con carrera (ajustan la nutrición). |

---

## 7. Front-end

### 7.1 Estado y arranque

- Objeto `st`: `range` (30/90/0), `type`, `tab`, `q`, `sort`, `met`, `pm` (mes del calendario), `pd` (día seleccionado), `dm` (modo de gráfica de pasos), `agn` (días mostrados en la Agenda).
- Datos: `D` (actividades), `X` (detalle), `PL` (plan y métricas) y `VISTAS` (resultados calculados por el backend, `components/vistas.js`). Se leen de `<script type="application/json">`; la web conectada los pide a la API.
- Al cargar: tema, `renderChips()` y `setTab()`.

### 7.2 Pestañas

| `data-t` | Título | Función de render | Qué muestra |
|---|---|---|---|
| `hoy` | Hoy | `renderHoy` | Última sincronización; tarjetas de hoy, «Qué hacer», «Qué comer hoy», próxima carrera, semana; valoración de recuperación; «Cómo estás» (sueño, VFC, pulso y Body Battery en una franja `.rsg`); pasos y calorías de hoy (spec 0030). |
| `rs` | Resumen | `renderRs` | Veredicto, frases del entrenador en lista (`msg_partes`), KPI, avisos y consejos de `coach.py`. |
| `ag` | Agenda | `renderAg` | Una tarjeta por día: plan, actividades, recuperación, valoración y resumen. |
| `rd` | Forma | `renderRd` | VO2, predicciones, umbral de lactato, pesos y, al final, «Recuperación y actividad diaria · 30 días» (`recHist()` con leyenda de sueño y `dailyHist()`; spec 0030). |
| `ls` | Actividad | `renderLs` | Lista filtrable por tipo y rango, de 20 en 20 con «Ver 20 más» (`st.lsn`, vuelve a 20 al buscar, ordenar o cambiar periodo, tipo o pestaña; spec 0029). Abre `openAct` (por `tocaAct`). **Comparar entrenamientos (spec 0081):** el botón `#cmpb` activa `st.cmp = {sel, aviso}`; en ese modo `tocaAct` marca (máximo dos, mismo tipo; las de otro deporte se atenúan y avisan) y `cmpBarra()` pinta la barra fija de abajo (`#cmpbar`) con los avisos de `avisoComparar()`; «Comparar» abre `openCmp()` en el panel `#dr` (tarjetas «Diferencias» y «Resumen», `pendiente` en `android/paridad.json`); `cmpResumen()` pinta el resumen después de las métricas, con «Reintentar» si falla; `cmpCopiar()` copia `textoParaClaude()` o lo enseña para copiarlo a mano; `closeAct()` vuelve al modo de selección vacío (`st.cmpAbierta`). Nada se guarda ni se envía. |
| `pl` | Plan | `renderPl` | Calendario (`renderCal`; los días cuyo título dice «club», según `esClub` de `ui/plan.js`, van en lila fuerte con la palabra CLUB, también en `CalendarioMes` de la app nativa: spec 0062, `datos.json` formato 14), semanas y cumplimiento (`compliance`). |
| `ar` | Artículos | `renderAr` | Lista y lectura de `textos.articulos` (spec 0065): cada artículo con `id`, `titulo`, `fecha`, `resumen` y `bloques` (`apartado`, `parrafo`, `lista`, `tabla` y `fechas`, que usa `buscar` y `desde`). Los pinta `bloqueArticulo()`, siempre escapados; las tablas, como fichas. La parte `articulos` es opcional, `comprobar.py plan` valida su forma y `coherencia` revisa sus textos. |
| `nu` | Nutrición | `renderNu` | «Mi agenda de comidas» (spec 0064; solo en el dashboard del ordenador). Calendario de comidas (`pintarCalNu`), calorías y carbohidratos por tipo de día (`nutDay`), menús y reglas. |
| `ps` | Peso | `renderPs` | Báscula (spec 0060): última medición con diferencias, próxima revisión de los lunes, gráficas e historial. |

`setTab()` oculta las demás, muestra la elegida y llama a su render.

### 7.3 Componentes reutilizables

- **`bars(el, data, opts)`**: gráfico de barras en SVG. Las barras tienen tooltip. `components/mobile.js` la sustituye por su propia versión al ancho real: **un cambio de `bars()` hay que hacerlo en las dos**. Opciones `paso` (lista de pasos posibles del eje, p. ej. `[1,2,3]`: el eje sube al múltiplo siguiente con ≤ 4 intervalos y las marcas quedan redondas) y `tfmt` (texto de las marcas); la gráfica de sueño las usa para marcar horas enteras (spec 0017). Sin `paso`, 4 marcas en 0, ⅓, ⅔ y el máximo.
- **`line(el, xs, series, opts)`**: gráfico de líneas en SVG, con cursor y tooltip. Cada serie tiene su escala.
- **`openAct(id)`**: cajón lateral con el detalle de una actividad (vueltas, zonas, series, clima).
- **`openCmp()`**: el mismo cajón con la comparación de dos actividades (spec 0081).
- **`openSession(fecha)`**: cajón lateral con el plan del día.
- **`tipOn(e, html)`**: tooltip flotante.

### 7.4 Qué hace el front (spec 0089)

No calcula plan, kilómetros, forma, recuperación, nutrición, peso ni comparaciones con la API: los pinta desde `VISTAS`. Las funciones de `ui/*.js` que se nombran en este documento tienen su equivalente en `backend/app/domain/calculations/`, que es el que alimenta la página.

| Función | Qué hace |
|---|---|
| `ponerVistas(v)`, `DIAS` | Guarda las vistas y los días del plan por fecha. |
| `periodoAct()`, `comboAct()` | Elige el periodo, tipo y orden ya calculados de Actividad. |
| `comidaDe(fecha, hoy)`, `vistasDeHoy()` | Qué comida enseñar y si las vistas son de hoy. |
| `diaLargo`, `diaCorto`, `buscarActividades` | Fechas escritas y búsqueda por texto. |
| `fH`, `fT`, `fP`, `fD` | Formatos: horas, duración, ritmo y fecha. |
| `fN(v, d)` | Número con `d` decimales fijos y **coma** (`3,7`, `10,11`), sin separador de miles. Para todo decimal que se muestre (spec 0009). |
| `fR(v)` | Valor ya redondeado (VO2, peso, diferencias): solo cambia el punto por coma, sin fijar decimales, para que `4` siga siendo `4` y no `4,0`. |
| `wkOf(s)` | Lunes de la semana de una fecha. |

### 7.5 Lógica de la Agenda (`agVerdict`)

**Etiqueta:**

| Caso | Etiqueta |
|---|---|
| Fecha futura | Próximo |
| Hoy sin actividades | Pendiente |
| Sesión de calidad, rodaje, tirada o carrera hecha, con km dentro del 85–120 % | Cumplido |
| Más corto / más largo que el plan | Más corto (X de Y km) / Más largo |
| Sesión de calidad cambiada por otra actividad | Cambiado por … |
| Sesión no hecha | No hecho |
| Día de descanso con actividad | Extra en día de descanso |
| Actividad libre hecha | Actividad libre hecha |
| Día sin plan con actividad | Hecho |
| Cumplido pero con intensidad alta | Hecho, más intenso |

**Texto (`txt`):**
1. Qué se hizo, con distancia, tiempo y FC.
2. Límites de FC leídos del plan: se buscan textos como «< 130» o «por debajo de ~150» en la etiqueta y en `st`. Si la FC media supera el límite en más de 3 ppm, avisa. En días suaves avisa si el TE ≥ 3,5.
3. Recuperación: sueño, VFC y Body Battery. «Recuperación justa» o «bien recuperado».
4. Consejo para el día siguiente (solo ayer y hoy). Según la carga del día, sugiere llegar fresco, mantener la clase moderada o descansar.

Las fechas se calculan con `new Date(...)` en la zona horaria del navegador.

### 7.6 Diseño (spec 0008)

**Colores de estado.** Cuatro variables CSS con versión clara y oscura, definidas en `:root` y en los dos bloques del tema oscuro (`prefers-color-scheme` y `[data-theme="dark"]`):

| Variable | Claro | Oscuro | Significa |
|---|---|---|---|
| `--ok` | `#16a34a` | `#22c55e` | Cumplido, bien recuperado, mejora |
| `--warn` | `#d97706` | `#eab308` | Más intenso, más corto, atención |
| `--bad` | `#dc2626` | `#ef4444` | No hecho, rebaja, empeora |
| `--neutral` | `#94a3b8` | `#94a3b8` | Descanso, próximo, sin datos |

Todo color de **estado** usa estas variables (`var(--ok)`…). Para un fondo suave se usa `color-mix(in srgb, var(--ok) 12%, transparent)`, porque el sufijo de opacidad (`#16a34a1f`) no funciona con variables. Los colores de **tipo** (`T`, `COL`, tipos de día de nutrición, fases) y los de las **series de gráficas** (FC, zonas, peso) son fijos y no cambian con el tema.

**Portada de Hoy.** `hero(ver)` recibe la valoración de recuperación (`recovery()` devuelve `{ver, rest}`) y la coloca con zonas de rejilla:
- Escritorio: `"hoy car sem" / "rec rec rec"`.
- Móvil (≤ 860 px): `"hoy hoy" / "rec rec" / "car sem"`. La valoración se ve sin desplazar la página, y carrera y semana van compactas en una fila.

**Agenda.** Hoy es la primera tarjeta. Los dos días siguientes van debajo, en la franja «Próximos días» (`.agf`, una línea por día que abre su sesión). La recuperación de cada día es una sola línea de texto (`.agr`, separada con «·» por CSS). En móvil, `styles/mobile.css` reduce el relleno y la letra de las tarjetas. Cada semana va en un `<details class="agwk">` con la cabecera `.agw` (fechas y km) como `<summary>`: la actual y la anterior abiertas, las más antiguas plegadas (spec 0029).

**Decimales (spec 0009).** Todo decimal que se ve lleva coma: en el JavaScript con `fN`/`fR` (§7.4) y en `coach.py` con `_n(x, d)`. La única excepción son las **coordenadas SVG** de `line()` (atributos `d`, `cx`, `cy`), que siguen con `toFixed` porque con coma el dibujo se rompe. Los datos (`PL`, el plan) siguen con punto.

**Pestañas.** Al cambiar de pestaña, la página vuelve arriba de golpe (`behavior:'instant'`), porque el desplazamiento suave no siempre termina mientras se repinta la pestaña.

---

## 8. Móvil (`frontend/src/components/mobile.js` y `frontend/src/styles/mobile.css`)

- **Navbar superior (specs 0026, 0027 y 0028):** único menú del dashboard. `header.topbar` está fijo arriba (`position: sticky; top: 0`) en todos los anchos, con sombra al bajar (clase `sc`). Enlaces de `#tabs` solo con texto: Hoy, Resumen, Agenda, Forma (`rd`), Actividad (`ls`), Plan y Nutrición, con `aria-current="page"` en la activa (lo pone `setTab()`). Desde 1100 px (spec 0065), marca, enlaces y tema en una línea, con la activa subrayada (la línea secundaria de la marca se oculta por debajo de 1200 px). Por debajo de 1100 px los enlaces se ocultan y aparece el botón ☰ (`#navtg`): `navMenu(abrir)` pone la clase `open` en la cabecera y `aria-expanded`, y el menú se despliega en vertical; se cierra al elegir sección, con clic fuera, con Escape o con ☰ (que pasa a ✕). Sin iconos ni barra inferior. `#rng` y `#chips` van en la fila `.sub` bajo la barra, solo en Actividad. El CSS está en `build_dashboard.py` (bloque «navbar superior fijo»).
- **Barra inferior:** retirada en la spec 0027; el único menú es el navbar superior.
- **Botón de tema (spec 0030):** iconos SVG de medio círculo (automático), sol (claro) y luna (oscuro); guarda la elección en `localStorage`. El gris secundario `--mut` es `#4b5563` en claro y `#a8b3c2` en oscuro (contraste ≥ 4,5:1 sobre las tarjetas).
- **Tablas:** `wrapTables()` las envuelve para que se desplacen en horizontal.
- **Gráficos:** `chartW()` y `bars`/`line` usan el ancho real del contenedor. Sustituyen a las del dashboard, así que admiten las mismas opciones (`paso` y `tfmt` en `bars`, spec 0017).
- **Calendario:** `fixCalendar()`.
- **Cajón:** `drawerOpen()` y `endTouch()` gestionan el gesto de cerrar.
- **Tema:** `syncThemeColor()` actualiza el color de la barra del navegador.
- **Densidad (spec 0008):** `mobile.css` compacta las tarjetas de carrera y semana de la portada y las tarjetas de la Agenda. Va después del CSS del dashboard y usa `!important` en el relleno, así que los ajustes de tamaño para móvil se hacen aquí, no en `build_dashboard.py`.

---

## 9. Lanzadores y tareas

### 9.1 Tarea programada

No hay ninguna. La tarea `GarminDailySync` (07:00) se eliminó: todo el proceso es manual. `run_sync.bat` se conserva por si algún día se quiere programar de nuevo en el Programador de tareas de Windows.

### 9.2 `run_sync.bat`

1. `garmin_sync.py` → `sync_output.log`.
2. `garmin_details.py` → `sync_output.log`.
3. `build_dashboard.py` → `sync_output.log` (escribe también `apk/www/index.html`).
4. `apk/compilar.ps1` → `sync_output.log` (spec 0032). Si falla o faltan herramientas, queda anotado; la web ya está generada.
5. `android/compilar.ps1` → `sync_output.log` (spec 0033), con el mismo criterio.

Los scripts escriben su propio registro en `sync.log` con `logging`. La salida de consola va a otro fichero para evitar el `PermissionError` que bloqueaba `sync.log`.

### 9.3 `Actualizar dashboard.bat`

Igual que `run_sync.bat`, pero con mensajes en pantalla ([1/5] a [5/5]), aviso claro si faltan las herramientas de Android (los pasos 4 y 5 nunca paran el lanzador), pausa si hay error y apertura del dashboard al final. Los `.bat` se guardan con saltos de línea CRLF.

### 9.4 `dashboard_al_dia.py` (spec 0073)

Los pasos del skill `dashboard-al-dia` en un comando: `.\.venv\Scripts\python.exe dashboard_al_dia.py`. Trabaja en la carpeta del propio script y ejecuta los demás con el mismo Python (`ejecutar()`), enseñando la salida en directo. No escribe log propio.

1. `paso_codigo()`: `git status -sb` y `git pull --ff-only`. Si no avanza, enseña el error y los ficheros cambiados y sigue con el código que hay; nunca `stash`, `reset` ni `checkout`. Devuelve los ficheros que ha traído (`git diff --name-only`).
2. `paso_garmin()`: `garmin_sync.py` y, si va bien, `garmin_details.py`, **sin argumentos** (nunca `--borrar-eliminadas`). Si faltan o caducan los tokens, dice que se ejecute `garmin_login.py`. Avisa si hay actividades que ya no están en Garmin y enseña las líneas `ERROR` del final de `sync.log`. Si falla, sigue con lo guardado.
3. `paso_generar()`: `build_dashboard.py`. Exige salida 0, `COMPROBACIONES` (`dashboard.html generado`, `dashboard: OK`, `navegador: OK`), ninguna línea `nombre: …` que no sea OK, ningún `ERROR` y ningún aviso del entrenador. Si no, para con 1 y no abre nada.
4. `paso_abrir()`: si nada escucha en `127.0.0.1:5182` lanza `Abrir dashboard.bat`; si escucha y el pull trajo `CODIGO_DASHBOARD` (`notas_local.py`, `datos_dashboard.py`, `build_dashboard.py`, `coach.py`, `ui/`), cierra `notas_local.py` (`cerrar_notas_local()`) y lo vuelve a abrir. Espera a que responda 200.

Opciones: `--solo-regenerar` (sin el paso 2), `--sin-pull` (sin el 1) y `--no-abrir` (sin el 4). Termina con un resumen (código, recuentos de la sincronización, comprobaciones, avisos y fallos) y sale con 0 si todo está en OK y con 1 si algo ha fallado. No compila la APK ni las apps: eso sigue en `Actualizar dashboard.bat`.

---

## 10. Puntos frágiles y deuda técnica

- **Dos implementaciones mientras dura la migración (spec 0089):** la página pinta los cálculos de `backend/app/domain/calculations/`, pero `ui/*.js` sigue alimentando por defecto la app nativa y `comprobar.py coherencia`. Un cambio de cálculo hay que hacerlo en los dos sitios; las pruebas de equivalencia de `backend/tests/` lo detectan con datos inventados.

1. **Índices posicionales:** resuelto. Todos los bloques de `PL` son objetos con nombre (specs 0007, 0014 y 0015). El riesgo que queda es desestructurar un objeto como si fuera una lista (en Python, `a, b = fila` coge los nombres sin dar error); ver la regla `plan.md`.
2. **Parte del plan sigue en el código.** Los datos están en la base (Supabase o local), pero la semana tipo (`dayPlan()`) y las condiciones de qué texto toca cada día siguen en `steps()`. Todos los textos, también los que llevan datos, están en `textos` (en el plan) (specs 0013, 0018 y 0019). El plan se valida en formato (spec 0010), pero no en contenido: un ritmo o un nombre de sesión equivocados no se detectan.
3. **Duplicación:** `textos` (en el plan) y `steps()` tienen los textos de sesión; `coach.py` tiene textos parecidos. Un cambio de plan puede dejar uno desactualizado.
4. **Fechas con zona horaria:** la Agenda y `dayPlan()` usan `new Date("YYYY-MM-DD")` en el navegador.
5. **`fH` declarada dos veces** en el mismo `<script>` (corregido en la Agenda; si se vuelve a añadir, el dashboard deja de funcionar).
6. **APK y app nativa (specs 0032 y 0033):** la app nativa repite en Kotlin las pantallas Hoy, Agenda y Plan; un cambio de diseño del dashboard no le llega solo. La lógica del plan sí es común (`ui/plan.js`).
   **APK (spec 0032):** vive en `apk/`. Su `www` se escribe en cada generación y `comprobar.py apk` falla si no es el dashboard actual o si sus datos entran en git. La APK es una instantánea: hay que reinstalarla (el lanzador lo hace si el móvil está conectado por USB) para ver datos nuevos. La primera compilación descarga Gradle; sin red puede fallar, y el lanzador sigue. La carpeta antigua `C:\Develop\garmin-apk` ya no se usa (0032/B1).
7. **Scripts de escritura en Garmin.** Los de `scripts/entrenamientos/` tienen fechas y ritmos fijos; la protección `--ejecutar` evita lanzarlos por error, pero ejecutados con esa opción duplicarían entrenamientos o borrarían por ID. `scripts/material/assign_novablast.py` tiene la misma protección (spec 0021); ejecutado no duplica la zapatilla ni las asignaciones.
8. **`stats`, `sleep` y `hrv` deben tener las mismas fechas;** si falta un día en una carpeta, ese día se pierde en el índice de recuperación.
9. **Los logs de `sync.log` y `sync_output.log`** no rotan. Crecen sin límite.
10. **Tests limitados.** `comprobar.py` detecta HTML roto, specs mal cerradas y, desde la spec 0016, fallos al ejecutar la página (excepciones, pestañas vacías, `undefined`/`NaN`, scroll horizontal en móvil). Desde la spec 0020 revisa también el tema oscuro y que cada gráfica se dibuje, que cada `.py`/`.bat` esté en su regla y que los scripts de entrenamientos envíen lo mismo (con un Garmin falso). No comprueba el aspecto visual ni cada día del calendario: eso sigue siendo a mano en el navegador.

---

## 11. Cómo reproducir un ciclo completo

```powershell
# 1. Primera vez: tokens de Garmin (pide email, contraseña y MFA)
.\.venv\Scripts\python.exe garmin_login.py

# 2. Descargar datos e información de actividades
.\.venv\Scripts\python.exe garmin_sync.py
.\.venv\Scripts\python.exe garmin_details.py

# 3. Generar dashboard
.\.venv\Scripts\python.exe build_dashboard.py

# 4. Ver en local (sin caché)
.\.venv\Scripts\python.exe serve.py 5180 .
```

O, en la práctica, doble clic en **Actualizar dashboard.bat** (con las apps) o `.\.venv\Scripts\python.exe dashboard_al_dia.py` (sin las apps, spec 0073).

---

## 12. Mantenimiento de este documento

- Cada cambio de código, plan o regla del entrenador se refleja aquí en la misma sesión.
- Si se añade una pestaña, un campo a `PL` o una tarea programada, actualizar las secciones 2, 4, 6 o 7 según corresponda.
- Si se añade un fichero al proyecto, añadirlo al inventario de §2.
- Si el cambio afecta a la arquitectura, cambiar sus fuentes en `docs/fuente/` y ejecutar `python docs/generar.py` (spec 0024). Al cerrar una spec: sus criterios con veredicto en `docs/criterios.md`, su resumen en `docs/fuente/historial.json` y regenerar.
- Si es un `.py` o un `.bat` en la raíz, añadirlo también a `paths:` de su regla (`python.md` o `lanzadores.md`). Las reglas listan los ficheros por nombre para no aplicarse a `.venv` (spec 0011); un fichero nuevo sin añadir se quedaría sin su regla.
- Revisar las fechas de `dias` (en el plan) cada semana.
- Si se añade un script a `scripts/entrenamientos/`, añadirlo a su README y a la tabla de §2.2. Debe usar `garmin_comun.py`; si cambia una pieza común (ruta de los tokens, formato del ritmo), se cambia solo en ese módulo.
