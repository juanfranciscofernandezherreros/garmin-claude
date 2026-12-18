# Registro de cambios

Cada cambio se anota aquí con su spec (si la tiene), los ficheros que toca y la verificación hecha. Las entradas más recientes van primero.

Formato de cada entrada:

```
## AAAA-MM-DD — Título (spec NNNN o «sin spec»)
- **Qué:** …
- **Por qué:** …
- **Ficheros:** …
- **Verificación:** …
- **Commit:** …
```

## 2026-12-18 — Lanzadores en Python y textos de la nube (spec 0108)
- **Qué:** los tres `.bat` pasan a Python en la raíz: `abrir_dashboard.py`, `actualizar_dashboard.py` y
  `sincronizar.py`, con lo común en `lanzador.py` (se relanzan con el Python de `.venv`). En la nube, los avisos de
  servidor sin respuesta y de versión nueva tienen su propio texto y ya no nombran `.bat` ni la ventana del programa.
- **Por qué:** petición del propietario: el panel de producción decía «Vuelve a abrirlo con «Abrir dashboard.bat»».
- **Ficheros:** `lanzador.py`, `abrir_dashboard.py`, `actualizar_dashboard.py`, `sincronizar.py` (y fuera los `.bat`),
  `frontend/src/api/errors.ts`, `client.ts`, `components/common/States.tsx`, `components/layout/AppLayout.tsx`,
  `backend/app/cli/servidor_local.py`, `.claude/rules/lanzadores.md`, `comprobar.py`, pruebas y documentación.
- **Verificación:** `frontend/tests/test_lanzadores.py` (7, también en Linux) y Vitest de los mensajes con https y http.
- **Commit:** `fix(0108)`.

## 2026-12-18 — Botón «Cerrar sesión» (spec 0106, tras el cierre)
- **Qué:** «Salir» pasa a «Cerrar sesión» con icono en la cabecera (solo icono en pantallas estrechas), y se añade en
  el lateral de escritorio y en el menú «Más» del móvil. Solo en la nube.
- **Por qué:** petición del propietario: no se encontraba cómo cerrar la sesión.
- **Ficheros:** `frontend/src/components/layout/AppLayout.tsx`.
- **Verificación:** navegador a 375 px y en escritorio; Vitest 129 y Playwright 65 en OK; despliegue de producción en
  verde.
- **Commit:** `feat(0106)`, PR #111.

## 2026-12-18 — Despliegue de producción: suma de la migración inicial (spec 0106)
- **Qué:** `migrations/20261215170000_garmin.sql` se guarda con CRLF, byte a byte como se aplicó en producción, y
  `.gitattributes` fija los finales de línea de las migraciones (esa, sin tocar; las demás, LF también en Windows).
- **Por qué:** el despliegue de producción del merge de 0106 falló antes de migrar: producción aplicó ese fichero el
  15/12 desde Windows (CRLF) y GitHub lo envía con LF, así que Amplify lo daba por cambiado. El contenido es el mismo.
- **Ficheros:** `migrations/20261215170000_garmin.sql`, `.gitattributes`.
- **Verificación:** la suma SHA-256 del fichero coincide con la que guarda `amplify.migrations` en producción; pruebas
  de migración en OK. El entorno `preview` aplicó la versión LF y tendrá que recrearse.
- **Commit:** `fix(0106)` en `fix/0106-checksum-migracion`.

## 2026-12-18 — Registro abierto por defecto (spec 0106, en curso)
- **Qué:** `disableSignUp: false` en `amplify.jsonc` y migración `20261218080000_altas_abiertas.sql`, que abre las altas
  de `garmin.admision_cuenta` (con su tope de cuentas) en todos los entornos de Amplify. El panel para cuentas nuevas
  sigue cerrado (`operaciones_publicas` y función pública).
- **Por qué:** decisión del propietario.
- **Ficheros:** `amplify.jsonc`, `migrations/`, `app/_lib/configuracion.test.mjs`, `infra/README.md`, prueba de
  Amplify sin roles y spec 0106.
- **Verificación:** 35 pruebas de Node y 8 de la base de Amplify simulada, en OK.
- **Commit:** `feat(0106)` en `feature/0106-amplify-multiusuario`.

## 2026-12-17 — Despliegue de Amplify sin roles propios, RLS forzada y vistas sin plan (spec 0106, en curso)
- **Qué:** la migración multiusuario ya no exige crear roles: en Amplify se saltan los permisos y políticas de
  `garmin_runtime`/`garmin_puente` y las conexiones no hacen `SET ROLE`. Una migración nueva fuerza RLS al dueño en las
  tablas de datos, con la cuenta de la transacción. Sin plan o sin actividades, Actividad, Peso y Seguimiento funcionan
  con vistas parciales (pendiente P6).
- **Por qué:** el despliegue `preview` fallaba en `CREATE ROLE` porque `amplify_admin` no puede crear roles ni cambiar
  de rol; sin roles, la base dejaba de separar los datos por usuario.
- **Ficheros:** `migrations/`, `backend/db/schema.sql` y `0106_multiusuario.sql`, `connection.py`, `cuotas.py`,
  `identidades.py`, `app/_lib/base.mjs`, `vistas_service.py`, `proyeccion_vistas.py`, `dashboard_cache.py`,
  `schemas/`, `docs/openapi-v1.json`, `frontend/src/` (Actividad, Peso, Seguimiento, fichas) y pruebas.
- **Verificación:** migraciones aplicadas con un dueño sin CREATEROLE; aislamiento con RLS forzada y conexión del
  backend sin `SET ROLE` (6 pruebas nuevas); vistas parciales de extremo a extremo; 35 pruebas de Node, 129 de Vitest y
  64 E2E (escritorio y 375 px); batería del backend sin fallos nuevos. Despliegue `preview` de Amplify en verde.
- **Commit:** `fix(0106)` y `feat(0106)` en `feature/0106-amplify-multiusuario`.

## 2026-12-17 — Acceso multiusuario implementado, sin abrir (spec 0106, en curso)
- **Qué:** registro y sesión verificada en el BFF, identidad derivada en servidor y contrato privado v2 con la Lambda, migración aditiva con RLS (`garmin_runtime`) y vínculo del propietario, lista positiva de operaciones, panel vacío y borrador del plan para cuentas nuevas, cachés por cuenta, integraciones solo del propietario, cuotas atómicas con fallo cerrado y función pública de 15 s (apagada), perfil, permiso de salud, exportación y eliminación de la cuenta propia.
- **Por qué:** spec 0106 (plan aprobado el 2026-12-17). El registro, las operaciones públicas y la función pública siguen cerrados; nada se ha migrado ni desplegado.
- **Ficheros:** `app/` (BFF, MCP, entrada), `backend/app/` (identidad, repositorios, servicios, API, Lambda), `backend/db/` y `migrations/`, `frontend/src/` (panel vacío, borrador, cuenta, sesión), `infra/`, pruebas y `specs/0106-amplify-multiusuario/`.
- **Verificación:** 72 pruebas de integración 0106 sobre PostgreSQL desechable sin omitidas, 35 de Node, 128 de Vitest (1 fallo previo), 62 E2E del panel y 7 de la entrada; la batería del backend sin fallos nuevos respecto a la rama. Pendientes: Windows, CI remota, prueba en Amplify (T057), coste real (T058), textos de privacidad y auditoría por un tercero.
- **Commit:** `feat(0106)` en `feature/0106-amplify-multiusuario`.

## 2026-12-16 — Pista del 16/12 con la recuperación del club (sin spec)
- **Qué:** la recuperación entre series pasa de 2:30 a 2:00, la del club, en el plan y en Garmin (se sustituye la sesión del mismo día).
- **Por qué:** lo pide el usuario; los 2:30 eran una propuesta por la fatiga que no había pedido.
- **Ficheros:** `scripts/entrenamientos/create_pista_16_12_suave.py` y su huella.
- **Verificación:** `comprobar.py entrenamientos` y `coherencia` en OK.
- **Commit:** `fix: recuperación de 2:00 en la pista del 16/12`.

## 2026-12-16 — Pista del 16/12 conservadora en Garmin y en el plan (sin spec)
- **Qué:** 6×1000 progresivos de 5:55 a 5:35–5:40 /km con 2:30 de recuperación, con los tiempos por vuelta de pista. En `dias` del plan y en Garmin con `create_pista_16_12_suave.py`, que sustituye la sesión del club sin ritmos manteniendo su nombre.
- **Por qué:** lo pide el usuario, que llega con fatiga de varias carreras.
- **Ficheros:** `scripts/entrenamientos/create_pista_16_12_suave.py`, su huella en `huellas.json` y el README de la carpeta.
- **Verificación:** `comprobar.py entrenamientos` (arnés sin red) y `comprobar.py coherencia` en OK.
- **Commit:** `feat: pista del 16/12 conservadora`.

## 2026-12-16 — Conector MCP de producción para Claude y Codex (spec 0104)
- **Qué:** `https://garmin-claude.amplify.app/mcp`, servidor MCP (Streamable HTTP, sin estado) con 11 herramientas de solo lectura que piden a la Lambda privada rutas GET de `/api/v1/`. Token personal `GARMIN_MCP_TOKEN` (secreto de Amplify), sin peticiones de navegador. La invocación de la Lambda pasa a `app/_lib/panel.mjs`, común con el puente.
- **Por qué:** consultar los datos de producción desde Claude Code y Codex sin abrir el panel (decisiones M1–M3; constitución 10.0.0).
- **Ficheros:** `app/mcp/route.js`, `app/_lib/mcp.mjs`, `app/_lib/mcp.test.mjs`, `app/_lib/panel.mjs`, `app/api/v1/[...path]/route.js`, constitución, `privacidad.md`, `CLAUDE.md`, `infra/README.md`, `ARQUITECTURA.md` y spec 0104.
- **Verificación:** `node --test app/_lib/` (9 OK); la ruta, en local con la Lambda simulada (401, 403, 413, 405 y respuestas correctas); en producción, sin token o con uno incorrecto, 401; con el token, `tools/list` (11) y `estado`, `vistas` y `plan` con datos; conectado en Claude Code y Codex. Sin batería completa (a petición del propietario).
- **Commit:** `feat(0104)`.

## 2026-12-14 — «Conservar ambas» guarda en el plan (spec 0100)
- **Qué:** «Conservar ambas» crea en el plan la sesión de Garmin que no está (también en un posible duplicado); deja de ofrecerse en las que solo están en el plan. Una sesión borrada se puede volver a crear.
- **Por qué:** antes solo guardaba la decisión y no se veía nada; y lo borrado respondía «Ya está aplicada».
- **Ficheros:** `comparacion_plan.py`, `sincronizacion_plan.py`, sus pruebas y spec 0100.
- **Verificación:** pruebas del plan y suite del backend. Sin escrituras en Garmin.
- **Commit:** `fix(0100)`.

## 2026-12-14 — Borrar es borrar (spec 0100, FR-008)
- **Qué:** «Borrar del plan» elimina la sesión de la base en lugar de marcarla como cancelada; ya no se cambia el nombre del entrenamiento en Garmin. Migración que borra las ya marcadas.
- **Por qué:** lo pide el propietario: borrar no es ocultar ni marcar.
- **Ficheros:** `plan_garmin.py`, `sincronizacion_plan.py`, `comparacion_plan.py`, `ComparacionPlanGarmin.tsx`, `EstadoSincronizacion.tsx`, `0100_plan_garmin_borrar_canceladas.sql`, pruebas y spec 0100.
- **Verificación:** 33 pruebas del plan, suite del backend, compilación y 119 pruebas del frontend. Sin probar en el navegador ni contra Garmin; migración sin aplicar a la base real.
- **Commit:** `fix(0100)`.

## 2026-12-14 — PLAN pinta en negrita lo marcado en el objetivo (sin spec)
- **Qué:** «Para qué es este plan» muestra en negrita los trozos marcados con `<b>` en el objetivo, en vez de enseñar las etiquetas. El resto de HTML se sigue pintando como texto.
- **Por qué:** las etiquetas salían escritas en la pestaña.
- **Ficheros:** `frontend/src/features/plan/PlanPage.tsx` y `frontend/tests/integration/features/paginas.test.tsx`.
- **Verificación:** pruebas, tipos y lint de la web, y la pestaña en el navegador.

## 2026-12-14 — La prueba de PLAN ya no depende del día (spec 0100, en curso)
- **Qué:** la prueba que abre la sesión de hoy desde el calendario fija el reloj en el día de sus datos inventados.
- **Por qué:** fallaba en la CI de GitHub en cuanto el día real no era el de los datos.
- **Ficheros:** `frontend/tests/integration/features/paginas.test.tsx`.
- **Verificación:** Vitest 118 de 118 y tipos en OK.

## 2026-12-14 — IMC en la báscula (spec 0101, en curso)
- **Qué:** la medición de la báscula admite el IMC (opcional, de 10 a 80) y la pestaña Peso lo enseña con su diferencia y en el historial.
- **Por qué:** lo pide el propietario.
- **Ficheros:** `backend/db/schema.sql` y `migrations/0101_imc_bascula.sql`, `backend/app/`, `backend/tests/`, `frontend/tests/` y `schema.d.ts`, `docs/openapi-v1.json` y `.claude/rules/peso.md`.
- **Verificación:** ver `specs/0101-imc-bascula/tasks.md`.
- **Antes de usarlo:** copia verificada de la base, aplicar `0101_imc_bascula.sql` y **después** actualizar el programa; sin la columna el dashboard no carga.
- **Commit:** rama `feature/0101-imc-bascula-plan`.

## 2026-12-13 — Descargar y sincronizar el plan con Garmin (spec 0100, en curso)
- **Qué:** la pestaña PLAN descarga el calendario de Garmin (solo lectura), lo compara con el plan y aplica, previa confirmación, crear, actualizar o cancelar. Migración `0100_plan_garmin.sql`.
- **Por qué:** lo pide el propietario.
- **Ficheros:** `backend/`, `frontend/`, `docs/openapi-v1.json`, `ARQUITECTURA.md`, `README.md` y `backend/db/README.md`.
- **Verificación:** **parcial**; el propietario mandó parar las pruebas. En OK: tipos, lint, formato de los ficheros tocados, 118 pruebas de Vitest y compilación; `openapi-v1.json` y `schema.d.ts` regenerados. Las 490 del backend dieron 15 fallos: se corrigieron los de contrato y de datos de prueba, y `test_web` pasa tras compilar. Playwright: 58 de 58, tras añadir las rutas nuevas al servidor de pruebas. Sin `comprobar.py specs/ci/coherencia` (`ci` se interrumpió) ni revisión en navegador.

## 2026-12-13 — La ingeniería inversa atrasada ya no bloquea (spec 0099)
- **Qué:** `comprobar.py docs` sigue informando, pero en `ci` es opcional y en `specs` no cambia el resultado.
- **Por qué:** lo pide el propietario para pasar cambios sin regenerarla.
- **Ficheros:** `comprobar.py` y `.claude/rules/sdd.md`.
- **Verificación:** `comprobar.py ci` y `specs`.

## 2026-12-13 — Verificación de varias sesiones por día (spec 0099, en curso)
- **Qué:** corregidos un error de tipos de la web, el formato y un fallo del cumplimiento semanal con actividades sin identificador; pruebas nuevas de migración, duplicados y PLAN.
- **Por qué:** la implementación estaba sin probar.
- **Ficheros:** `backend/`, `frontend/` y `specs/0099-plan-multisesion/`.
- **Verificación:** `comprobar.py ci` 17/19 (faltan la ingeniería inversa y `git`, por lanzarse desde una copia de sesión) y 56 pruebas de navegador. Sin base real ni Garmin.

## 2026-12-13 — La sesión ya programada deja de salir como «enviándose» (spec 0099, en curso, sin verificar)
- **Qué:** si PLAN ya muestra programada la sesión repetida, el aviso lo dice aunque la lista de pendientes aún la dé en curso; mientras no conste, se puede actualizar el estado.
- **Por qué:** H09, abierto parcialmente en la revisión adicional.
- **Ficheros:** `frontend/src/features/entrenamientos/RevisionSesion.tsx` y `specs/0099-plan-multisesion/`.
- **Verificación:** ninguna, por orden del propietario.

## 2026-12-13 — El aviso de sesión repetida ya no se queda desfasado (spec 0099, en curso, sin verificar)
- **Qué:** al actualizar el estado de una sesión repetida que se estaba enviando, el texto pasa a lo que se lee en ese momento; si no consta cómo acabó, se dice que no se puede confirmar.
- **Por qué:** H09 de la reauditoría.
- **Ficheros:** `frontend/src/features/entrenamientos/` y `specs/0099-plan-multisesion/`.
- **Verificación:** ninguna, por orden del propietario.

## 2026-12-13 — Correcciones de la reauditoría (spec 0099, en curso, sin verificar)
- **Qué:** no se reintenta la programación si hay otra publicación igual; Entrenamientos ya no dice «sin programar» cuando no se sabe; PLAN se actualiza al caducar un envío a medias; y «Ver en PLAN» solo sale cuando la ficha está.
- **Por qué:** H04, H06, H07 y H08 de la reauditoría de Codex.
- **Ficheros:** `backend/` (repositorios, publicador, esquemas), `frontend/src/`, `docs/openapi-v1.json`, tipos generados y `specs/0099-plan-multisesion/`.
- **Verificación:** ninguna, por orden del propietario. Pendiente la reauditoría.

## 2026-12-13 — Correcciones de la auditoría y sin sesiones duplicadas (spec 0099, en curso, sin verificar)
- **Qué:** una respuesta ilegible de Garmin ya no cuenta como rechazo; dos recuperaciones a la vez no programan dos veces; un envío que nunca salió no bloquea la sesión; PLAN, Hoy y Agenda enseñan lo que quedó sin confirmar; una ficha solo figura como hecha con una sola sesión y una sola actividad; y la misma sesión en la misma fecha no se vuelve a subir aunque venga de otra carga del PDF o con otro nombre.
- **Por qué:** auditoría de Codex (H01–H05) y petición del propietario.
- **Ficheros:** `backend/` (adaptador, repositorios, publicador, esquema y migración, vistas), `frontend/src/`, `docs/openapi-v1.json`, tipos generados y `specs/0099-plan-multisesion/`.
- **Verificación:** ninguna, por orden del propietario. Pendiente la reauditoría.

## 2026-12-13 — PLAN con varias sesiones por día (spec 0099, en curso, sin verificar)
- **Qué:** lo publicado desde Entrenamientos se guarda en la base con la versión confirmada y aparece en PLAN, Hoy y Agenda junto a la previsión, con su propia ficha; lo que quedó sin programar o sin resolver se recupera en Entrenamientos y solo se reintenta la programación cuando consta que faltaba.
- **Por qué:** petición del propietario: consultar juntas las sesiones de un día sin perder el plan ni lo que de verdad se envió.
- **Ficheros:** `backend/` (esquema, migración `0099_plan_sesiones.sql`, repositorios, publicador, vistas), `frontend/src/`, `docs/openapi-v1.json`, tipos generados y `specs/0099-plan-multisesion/`.
- **Verificación:** ninguna, por orden del propietario (sin pruebas, comprobaciones, lint, builds ni navegador). El contrato y los tipos se regeneraron con sus generadores. La ingeniería inversa no se ha regenerado.
- **Antes de usarlo:** copia de la base y aplicar `backend/db/migrations/0099_plan_sesiones.sql`.

## 2026-12-13 — La CI conoce las rutas nuevas (spec 0098)
- **Qué:** la prueba de rutas publicadas incluye las tres de `entrenamientos-pdf`.
- **Por qué:** fallaba en la CI de la PR 76; las pruebas focalizadas no la ejecutaban.
- **Ficheros:** `backend/tests/contract/test_dashboard.py`.
- **Verificación:** pruebas de contrato del backend y CI de la PR.

## 2026-12-13 — Cierre de la spec 0098
- **Qué:** spec cerrada tras la auditoría `APROBADA` y el «pásalo» del propietario.
- **Ficheros:** `specs/`, `CHANGELOG.md` y `docs/ingenieria-inversa.html` (regenerado).

## 2026-12-13 — Sin duración inventada y CI opcional en la auditoría (spec 0098)
- **Qué:** una sesión sin ningún tiempo se envía a Garmin sin duración estimada (antes, 1 segundo). Además, `comprobar.py auditoria` admite la CI omitida con motivo; vale para todas las specs.
- **Por qué:** hallazgo A-006 de `audit.md`; lo segundo, por decisión del propietario (cambio de la regla de la 0086 incluido aquí).
- **Ficheros:** `backend/app/integrations/garmin_entrenamientos.py`, `comprobar.py`, `specs/0086-auditoria-independiente/pruebas_auditoria.py`, `docs/criterios.md` y pruebas.
- **Verificación:** pruebas focalizadas y las de la auditoría, con Garmin simulado. Sin probar con Garmin real el envío sin duración.
- **Commit:** rama `feature/0098-importar-pdf-entrenamientos`, solo local.

## 2026-12-13 — Correcciones de la auditoría (spec 0098)
- **Qué:** botón para reintentar solo la programación; sin duración inventada para distancias sin ritmo; una casilla demasiado larga ya no se recorta en silencio.
- **Por qué:** hallazgos A-002, A-003 y A-006 de `audit.md`; A-001 y A-005, documentales; A-004 lo acepta el propietario.
- **Ficheros:** `backend/app/`, `frontend/src/features/entrenamientos/`, `docs/openapi-v1.json` y pruebas.
- **Verificación:** 52 pruebas focalizadas de backend (incluida la de duración), 15 de Vitest y 9 de Playwright (puerto 5411). Sin `comprobar.py ci`, por decisión del propietario. Sin tocar Garmin.
- **Commit:** rama `feature/0098-importar-pdf-entrenamientos`, solo local.

## 2026-12-13 — La lectura del PDF, ajustada a un calendario real (spec 0098)
- **Qué:** las casillas se sacan por la posición de cada texto (columnas de anchos distintos, número en la esquina) y la notación habitual de las series y rodajes se lee con reglas fijas; el modelo local queda para lo que no reconozcan.
- **Por qué:** con el primer PDF real no se reconocía el calendario y `qwen3.5:4b` inventaba sesiones y mezclaba pasos.
- **Ficheros:** `backend/app/services/importador_pdf_entrenamientos.py`, `notacion_entrenamientos.py` y sus pruebas.
- **Verificación:** 38 pruebas focalizadas de backend y el PDF real cargado en el dashboard local (31 días en su fecha). Sin crear nada en Garmin.
- **Commit:** rama `feature/0098-importar-pdf-entrenamientos`, solo local.

## 2026-12-13 — Importar el PDF mensual y crear una sesión en Garmin (spec 0098)
- **Qué:** pestaña «Entrenamientos»: se carga el PDF del mes, se interpreta en este ordenador (texto con `pypdf`, pasos con Ollama), se revisa una sesión y, solo al confirmar, se crea y se programa en Garmin Connect. Tres tablas nuevas y dos rutas en `/api/v1/entrenamientos-pdf/`.
- **Por qué:** pasar al calendario de Garmin las sesiones de carrera del plan sin copiarlas a mano.
- **Ficheros:** `backend/app/` (API, servicios, integraciones, repositorio, esquemas), `backend/db/schema.sql`, `backend/pyproject.toml` y `requirements.lock` (`pypdf`), `frontend/src/features/entrenamientos/`, pestaña y ruta, `docs/openapi-v1.json` y pruebas.
- **Verificación:** solo pruebas focalizadas (por encargo del propietario): 32 de backend, 14 de Vitest, 13 de navegación y 9 de Playwright con axe a 1280 y 375 px, todo con PDF inventados y la IA y Garmin simulados. Sin ejecutar las suites generales ni `comprobar.py ci`. Sin probar: el modelo local real, Garmin real y la base real.
- **Pendiente antes de usarlo:** auditoría independiente, aplicar `schema.sql` a la base local, instalar el modelo de Ollama y reiniciar el dashboard.
- **Commit:** rama `feature/0098-importar-pdf-entrenamientos`, solo local.

## 2026-12-12 — Optimización hasta 20 000 actividades (spec 0096, ampliación A–Q)
- **Qué:** el panel queda preparado para 20 000 actividades (hoy 534). Lectura incremental de actividades y diario; el detalle se guarda compacto en la base (`actividades.detalle_compacto`, con disparador); `/vistas` ya no lleva la ficha de cada actividad (se pide con `GET /api/v1/vistas/actividad/{id}`); nuevo `GET /api/v1/estado`; conexiones reutilizadas; huella de código acotada; arranque con la web ya montada; gráficas que reutilizan su instancia; la sincronización no dice «ok» si falla la lista de actividades; `copia.py` para copia y restauración; límite de cuerpo por longitud; validación del plan en dominio puro.
- **Por qué:** con 20 000 actividades la respuesta de vistas pesaba 113 MB, el recálculo tardaba 15–28 s y el servidor llegaba a 4,7 GB.
- **Ficheros:** `backend/app/` (repositorios, servicios, API v1, esquemas), `backend/db/schema.sql` y `README.md`, `frontend/src/`, fixtures y `docs/openapi-v1.json`, `backend/tests/` y `frontend/tests/`, y `specs/0096-auditoria-rendimiento/`.
- **Verificación:** backend 402 pruebas, Vitest 94, Playwright 43, tipos, lint y build OK. Con 20 000 sintéticas: vistas 113 → 15,9 MB, `/vistas` caliente 648 → 92 ms, web de Hoy 1,88 → 0,91 s; el arranque en frío (22 s) y la memoria (5,3 GB) **no** mejoran. Con series reales de 5000 actividades, la lectura del detalle pasa de 5,6 a 2,8 s. Detalle y límites en `specs/0096-auditoria-rendimiento/evidencias/verificacion.md`.
- **Base local:** el esquema se aplicó el 2026-12-12 tras copia verificada (534 actividades rellenadas). Hay que reiniciar el dashboard para usar el código nuevo.
- **Commit:** rama `chore/0096-auditoria-rendimiento`, sin mergear (PR 75 abierta).
- **Cierre:** spec cerrada el 2026-12-12 tras la auditoría independiente de Codex (aprobada con observaciones); P38–P44 y lo parcial de P1–P8 quedan pendientes.
- **CI (posterior a la auditoría):** la matriz instala también `backend/requirements-dev.txt`; sin `hypothesis`, `test_propiedades` no se podía importar.

## 2026-12-10 — Auditoría de rendimiento (spec 0096)
- **Qué:** herramienta para medir arranque, API, SQL, las diez pestañas, el crecimiento con el historial y la sincronización, con datos inventados, y un informe con presupuestos y prioridades. No cambia el producto.
- **Por qué:** saber qué va lento y por qué antes de optimizar nada.
- **Ficheros:** `backend/tests/performance/auditoria/`, `frontend/tests/performance/{auditoria,comun,visible}.cjs`, `specs/0096-auditoria-rendimiento/` y documentación. Sin cambios en `backend/app`, `frontend/src` ni el contrato de la API.
- **Verificación:** `comprobar.py ci` (backend, 276 pruebas), Vitest 91, Playwright 43, tipos, lint y build; detalle en `specs/0096-auditoria-rendimiento/evidencias/verificacion.md`. Sin medir: 20000 actividades. Pendiente de la auditoría independiente.
- **Commit:** rama `chore/0096-auditoria-rendimiento`, sin publicar.

## 2026-12-09 — Retirada de las aplicaciones antiguas y de la distribución sin conexión (spec 0095)
- **Qué:** se retiran las apps del móvil (web empaquetada y nativa), la app del reloj, el HTML autocontenido, los snapshots y el modo sin conexión de React. La web de React conectada a la API local es la única interfaz. La sincronización solo ejecuta `garmin_sync.py` y `garmin_details.py`. Constitución 5.0.0. Nueva guarda `comprobar.py retirado`. Swagger UI pasa a `backend/app/api/vendor/swagger-ui/`.
- **Por qué:** una sola interfaz mantenida; las apps no se actualizaban solas y duplicaban la lógica.
- **Ficheros:** `apk/`, `android/`, `connectiq/`, `ui/exportar_app.js`, `comprobar_navegador.js`, `backend/app/cli/generar_dashboard.py`, `backend/app/cli/dashboard_al_dia.py`, `backend/app/services/proyeccion_vistas.py`, `frontend/`, `comprobar.py`, lanzadores `.bat`, reglas, plantillas, documentación y specs 0032–0035, 0059, 0089 y 0093 (marcadas, sin reescribir su historia).
- **Verificación:** backend 209 pruebas, Vitest 91, Playwright 43, `comprobar.py contrato` sin cambios en `docs/openapi-v1.json`; la verificación final queda en `specs/0095-eliminar-aplicaciones-antiguas/informe-final.md`.
- **Commit:** rama `refactor/0095-eliminar-aplicaciones-antiguas`, sin publicar.

## 2026-12-09 — Corrección de la auditoría de la spec 0094 (spec 0094)
- **Qué:** revisión de accesibilidad con el navegador real (`evidencias/accesibilidad.md`, guion `revision-accesibilidad.mjs`) y correcciones: encabezados h2 en Hoy y Agenda, `aria-modal` y devolución del foco en las fichas, anillo de foco en campos de fecha y 24 px mínimos en enlaces y botones de texto. La spec vuelve a `en curso` y el handoff queda en `verificación` para Codex.
- **Por qué:** la auditoría la bloqueó (A-01: revisión manual incompleta con T040 marcada hecha; A-02: handoff desactualizado).
- **Ficheros:** `frontend/src/` (6 ficheros), `frontend/tests/e2e/accesibilidad-manual.spec.ts`, `frontend/tests/visual/revision-accesibilidad.mjs` y `specs/0094-diseno-premium/`. Sin backend, Cordova, Android ni Connect IQ.
- **Verificación:** pruebas del frontend y e2e en OK, `comprobar.py ci` 18/18, y prueba con lector de pantalla real (Narrador y Chrome) hecha por el propietario con los cinco puntos «bien». Auditoría de Codex APROBADA sobre 2818914 y spec cerrada de nuevo.
- **Commit:** rama `fix/0094-auditoria-accesibilidad`, sin publicar.

## 2026-12-09 — El chequeo del navegador espera a que la pestaña quede activa (sin spec)
- **Qué:** `comprobar_navegador.js` espera hasta 4 s a que el enlace pulsado tenga `aria-current="page"` antes de dar la pestaña por no visible.
- **Por qué:** con datos reales, Forma, Actividad, Plan y Artículos tardaban más que la espera fija y el generador daba `navegador: ERROR` aunque la web funcionaba.
- **Ficheros:** `comprobar_navegador.js`.
- **Verificación:** `generar_dashboard.py` con `dashboard: OK` y `navegador: OK` (10 pestañas en tres vistas).
- **Commit:** rama `fix/errata-comprobar-navegador`.

## 2026-12-09 — Diseño premium de la web (spec 0094)
- **Qué:** nueva barra lateral, cabecera y navegación móvil; paleta clara y oscura, fuente Inter local, tarjetas de indicador y Hoy rediseñado según la referencia aprobada (seis indicadores, entrenamiento, semana actual, evolución y competición). Las demás pestañas toman el estilo nuevo.
- **Por qué:** el propietario aportó una imagen de referencia de Hoy en escritorio oscuro y pidió llevar ese diseño al frontend sin cambiar datos ni API.
- **Ficheros:** solo `frontend/` (estilos, `components/layout`, `components/common`, `features/hoy`, pruebas y capturas) y `specs/0094-diseno-premium/`. Sin cambios en backend, Cordova, Android ni Connect IQ.
- **Verificación:** typecheck, lint, formato, 106 pruebas, e2e con axe, `build:offline`, `comprobar.py specs`, `topologia` y `contrato` en OK; 180 capturas sin errores ni scroll horizontal. Rendimiento: ver `specs/0094-diseno-premium/evidencias/rendimiento.md` (carga +159 %, pendiente de aprobación).
- **Commit:** rama `feature/0094-diseno-premium`.

## 2026-12-09 — Retirada de la web anterior (spec 0093)
- **Qué:** se borran `frontend/ensamblar.py`, `frontend/src/{app.js,pages,http}`, los componentes y estilos `.js`/`.css` de la web Vanilla, `ui/notas.js` y `ui/comidas.js`, y sus pruebas (`test_ensamblar.py`, `dashboard-regression.js`, `http-client.test.js`, `servidor_prueba.py`, `pagina_offline.py`, `offline-regression.js`). `comprobar.py` lee las pestañas de `frontend/src/app/tabs.ts` y las tarjetas de la app nativa de la web de React; `docs/generar.py` y `docs/fuente/pestanas.json` pasan a rutas y componentes. Se quita el código muerto de la comprobación de topología y se añaden cuatro tarjetas a `android/paridad.json` que la web de React ya tenía.
- **Por qué:** el propietario aprobó la retirada (T060) tras ver la web nueva.
- **Ficheros:** los anteriores, `comprobar.py`, `android/paridad.json`, `docs/`, `ARQUITECTURA.md`, `.claude/rules/interfaz.md`, `frontend/README.md`, `frontend/tests/`.
- **Verificación:** ver `specs/0093-modernizacion-frontend/evidencias/validacion-final.md`.

## 2026-12-09 — La web del dashboard pasa a React (spec 0093)
- **Qué:** las diez pestañas en React y TypeScript; el generador, la APK de Cordova y el programa local montan la web nueva con `frontend/montaje.py`. La web anterior se conserva sin usarse. Controles de arquitectura, CI de la web y documentación.
- **Por qué:** modernizar la interfaz sin cambiar la API, la base ni las apps nativas.
- **Ficheros:** `frontend/`, `backend/app/cli/`, `backend/app/services/dashboard_service.py`, `backend/app/schemas/`, `comprobar.py`, `comprobar_navegador.js`, `.github/workflows/ci.yml`, `docs/`, `specs/0093-modernizacion-frontend/`.
- **Verificación:** con datos inventados; resultados y omisiones en `specs/0093-modernizacion-frontend/evidencias/validacion-final.md`. **El criterio de rendimiento (SC-007) no se cumple**; el propietario lo acepta así. Sin probar con la base ni los datos reales.
- **Antes de usarlo:** hace falta Node para abrir o generar el dashboard.
- **Commit:** rama `refactor/0093-modernizacion-frontend`.

## 2026-12-08 — Modernización del frontend: fixtures y referencia previa (spec 0093, en curso)
- **Qué:** fixtures inventados de la API v1 generados por `frontend/tests/fixtures/generar.py` (T003); referencia visual (T004) y de rendimiento (T005) de la web actual; flujos y contrato reales documentados (T006); ingeniería inversa de nuevo alineada. La página no cambia.
- **Por qué:** las pruebas de la migración necesitan respuestas reproducibles sin datos reales.
- **Ficheros:** `frontend/tests/fixtures/`, `frontend/tests/test_fixtures.py`, `frontend/tests/lib/`, `frontend/tests/visual/`, `frontend/tests/performance/`, `ARQUITECTURA.md`, `docs/generar.py`, `docs/fuente/ficheros.json`, `docs/ingenieria-inversa.html`, `specs/0093-modernizacion-frontend/`.
- **Verificación:** pruebas de `frontend/tests` (13), `comprobar.py topologia` y `comprobar.py docs` en OK; capturas (`visual: OK`) y mediciones (`rendimiento: OK`) en Edge. Con la web de hoy, no con React, que aún no existe. Sin sincronizar ni leer la base.

## 2026-12-08 — Backend único con API y base de datos local (spec 0091)
- **Qué:** el PostgreSQL local (`GARMIN_DB_URL`, solo loopback) es la única base: se retiran Supabase, `SUPABASE_DB_URL` y cualquier base alternativa. Todo el Python de producto pasa a `backend/` (órdenes en `backend/app/cli/`, esquema y migraciones en `backend/db/`); en la raíz solo queda `comprobar.py`. La web lee y escribe solo por `/api/v1/` (rutas nuevas de peso, báscula y entradas del plan) en 127.0.0.1:5182 y se sirve en 127.0.0.1:5180. Se retiran `notas_local.py`, las rutas `/api/*` antiguas, `docs/openapi.json` y `GARMIN_LEGACY_DASHBOARD`.
- **Por qué:** una sola base y un solo sitio para la lógica del producto.
- **Ficheros:** `backend/`, `frontend/`, `ui/`, `comprobar.py`, los `.bat`, `android/`, `apk/`, `connectiq/`, `docs/`, `.claude/`, `.specify/templates/overrides/`, `README.md`, `ARQUITECTURA.md`, `CLAUDE.md`, `AGENTS.md`, `specs/0091-backend-api-local/`.
- **Verificación:** con datos inventados: pruebas del backend (212) y del frontend en OK; `comprobar.py ci`; regresiones del navegador (diez pestañas en escritorio y móvil, claro y oscuro) y salidas sin conexión; generación desde un PostgreSQL desechable con `dashboard`, `navegador`, `apk`, `android` y `connectiq` en OK. Sin probar: la base y los datos reales, Garmin real, los `.bat` sobre la instalación, compilar o instalar las apps, el reloj y CI en GitHub (0091/P3 y P4).
- **Antes de usarlo:** `.env` debe definir `GARMIN_DB_URL` con la base local; hay que cerrar el programa antiguo del dashboard. No se importan datos de Supabase.
- **Commit:** rama `refactor/0091-backend-api-local-cont`.

## 2026-12-08 — Cambiar de pestaña sin recalcular cuando nada ha cambiado (spec 0090)
- **Qué:** `notas_local.py` marca cada lectura de datos, calcula las vistas una sola vez y responde «sin cambios» (`304`, sin cuerpo) cuando la página ya tiene la versión vigente. El botón de recargar vuelve a leer y a traerlo todo.
- **Por qué:** desde la 0089, cada cambio de pestaña recalculaba las vistas y reenviaba todos los datos aunque no hubiera nada nuevo.
- **Ficheros:** `notas_local.py`, `docs/openapi.json`, `backend/tests/unit/test_pestanas.py`, `.claude/rules/python.md`, `ARQUITECTURA.md`, `docs/`, `specs/README.md`, `specs/0090-pestanas-sin-recalcular/`.
- **Verificación:** con datos inventados: prueba nueva (7 casos) y `comprobar.py ci` en OK; en el navegador, escritorio y 375 px, las diez pestañas con el mismo texto que antes, 184 bytes por cambio sin novedades, datos nuevos, recargar y reintentar correctos y sin errores. Sin medir con datos reales.
- **Commit:** rama `fix/0090-pestanas-sin-recalcular`.

## 2026-12-08 — Backend y frontend separados (spec 0089)
- **Qué:** los cálculos, la base, Garmin y una API local `/api/v1/` (solo en 127.0.0.1) pasan a `backend/`; la página pasa a `frontend/` y pinta las vistas calculadas en Python. El camino de siempre sigue siendo el predeterminado; `GARMIN_LEGACY_DASHBOARD=0` arranca la API (5182) y la web conectada (5180). `datos_bd.py`, `plan_bd.py`, `garmin_sync.py`, `garmin_details.py` y `notas_local.py` conservan sus órdenes. Nuevos modos `comprobar.py topologia` y `contrato`.
- **Por qué:** separar presentación, cálculos, datos e integraciones para cambiar una sin tocar las demás.
- **Ficheros:** `backend/`, `frontend/`, `docs/openapi-v1.json`, `build_dashboard.py`, `datos_dashboard.py`, `notas_local.py`, `datos_bd.py`, `plan_bd.py`, `garmin_sync.py`, `garmin_details.py`, `dashboard_al_dia.py`, `comprobar.py`, `android/`, `ARQUITECTURA.md`, `README.md`, `CLAUDE.md`, `.claude/rules/`, `docs/`, `specs/0089-separacion-backend-frontend/`. `ui/mobile.css` y `ui/mobile.js` pasan a `frontend/src/`.
- **Verificación:** con datos inventados: 196 pruebas del backend y 15 del frontend en OK; diez pestañas en escritorio y móvil, claro y oscuro, sin errores de consola y con el mismo texto que la página anterior; vuelta atrás con la variable sin poner, a 1 y a 0 (dashboard, navegador y servidor en OK); `apk`, `android` y `connectiq` en OK. Sin probar: datos reales, Supabase, Garmin real, móvil, APK de Cordova, reloj y CI en GitHub. Spec cerrada tras la auditoría independiente (aprobada con observaciones) y `comprobar.py ci` 18/18, con pendientes: P11 (APK de Cordova y reloj), P12 (retirar el camino anterior) y P13 (revisar con datos reales).
- **Commit:** rama `refactor/0089-separacion-backend-frontend`.

## 2026-12-07 — Base de datos elegida en .env: Supabase o PostgreSQL local (spec 0088)
- **Qué:** `GARMIN_DB_URL` (entorno o `.env`) elige la base y manda sobre `SUPABASE_DB_URL`: dashboard, plan, notas, comidas y sincronización usan la misma, sin tocar código. Vale el PostgreSQL 19 local (`127.0.0.1:5432`, base `garmin`, esquema `garmin`). Sin TLS solo en `localhost`, `127.0.0.1` y `::1`; si la base falla no se prueba otra, y los errores dicen «la base local» o «Supabase» sin la cadena. El pie del dashboard dice de qué base se leyó. Pruebas en `pruebas_conexion.py` (aisladas, nueva entrada `conexion` en `comprobar.py ci`; con `--local`, contra la base local sin cambiar datos). Constitución 2.3.0.
- **Por qué:** trabajar con la base local, la misma que consulta el MCP `garmin-local`, y volver a Supabase cambiando solo `.env`.
- **Ficheros:** `plan_bd.py`, `datos_bd.py`, `datos_dashboard.py`, `build_dashboard.py`, `notas_local.py`, `garmin_sync.py`, `garmin_details.py`, `comprobar.py`, `.env.example`, `.specify/memory/constitution.md`, `.claude/rules/privacidad.md`, `CLAUDE.md`, `AGENTS.md`, `ARQUITECTURA.md`, `docs/criterios.md`, `docs/fuente/historial.json`, `docs/ingenieria-inversa.html`, `specs/README.md`, `specs/0088-base-datos-local/`, `CHANGELOG.md`.
- **Verificación:** `pruebas_conexion.py` en OK (aisladas y `--local`: 13 tablas, escritura en transacción deshecha); `build_dashboard.py` contra la base local sin sincronizar, con plan, coherencia, dashboard, navegador y servidor en OK. Sin probar: una sincronización real contra la base local (necesita tu confirmación) y CI en GitHub.
- **Commit:** rama `feature/0088-base-datos-local`.

## 2026-12-07 — Auditoría independiente de las implementaciones (spec 0086, en curso)
- **Qué:** Codex puede auditar en solo lectura lo que implementa Claude Code y deja `audit.md` con hallazgos, comprobaciones, riesgo y veredicto. `comprobar.py auditoria` valida el informe y decide si se puede integrar: bloquea con P0/P1 sin corregir, rechaza informes obsoletos y limita a dos correcciones más una verificación final. Pruebas en un repositorio temporal (`pruebas_auditoria.py`, 41 casos), incluidas en `comprobar.py ci`. Aclaración aprobada por el propietario: los commits que solo tocan `audit.md` y `handoff.md` de la spec auditada no invalidan el informe. Sin orquestador ni cambios en el ruleset.
- **Por qué:** detectar errores antes de integrar sin depender de que el propietario revise el código.
- **Ficheros:** `comprobar.py`, `AGENTS.md`, `ARQUITECTURA.md`, `docs/criterios.md`, `docs/fuente/ficheros.json`, `docs/fuente/historial.json`, `docs/ingenieria-inversa.html`, `specs/0085-ci-calidad-automatica/pruebas_ci.py`, `specs/0086-auditoria-independiente/`, `CHANGELOG.md`.
- **Verificación:** `comprobar.py ci` 13/13 obligatorias en OK (6 opcionales omitidas); `pruebas_auditoria.py` y `pruebas_ci.py`, `transferencia`, `git`, `specs`, `docs` y `coherencia` en OK. Sin probar: CI en GitHub (sin push) y una auditoría real de Codex (0086/P4).
- **Commit:** rama `feature/0086-auditoria-independiente`.

## 2026-12-07 — Integración continua y calidad automática (spec 0085)
- **Qué:** `comprobar.py ci` es la matriz de CI, la misma en local y en GitHub Actions: 12 comprobaciones obligatorias (sintaxis de Python y JavaScript, `specs`, `reglas`, `docs`, `git`, `comparar`, `entrenamientos`, `servidor`, `coherencia` con un plan ficticio, las pruebas de transferencia de la 0084 y el contrato de la propia matriz) y 6 opcionales que se omiten con su motivo (necesitan Supabase, el dashboard generado o los datos del usuario). Cada una sale `OK`, `ERROR` u `OMITIDA`; los requisitos se miran antes de ejecutar y una obligatoria omitida hace fallar el resultado. `.github/workflows/ci.yml` la ejecuta en cada PR contra `main` y a mano, en Ubuntu con Python 3.14 y Node 22, `contents: read`, sin credenciales guardadas y cancelando las ejecuciones antiguas de la misma PR, y publica la tabla en el resumen. Check estable: «CI / calidad obligatoria», sin activarlo todavía en el ruleset de `main` (0085/P1). Dependencias fijadas en `ci/requirements.txt` (`garminconnect` y `pydantic`, sin red ni cuenta) y plan inventado en `ci/plan_ficticio.json`.
- **Por qué:** integrar en `main` solo con pruebas reproducibles, iguales para Codex, Claude Code y GitHub, y sin credenciales ni datos personales en CI.
- **Ficheros:** `comprobar.py`, `.github/workflows/ci.yml`, `ci/requirements.txt`, `ci/plan_ficticio.json`, `specs/0084-flujo-handoff/pruebas_transferencia.py`, `README.md`, `ARQUITECTURA.md`, `docs/fuente/ficheros.json`, `docs/fuente/historial.json`, `docs/criterios.md`, `docs/ingenieria-inversa.html`, `specs/README.md`, `specs/0085-ci-calidad-automatica/`, `CHANGELOG.md`.
- **Verificación:** en local, `comprobar.py ci` en OK (12/12) y `pruebas_ci.py` en OK (16 casos: fallo y omisión simulados, obligatorias sin Node que quedan `OMITIDA`, contradicciones inventadas en el plan y pasada completa con el resumen). Simulación de GitHub Actions en un clon sin `.env`, `.garmin_tokens` ni `data/`, con HEAD suelto y un entorno de Python vacío: OK; destapó la falta de `pydantic` y un HTML de documentación desfasado, ya corregidos. En GitHub: PR válida en verde (12/12); PR de prueba en rojo con un error de sintaxis (`sintaxis-js`, `comparar` y `coherencia` en ERROR) y con una omisión obligatoria (sin dependencias, `entrenamientos` OMITIDA), en verde al restaurar y con una ejecución en marcha cancelada al subir otro commit; la PR de prueba se cerró sin mezclar y su rama se borró. Ruleset de `main` sin cambios. `comprobar.py coherencia`, `docs`, `specs` y `git` en OK.
- **Commit:** rama `feature/0085-ci-calidad-automatica`.

## 2026-12-07 — Handoff verificable entre agentes (spec 0084)
- **Qué:** cada spec que pasa de un agente a otro lleva `handoff.md` versionado (spec, rama, copia oficial, agentes, estado de fase, fase completada, siguiente tarea, commit base, aprobaciones, comprobaciones, bloqueos y fecha) y el receptor lo valida con `comprobar.py transferencia <handoff.md>` antes de escribir. El modo es de solo lectura y rechaza rama o copia distintas, cambios sin confirmar, hooks desactivados o ausentes, estado desconocido, commit base inexistente o de otro historial, spec sin aprobar o sin la aprobación del plan, siguiente tarea que no es la primera pendiente y la misma rama abierta en otra copia; avisa si tras el commit base cambian otros ficheros. `AGENTS.md`, `sdd.md`, `CLAUDE.md` y `README.md` lo exigen. Las pruebas, en `specs/0084-flujo-handoff/pruebas_transferencia.py` (26 escenarios en un clon temporal), cubiertas por `python.md`.
- **Por qué:** en la 0082 se marcaron tareas sin hacer, se tocó la copia de otro agente y llegó a la rama una spec de prueba; la transferencia dependía de la conversación. Al recibir esta spec, el propio handoff de Codex estaba desfasado (T004 en lugar de T011) y T006 estaba marcada sin validar las aprobaciones: el validador detectó lo primero y el contraste con el código, lo segundo.
- **Ficheros:** `comprobar.py`, `AGENTS.md`, `CLAUDE.md`, `README.md`, `.claude/rules/sdd.md`, `.claude/rules/python.md`, `ARQUITECTURA.md`, `docs/fuente/ficheros.json`, `docs/fuente/historial.json`, `docs/criterios.md`, `docs/ingenieria-inversa.html`, `specs/README.md`, `specs/0084-flujo-handoff/`, `CHANGELOG.md`.
- **Verificación:** transferencia de Codex en OK en la copia oficial (`ded7a6e`); `pruebas_transferencia.py` en OK (2 válidos de T011, 14 negativos de T012, 4 de concurrencia y copia no registrada de T013, 6 de T014: subida desactivada, `pre-push` y `pre-commit` rechazan `main` y el repositorio real no cambia); `comprobar.py coherencia`, `reglas`, `docs`, `specs` y `git` en OK. Sin datos personales ni `.env` en las pruebas. No se ha probado una sesión nueva sin contexto ni Codex como receptor (0084/P4).
- **Commit:** rama `feature/0084-flujo-handoff`.

## 2026-12-07 — Gobernanza multiagente Codex y Claude (spec 0082)
- **Qué:** Codex entra como analista y arquitecto y Claude Code queda como implementador, con un único proceso SDD. `AGENTS.md` es el contrato común: qué leer y qué manda, roles, transferencia manual por la rama y los artefactos, Git y privacidad por referencia y cómo contar lo verificado. La constitución sube a 2.2.0 con el principio IX (colaboración entre agentes) y precisa el III (los skills de Codex los genera Spec Kit). `sdd.md` reparte los pasos y `CLAUDE.md` recoge el rol de Claude. Integración oficial `codex` de Spec Kit 1.4.6 junto a `claude`, que sigue siendo la integración por defecto: skills en `.agents/skills/`, también los de la extensión `git`. Tras una auditoría independiente: commits automáticos de Spec Kit desactivados en `git-config.yml` (sus scripts hacen `git add .`; con autorización, cambia el plan), reanudación de specs `en curso` con aprobaciones registradas y parada obligatoria si no se pueden verificar los hooks o la rama creada.
- **Por qué:** el propietario quiere analizar y especificar con Codex e implementar con Claude Code, compartiendo constitución, reglas y artefactos, sin orquestadores ni procesos automáticos.
- **Ficheros:** `AGENTS.md`, `.agents/skills/` (14 skills generados), `CLAUDE.md`, `.specify/memory/constitution.md`, `.specify/integration.json`, `.specify/integrations/codex.manifest.json`, `.specify/extensions/.registry`, `.claude/rules/sdd.md`, `.claude/rules/git.md`, `.specify/extensions/git/git-config.yml`, `.gitignore`, `README.md`, `ARQUITECTURA.md`, `docs/fuente/ficheros.json`, `docs/fuente/cuerpo.html`, `docs/ingenieria-inversa.html`, `specs/README.md`, `specs/0082-gobernanza-multiagente/`, `CHANGELOG.md`.
- **Verificación:** instalación de Codex en una copia aislada y después en la rama, sin cambios en plantillas, numeración ni `git-config.yml`; hooks de Git en una copia aislada (rechazan `main`, mensajes mal escritos y push a `main`); commits automáticos desactivados (bash y Python en copia aislada, sin commit en seis eventos; antes metían un fichero ajeno); sin `GIT_BRANCH_NAME`, rama `083-…` rechazada por `pre-commit`; revisión sin secretos ni datos personales; `comprobar.py specs`, `reglas`, `docs` y `git` en OK. Validación final en Windows (2026-12-07): versiones (Spec Kit 1.4.6, Codex CLI 0.173.0, Claude Code 2.1.337), `auto-commit.ps1` sin commit en seis eventos (con la configuración antigua metía el fichero ajeno), 14 escenarios de Claude en copias aisladas con agentes sin contexto (contexto y roles, contradicción con la constitución, spec o plan sin aprobar, implementación aprobada, requisito nuevo, reanudación, rama incorrecta, cambios ajenos, `main`, publicación sin «pásalo», hooks sin activar o con ruta inexistente y rama sin `GIT_BRANCH_NAME`), `comprobar.py coherencia`, `git`, `reglas`, `docs` y `specs` y generación sin sincronizar (plan, coherencia, dashboard, navegador y servidor) en OK. Pruebas de Codex en sesión nueva y en una copia aislada (contexto y roles, contradicción, spec ficticia 0083 con plan, tareas y análisis, rechazo en `main`) y transferencia real de esa spec a una sesión nueva de Claude, que la implementa y verifica (T022). La spec de prueba que había llegado a la rama se quitó rehaciendo la rama, con autorización expresa del propietario. Spec cerrada con 42/42 tareas; quedan abiertos P8 (aislar mejor las pruebas entre agentes) y P9 (casos negativos V04–V06 con Codex).
- **Commit:** rama `feature/0082-gobernanza-multiagente`.

## 2026-12-06 — Comparar entrenamientos (spec 0081)
- **Qué:** en la pestaña Actividad, botón «Comparar entrenamientos»: se marcan dos actividades del mismo deporte (las de otro deporte se atenúan y avisan) y se abre una pantalla con distancia, tiempo, ritmo (velocidad en ciclismo), FC media y máxima, desnivel y calorías, con la diferencia absoluta y porcentual respecto a la más antigua, una barra por métrica y verde o rojo solo en ritmo y FC media con condiciones parecidas (si no, neutro). Avisos de cautela por distancia o desnivel muy distintos, «Sin datos» y «—» con ceros. Resumen en lenguaje sencillo hecho en local por reglas (con «Reintentar») y botón «Copiar para Claude» para pegarlo a mano. Nada se guarda ni se envía. Modo nuevo `comprobar.py comparar`. La app nativa queda pendiente (P4).
- **Por qué:** el usuario quiere saber si mejora entre dos entrenamientos sin interpretar decenas de métricas; el resumen se hace en local para no enviar datos de salud a ningún servicio (decisión del usuario, opción C).
- **Ficheros:** `ui/comparar.js`, `ui/comparar_pruebas.js`, `build_dashboard.py`, `comprobar.py`, `android/paridad.json`, `ARQUITECTURA.md`, `docs/fuente/ficheros.json`, `docs/fuente/historial.json`, `docs/criterios.md`, `docs/ingenieria-inversa.html`, `specs/README.md`, `specs/0081-comparar-entrenamientos/`, `CHANGELOG.md`.
- **Verificación:** `comprobar.py comparar` (42 casos) en OK; generación sin sincronizar con plan, coherencia, dashboard, navegador y servidor en OK; `android` en OK (avisos de las tarjetas pendientes); en el navegador, comparación real de carreras en escritorio y a 375 px en tema oscuro sin scroll horizontal, valores iguales al detalle, aviso al marcar otro deporte, avisos sin actividades y sin dos del mismo deporte, fallo forzado del resumen con «Reintentar», copia con alternativa a mano, 10 comparaciones seguidas sin cambiar ninguna actividad y consola sin errores.
- **Commit:** rama `feature/0081-comparar-entrenamientos`.

## 2026-12-06 — La política de Git se cumple sola (spec 0080)
- **Qué:** cuatro capas que hacen cumplir `git.md` sin tener que estar pendiente: la extensión `git` de Spec Kit crea la rama al empezar la spec (`GIT_BRANCH_NAME`) y hace commits con Conventional Commits tras specify, plan, tasks e implement; un hook `PreToolUse` de Claude Code (`.claude/hooks/rama-del-cambio.sh`) no deja editar ficheros del proyecto fuera de una rama de cambio; los hooks de `.githooks/` (`core.hooksPath`) rechazan commits fuera de rama, mensajes mal escritos y pushes a `main`; y `comprobar.py git` (también dentro de `specs`) avisa si los hooks no están activos o no coinciden, si la rama o sus commits incumplen y si un paso a `main` no tiene etiqueta. Constitución 2.1.0. Resuelve 0078/P1 y 0076/B2.
- **Por qué:** el usuario quiere que la política de Git, obligatoria siempre, se cumpla sin tener que vigilarla.
- **Ficheros:** `.githooks/` (`comun.sh`, `pre-commit`, `commit-msg`, `pre-push`), `.gitattributes`, `.claude/hooks/rama-del-cambio.sh`, `.claude/settings.json`, `comprobar.py`, `.specify/extensions/` y `.specify/extensions.yml`, `.gitignore`, `.claude/rules/git.md`, `.claude/rules/sdd.md`, `.claude/rules/pasar-a-main.md`, `.specify/memory/constitution.md`, `CLAUDE.md`, `README.md`, `specs/README.md`, `ARQUITECTURA.md`, `docs/fuente/*`, `docs/criterios.md`, `docs/ingenieria-inversa.html`, `specs/0076-incorporar-spec-kit/backlog.md`, `specs/0078-politica-git/spec.md`, `specs/0080-git-obligatorio/`.
- **Verificación:** hooks de Git en un repositorio temporal (10 de 10 casos); bloqueo de Claude Code llamado con la entrada de `Write` y `NotebookEdit` (8 casos: `main`, `claude/…` y HEAD suelto bloquean; rama de cambio, fuera del repositorio e ignorado pasan); `comprobar.py git` en repositorios temporales (10 casos); extensión en una copia temporal (`docs/0081-prueba` y `specs/0081-prueba/`); en la copia de trabajo, con los hooks activos, `comprobar.py specs` en OK (`specs`, `reglas`, `docs` y `git`), un commit mal escrito rechazado y generación sin sincronizar en OK. El bloqueo de Claude Code se carga al abrir una sesión nueva.
- **Commit:** rama `feature/0080-git-obligatorio`.

## 2026-12-06 — CLAUDE.md corto como memoria técnica (spec 0079)
- **Qué:** `CLAUDE.md` pasa a 31 líneas: qué es la app, stack, cómo se arranca y se prueba, convenciones y la línea «Las reglas de producto viven en .specify/memory/constitution.md y el estado del producto en specs/README.md». La constitución sube a 2.0.0: manda sobre `CLAUDE.md` y las reglas y recoge lo que salió de `CLAUDE.md` (decir qué aporta cada sesión, rutina manual, lo que no se toca sin preguntar, ingeniería inversa nunca a mano, rutas). `specs/README.md` gana «Estado del producto»; `sdd.md` y `pasar-a-main.md`, alineados.
- **Por qué:** el usuario quiere un `CLAUDE.md` que quepa en una pantalla como memoria técnica, con las reglas de producto en la constitución.
- **Ficheros:** `CLAUDE.md`, `.specify/memory/constitution.md`, `.claude/rules/sdd.md`, `.claude/rules/pasar-a-main.md`, `specs/README.md`, `ARQUITECTURA.md`, `docs/fuente/ficheros.json`, `docs/fuente/cuerpo.html`, `docs/fuente/historial.json`, `docs/criterios.md`, `docs/ingenieria-inversa.html`, `specs/0079-claude-md-corto/`, `CHANGELOG.md`.
- **Verificación:** `CLAUDE.md` de 31 líneas con la última línea literal; cada punto del antiguo, en su sitio nuevo (tabla del plan); ninguna frase que diga que `CLAUDE.md` manda; `comprobar.py specs` en OK; sin código; generación sin sincronizar en OK.
- **Commit:** rama `docs/0079-claude-md-corto`.

## 2026-12-06 — Política de Git en la constitución (spec 0078)
- **Qué:** regla nueva `.claude/rules/git.md`, que se aplica siempre: rama por cambio desde `main` antes de tocar nada (`<prefijo>/<NNNN>-<nombre>`), commits durante el trabajo con Conventional Commits (tipo en inglés, descripción en español), resumen de ficheros, commits y pruebas antes de pedir autorización, push, PR, merge y etiquetas solo con el «pásalo», etiqueta `vAAAA.MM.DD-N` en cada paso a `main` y ningún comando destructivo sin autorización. La constitución pasa a la 1.1.0 con el principio VIII; `CLAUDE.md`, `sdd.md` (paso 0: la rama), `pasar-a-main.md` (resumen previo y etiqueta), el skill `dashboard-al-dia` y la plantilla de tareas, alineados. Ningún fichero de código cambia y el historial no se reescribe.
- **Por qué:** el usuario pide una política obligatoria de control de versiones. Decidió que los commits en la rama no necesitan permiso, ramas con prefijo y número de spec, Conventional Commits con descripción en español y una etiqueta por cada paso a `main`.
- **Ficheros:** `.claude/rules/git.md`, `.specify/memory/constitution.md`, `CLAUDE.md`, `.claude/rules/sdd.md`, `.claude/rules/pasar-a-main.md`, `.claude/skills/dashboard-al-dia/SKILL.md`, `.specify/templates/overrides/tasks-template.md`, `ARQUITECTURA.md`, `docs/fuente/reglas.json`, `docs/fuente/historial.json`, `docs/criterios.md`, `docs/ingenieria-inversa.html`, `specs/0078-politica-git/`, `CHANGELOG.md`.
- **Verificación:** lectura cruzada sin frases que sigan prohibiendo los commits ni permitan integrar sin autorización; `comprobar.py specs` con `specs`, `reglas` y `docs` en OK; `git diff --stat main` sin código; generación sin sincronizar con todo en OK; el propio cambio en `docs/0078-politica-git` con commits `docs(0078): …`.
- **Commit:** rama `docs/0078-politica-git`.

## 2026-12-06 — Pendientes de las specs 0075, 0076 y 0077 descartados (sin spec)
- **Qué:** 0075/B1, 0076/B1, B2 y B3 y 0077/P1 pasan a `descartado`, con su motivo, en el backlog o en la tabla de pendientes de su spec.
- **Por qué:** el usuario decide no seguir con ellos porque no son urgentes.
- **Ficheros:** `specs/0075-conexion-cortada-sin-traza/backlog.md`, `specs/0076-incorporar-spec-kit/backlog.md`, `specs/0077-reglas-sin-worktrees/spec.md`, `docs/ingenieria-inversa.html`, `CHANGELOG.md`.
- **Verificación:** `comprobar.py specs` con `reglas` y `docs` en OK.
- **Commit:** pendiente.

## 2026-12-06 — La comprobación de reglas no mira las copias de trabajo (spec 0077)
- **Qué:** `_ficheros()` de `comprobar.py` deja fuera `.claude/worktrees/`, así que `comprobar.py reglas` (y `specs`) sale en OK desde la carpeta principal aunque haya copias de trabajo. Además, `specs()` ya no exige `plan.md` ni `tasks.md` a una spec de Spec Kit a medio hacer; solo al cerrarla (fallo de la spec 0076). Y `docs()` reconoce como cerradas las specs de Spec Kit (`**Estado**: cerrada`), no solo las antiguas, para exigir que el historial y la auditoría las mencionen (FR-007, otro fallo de la 0076). Primera spec hecha con Spec Kit.
- **Por qué:** desde la carpeta principal salían más de 2000 errores por los `.py` de las copias de trabajo, cualquier spec nueva fallaba entre `/speckit-plan` y `/speckit-tasks`, y `docs` no comprobaba en el HTML ninguna spec de Spec Kit cerrada.
- **Ficheros:** `comprobar.py`, `ARQUITECTURA.md`, `specs/0077-reglas-sin-worktrees/`, `docs/criterios.md`, `docs/fuente/historial.json`, `docs/ingenieria-inversa.html`, `CHANGELOG.md`.
- **Verificación:** carpeta de proyecto temporal con una copia falsa: 3 errores con el código anterior y 0 con el nuevo, con los mismos 28 ficheros; carpeta principal real con 25 copias: de 2424 errores a 0, y `specs`, `reglas` y `docs` en OK (solo lectura); un `.py` o `.bat` sin regla sigue dando 1 error; spec de Spec Kit en curso sin `tasks.md`: 0 errores, cerrada: 1; `docs` cuenta las mismas specs cerradas que `specs` (72) y una copia del HTML sin la 0077 en el historial da 1 error; generación con todo en OK.
- **Commit:** pendiente (spec 0077).

## 2026-12-06 — Spec Kit como proceso de specs (spec 0076)
- **Qué:** se instala Spec Kit 1.4.6 en `.specify/` (sin copiar sus skills: se usan los `/speckit-*` del usuario), con plantillas en español en `.specify/templates/overrides/`, constitución en español (`.specify/memory/constitution.md`, resumen de `CLAUDE.md` y las reglas) y numeración de 4 cifras en `create-new-feature.ps1`. Desde la spec 0077, cada cambio lleva `spec.md`, `plan.md` y `tasks.md`, sin `backlog.md` ni `tareas.md`: los pendientes van en `spec.md`. `comprobar.py specs` reconoce los dos formatos, exige 4 cifras y avisa si se pierde la numeración; `docs/generar.py` también los reconoce. Las specs 0001–0076 no cambian.
- **Por qué:** el usuario quiere usar Spec Kit (`/speckit-specify`, `/speckit-plan`, `/speckit-analyze`…) en vez del SDD propio.
- **Ficheros:** `.specify/`, `.claude/rules/sdd.md`, `CLAUDE.md`, `specs/README.md`, `specs/_plantilla/spec.md`, `comprobar.py`, `docs/generar.py`, `docs/fuente/` (cuerpo, diagramas, ficheros y reglas), `docs/criterios.md`, `docs/fuente/historial.json`, `docs/ingenieria-inversa.html`, `ARQUITECTURA.md`, `specs/0076-incorporar-spec-kit/`, `CHANGELOG.md`.
- **Verificación:** `check-prerequisites.ps1` y `resolve-template.ps1` usan las plantillas del proyecto; spec de prueba `0077-…` creada en una copia temporal; `comprobar.py specs` con specs falsas detecta tareas sin `[X]`, `[NEEDS CLARIFICATION]`, 3 cifras, cierre sin registro, pendientes citados sin `hecho` o inexistentes y el script con `{0:000}`; `specs`, `reglas` y `docs` en OK; generación con todo en OK.
- **Commit:** pendiente (spec 0076).

## 2026-12-06 — Conexión cortada por el navegador, sin traza en la ventana (spec 0075)
- **Qué:** si el navegador corta mientras `notas_local.py` le envía la página, el programa cierra la conexión sin intentar un 500 y sin imprimir trazas (`CORTADA` en `_responder` y `Servidor.handle_error`). Los demás errores siguen igual. `comprobar.py servidor` lo prueba con una página falsa y lenta y un cliente que corta.
- **Por qué:** al recargar el dashboard, la ventana de `Abrir dashboard.bat` se llenaba de trazas `ConnectionAbortedError` (WinError 10053) que parecían una avería.
- **Ficheros:** `notas_local.py`, `comprobar.py`, `ARQUITECTURA.md`, `specs/0075-conexion-cortada-sin-traza/`, `docs/criterios.md`, `docs/fuente/historial.json`, `docs/ingenieria-inversa.html`, `CHANGELOG.md`.
- **Verificación:** `comprobar.py servidor` OK con el código nuevo y en error con el antiguo (traza reproducida); un error que no es de conexión sigue dando 500 sin detalles; generación con todo en OK.
- **Commit:** pendiente (spec 0075).

## 2026-12-03 — Pista del 9/12 suave en Garmin, igual que el plan (sin spec)
- **Qué:** se borra en Garmin la «Pista 9/12 Bloques 1000+500+200» (5:15, 5:00 y 4:35 /km) y se sube, programa y envía al reloj la versión suave que ya tenía el plan: 1000 a 5:40–5:45, 500 a 5:20–5:30 y 200 a 4:55–5:10 /km, con las mismas recuperaciones (2:00, 1:45 y 2:30 entre bloques) y calentamiento y vuelta a la calma hasta LAP.
- **Por qué:** el usuario quiere que Garmin tenga lo mismo que el plan, en su versión suave, cuatro días antes del 10K de Alcobendas.
- **Ficheros:** `scripts/entrenamientos/create_pista_9_12_suave.py`, `scripts/entrenamientos/huellas.json`, `scripts/entrenamientos/README.md`, `ARQUITECTURA.md`, `docs/fuente/ficheros.json`, `docs/ingenieria-inversa.html`, `CHANGELOG.md`. Garmin Connect (9/12). El plan no cambia.
- **Verificación:** pasos revisados con un Garmin falso y `comprobar.py entrenamientos` OK antes de ejecutar; ejecutado con confirmación del usuario; leído de vuelta en Garmin: un solo entrenamiento el 9/12, con los pasos y ritmos del plan.
- **Commit:** pendiente (sin spec).

## 2026-12-03 — Los jueves, día «Suave» de comida (spec 0074)
- **Qué:** `nutDay()` pone «Suave» todos los jueves salvo que haya series, tirada larga o carrera (siguen «Duro»). Nutrición lo dice en los tipos de día. Cambian el 03/12, el 24/12 y el 31/12 (estos dos, sin déficit por Navidad) y el 26/11, ya pasado.
- **Por qué:** los jueves son los días con menos movimiento del usuario.
- **Ficheros:** `ui/plan.js`, `ui/nutricion.js`, `ARQUITECTURA.md`, `specs/0074-jueves-dieta-suave/`, `docs/criterios.md`, `docs/fuente/historial.json`, `docs/ingenieria-inversa.html`, `CHANGELOG.md`.
- **Verificación:** `nutDay()` con Node para cada tipo de sesión; `datos.json` comparado con el de main (solo cambian esos jueves); `plan`, `coherencia`, `dashboard`, `navegador`, `servidor` y `android` OK.
- **Commit:** pendiente (spec 0074).

## 2026-12-03 — Script `dashboard_al_dia.py` (spec 0073)
- **Qué:** un comando, `.\.venv\Scripts\python.exe dashboard_al_dia.py`, hace los pasos del skill `dashboard-al-dia`: trae el código, sincroniza Garmin, regenera y comprueba, y abre o reinicia el dashboard. Opciones `--solo-regenerar`, `--sin-pull` y `--no-abrir`. El skill pasa a ejecutarlo. Cierra también la spec 0072 (CA3 comprobado en el dashboard).
- **Por qué:** el usuario quiere los pasos del skill en un script que funcione sin Claude.
- **Ficheros:** `dashboard_al_dia.py`, `.claude/skills/dashboard-al-dia/SKILL.md`, `.claude/rules/python.md`, `ARQUITECTURA.md`, `README.md`, `docs/fuente/ficheros.json`, `docs/fuente/historial.json`, `docs/criterios.md`, `docs/ingenieria-inversa.html`, `specs/0072-colores-fases-plan/`, `specs/0073-script-dashboard-al-dia/`, `CHANGELOG.md`.
- **Verificación:** ejecución real con salida 0 y todo en OK; reinicio de `notas_local.py` probado; pull que no avanza y generación que falla probados en una copia temporal (salida 1, sin stash); `comprobar.py reglas`, `specs` y `docs` OK.
- **Commit:** pendiente (spec 0073).

## 2026-12-03 — Colores para las fases «Transición» y «Pico específico» (spec 0072)
- **Qué:** `PH` de `ui/plan.js` tiene color para «Transición» (amarillo) y «Pico específico» (rosa). Así la comprobación de coherencia deja de dar tres errores de color de fase.
- **Por qué:** las semanas del 21/12, 28/12 y 08/03 tenían fase sin color y la comprobación no daba el cambio por terminado.
- **Ficheros:** `ui/plan.js`, `specs/0072-colores-fases-plan/`, `docs/criterios.md`, `docs/fuente/historial.json`, `CHANGELOG.md`.
- **Verificación:** `comprobar.py coherencia` OK; `build_dashboard.py` regenerado sin sincronizar con `plan`, `dashboard`, `navegador` y `servidor` OK; `comprobar.py android` OK (sin cambios en la app nativa; sus 7 avisos son de antes). Pendiente: vista en la pestaña Plan del dashboard del usuario tras «pásalo».
- **Commit:** pendiente (spec 0072).

## 2026-12-01 — Semana del 14/12 como «Competición» (sin spec)
- **Qué:** la fase de la semana 4 (14/12, la del 12K y la de más km de diciembre) pasa de «Recuperación» a «Competición».
- **Por qué:** la etiqueta venía del plan antiguo y no cuadraba con la carga; además, con «Recuperación» el Resumen habría dicho esa semana que tocaba recuperar.
- **Ficheros:** plan en Supabase (`semanas.4`), `CHANGELOG.md`.
- **Verificación:** `plan` y `coherencia` OK; dashboard regenerado sin sincronizar con `dashboard`, `navegador` y `servidor` OK.
- **Commit:** pendiente (sin spec).

## 2026-12-01 — Martes de DIF suave en vez de yoga (sin spec)
- **Qué:** los martes del 8/12 al 30/3 pasan a DIF suave. En diciembre, con la clase elegida del calendario de DIF (8 y 22: GAP; 15 y 29: FULLBODY, con poco peso) y las que se evitan; desde enero, «DIF suave: clase por confirmar». Sin trote después (al día siguiente está el club) y yoga opcional en casa. `textos.semana_tipo`, las tarjetas «Semana tipo» y «Fuerza y DIF» de Plan y el campo de fuerza de las semanas, al día.
- **Ajuste del mismo día:** el usuario elige TRIDIF (sala B) el 8/12 y no puede ir el 22 ni el 29, que pasan a descanso con estiramientos opcionales. El 15/12 se queda con FULLBODY. Después, el 22 (yoga y Pilates por la mañana) y el 29 (Pilates) quedan sin gym porque el usuario está en Granollers; el Pilates del jueves 24 y 31 pasa a esos martes y el 24 y el 31 quedan de descanso.
- **Por qué:** el usuario quiere ir a DIF todos los martes, aunque sea suave.
- **Ficheros:** plan en Supabase (`dias` de los martes, `semanas` 7 a 18, `textos.semana_tipo`, `textos.claves`), `CHANGELOG.md`.
- **Verificación:** `plan` y `coherencia` OK; dashboard regenerado sin sincronizar con `dashboard`, `navegador` y `servidor` OK; en el navegador, Plan con la semana tipo nueva y la Agenda sin el yoga de los martes, sin errores en consola.
- **Commit:** pendiente (sin spec).

## 2026-12-01 — Cuarto día de carrera: trote después del gym del viernes (sin spec)
- **Qué:** los viernes del 4/12 al 26/3 pasan a gym/DIF con trote suave después (4 km; 3 en descarga, afinado y antes de carreras o de la tirada clave). Km de las semanas 2 a 18 recalculados (pico de 37). `textos.semana_tipo`, la tarjeta «Semana tipo» de Plan y la tabla «Cómo se reparten» del artículo de entrenamientos dicen que se corre 4 días. El miércoles sigue siendo del club.
- **Por qué:** el usuario puede correr 4 días y suele trotar después de DIF.
- **Ficheros:** plan en Supabase (`dias` de los viernes, `semanas` 2 a 18, `textos.semana_tipo`, `textos.claves`, `textos.articulos`), `CHANGELOG.md`.
- **Verificación:** `plan` y `coherencia` OK; dashboard regenerado sin sincronizar con `dashboard`, `navegador` y `servidor` OK; en el navegador, Plan con la semana tipo de 4 días y sin errores en consola.
- **Commit:** pendiente (sin spec).

## 2026-12-01 — Rodajes hasta la media con cuestas, club los miércoles y gym por confirmar (sin spec)
- **Qué:** en `dias`, del 4/1 al 3/4: lunes de rodaje con cuestas cortas o subidas largas a esfuerzo de media; miércoles reservados al club como «Club: sesión por desbloquear» (en lila); sábados de tirada larga, algunas empezando en subida (la clave del 13/03, con 5 km) o acabando a ritmo de media; martes yoga, jueves Pilates, viernes «Gym: por confirmar» y domingo descanso. Semanas 7 a 19 con km, tirada, sesión clave y calidad recalculados. `textos.semana_tipo`, `textos.bloques`, las tarjetas de Plan (`claves`: fuera los ciclos A/B, nueva «Cuestas») y el artículo de los entrenamientos clave (cuestas y club en lugar de umbral y VO2máx).
- **Por qué:** la Media de Madrid empieza con unos 5 km de subida y el plan no tenía cuestas; los miércoles los publica el club cada mes y los días de gym aún no se saben.
- **Ficheros:** plan en Supabase (`dias`, `semanas` 7 a 19, `textos.semana_tipo`, `textos.bloques`, `textos.claves`, `textos.articulos`), `CHANGELOG.md`.
- **Verificación:** `plan` y `coherencia` OK; dashboard regenerado sin sincronizar con `dashboard`, `navegador` y `servidor` OK; en el navegador, Plan con la semana tipo nueva y Artículos con las fechas de cuestas, sin errores en consola.
- **Commit:** pendiente (sin spec).

## 2026-12-01 — Todo pensado para la Media Maratón de Madrid, en CLAUDE.md (sin spec)
- **Qué:** sección «Objetivo de la temporada» en `CLAUDE.md`: cada sesión, análisis y propuesta se valora por lo que aporta a la Media Maratón de Madrid del 4/4/2027; las carreras intermedias son preparación. El objetivo de tiempo se sigue leyendo de `textos.objetivo`, sin copiarlo.
- **Por qué:** lo pide el usuario en el chat.
- **Ficheros:** `CLAUDE.md`, `ARQUITECTURA.md`, `docs/fuente/ficheros.json`, `docs/ingenieria-inversa.html`, `CHANGELOG.md`.
- **Verificación:** `docs/generar.py` y `comprobar.py specs` OK.
- **Commit:** pendiente (sin spec).

## 2026-12-01 — Pista de diciembre sin paso de técnica (sin spec)
- **Qué:** las cinco sesiones de pista quedan con calentamiento hasta LAP, las series y enfriamiento hasta LAP; la técnica de carrera va dentro del calentamiento y deja de ser un paso propio. Se borran en Garmin las cinco antiguas y se suben, programan y envían al reloj las nuevas. En el plan, los miércoles de pista pierden el paso «Técnica de carrera».
- **Por qué:** el usuario no quiere pulsar LAP dos veces antes de las series.
- **Ficheros:** `scripts/entrenamientos/create_pista_diciembre.py`, `scripts/entrenamientos/huellas.json`, `scripts/entrenamientos/README.md`, `ARQUITECTURA.md`, `docs/fuente/ficheros.json`, `docs/ingenieria-inversa.html`, plan en Supabase (`dias` de los miércoles 2, 9, 16, 23 y 30/12), `CHANGELOG.md`.
- **Verificación:** pasos leídos de vuelta en Garmin (calentamiento LAP, series con su ritmo, enfriamiento LAP) y calendario de diciembre sin duplicados; `comprobar.py entrenamientos`, `plan` y `coherencia` OK; dashboard regenerado sin sincronizar.
- **Commit:** pendiente (sin spec).

## 2026-12-01 — Diciembre del plan igual que Villalba y que la pista cargada en Garmin (sin spec)
- **Qué:** en `dias`, del 2 al 31/12: miércoles con las cinco sesiones de pista cargadas en Garmin (pasos y tiempos), lunes y sábados de Villalba, martes yoga, jueves Pilates, viernes fuerza suave y domingos de descanso; se conservan el 10K de Alcobendas (13/12) y la Carrera 12K (19/12). Semanas 2 a 6 con sus km, tirada larga y sesión clave recalculados.
- **Por qué:** el usuario pidió que el dashboard tenga los cambios dictados en el chat y los entrenamientos ya puestos en Garmin.
- **Ficheros:** plan en Supabase (`dias` de diciembre y `semanas` 2 a 6), `CHANGELOG.md`.
- **Verificación:** `plan` y `coherencia` OK; dashboard regenerado sin sincronizar con `dashboard`, `navegador` y `servidor` OK; el servidor local sirve las sesiones nuevas.
- **Commit:** pendiente (sin spec).

## 2026-12-01 — X45 de movilidad del 30/11 y Strong de hoy en el plan (sin spec)
- **Qué:** en `dias` del plan, el 30/11 pasa a «Rodaje 4 km Z2 + X45 movilidad» (la clase de movilidad que Garmin guardó como «Fuerza») y el 1/12 a «Strong (fuerza) al 70 % por la tarde», con consejos: piernas moderadas por la pista del miércoles, yoga opcional y core o movilidad el viernes en vez de otra Strong.
- **Por qué:** sesiones contadas por el usuario en el chat.
- **Ficheros:** plan en Supabase (`dias.2026-11-30` y `dias.2026-12-01`), `CHANGELOG.md`.
- **Verificación:** `plan` y `coherencia` OK; dashboard regenerado sin sincronizar con `dashboard`, `navegador` y `servidor` OK y los textos nuevos en `dashboard.html`.
- **Commit:** pendiente (sin spec).

## 2026-12-01 — Sesiones de pista de diciembre en el reloj (sin spec)
- **Qué:** con confirmación del usuario, se subieron a Garmin, se programaron y se enviaron al reloj cinco sesiones de pista: 2/12 series mixtas (1500, 2×1000, 3×500, 4×400), 9/12 3×(1000+500+200), 16/12 6×1000, 23/12 test VAM y 30/12 8×500. Calentamiento, técnica de carrera y enfriamiento terminan al pulsar LAP; las series llevan ritmo objetivo (±5 s/km; el 200, ±10) y el tiempo de cada repetición en la descripción; el test VAM es un paso abierto sin ritmo, con el protocolo pendiente.
- **Por qué:** entrenamientos del club dictados en el chat; los ritmos salen de las últimas sesiones de pista (no de la predicción de Garmin) y el usuario los aprobó.
- **Ficheros:** `scripts/entrenamientos/create_pista_diciembre.py`, `scripts/entrenamientos/huellas.json`, `scripts/entrenamientos/README.md`, `ARQUITECTURA.md`, `docs/fuente/ficheros.json`, `docs/ingenieria-inversa.html`.
- **Verificación:** `comprobar.py entrenamientos` OK (huella guardada); antes de subir, sin entrenamientos programados en diciembre; después, los cinco leídos de Garmin con sus pasos, ritmos y fechas, y enviados al Forerunner 255.
- **Commit:** este (sin spec).

## 2026-11-30 — Reglas de revisión de pestañas y de «pásalo» (spec 0071)
- **Qué:** regla `revision-pestanas.md` («revisa todas las pestañas»: las 10, cruces fijos, contradicciones importantes y menores, sin cambiar nada) y regla `pasar-a-main.md` («pásalo»: ficheros uno a uno, PR mezclada en main, carpeta principal al día, regenerar y reiniciar el dashboard).
- **Por qué:** el usuario quiere que las dos cosas salgan siempre igual, en cualquier sesión.
- **Ficheros:** `.claude/rules/revision-pestanas.md`, `.claude/rules/pasar-a-main.md`, `CLAUDE.md`, `ARQUITECTURA.md`, README, `docs/fuente/reglas.json` y documentación.
- **Verificación:** `reglas`, `specs` y `docs`: OK.
- **Commit:** este (spec 0071).

## 2026-11-30 — Contradicciones entre pestañas (spec 0070)
- **Qué:** Nutrición enseña el plazo y el ritmo de peso del plan como «Plan: …» junto a la previsión calculada; el Resumen compara la predicción de la media con la de hace 90 días, como Forma; la tarjeta de ayer de la Agenda no dice «Hoy toca» si hoy ya hay actividad; Forma no enseña la tendencia de forma sin traducción.
- **Por qué:** revisión de las 10 pestañas a petición del usuario.
- **Ficheros:** `ui/nutricion.js`, `coach.py`, `ui/agenda.js`, `ui/forma.js`, spec 0070 y documentación.
- **Verificación:** `plan`, `coherencia`, `dashboard`, `navegador`, `servidor` y `android`: OK; Nutrición, Resumen, Agenda y Forma revisadas en escritorio y a 375 px sin scroll horizontal; el único 404 es `api/comidas` en el servidor estático.
- **Commit:** este (spec 0070).

## 2026-11-30 — Repasar siempre las actividades de los últimos 7 días (spec 0069)
- **Qué:** cada sincronización vuelve a bajar completas (resumen y detalle) las actividades de los últimos 7 días aunque no hayan cambiado, y el resumen dice cuántas ha repasado.
- **Por qué:** Garmin recalcula después datos de la actividad (VO2, carga, efecto aeróbico) que no llegaban a Supabase.
- **Ficheros:** `garmin_sync.py` (`VENTANA_REPASO`, `sincronizar_actividades()`, resumen), spec 0069 y documentación.
- **Verificación:** sincronización real: 9 actividades repasadas y guardadas de nuevo con su detalle, en 77 s; `plan`, `coherencia`, `dashboard`, `navegador` y `servidor`: OK.
- **Commit:** este (spec 0069).

## 2026-11-30 — VO2 máx. y predicciones de carrera por día (spec 0068)
- **Qué:** la sincronización descarga el VO2 máx. y las predicciones de carrera del último año por día (antes, por semana y por mes). Las gráficas de Forma tienen un punto por día y, con más de 60 valores, solo pintan la línea, en el dashboard y en la app nativa.
- **Por qué:** el VO2 que sube tras una carrera no se veía hasta que cambiaba el valor de la semana.
- **Ficheros:** `garmin_sync.py`, `datos_dashboard.py` (comentario), `build_dashboard.py`, `android/.../FormaPantalla.kt`, spec 0068 y documentación.
- **Verificación:** sincronización con series diarias en Supabase; `plan`, `coherencia`, `dashboard`, `navegador`, `servidor` y `android`: OK; Forma en escritorio y a 375 px sin scroll horizontal ni errores; el Resumen sigue dando el cambio en 8 semanas.
- **Commit:** este (spec 0068).

## 2026-11-30 — Media mañana en los menús de ejemplo (spec 0067)
- **Qué:** los tres menús de ejemplo (día duro, medio y suave) tienen una línea «Media mañana» entre el desayuno y la comida, en Nutrición y en «Qué comer hoy». Sin cambios en calorías ni macros.
- **Por qué:** lo pide el usuario.
- **Ficheros:** `ui/nutricion.js` (`MENUS_NUT`), spec 0067 y documentación.
- **Verificación:** `plan`, `coherencia`, `dashboard`, `navegador` y `servidor`: OK; Nutrición y Hoy revisadas en escritorio y a 375 px, sin scroll horizontal; el único 404 es `api/comidas` en el servidor estático.
- **Commit:** este (spec 0067).

## 2026-11-30 — Regla de revisión de la media (spec 0066)
- **Qué:** regla `revision-media.md`: al pedir «haz la revisión de la media», sincronizar sin borrar, leer actividades, parciales, recuperación, notas y plan, preguntar lo que falte, dar las señales y una recomendación sobre el objetivo, sin cambiar el plan.
- **Por qué:** el usuario quiere poder repetir la revisión siempre igual.
- **Ficheros:** `.claude/rules/revision-media.md`, `CLAUDE.md`, `ARQUITECTURA.md`, README y documentación.
- **Verificación:** `reglas`, `specs` y `docs`: OK.
- **Commit:** este (spec 0066).

## 2026-11-30 — Nuevo objetivo para la media (sin spec)
- **Qué:** cambia el objetivo de la media en `textos.objetivo`; los ritmos y textos que dependen de él se actualizan solos. Ajustada la estrategia del día de la carrera.
- **Por qué:** decisión del usuario.
- **Ficheros:** ninguno del código; plan de Supabase (`textos`, `dias`) con `plan_bd.py`.
- **Verificación:** `plan`, `coherencia`, `dashboard`, `navegador` y `servidor`: OK; sin restos del objetivo anterior en las pestañas revisadas.
- **Commit:** este (sin spec).

## 2026-11-30 — Vuelta a la versión de máximo 35 km (sin spec)
- **Qué:** del 04/01 al 28/03 se recupera la versión anterior al recorte (máximo 35 km) y una tirada de marzo sube a 15 km. Se conservan el ritmo de media, el terreno, la preparación de las tiradas y la fuerza. La semana de la media se queda con el afinado corto. Sustituye a «Menos kilómetros de enero a abril» salvo en esa última semana.
- **Por qué:** al comparar con el historial completo de Garmin, descargado desde enero con `garmin_sync.py --since` a petición del usuario, el recorte se había decidido mirando solo las últimas semanas.
- **Ficheros:** ninguno del código; plan de Supabase (`dias`, `semanas`) con `plan_bd.py`.
- **Verificación:** ensayo previo; 36 escrituras validadas; `coherencia`: OK; revisado en el navegador en escritorio y 375 px.
- **Commit:** este (sin spec).

## 2026-11-30 — Ritmo de media, fuerza fija y preparación de las tiradas (sin spec)
- **Qué:** tres tiradas acaban a ritmo de media dentro de la misma distancia y otras tres van por terreno ondulado; las tiradas de enero a marzo indican hidratación, geles y ropa; de enero a marzo, fuerza los martes (moderada o ligera según la semana) y jueves ligera y opcional. Actualizados semanas, semana tipo y claves. Los kilómetros no cambian.
- **Por qué:** ajustes propuestos al analizar el plan y aprobados por el usuario.
- **Ficheros:** ninguno del código; plan de Supabase (`dias`, `semanas`, `textos`) con `plan_bd.py`.
- **Verificación:** ensayo previo sin cambios de kilómetros; 50 escrituras validadas; `plan`, `coherencia`, `dashboard`, `navegador` y `servidor`: OK; revisado en el navegador.
- **Commit:** este (sin spec).

## 2026-11-30 — Un día de diciembre pasa a opcional (sin spec)
- **Qué:** la clase del 06/12 queda marcada como opcional. El resto de esas semanas se mantiene.
- **Por qué:** decisión del usuario.
- **Ficheros:** ninguno del código; plan de Supabase (`dias`) con `plan_bd.py`.
- **Verificación:** `plan` y `coherencia`: OK.
- **Commit:** este (sin spec).

## 2026-11-30 — Pestaña Artículos (spec 0065)
- **Qué:** pestaña nueva con explicaciones del plan; primer artículo, «Los cuatro entrenamientos clave», con las fechas sacadas del calendario. Los artículos viven en el plan (`textos.articulos`), con validación. El menú se pliega por debajo de 1100 px.
- **Por qué:** el usuario quiere poder releer las explicaciones en el dashboard.
- **Ficheros:** `ui/articulos.js`, `build_dashboard.py`, `comprobar.py`, `plan_bd.py`, `android/paridad.json`, reglas, README, ARQUITECTURA y documentación; artículo en el plan de Supabase.
- **Verificación:** validaciones probadas con artículos mal formados; navegador en escritorio y 375 px; comprobaciones en OK. La app nativa no tiene la pestaña.
- **Commit:** este (spec 0065).

## 2026-11-30 — Agenda de comidas del día (spec 0064)
- **Qué:** tarjeta «Mi agenda de comidas» en Nutrición: apuntar por momento del día, corregir, borrar y consultar días anteriores. Tabla `comidas` en Supabase y `api/comidas` en el programa del ordenador.
- **Por qué:** el usuario quiere anotar lo que come cada día.
- **Ficheros:** `db/0064_comidas.sql`, `db/esquema_supabase.sql`, `ui/comidas.js`, `build_dashboard.py`, `notas_local.py`, `docs/openapi.json`, `android/paridad.json`, regla de privacidad, README, ARQUITECTURA y documentación.
- **Verificación:** permisos de la tabla consultados; API probada con apuntes inventados (y borrados) y con peticiones no válidas o de otro origen; navegador en escritorio y 375 px; comprobaciones en OK. La app nativa no tiene la tarjeta.
- **Commit:** este (spec 0064).

## 2026-11-30 — Todas las pestañas coherentes con el plan (spec 0063)
- **Qué:** las semanas sin déficit salen de las carreras del plan (corrige una semana de carrera con déficit y otra sin carrera tratada como tal); una sola fase por semana y los tramos como «bloques»; el Resumen nombra el día real de la sesión clave; color para todas las fases; objetivos, bloques, semana tipo y periodos sin déficit pasan al plan en Supabase; comprobación `comprobar.py coherencia`, en cada generación y con aviso en el dashboard del ordenador; aviso cuando hay que reiniciar el programa; regla `coherencia.md`. `datos.json` pasa al formato 15.
- **Por qué:** parte de lo que decían las pestañas estaba escrito en el código y no cambiaba con el plan.
- **Ficheros:** `ui/` (`plan.js`, `nutricion.js`, `forma.js`, `exportar_app.js`, `comprobar_coherencia.js`), `build_dashboard.py`, `coach.py`, `comprobar.py`, `datos_dashboard.py`, `notas_local.py`, `plan_bd.py`, app nativa, reglas, `CLAUDE.md`, documentación; textos nuevos en el plan de Supabase.
- **Verificación:** seis contradicciones provocadas y detectadas; nueve pestañas revisadas en el navegador; aviso visto a 375 px; comprobaciones en OK. La app nativa no se ha compilado.
- **Commit:** este (spec 0063).

## 2026-11-30 — Días de club en lila en el calendario (spec 0062)
- **Qué:** en el calendario de la pestaña Plan, los días de club llevan borde y fondo lila fuerte, la palabra «CLUB» y una entrada en la leyenda, en la web, la APK y la app nativa (`datos.json` pasa al formato 14). El texto «Semana tipo» refleja que el viernes no se corre todas las semanas.
- **Por qué:** el usuario quiere tener presentes esos entrenamientos.
- **Ficheros:** `ui/plan.js`, `build_dashboard.py`, `ui/exportar_app.js`, `Datos.kt`, `PlanPantalla.kt`, `ARQUITECTURA.md`, documentación.
- **Verificación:** navegador en escritorio (claro) y 375 px (oscuro): los días con «club» del título en lila y ningún otro, sin errores de consola ni scroll horizontal; `plan`, `dashboard`, `navegador`, `servidor` y `android`: OK. La app nativa no se ha compilado.
- **Commit:** este (spec 0062).

## 2026-11-30 — Menos kilómetros de enero a abril (sin spec)
- **Qué:** del 04/01 al 04/04 el máximo semanal baja de 35 a 31 km y el afinado descarga antes. Se acortan rodajes, algunas semanas quedan con 3 salidas, se acortan las dos tiradas largas posteriores al pico y en la semana de la media el ritmo de carrera pasa al miércoles con menos volumen. El resto de sesiones de calidad y la tirada clave se mantienen. Diciembre no cambia. Actualizadas las semanas, el detalle de la semana 19 y la clave «Semana tipo».
- **Por qué:** al usuario le pareció demasiado volumen y pidió cargar la versión corregida.
- **Ficheros:** ninguno del código; plan de Supabase (`dias`, `semanas`, `detalle`, `textos`) con `plan_bd.py`.
- **Verificación:** ensayo previo con la suma de cada semana cuadrada; `plan_bd.py` validó cada escritura; generación con plan, dashboard, navegador y servidor en OK.
- **Commit:** este (sin spec).

## 2026-11-30 — Plan de la media rehecho en 9 ciclos de 14 días (sin spec)
- **Qué:** del 30/11 al 04/04 el plan se sustituye entero: semanas A (club el miércoles) y B (una sesión dura y otra ligera), tres test VAM, tirada clave el 13/03 y taper. En diciembre mandan las clases, con 3 días de carrera y la 12K como entrenamiento; del 21/12 al 03/01, 3 salidas flexibles. Fuera la MiniTragamillas; la Carrera de la Primavera deja de ser provisional. Se actualizan semanas, detalle de calidad, ritmos, claves y el objetivo de la media (también en el Resumen, la pestaña Plan, Forma y los textos de la app nativa), y el título de la tarjeta pasa a «Claves del plan».
- **Por qué:** el usuario pidió revisar el plan desde cero y aprobó la propuesta con diciembre adaptado.
- **Ficheros:** plan de Supabase (con `plan_bd.py`), `coach.py`, `build_dashboard.py`, `ui/plan.js`, `android/paridad.json`, `PlanPantalla.kt`, `FormaPantalla.kt`.
- **Verificación:** ensayo previo con los 126 días y los km de cada semana cuadrados; `plan`, `dashboard`, `navegador`, `servidor`, `android` y `docs`: OK. La app nativa no se ha compilado.
- **Commit:** este (sin spec).

## 2026-11-30 — Ciclos de carrera 2 a 10 hasta la media maratón (sin spec)
- **Qué:** del 14/12 al 04/04 el plan pasa a los ciclos que dio el usuario, con sus días, sesiones y tiempos. Cambios acordados para los choques: la 12K del 19/12 hace de tirada larga (antes activación corta y después descanso) y el test VAM del 23/12 sustituye a las cuestas, con el rodaje del día anterior recortado. El ciclo 1 se queda recortado. Semanas 4 a 19 recalculadas y detalle de calidad actualizado.
- **Por qué:** es el plan de carrera del usuario; pidió que se decidiera cómo resolver los choques.
- **Ficheros:** ninguno del código; plan de Supabase (`dias`, `semanas`, `detalle`) con `plan_bd.py`.
- **Verificación:** ensayo previo sin huecos entre fechas; `plan_bd.py` validó cada escritura; generación con plan, dashboard, navegador y servidor en OK.
- **Commit:** este (sin spec).

## 2026-11-30 — Ciclo 1 de carrera (30/11–13/12) con los kilómetros recortados (sin spec)
- **Qué:** las sesiones del 30/11 al 13/12 pasan al ciclo de 14 días que dio el usuario, con sus mismos días y tipos de sesión y tiempos recortados: unos 23 km la primera semana y 20 km la de Alcobendas. Semanas y detalle de las semanas 2 y 3 actualizados.
- **Por qué:** el ciclo original subía demasiado el volumen respecto a las semanas anteriores y el usuario pidió adaptarlo sin subir kilómetros.
- **Ficheros:** ninguno del código; plan de Supabase (`dias`, `semanas`, `detalle`) con `plan_bd.py poner`.
- **Verificación:** `plan_bd.py` validó los cambios; suma de km por semana comprobada; generación con plan, dashboard, navegador y servidor en OK.
- **Commit:** este (sin spec).

## 2026-11-30 — El test VAM vuelve al 23 de diciembre (sin spec)
- **Qué:** se restaura el test VAM de 6 minutos del miércoles 23/12 y la semana 5 vuelve a indicarlo como sesión clave (5 km). El resto de días del 21 al 31 sigue sin plan.
- **Por qué:** se quitó al marcar esos días como «Fuera» sin avisar; el usuario pidió mantenerlo.
- **Ficheros:** ninguno del código; plan de Supabase (`dias`, `semanas`) con `plan_bd.py poner`.
- **Verificación:** `plan_bd.py` validó los cambios; generación con plan, dashboard, navegador y servidor en OK.
- **Commit:** este (sin spec).

## 2026-11-30 — Regla para apuntar el peso y la báscula (spec 0061)
- **Qué:** regla nueva `.claude/rules/peso.md`, siempre activa: el peso o la báscula se apuntan con `datos_bd.py bascula` (fecha de hoy por defecto), enseñando antes cómo se ha leído cada valor, preguntando ante cambios grandes y regenerando sin sincronizar; los valores no van a ningún fichero del proyecto.
- **Por qué:** que cada medición se apunte igual sin tener que explicarlo cada vez.
- **Ficheros:** `.claude/rules/peso.md`, `CLAUDE.md`, `ARQUITECTURA.md`, `docs/fuente/reglas.json`, `docs/fuente/historial.json`, `docs/generar.py` (la prueba de la spec 0001 cuenta al menos 7 reglas), `docs/criterios.md`, `docs/ingenieria-inversa.html`, spec 0061.
- **Verificación:** `docs/generar.py` y `comprobar.py reglas`, `docs` y `specs` en OK.
- **Commit:** este (spec 0061).

## 2026-11-30 — Calendario de diciembre con cargas reguladas (sin spec)
- **Qué:** sesiones del 1 al 20 de diciembre dictadas por el usuario (clases del gimnasio, rodaje de 8 km, 10K Alcobendas y Carrera 12K), cada una con su intensidad y consejos para regular la carga; del 21 al 31, «Fuera (sin plan)». Carrera nueva «Carrera 12K» (19/12) y semanas 2 a 5 con sus km, clave y fase.
- **Por qué:** el usuario ha fijado su calendario de diciembre y estará fuera desde el 21.
- **Ficheros:** ninguno del código; plan de Supabase (`dias`, `semanas`, `carreras`) con `plan_bd.py poner`.
- **Verificación:** `plan_bd.py` validó cada cambio; generación con plan, dashboard, navegador y servidor en OK.
- **Commit:** este (sin spec).

## 2026-11-30 — Pestaña Peso con la báscula (spec 0060)
- **Qué:** tabla nueva `bascula` en Supabase (composición corporal por día, RLS sin políticas), comandos `bascula`, `basculas` y `quitar-bascula` en `datos_bd.py` (el peso se copia como pesaje a mano), `PL.bascula` y pestaña nueva **Peso** (`renderPs`, cálculos en `ui/peso.js`): última medición con la diferencia de cada valor respecto a la anterior, próxima revisión de los lunes, gráficas e historial. Primera medición apuntada.
- **Por qué:** la báscula da mucho más que el peso y el usuario quiere revisarlo cada lunes.
- **Ficheros:** `db/0060_bascula.sql`, `db/esquema_supabase.sql`, `datos_bd.py`, `datos_dashboard.py`, `build_dashboard.py`, `ui/peso.js`, `android/paridad.json` (tarjetas `pendiente`), spec 0060, README, ARQUITECTURA, `docs/fuente/`, `docs/criterios.md` e `ingenieria-inversa.html`.
- **Verificación:** tabla con RLS, sin políticas ni permisos públicos; el CLI rechaza campos desconocidos, valores fuera de rango y fechas futuras; dashboard, navegador, apk, android (aviso por las tarjetas pendientes), connectiq, reglas, specs y docs en OK; pestaña vista en escritorio y a 375 px en oscuro sin errores ni scroll horizontal, y con una segunda medición de prueba (solo en el navegador) para las diferencias y las gráficas.
- **Commit:** este (sin spec).

## 2026-11-29 — App del reloj en Connect IQ (spec 0059, en curso)
- **Qué:** carpeta nueva `connectiq/` con la app «Plan» en Monkey C para el Forerunner 255: vista rápida con la sesión de hoy y, al abrirla, Hoy, Resumen, Semana (con pasos), Carreras y Forma. `build_dashboard.py` escribe sus datos (`datos_reloj()`) recortando `datos.json` de la app nativa; `connectiq/compilar.ps1` la compila a mano; comprobación nueva `comprobar.py connectiq` y regla `connectiq.md`.
- **Por qué:** ver el plan y el Resumen en el reloj sin sacar el móvil.
- **Ficheros:** `connectiq/`, `build_dashboard.py`, `comprobar.py`, `.gitignore`, reglas `connectiq.md` y `lanzadores.md`, `CLAUDE.md`, README, ARQUITECTURA, `docs/fuente/` y `docs/generar.py`.
- **Verificación:** `connectiq`, `reglas`, `specs` y `docs` en OK; datos generados (35 días, 16,6 KB); `compilar.ps1` sin SDK avisa y sale con 3; con el SDK 9.3.0 compila sin errores ni avisos para `fr255` y `fr255m`. Simulador: vista rápida del 255 (6,8 de 59,9 KB) y pantalla Hoy. Instalada en el reloj por el usuario: funciona. Sin comprobar en el reloj los casos sin datos (CA6).
- **Commit:** este (sin spec).

## 2026-11-29 — El botón de sincronizar pasa a ser flotante (spec 0058)
- **Qué:** el botón «Sincronizar con Garmin» deja el pie y pasa a ser un botón redondo azul fijo abajo a la derecha, en todas las pestañas, con los mensajes en un globo encima.
- **Por qué:** al pie, con letra pequeña, no se encontraba.
- **Ficheros:** `build_dashboard.py`, `comprobar_navegador.js`, spec 0058, README, skill `dashboard-al-dia`, ARQUITECTURA y documentación.
- **Verificación:** `plan`, `dashboard`, `navegador` y `servidor` en OK; a mano, botón visto en escritorio y a 375 px con el tema oscuro, sin scroll horizontal, y aviso de `garmin_login.py` sin sesión.
- **Commit:** este (sin spec).

## 2026-11-29 — Sincronizar con Garmin desde el dashboard (spec 0058)
- **Qué:** botón «Sincronizar con Garmin» al pie del dashboard servido en el ordenador. Ejecuta `garmin_sync.py` y `garmin_details.py` mediante la ruta nueva `POST api/sincronizar` de `notas_local.py`, enseña el resumen de recuentos y vuelve a leer los datos. Solo una a la vez, con un límite de 10 minutos, sin argumentos de la petición y sin borrar actividades. Comprobación nueva `comprobar.py servidor`.
- **Por qué:** recargar no traía los datos nuevos de Garmin si antes no se sincronizaba en una terminal (pendiente 0049/B1).
- **Ficheros:** `notas_local.py`, `build_dashboard.py`, `comprobar.py`, `comprobar_navegador.js`, `docs/openapi.json`, regla `privacidad.md`, skill `dashboard-al-dia`, README, ARQUITECTURA y documentación.
- **Verificación:** `plan`, `dashboard`, `navegador` y `servidor` en OK; a mano, sin sesión de Garmin (aviso de `garmin_login.py`), dos a la vez (409) y una sincronización real con el resumen y la página releída; a 375 px sin scroll horizontal y con el tema oscuro.
- **Commit:** este (sin spec).

## 2026-11-29 — Los datos pertenecen a un usuario con roles (spec 0057)
- **Qué:** tablas de usuarios, roles y la relación entre ambos; un usuario con `ROLE_USER` y `ROLE_RUNNER`; todo lo guardado es suyo, y el programa lee y escribe solo lo del usuario activo. Sin inicio de sesión; los roles no dan ni quitan permisos.
- **Por qué:** base para un futuro inicio de sesión.
- **Ficheros:** `db/0057_usuarios.sql`, `db/0057_deshacer.sql`, `db/esquema_supabase.sql`, `plan_bd.py`, `datos_bd.py`, `notas_local.py`, `.env.example`, regla `privacidad.md` y documentación.
- **Verificación:** ensayo de la migración y de la vuelta atrás sin guardar; aplicada con las mismas filas y el mismo contenido en las ocho tablas; prueba con un segundo usuario deshecha; instalación nueva igual que la base migrada; sincronización, nota de prueba creada, cambiada y borrada, `plan`, `dashboard` y `navegador` en OK.
- **Commit:** este (sin spec).

## 2026-11-29 — El plan sin contradicciones (spec 0056)
- **Qué:** ritmos de las carreras coherentes con 2:10; kilómetros reales de dos miércoles de abril y un rodaje opcional que ya no cuenta como día duro; textos y fases corregidos; las frases que anuncian otro día toman la sesión real; el Resumen solo habla de lo que queda.
- **Por qué:** una revisión de las 22 semanas encontró textos que contradecían el calendario y ritmos incompatibles entre sí.
- **Ficheros:** `ui/plan.js`, `ui/nutricion.js`, `ui/exportar_app.js`, `build_dashboard.py`, `coach.py`, `comprobar.py`, regla `plan.md` y documentación; plan en Supabase (textos, semanas 19 y 21, detalle 21 y los días 29/11 y 7/4).
- **Verificación:** ensayo con una copia del plan; después, 13 comprobaciones sobre todos los días con el plan real y 10 del Resumen con fechas fijas; `plan`, `dashboard`, `navegador`, `apk` y `android` en OK; la app nativa compila (no instalada ni vista en un móvil). Valores anteriores en `garmin.plan_historial`.
- **Commit:** este (sin spec).

## 2026-11-29 — Zapatillas, estado de entrenamiento y técnica de carrera (spec 0055)
- **Qué:** tres tarjetas nuevas en Forma (zapatillas, estado de entrenamiento y equilibrio de carga), con la fecha del dato, y cuatro datos de técnica en la ficha de cada actividad. Igual en la app nativa (`datos.json`, formato 13). La sincronización pide zapatillas y estado solo con consultas de lectura.
- **Por qué:** estaban en la cuenta de Garmin o ya guardados y no se veían.
- **Ficheros:** `garmin_sync.py`, `datos_bd.py`, `datos_dashboard.py`, `build_dashboard.py`, `ui/forma.js`, `ui/actividad.js`, `ui/exportar_app.js`, `Datos.kt`, `FormaPantalla.kt`, `FichaActividad.kt`, `paridad.json` y documentación.
- **Verificación:** 10 pruebas de sincronización simulada y 10 de la interfaz; sincronización real; navegador en escritorio, 375 px y oscuro; `dashboard`, `navegador`, `android` y `apk` en OK; la app nativa compila (no instalada ni vista en un móvil).
- **Commit:** este (sin spec).

## 2026-11-29 — Calendario de comidas en Nutrición (spec 0054)
- **Qué:** calendario por meses con el tipo de cada día; al pulsar un día se ve su comida. Sustituye a «Hoy» y «Esta semana» de Nutrición. Igual en la app nativa (`datos.json`, formato 12). Además, la tabla de «Gasto y pérdida prevista» ya no provoca scroll horizontal en el móvil.
- **Por qué:** no se podía ver la comida de otro día. El scroll horizontal ya existía.
- **Ficheros:** `ui/nutricion.js`, `build_dashboard.py`, `ui/exportar_app.js`, `Datos.kt`, `NutricionPantalla.kt`, `paridad.json` y documentación.
- **Verificación:** 12 pruebas del calendario; navegador con ratón y teclado, 375 px y oscuro, y las 8 pestañas sin scroll horizontal; `dashboard`, `navegador`, `android` y `apk` en OK; la app nativa compila (no instalada ni vista en un móvil).
- **Commit:** este (sin spec).

## 2026-11-29 — Hoy enseña qué comer (spec 0053)
- **Qué:** tarjeta «Qué comer hoy» con el menú de ejemplo del tipo de día, calorías y macronutrientes y enlace a Nutrición; menú nuevo para el día medio y títulos de los menús sin día de la semana. Igual en la app nativa (`datos.json`, formato 11).
- **Por qué:** para saber qué comer había que ir a Nutrición, y no había menú para el día medio.
- **Ficheros:** `ui/nutricion.js`, `build_dashboard.py`, `ui/exportar_app.js`, `Datos.kt`, `HoyPantalla.kt`, `App.kt`, `paridad.json` y documentación.
- **Verificación:** 10 pruebas de `comidaDeHoy()`; navegador en escritorio, 375 px y oscuro; `dashboard`, `navegador`, `android` y `apk` en OK; la app nativa compila (no instalada ni vista en un móvil).
- **Commit:** este (sin spec).

## 2026-11-29 — Hoy dice de cuándo son sus datos y enseña la sesión (spec 0052)
- **Qué:** «hoy» y «anoche» solo salen con datos del día; sin señales de hoy, la recuperación dice «Sin datos de hoy»; se muestra la última sincronización con Garmin y la tarjeta «Qué hacer». Igual en la app nativa (`datos.json`, formato 10).
- **Por qué:** se enseñaban datos de otro día como si fueran de hoy y, sin datos, podía recomendar entrenar como estaba previsto.
- **Ficheros:** `ui/salud.js`, `build_dashboard.py`, `datos_bd.py`, `datos_dashboard.py`, `notas_local.py`, `ui/exportar_app.js`, `Datos.kt`, `HoyPantalla.kt`, `paridad.json` y documentación.
- **Verificación:** 15 pruebas de `ui/salud.js` con datos inventados; navegador en escritorio, 375 px y oscuro; `dashboard`, `navegador`, `android` y `apk` en OK; la app nativa compila (no instalada ni vista en un móvil).
- **Commit:** este (sin spec).

## 2026-11-29 — La sincronización recoge cambios y huecos (spec 0051)
- **Qué:** actualiza las actividades de los últimos 30 días que hayan cambiado, avisa de las borradas en Garmin (solo las borra con `--borrar-eliminadas`), repasa 7 días, rellena los huecos diarios de los últimos 90 y reintenta los apartados que falten en el detalle.
- **Por qué:** lo ya guardado no se volvía a leer y un fallo suelto podía quedarse sin reintentar.
- **Ficheros:** `garmin_sync.py`, `garmin_details.py`, `datos_bd.py`, skill `dashboard-al-dia`, README, ARQUITECTURA y documentación.
- **Verificación:** 17 pruebas con Garmin y base de datos simulados; SQL nuevo con una fila ficticia en una transacción deshecha; dos sincronizaciones reales seguidas en `Sync OK` sin actividades actualizadas; generación con `dashboard: OK` y `navegador: OK`.
- **Commit:** este (sin spec).

---

## 2026-11-28 — OpenAPI y Swagger de la API local (spec 0050)
- **Qué:** `docs/openapi.json` describe en OpenAPI 3.1 todo lo que atiende `notas_local.py`, y el programa sirve Swagger UI en `api/docs` desde una copia local (`ui/vendor/swagger-ui/`). `comprobar.py docs` exige que la descripción y las rutas coincidan.
- **Por qué:** lo pediste: ver y probar la API sin leer el código ni usar `curl`.
- **Ficheros:** `docs/openapi.json`, `ui/vendor/swagger-ui/`, `.gitattributes`, `notas_local.py`, `comprobar.py`, regla `privacidad.md`, README, ARQUITECTURA e ingeniería inversa.
- **Verificación:** los criterios de la spec, en `docs/criterios.md`.
- **Commit:** este (sin spec).

## 2026-11-28 — README sin la sección «Tener al día el programa» (sin spec)
- **Qué:** se quita la sección y la fila de «Si algo falla» que la citaba pasa a decir que se vuelva a abrir el dashboard.
- **Por qué:** lo pediste; ya la habías quitado en tu copia.
- **Ficheros:** `README.md`, `CHANGELOG.md`.
- **Verificación:** `comprobar.py specs` OK.
- **Commit:** este (sin spec).

## 2026-11-28 — El dashboard se lee de Supabase al abrirlo (spec 0049)
- **Qué:** `datos_dashboard.py` calcula los datos; `notas_local.py` sirve la página con los datos del momento (y `api/datos`), recalculando solo si algo cambió; `build_dashboard.py` queda para la copia estática, las apps y las comprobaciones.
- **Por qué:** lo pediste: con todo en Supabase no debería hacer falta regenerar para ver un cambio.
- **Ficheros:** `datos_dashboard.py`, `build_dashboard.py`, `notas_local.py`, `docs/generar.py`, reglas, skill, README, ARQUITECTURA, CLAUDE.md e ingeniería inversa.
- **Verificación:** los criterios de la spec, en `docs/criterios.md`.
- **Commit:** este (sin spec).

## 2026-11-28 — Plan rehecho tras el análisis (spec 0048)
- **Qué:** objetivo único de 2:10 con ritmos coherentes; los miércoles muestran la sesión del plan con sus km; pico de 42 km con 4 días de carrera; lunes de funcional suave para no pasar de 3 días exigentes; textos de la pestaña Plan al día.
- **Por qué:** el análisis encontró objetivos y ritmos contradictorios, series ocultas y demasiada carga.
- **Ficheros:** `ui/plan.js`, `build_dashboard.py`, `comprobar.py`, regla `plan.md`, ARQUITECTURA e ingeniería inversa; plan en Supabase.
- **Verificación:** los criterios de la spec, en `docs/criterios.md`.
- **Commit:** este (sin spec).

## 2026-11-28 — Reparto de los km de la semana entre los días (spec 0047)
- **Qué:** el miércoles recibe los km restantes, hay un cuarto rodaje el viernes de la semana 6 a la 18 y la tirada no se sustituye por bici. Ajustada la semana del 30/11.
- **Por qué:** los días no sumaban el total semanal.
- **Ficheros:** `ui/plan.js`, ARQUITECTURA e ingeniería inversa; plan en Supabase.
- **Verificación:** los criterios de la spec, en `docs/criterios.md`.
- **Commit:** este (sin spec).

## 2026-11-28 — Plan reestructurado hasta la media maratón, con test VAM (sin spec)
- **Qué:** nuevos totales y tiradas de las semanas del 30/11 al 29/03, sin repetir tirada en semanas seguidas y con pico de 37 km. La semana del 21/12 queda con 4 días de carrera y el test VAM el 23. Actualizados dos textos fijos de la pestaña Plan.
- **Por qué:** cambio de plan aprobado en el chat.
- **Ficheros:** ninguno del programa; el plan está en Supabase. `CHANGELOG.md`.
- **Verificación:** validación del plan al guardar; dashboard regenerado con las comprobaciones OK.
- **Commit:** este (sin spec).

## 2026-11-28 — Un solo skill: dashboard-al-dia (spec 0046)
- **Qué:** nuevo skill que trae el código, sincroniza Garmin, regenera, comprueba y abre el dashboard, sin compilar las apps. Se borran los nueve anteriores y sus referencias.
- **Por qué:** lo pediste.
- **Ficheros:** `.claude/skills/`, `.claude/rules/`, `CLAUDE.md`, README, ARQUITECTURA, `scripts/entrenamientos/README.md` e ingeniería inversa.
- **Verificación:** los criterios de la spec, en `docs/criterios.md`.
- **Commit:** este (sin spec).

## 2026-11-28 — Los mismos km previstos en todas las pestañas (spec 0045)
- **Qué:** Hoy, Agenda, Plan y la app nativa usan el total semanal del plan, como el Resumen. La semana del 23 al 29 pasa a 20 km con tirada de 12.
- **Por qué:** los km no coincidían entre pestañas.
- **Ficheros:** `ui/plan.js`, `ui/agenda.js`, `build_dashboard.py`, `android/` (`HoyPantalla.kt`, `PlanPantalla.kt`), ARQUITECTURA e ingeniería inversa; plan en Supabase.
- **Verificación:** los criterios de la spec, en `docs/criterios.md`.
- **Commit:** este (sin spec).

## 2026-11-28 — Guía de arranque en el README (spec 0044)
- **Qué:** el README explica qué ejecutar cada día, cómo actualizar el programa, la primera puesta en marcha y los fallos habituales. Se descarta 0043/B1.
- **Por qué:** lo pediste.
- **Ficheros:** `README.md`, specs, criterios e ingeniería inversa.
- **Verificación:** nombres de ficheros y comandos revisados contra el código; `comprobar.py specs` OK.
- **Commit:** este (sin spec).

## 2026-11-28 — Hoy pasa a la sesión de mañana (spec 0043)
- **Qué:** con lo de hoy hecho, la primera tarjeta de Hoy muestra la sesión de mañana y lista las actividades de hoy. También en la app nativa.
- **Por qué:** el cambio estaba en otra rama y no había llegado a `main`.
- **Ficheros:** `ui/plan.js`, `build_dashboard.py`, `ui/exportar_app.js`, `android/` (`Datos.kt`, `HoyPantalla.kt`, `App.kt`), ARQUITECTURA e ingeniería inversa.
- **Verificación:** los criterios de la spec, en `docs/criterios.md`.
- **Commit:** este (sin spec).

## 2026-11-28 — Pestaña Notas (spec 0042)
- **Qué:** pestaña Notas tipo agenda. En el ordenador se crean, editan y borran notas, guardadas en Supabase por `notas_local.py`, sin cuentas. El dashboard se abre con `Abrir dashboard.bat`. En las apps la pestaña lo explica. Se copiaron las anotaciones de «Suplementos y agua» del 24 al 27.
- **Por qué:** lo pediste; se descartó el inicio de sesión.
- **Ficheros:** `notas_local.py`, `Abrir dashboard.bat`, `Actualizar dashboard.bat`, `ui/notas.js`, `build_dashboard.py`, `android/`, `comprobar.py`, `db/esquema_supabase.sql`, reglas, skill, README, ARQUITECTURA, CLAUDE.md e ingeniería inversa.
- **Verificación:** los criterios de la spec, en `docs/criterios.md`.
- **Commit:** este (sin spec).

## 2026-11-28 — Todos los datos en Supabase, sin ficheros JSON (spec 0041)
- **Qué:** la sincronización, los detalles y el relleno histórico guardan directamente en Supabase con `datos_bd.py`, y el generador lee de allí. Se retiran Docker, `cargar_bd.py`, `db/esquema.sql`, el paso 1b de la skill y la copia local del plan: sin conexión no se genera. Los pesajes a mano se apuntan con `datos_bd.py peso`. `data/` deja de usarse y no se ha borrado.
- **Por qué:** pediste todo en Supabase y nada en JSON; se descartó Kafka Connect.
- **Ficheros:** `datos_bd.py`, `garmin_sync.py`, `garmin_details.py`, `backfill_stats.py`, `build_dashboard.py`, `plan_bd.py`, lanzadores, `.env.example`, `.gitignore`, reglas, skills, README, ARQUITECTURA, CLAUDE.md e ingeniería inversa.
- **Verificación:** los criterios de la spec, en `docs/criterios.md`.
- **Commit:** este (sin spec).

## 2026-11-28 — El plan vive en Supabase (spec 0040)
- **Qué:** el plan se lee y se guarda en `garmin.plan` con `plan_bd.py`; `plan.json` se retira. Historial de valores anteriores, validación antes de escribir y copia local para generar sin conexión. El lunes 30/11 pasa a X45 (estiramientos) y 1 h de rodaje suave (cambio dictado en el chat). El esquema `garmin` y la copia de los datos de Garmin se habían creado antes en el chat, sin spec.
- **Por qué:** pediste que todo esté en Supabase y no en el JSON.
- **Ficheros:** `plan_bd.py`, `db/esquema_supabase.sql`, `build_dashboard.py`, `comprobar.py`, `docs/generar.py`, `plan.json` (retirado), `.env.example`, `.gitignore`, reglas, skills `cambiar-plan`, `revision-semanal` y `actualizar-dashboard`, `ui/plan.js` (comentarios), README, ARQUITECTURA, ingeniería inversa.
- **Verificación:** los criterios de la spec, en `docs/criterios.md`.
- **Commit:** este (sin spec).

---

## 2026-11-27 — Sábado 28: rodaje Z2 de 12 km en lugar de spinning (sin spec)
- **Qué:** la sesión del 28 de noviembre pasa de «Spinning suave» a «Rodaje Z2 12 km (Dehesa de Villalba)», con caminar si hace falta. El domingo 29 pasa de «Rodaje 10 km fácil» a descanso.
- **Por qué:** fatiga acumulada, dictada por el usuario en el chat (cambio de plan, sin spec).
- **Ficheros:** `plan.json`, `CHANGELOG.md`.
- **Verificación:** `comprobar.py plan` OK. Pendiente de generar el dashboard en la carpeta principal, que tiene los datos.
- **Commit:** este (sin spec).

## 2026-11-27 — Suplementos y agua en la Agenda (sin spec)
- **Qué:** nota «Suplementos y agua» en las sesiones del 24, 25, 26 y 27 de noviembre: sin coca-cola los cuatro días; creatina el 26 y 27; batido de proteína y agua del 24 al 27. El 25 no tenía entrada propia: se creó con la sesión de la semana tipo («5x1000 m progresivo», 8 km), copiando los pasos de `detalle` "1".
- **Por qué:** registro pedido por el usuario en el chat (cambio de plan dictado, sin spec).
- **Ficheros:** `plan.json`, `CHANGELOG.md`.
- **Verificación:** `comprobar.py plan` OK; generación sin errores de validación. Las comprobaciones de navegador fallan en esta copia de trabajo porque no tiene `data/` (0 actividades), no por este cambio; falta verlo con datos.
- **Commit:** este (sin spec).

## 2026-11-25 — Histórico de cambios de git en la ingeniería inversa (spec 0036)
- **Qué:** `docs/ingenieria-inversa.html` tiene una sección nueva, «14. Histórico de cambios en git»: cifras (commits, con spec, «sin spec», otros), cruce con las specs (cerradas sin commit y commits por spec) y la tabla de commits con hash, fecha, título, specs enlazadas al historial y tamaño. Solo datos de `git log`, sin autor ni correo. Es determinista: `comprobar.py docs` no falla después de cada commit. Además, la auditoría deja de dar falsas alarmas: busca el código también en `ui/*.js` y reconoce «specs NNNN y NNNN» (35/35 specs; antes 26/35).
- **Por qué:** lo pediste, y en la revisión del SDD salió que la auditoría marcaba specs en rojo por fallos del comprobador (ampliación aprobada en el chat).
- **Ficheros:** `docs/generar.py`, `docs/fuente/cuerpo.html`, `docs/fuente/ficheros.json`, `docs/fuente/historial.json`, `docs/criterios.md`, `docs/ingenieria-inversa.html`, `ARQUITECTURA.md`, `specs/0036-historico-git/`.
- **Verificación:** 47 commits en la tabla; enlaces sin rotos; navegador en escritorio y móvil oscuro; determinismo probado en una copia del repositorio (antes del commit, después y tras otro commit); `comprobar.py specs`, `reglas` y `docs` OK.
- **Backlog:** B1 (hashes en el CHANGELOG) y B2 (comprobación de commit) pendientes.
- **Commit:** este (sin spec).

## 2026-11-25 — Puertos de la vista previa: 5180 y 5181 (sin spec)
- **Qué:** `serve.py` usa por defecto el puerto 5180 (antes 8765), y `.claude/launch.json` usa 5180 para `dashboard` y 5181 para `apk-www` (antes 8765 y 8766). Skill `verificar-dashboard`, README, ARQUITECTURA e ingeniería inversa al día.
- **Por qué:** Windows reservó el tramo 8765–8864 tras un reinicio (`netsh int ipv4 show excludedportrange`) y los dos servidores fallaban con `WinError 10013`. Lo pediste en el chat («cámbialo por defecto»).
- **Ficheros:** `serve.py`, `.claude/launch.json`, `.claude/skills/verificar-dashboard/SKILL.md`, `README.md`, `ARQUITECTURA.md`, `docs/fuente/cuerpo.html`, `docs/fuente/ficheros.json`, `docs/ingenieria-inversa.html`.
- **Verificación:** los dos servidores arrancan y el dashboard se ve en el navegador; `comprobar.py specs`, `reglas` y `docs` OK.
- **Commit:** este (sin spec).

## 2026-11-25 — El menú es la única diferencia entre las dos apps (sin spec)
- **Qué:** queda escrito en la regla `interfaz.md`, en `CLAUDE.md` y en `android/paridad.json` que la única diferencia querida entre la app nativa y la de Cordova es el menú (abajo en la nativa, spec 0035); todo lo demás debe ser igual.
- **Por qué:** lo dijiste en el chat al aceptar la spec 0035.
- **Ficheros:** `.claude/rules/interfaz.md`, `CLAUDE.md`, `android/paridad.json`.
- **Verificación:** `comprobar.py reglas`, `specs`, `docs` y `android` OK.
- **Commit:** este (sin spec).

## 2026-11-25 — Menú inferior en la app nativa (spec 0035)
- **Qué:** la app nativa pasa del menú ☰ de arriba a una barra inferior de Material 3 con Hoy, Agenda, Forma, Actividad y «Más»; «Más» abre una hoja inferior con Resumen, Plan y Nutrición y, con una de ellas abierta, lleva su nombre. La app de Cordova y el dashboard no cambian.
- **Por qué:** pediste el menú abajo en la app nativa. Siete destinos no caben con nombre legible en una barra inferior (Material recomienda 3–5).
- **Ficheros:** `android/app/src/main/java/com/misentrenamientos/nativa/ui/App.kt`, `ARQUITECTURA.md`, `docs/fuente/ficheros.json`, `docs/ingenieria-inversa.html`, `specs/0035-menu-inferior-nativa/`.
- **Verificación:** compilada e instalada en el móvil, abierta con la barra inferior; `comprobar.py android` 42 de 42; probada y aceptada en el móvil.
- **Commit:** este (sin spec).

## 2026-11-25 — App nativa igual que la de Cordova (spec 0034)
- **Qué:**
  - La app nativa tiene las siete secciones del dashboard (Hoy, Resumen, Agenda, Forma, Actividad, Plan y Nutrición) con sus mismas tarjetas, textos y números, y la ficha de cada día y de cada actividad. Navega con una barra superior y el menú ☰, como la de Cordova; las fichas se abren encima de la sección.
  - Todo lo que el dashboard calculaba en JavaScript para pintar sale a ficheros comunes de `ui/` sin DOM (`formato`, `tipos`, `salud`, `resumen`, `forma`, `actividad`, `agenda`, `nutricion` y más funciones en `plan`). El dashboard los incrusta y solo pinta; `ui/exportar_app.js` los ejecuta para `datos.json` (versión 7). El dashboard no cambia: se comparó la huella del HTML de cada sección antes y después de cada traslado.
  - Comprobación de igualdad: `android/paridad.json` con las 42 tarjetas del dashboard; `comprobar.py android` falla si aparece una tarjeta sin llevar a la app o si una «hecha» no está en Kotlin. La regla `interfaz.md` exige llevar cada cambio de tarjeta a la app nativa en el mismo cambio.
  - La Agenda nativa de la 0033 no era la del dashboard (enseñaba el plan de las semanas siguientes): se rehízo, y el calendario mensual pasó al Plan, como en el dashboard.
  - `compilar.ps1` (las dos apps) instala en cada dispositivo conectado (`adb -s`).
- **Por qué:** la app nativa tenía menos que la de Cordova y nada impedía que se separaran.
- **Ficheros:** `ui/formato.js`, `ui/tipos.js`, `ui/salud.js`, `ui/resumen.js`, `ui/forma.js`, `ui/actividad.js`, `ui/agenda.js`, `ui/nutricion.js`, `ui/plan.js`, `ui/exportar_app.js`, `build_dashboard.py`, `comprobar.py`, `android/paridad.json`, `android/app/src/main/java/…` (pantallas, gráficas, modelos y navegación), `apk/compilar.ps1`, `android/compilar.ps1`, `.claude/rules/interfaz.md`, `CLAUDE.md`, `ARQUITECTURA.md`, `docs/fuente/ficheros.json`, `docs/fuente/historial.json`, `docs/criterios.md`, `docs/ingenieria-inversa.html`, `specs/0034-app-nativa-paridad/`, `specs/0033-app-nativa-kotlin/backlog.md`.
- **Verificación:** huellas del dashboard iguales en todas las secciones; números de cada sección comparados entre las dos apps (móvil y emulador); `comprobar.py android` 42 de 42; `dashboard`, `navegador`, `reglas`, `specs` y `docs` OK.
- **Backlog:** 0033/B1–B5 hechos; siguen 0033/B6 (widget) y B7 (retirar Cordova).
- **Commit:** este (sin spec).

## 2026-11-25 — App nativa en Kotlin y Compose: Hoy, Agenda y Plan (spec 0033)
- **Qué:**
  - La lógica del plan (`dayPlan()`, `steps()`, `nutDay()` y sus constantes) sale de `build_dashboard.py` a `ui/plan.js`, que se incrusta en el HTML donde estaba: el dashboard no cambia.
  - `ui/exportar_app.js` ejecuta esa misma lógica con Node y escribe `android/app/src/main/assets/datos.json` en cada generación (agenda con pasos y alimentación, actividades, semanas, carreras y Resumen).
  - App «Entrenamientos» en `android/` (Kotlin, Jetpack Compose, Material 3, id `com.misentrenamientos.nativa`): barra inferior con Hoy, Agenda (semanas desplegables y ficha de día) y Plan; tema claro y oscuro con los colores del dashboard; sin permiso de Internet. Convive con la de Cordova.
  - `android/compilar.ps1` y paso [7/7] en `Actualizar dashboard.bat` y `run_sync.bat`; modo `comprobar.py android`; `comprobar.py plan` lee `ui/plan.js`.
  - Reglas `interfaz.md` y `lanzadores.md`, `CLAUDE.md`, skill `actualizar-dashboard`, README, ARQUITECTURA e ingeniería inversa (grupo «App nativa»).
- **Por qué:** pediste una APK nativa en Kotlin con pantallas propias, en un directorio nuevo y conviviendo con la de Cordova.
- **Ficheros:** `ui/plan.js`, `ui/exportar_app.js`, `android/` (Gradle, código Kotlin, recursos y `compilar.ps1`), `build_dashboard.py`, `comprobar.py`, `Actualizar dashboard.bat`, `run_sync.bat`, `.gitignore`, `.claude/rules/interfaz.md`, `.claude/rules/lanzadores.md`, `.claude/skills/actualizar-dashboard/SKILL.md`, `CLAUDE.md`, `README.md`, `ARQUITECTURA.md`, `docs/generar.py`, `docs/fuente/ficheros.json`, `docs/fuente/historial.json`, `docs/criterios.md`, `docs/ingenieria-inversa.html`, `specs/0033-app-nativa-kotlin/`.
- **Verificación:** huella del plan de los 154 días idéntica antes y después del refactor; tres fechas de `datos.json` iguales que en el dashboard; compilación sin avisos; capturas en el emulador (Pixel 7, Android 16) de Hoy, Agenda, ficha y Plan en claro y oscuro, con dos correcciones (hueco en las tarjetas y km de la semana); las dos apps instaladas a la vez; lanzador de siete pasos con código 0 y sin Java avisa y sigue; `comprobar.py android`, `reglas`, `specs` y `docs` OK.
- **Backlog:** B1–B7 pendientes (Resumen completo, «Cómo estás», Forma, Actividad, Nutrición, widget y decidir sobre Cordova).
- **Commit:** este (sin spec).

## 2026-11-25 — APK de Android con Cordova dentro del proyecto (spec 0032)
- **Qué:**
  - Proyecto Cordova en `apk/` (mismo id que la APK antigua, así se instala encima): `config.xml`, `package.json`, `package-lock.json`, icono y `build-extras.gradle`.
  - `build_dashboard.py` escribe en cada generación `apk/www/index.html` = `dashboard.html` + `cordova.js` (`html_apk()` de `comprobar.py`): la web y la app son el mismo HTML.
  - `apk/compilar.ps1` comprueba el `www`, compila `apk/dist/GarminAPK.apk` y la instala con `adb` si hay un móvil conectado. Sale con 3 si faltan Node, Java o el SDK.
  - Paso [6/6] «APK» en `Actualizar dashboard.bat` y al final de `run_sync.bat`; si falla, avisan y siguen.
  - Modo nuevo `comprobar.py apk`; `comprobar.py reglas` salta las dependencias de `apk/`.
  - `.gitignore`, `CLAUDE.md`, reglas `interfaz.md` y `lanzadores.md`, skill `actualizar-dashboard`, `.claude/launch.json` (`apk-www` → `apk/www`), README, ARQUITECTURA e ingeniería inversa (grupo «APK»).
- **Por qué:** pediste que el proyecto tenga su propia APK con Cordova y que cada cambio se aplique en los dos sitios. La APK antigua (`C:\Develop\garmin-apk`, fuera del repositorio) se había quedado en el 23/11 y su comprobación buscaba la barra inferior retirada.
- **Ficheros:** `apk/config.xml`, `apk/package.json`, `apk/package-lock.json`, `apk/compilar.ps1`, `apk/res/`, `build_dashboard.py`, `comprobar.py`, `Actualizar dashboard.bat`, `run_sync.bat`, `.gitignore`, `.claude/launch.json`, `.claude/rules/interfaz.md`, `.claude/rules/lanzadores.md`, `.claude/skills/actualizar-dashboard/SKILL.md`, `CLAUDE.md`, `README.md`, `ARQUITECTURA.md`, `docs/generar.py`, `docs/fuente/ficheros.json`, `docs/fuente/cuerpo.html`, `docs/ingenieria-inversa.html`, `specs/0032-apk-cordova/`.
- **Verificación:** `comprobar.py apk` OK; la APK compilada (3,7 MB) lleva un `index.html` idéntico al `www`; `Actualizar dashboard.bat` y `run_sync.bat` hacen los seis pasos con código 0; sin Node, aviso y código 0; `www` en el panel `apk-www` a 375 px sin scroll horizontal en las siete pestañas; `comprobar.py reglas` y `docs` OK. Instalación automática en el emulador del SDK (Android 16) y reinstalación encima, ambas «Success».
- **Backlog:** 0026/B1 hecho (spec 0032, T3); B1 (borrar la carpeta antigua) y B2 (APK firmada) pendientes.
- **Commit:** este (sin spec).

## 2026-11-25 — 5x1000 progresivo de hoy 10 s más suave, en el plan y en el reloj (sin spec)
- **Qué:** en `plan.json` → `detalle` de la semana 1, las series pasan a 6:05–6:15 · 5:55–6:05 · 5:45–5:55 · 5:35–5:45 · 5:25–5:35 /km (antes 6:00 a 5:20), con «Por qué así» y «Ojo» ajustados. En Garmin, con confirmación del usuario, se borró el «Club 5x1000 progresivo» anterior y se subió, programó para el 25/11 y envió al reloj el nuevo con los mismos rangos (`scripts/entrenamientos/create_club_5x1000_progresivo_suave.py`).
- **Por qué:** cambio de plan dictado en el chat: empezar en 6:05–6:15 y seguir bajando desde ahí, también en el reloj.
- **Ficheros:** `plan.json`, `scripts/entrenamientos/create_club_5x1000_progresivo_suave.py`, `scripts/entrenamientos/huellas.json`, `scripts/entrenamientos/README.md`, `docs/fuente/ficheros.json`, `docs/ingenieria-inversa.html`.
- **Verificación:** `comprobar.py plan` y `entrenamientos` OK (huella guardada); en Garmin solo queda el entrenamiento nuevo, con los cinco rangos comprobados por lectura; dashboard generado sin avisos y la ficha del 25/11 con los ritmos nuevos; `comprobar.py navegador` OK.
- **Commit:** este (sin spec).

## 2026-11-25 — Base de datos PostgreSQL en Docker (spec 0031)
- **Qué:**
  - `docker-compose.yml` con PostgreSQL 17 (servicio `bd`, volumen `garmin_pgdata`, solo en `127.0.0.1:5432`) y `.env.example`; el `.env` real, con contraseña aleatoria, lo crea `cargar_bd.py --preparar` y queda fuera de git.
  - `db/esquema.sql` con las tablas `actividades`, `diario`, `pesos`, `metricas` y `cargas`.
  - `cargar_bd.py` carga todo `data/` con upsert (no duplica) usando `pg8000`.
  - `Actualizar dashboard.bat` y `run_sync.bat` levantan la base de datos al empezar y la cargan tras los detalles; sin Docker, avisan y siguen. Los `.bat` pasan a CRLF.
  - Skill `actualizar-dashboard`, reglas `python.md` y `lanzadores.md`, README, ARQUITECTURA y `docs/generar.py` (grupo «Base de datos») al día.
- **Por qué:** pediste una base de datos PostgreSQL con Docker que se levante al iniciar todo.
- **Decisión durante la implementación:** `psycopg[binary]` no se puede usar porque el Control de aplicaciones de Windows bloquea su DLL; se usa `pg8000`, que es Python puro.
- **Ficheros:** `docker-compose.yml`, `.env.example`, `db/esquema.sql`, `cargar_bd.py`, `.gitignore`, `Actualizar dashboard.bat`, `run_sync.bat`, `.claude/skills/actualizar-dashboard/SKILL.md`, `.claude/rules/python.md`, `.claude/rules/lanzadores.md`, `README.md`, `ARQUITECTURA.md`, `docs/generar.py`, `docs/fuente/ficheros.json`, `docs/fuente/historial.json`, `docs/criterios.md`, `docs/ingenieria-inversa.html`, `specs/0031-postgresql-docker/`.
- **Verificación:** contenedor sano y solo en local; recuentos iguales a los ficheros; dos cargas sin duplicados; datos tras `down`/`up`; lanzador con y sin Docker; `run_sync.bat` OK; `comprobar.py reglas`, `specs` y `docs` OK.
- **Backlog:** B1 (dashboard leyendo de la base de datos) y B2 (`plan.json` en la base de datos) pendientes.
- **Commit:** este (sin spec).

## 2026-11-25 — Hoy más enfocado, Resumen en frases y acabados (spec 0030)
- **Qué:**
  - Hoy agrupa sueño, VFC, pulso en reposo y Body Battery en una franja «Cómo estás», y las gráficas de 30 días (sueño, VFC y pulso, pasos y calorías) pasan al final de Forma.
  - El análisis del entrenador sale como lista de frases, 3 a la vista y el resto en «Ver análisis completo». `coach.py` solo añade `msg_partes`; los textos no cambian.
  - El botón de tema usa iconos SVG, el gris secundario tiene más contraste y la gráfica de sueño tiene leyenda.
  - Se corrige una llave `}` sobrante que quedó en el CSS en la spec 0028 y anulaba la regla siguiente (el estilo de `.icon-btn`).
- **Por qué:** mejoras 4 a 6 de la revisión de diseño (0029/B1).
- **Ficheros:** `build_dashboard.py`, `coach.py`, `ARQUITECTURA.md`, `docs/fuente/cuerpo.html`, `docs/fuente/pestanas.json`, `docs/fuente/historial.json`, `docs/criterios.md`, `docs/ingenieria-inversa.html`, `specs/0030-hoy-resumen-acabados/`, `specs/0029-actividad-agenda-menu/backlog.md`.
- **Verificación:** Hoy pasa de 3 a 1,7 pantallas en 375 px; gráficas dibujadas en Forma; frases del Resumen idénticas a `msg`; iconos y guardado del tema; contraste 7,56:1 y 8,3:1; sin scroll horizontal; `comprobar.py navegador` OK.
- **Backlog:** 0029/B1 hecho; la 0030 no deja pendientes.
- **Commit:** este (sin spec).

## 2026-11-25 — Actividad y Agenda más cortas, y menú ☰ opaco (spec 0029)
- **Qué:** la lista de Actividad se muestra de 20 en 20 con «Ver 20 más (quedan N)» y vuelve a 20 al buscar, ordenar o cambiar periodo o tipo. En la Agenda, la semana actual y la anterior quedan abiertas y las más antiguas plegadas con su cabecera (fechas y km). Con el menú ☰ abierto, la barra tiene fondo opaco.
- **Por qué:** mejoras 1 a 3 de la revisión de diseño: en el móvil Actividad medía ~16,6 pantallas y la Agenda ~8, y el menú desplegado se leía mal sobre el contenido.
- **Ficheros:** `build_dashboard.py`, `ARQUITECTURA.md`, `docs/fuente/pestanas.json`, `docs/fuente/historial.json`, `docs/criterios.md`, `docs/ingenieria-inversa.html`, `specs/0029-actividad-agenda-menu/`.
- **Verificación:** en 375 px Actividad pasa a 4,0 pantallas y la Agenda a 3,4; paginación, reinicios, plegado y «Ver 30 días más» probados; menú opaco en claro y oscuro; fichas desde lista y Agenda; sin scroll horizontal; `comprobar.py navegador` OK.
- **Backlog:** B1 (mejoras 4 a 6: Hoy, Resumen y acabados) queda pendiente.
- **Commit:** este (sin spec).

## 2026-11-25 — Fin de semana: spinning el sábado y rodaje de 10 km el domingo (sin spec)
- **Qué:** en `plan.json` → `dias`, el sábado 28/11 pasa a spinning suave (tipo `bk`) y los 10 km de rodaje fácil se mueven del sábado al domingo 29/11 (antes, día libre). Ambos con los consejos del entrenador.
- **Por qué:** cambio de plan dictado en el chat, para llegar al rodaje con la mínima fatiga.
- **Ficheros:** `plan.json`.
- **Verificación:** `comprobar.py plan` OK; dashboard generado sin avisos; `dayPlan()` devuelve spinning el sábado y el rodaje de 10 km el domingo; `comprobar.py navegador` OK.
- **Commit:** este (sin spec).

## 2026-11-25 — Botón ☰ desplegable en pantallas estrechas (spec 0028)
- **Qué:** por debajo de 992 px el navbar muestra el botón ☰, que al hacer clic despliega las secciones en vertical (solo texto) y se cierra al elegir, con clic fuera, con Escape o volviendo a pulsarlo. En ordenador los enlaces siguen en línea.
- **Por qué:** lo habías pedido y se perdió al quitar los iconos en la spec 0027.
- **Ficheros:** `build_dashboard.py`, `ARQUITECTURA.md`, `docs/fuente/cuerpo.html`, `docs/fuente/historial.json`, `docs/criterios.md`, `docs/ingenieria-inversa.html`, `specs/0028-navbar-desplegable/`.
- **Verificación:** navegador interno en 1280, 1000, 768 y 375 px (☰ solo en pantallas estrechas, 7 secciones al abrir, cierres en los cuatro casos, aria-expanded, barra fija, sin scroll horizontal) y `comprobar.py navegador` OK.
- **Backlog:** sin ítems; la APK sigue en 0026/B1.
- **Commit:** este (sin spec).

## 2026-11-25 — Navbar superior único, solo texto (spec 0027)
- **Qué:** el navbar de arriba es el único menú, en todos los anchos, con enlaces solo de texto y la activa subrayada. Las pestañas pasan a llamarse Forma y Actividad. Se quitan la barra inferior del móvil y el botón ☰. En el móvil, los 7 enlaces van repartidos bajo la marca.
- **Por qué:** querías un solo menú arriba, con los nombres de la barra inferior, y al final un navbar normal y corriente, sin iconos.
- **Ficheros:** `build_dashboard.py`, `ui/mobile.js`, `ui/mobile.css`, `README.md`, `ARQUITECTURA.md`, `docs/fuente/cuerpo.html`, `docs/fuente/diagramas.svg`, `docs/fuente/ficheros.json`, `docs/fuente/historial.json`, `docs/criterios.md`, `docs/ingenieria-inversa.html`, `specs/0027-menu-iconos-arriba/`.
- **Verificación:** navegador interno en 1280, 1000, 768 y 375 px (barra en top 0, 7 enlaces visibles en una línea, sin texto cortado, sin scroll horizontal, sin #bnav ni #navtg), Actividad con periodo y filtros, ficha de un día, tema oscuro y `comprobar.py navegador` OK.
- **Backlog:** sin ítems; la APK sigue en 0026/B1.
- **Commit:** este (sin spec).

## 2026-11-25 — Navbar fijo arriba y desplegable con ☰ (spec 0026)
- **Qué:** la cabecera es un navbar fijo arriba en todos los anchos, al estilo del `navbar-expand-lg` de Bootstrap 5 pero sin cargar Bootstrap. Desde 992 px, marca, enlaces y tema en una línea, con la activa subrayada. Por debajo, botón ☰ que despliega las secciones en vertical con icono y texto, y se cierra al elegir, al tocar fuera o con Escape. Se mantiene la barra inferior del móvil. El periodo y los filtros van en una fila bajo la barra, solo en Entrenamientos.
- **Por qué:** pediste un menú profesional, responsive y siempre arriba, con el desplegable de toda la vida. Una primera versión con pestañas deslizables y sin barra inferior se descartó a petición tuya.
- **Ficheros:** `build_dashboard.py`, `ui/mobile.js`, `ui/mobile.css`, `ARQUITECTURA.md`, `docs/fuente/cuerpo.html`, `docs/fuente/ficheros.json`, `docs/fuente/historial.json`, `docs/criterios.md`, `docs/ingenieria-inversa.html`, `specs/0026-menu-superior-fijo/`.
- **Verificación:** navegador interno en 1280, 1000, 768 y 375 px (barra en top 0 tras bajar, una línea en ordenador, ☰ con 7 secciones y cierres, barra inferior con 7 botones, sin scroll horizontal), Entrenamientos con periodo y filtros, ficha de un día, tema oscuro y `comprobar.py navegador` OK.
- **Backlog:** B1 (llevar el navbar a la APK) queda pendiente.
- **Commit:** este (sin spec).

## 2026-11-25 — Sincronizar desde el último día descargado hasta hoy (spec 0025)
- **Qué:** `garmin_sync.py` calcula por defecto los días a descargar desde el último día de `data/stats/` hasta hoy (mínimo 3; 90 si no hay datos), con pausa entre días en recuperaciones largas y la fecha de inicio en la salida y en `sync.log`. La skill `actualizar-dashboard` lo explica y enseña a forzar un rango con `--since` o `--days`.
- **Por qué:** antes solo se volvían a bajar los 3 últimos días; si pasaban más días sin sincronizar, quedaban huecos en el dashboard.
- **Ficheros:** `garmin_sync.py`, `.claude/skills/actualizar-dashboard/SKILL.md`, `ARQUITECTURA.md`, `docs/fuente/cuerpo.html`, `docs/fuente/ficheros.json`, `docs/fuente/historial.json`, `docs/criterios.md`, `docs/ingenieria-inversa.html`, `specs/0025-sincronizar-hasta-hoy/`.
- **Verificación:** cálculo probado con fechas simuladas (sin datos, ayer, hoy, hace 10 días); ejecución real con Sync OK y dashboard generado sin avisos; `comprobar.py navegador` OK.
- **Backlog:** B1 (huecos en medio del histórico) queda pendiente.
- **Commit:** este (sin spec).

## 2026-11-24 — Auditoría de los criterios y documentación siempre alineada con las specs (spec 0024)
- **Qué:**
  - `docs/criterios.md` tiene el veredicto y la prueba de los 183 criterios de las specs 0001 a 0024, y el HTML los muestra con un desplegable por spec.
  - `docs/generar.py` genera `docs/ingenieria-inversa.html` desde el repositorio y sus fuentes en `docs/fuente/`. El HTML ya no se edita a mano.
  - `comprobar.py docs` regenera el HTML y lo compara; `comprobar.py specs` lo ejecuta al cerrar cada spec, así que no se puede cerrar una spec con la ingeniería inversa desalineada.
  - Skills `cambio-sdd` y `documentar-cambios`, reglas `sdd.md` y `python.md` y las notas de ARQUITECTURA, README y CLAUDE.md dicen cómo se mantiene.
  - El HTML tiene una sección 15, «Qué sobra o no tiene interés», con una recomendación para cada punto. No se ha borrado nada.
- **Por qué:** pediste que se cumplieran todas las specs y que la ingeniería inversa siempre quede alineada con las specs en cada cambio.
- **Resultado de la auditoría:**
  - Todos los criterios tienen veredicto y prueba: 183 en total: 151 «Cumple», 10 «Cumple, ampliado por NNNN» (una spec posterior lo amplió a propósito) y 22 «Histórico». Hay que leer el «Histórico» como una comparación de «antes y después» verificada al cerrar esa spec, consignada en el changelog, que no se puede repetir con el código de hoy sin rehacer versiones antiguas.
  - No hubo ningún criterio que no cumpliera, así que no hubo nada que corregir ni que llevar al backlog.
- **Correcciones:**
  - ARQUITECTURA.md §10 decía que `../garmin-apk/www` no existía. Sí existe, fuera del repositorio. Corregido.
  - `comprobar.py docs` daba error por la palabra @import dentro de un texto. Ahora solo cuenta el uso real. Probado con un @import de verdad y con el texto.
- **Verificación:**
  - El generador es determinista: dos ejecuciones dan el mismo fichero.
  - El desajuste se detecta con el mensaje que indica qué ejecutar, y un criterio sin registrar también se detecta. Ambas pruebas se hicieron sobre copias y los ficheros se restauraron.
  - Navegador: sin errores de consola, móvil sin desbordamiento, tema oscuro correcto, 23 desplegables, 174 filas con veredicto y sin datos personales.
- **Aprobación:** el usuario aprobó la spec y pidió que todo cuadre.
- **Backlog:** sin ítems que resolver ni pendientes.

## 2026-11-24 — Comprobación automática de que el HTML de ingeniería inversa está al día (spec 0023)
- **Qué:**
  - Nuevo `comprobar.py docs`. Da error si `docs/ingenieria-inversa.html` no menciona algo del código, nombrando lo que falta:
    - un fichero de git o un modo de `comprobar.py`;
    - una pestaña, un skill o una regla;
    - una sección o parte de `plan.json`, o un hueco de las plantillas;
    - una spec cerrada, en el historial o en la auditoría.
  - También da error si el HTML carga algo externo.
  - `comprobar.py specs` lo ejecuta al final; si el HTML no existe, solo avisa.
  - El HTML se actualiza: el propio `docs/` aparece en el mapa de ficheros, el modo `docs` en las comprobaciones (ya son siete), la 0022 y la 0023 en la auditoría, y la 0023 en el historial.
- **Por qué:** resuelve 0022/B1. El HTML está escrito a mano y podía quedarse atrás sin aviso.
- **Ficheros:** `comprobar.py`, `docs/ingenieria-inversa.html`, skill `documentar-cambios`, `ARQUITECTURA.md`, `README.md`, `specs/0023-comprobar-docs/`, backlog de 0022.
- **Verificación:**
  - La primera ejecución encontró justo lo que faltaba en el HTML: el propio fichero, el modo nuevo y la 0022 en la auditoría.
  - También dio un falso positivo con la dirección local de `serve.py`; ahora se excluyen las direcciones locales.
  - Con el HTML actualizado, en OK. Seis copias rotas (sin un fichero, un modo, una pestaña, un skill o una spec, o con un recurso externo) dan su error.
  - Sin el HTML, solo avisa.
  - La auditoría pasa en las 23 specs; la 0023 figura «en este commit».
- **Aprobación:** el usuario pidió hacer lo pendiente («Primero haz lo que queda»).
- **Backlog:** `0022/B1` → `hecho (spec 0023, T2)`.

## 2026-11-24 — Ingeniería inversa del proyecto en un HTML y auditoría del SDD (spec 0022)
- **Qué:**
  - Nuevo `docs/ingenieria-inversa.html`: un único HTML sin recursos externos, con índice, tema claro/oscuro y cinco diagramas (ciclo diario, flujo de datos, plan, comprobaciones y SDD).
  - Cubre: mapa de todos los ficheros de git, flujo de datos, generación y forma de `PL`, plan y plantillas, Resumen, interfaz, escritura en Garmin, comprobaciones, uso diario, trabajo con Claude, puntos frágiles, dónde tocar para cada cambio e historial de specs.
  - Por petición del usuario durante la spec, una **auditoría del SDD**: cada spec 0001–0021 cruzada con sus tres ficheros, estado, criterios, tareas, changelog, commit, documentación y una prueba en el código.
- **Resultado de la auditoría:**
  - 21 de 21 specs pasan los 8 controles. El backlog tiene 20 ítems hechos, 2 descartados y 1 pendiente (el de esta spec).
  - Desajustes de documentación encontrados y corregidos: `ARQUITECTURA.md` leía la sesión clave por posición (§6.2), decía que el material estaba fuera de git (§2.2), ponía la carga del plan en el paso 9 cuando es el 3 (§4) y no decía que `plan.md` se aplica a `plan.json` (§2.5). `specs/README.md` no aclaraba que un ítem descartado no va en la columna «Backlog».
- **Por qué:** el usuario pidió documentar todo el proyecto en un HTML y comprobar si el SDD está perfecto.
- **Ficheros:** `docs/ingenieria-inversa.html` (nuevo), `ARQUITECTURA.md`, `specs/README.md`, `README.md`, `CLAUDE.md`, skill `documentar-cambios`, `specs/0022-documentacion-html/`.
- **Verificación:**
  - Sin errores de consola en escritorio y en móvil (375 px), sin scroll horizontal, tema oscuro y botón de tema correctos.
  - Los 14 enlaces del índice llevan a su sección; abre también como fichero local.
  - Ningún recurso externo.
  - El cruce con el código encuentra todos los ficheros de git, los 6 modos de `comprobar.py`, las secciones y textos de `plan.json`, los huecos, los skills, las pestañas y los campos de `PL`.
  - Ningún peso, FC, tiempo, ritmo, carrera real ni fecha de actividad. No se leyó `data/`.
- **Backlog:** nuevo `0022/B1` (comprobar o generar el HTML automáticamente para que no se quede atrás).

## 2026-11-24 — Script de material a `scripts/material/` y decisión sobre reglas pendientes (spec 0021)
- **Qué:**
  - `assign_novablast.py` pasa de la raíz (fuera de git) a `scripts/material/assign_novablast.py`, con la protección `--ejecutar` antes de crear el cliente de Garmin, `ROOT` de la raíz y un `README.md` en la carpeta. Entra en git y sale de `.gitignore`. Su descripción ya no nombra una carrera concreta; el resto del código es idéntico.
  - `0001/B1` (reglas para `cambio-sdd` y skills de Garmin) y `0001/B2` (regla de formato de `specs/`) se descartan: lo cubren ya `sdd.md`, `python.md`, la plantilla y `comprobar.py specs`.
- **Por qué:** resuelve 0002/B1 y cierra 0001/B1 y 0001/B2. Era el único script de escritura en Garmin sin protección ni control de versiones.
- **Ficheros:** `scripts/material/assign_novablast.py` y `README.md` (nuevos en git), `.gitignore`, `.claude/rules/python.md`, skill `actualizar-dashboard`, `CLAUDE.md`, `ARQUITECTURA.md` (§1, §2, §10), `specs/0021-organizacion-material-y-reglas/`, backlogs de 0001 y 0002.
- **Verificación:** sin opciones sale con «no se ha tocado Garmin» (no se ejecutó con `--ejecutar`); el cuerpo es idéntico al original; sin credenciales; `git check-ignore` ya no lo ignora; `comprobar.py reglas` en OK; ninguna mención a la ruta antigua fuera de specs y changelog.
- **Aprobación:** el usuario aprobó de antemano todas las specs del backlog pendiente y dejó esta decisión a criterio de Claude.
- **Backlog:** `0002/B1` → `hecho (spec 0021, T1)`; `0001/B1` y `0001/B2` → `descartado`.

## 2026-11-24 — Más comprobaciones automáticas: gráficas y tema oscuro, reglas y scripts de entrenamientos (spec 0020)
- **Qué:**
  - `comprobar_navegador.js` hace una tercera pasada en escritorio con tema oscuro (fondo oscuro y texto claro) y da error si un contenedor de gráfica se queda vacío.
  - Nuevo `comprobar.py reglas`: cada `.py` y `.bat` está en `paths:` de su regla, ningún patrón coge `.venv` y avisa de patrones que no coinciden con nada. `comprobar.py specs` lo ejecuta al final.
  - Nuevo `comprobar.py entrenamientos [actualizar]` con `scripts/entrenamientos/arnes.py` (red bloqueada, Garmin falso) y `huellas.json`.
- **Por qué:** resuelve 0016/B1, 0011/B1 y 0012/B1.
- **Ficheros:** `comprobar_navegador.js`, `comprobar.py`, `scripts/entrenamientos/arnes.py` y `huellas.json` (nuevos), `scripts/entrenamientos/README.md`, skills `cambio-sdd`, `crear-entrenamiento-garmin` y `verificar-dashboard`, `ARQUITECTURA.md`, `README.md`, `specs/0020-mas-comprobaciones/`, backlogs de 0011, 0012 y 0016.
- **Verificación:**
  - Navegador: el dashboard real pasa en las tres pasadas; una copia con la gráfica de VFC sin dibujar y otra con el tema oscuro roto dan su error.
  - Reglas: el proyecto pasa (18 `.py`/`.bat`); en una copia del proyecto en el scratchpad, un `.py` nuevo sin añadir y un patrón `**/*.bat` dan su error.
  - Entrenamientos: las 5 huellas coinciden con las medidas en la spec 0012; un cambio de fecha en un script da error y se restauró; el arnés corta una conexión real.
  - La generación completa tarda unos 8 s (antes de la spec 0016, 1,4 s).
- **Durante el cambio:** la búsqueda de contenedores vacíos marcaba `#cx`, un elemento interno de cada gráfica SVG vacío a propósito; ahora solo se miran `div`.
- **Aprobación:** el usuario aprobó de antemano todas las specs del backlog pendiente.
- **Backlog:** `0016/B1` → `hecho (spec 0020, T1)`, `0011/B1` → `hecho (spec 0020, T2)`, `0012/B1` → `hecho (spec 0020, T3)`.

## 2026-11-24 — Plantillas para los textos de sesión con datos (spec 0019)
- **Qué:** los textos de `steps()` que llevaban datos pasan a `plan.json → textos` como plantillas con huecos (`{km}`, `{rutina}`, `{lite}`, `{rectas}`, `{m}`, `{porque}`, `{clase}`, `{cuestas}`, `{label}`): 17 plantillas en `sesiones` y 6 frases en `frases`. En el JS, `TPL()` y `FR()` las rellenan; en `steps()` solo quedan las condiciones. `comprobar.py plan` exige `frases`, comprueba cada `TF.nombre` del código y rechaza huecos desconocidos.
- **Por qué:** resuelve 0013/B1. Todo lo que dice el plan queda en `plan.json`.
- **Ficheros:** `plan.json`, `build_dashboard.py`, `comprobar.py`, regla `plan.md`, skill `cambiar-plan`, `ARQUITECTURA.md` (§6.1, §6.4, §10), `specs/0019-plantillas-textos-con-datos/`, backlog de 0013.
- **Verificación:** cada texto se comprobó literal en el código antes de quitarlo. Huella igual de `steps()` en los 154 días y en 1.050 sesiones inventadas (cada rama en cada semana y en tres semanas extra que activan cuestas, bloque a ritmo de media y bajadas); ningún hueco sin rellenar; 7 pestañas iguales; cinco copias rotas de `plan.json` dan su error; `comprobar.py navegador` en OK.
- **Aprobación:** el usuario aprobó de antemano todas las specs del backlog pendiente.
- **Backlog:** `0013/B1` → `hecho (spec 0019, T4)`.

## 2026-11-24 — Tarjetas fijas de la pestaña Plan en `plan.json` (spec 0018)
- **Qué:** «Ritmos de referencia» (4 ritmos y su nota) y «Cuestas y bajadas» (9 bloques) pasan a `plan.json → textos` como `ritmos`, `ritmos_nota` y `claves`. `renderPl()` los lee de `TX`. `comprobar.py plan` exige las tres claves con su forma.
- **Por qué:** resuelve 0013/B2. Ajustar un ritmo de referencia obligaba a tocar código.
- **Ficheros:** `plan.json`, `build_dashboard.py`, `comprobar.py`, regla `plan.md`, skill `cambiar-plan`, `ARQUITECTURA.md` (§6.1), `specs/0018-tarjetas-plan-a-datos/`, backlog de 0013.
- **Verificación:** textos sacados ejecutando los literales del código con Node; huella de la pestaña Plan (y de las demás) igual que antes; cuatro copias rotas de `plan.json` dan su error; `comprobar.py navegador` en OK.
- **Aprobación:** el usuario aprobó de antemano todas las specs del backlog pendiente.
- **Backlog:** `0013/B2` → `hecho (spec 0018, T3)`.

## 2026-11-24 — Marcas redondas en el eje de la gráfica de sueño (spec 0017)
- **Qué:** `bars()` admite `paso` y `tfmt`. La gráfica de sueño marca horas enteras (por ejemplo «0 h · 2 h · 4 h · 6 h · 8 h») en vez de «2 h 37 · 5 h 15 · 7 h 52», y las barras se escalan a ese eje.
- **Por qué:** resuelve 0008/B2.
- **Ficheros:** `build_dashboard.py`, `ui/mobile.js`, `ARQUITECTURA.md` (§7, §8), `specs/0017-eje-grafica-sueno/`, backlog de 0008.
- **Verificación:** marcas enteras y el eje cubre la barra más alta; huellas iguales en las otras 6 pestañas; `comprobar.py navegador` en OK.
- **Durante el cambio:** el primer intento no cambiaba nada en pantalla, porque `ui/mobile.js` sustituye `bars()` por su propia versión. Se cambió en las dos y se anotó en `ARQUITECTURA.md`.
- **Aprobación:** el usuario aprobó de antemano todas las specs del backlog pendiente.
- **Backlog:** `0008/B2` → `hecho (spec 0017, T2)`.

## 2026-11-24 — Comprobación automática en un navegador sin ventana (spec 0016)
- **Qué:** nuevo modo `comprobar.py navegador` y script `comprobar_navegador.js`. Abre `dashboard.html` en Edge o Chrome sin ventana, en escritorio y en móvil, pulsa cada pestaña y abre la ficha de hoy. Da error con excepciones o `console.error`, pestañas vacías, `undefined`/`NaN`/`[object Object]` en pantalla, scroll horizontal en móvil o una ficha sin «Qué hacer». `build_dashboard.py` lo ejecuta al terminar, después de `comprobar.py dashboard`. Sin Edge/Chrome o sin Node, avisa y sigue.
- **Por qué:** resuelve 0005/B1. Los fallos que solo aparecen al ejecutar la página se comprobaban a mano.
- **Cómo:** sin dependencias nuevas. Node 26 trae `fetch` y `WebSocket`, con los que se maneja el navegador por su protocolo de depuración. El navegador arranca con un puerto libre y un perfil temporal; al terminar se cierra con todos sus procesos y el perfil se borra, también si falla.
- **Ficheros:** `comprobar.py`, `comprobar_navegador.js` (nuevo), `build_dashboard.py`, skill `verificar-dashboard`, `ARQUITECTURA.md` (inventario, §4, §10), `README.md`, `specs/0016-comprobacion-en-navegador/`, backlog de 0005.
- **Verificación:** el dashboard real pasa (7 pestañas en escritorio y móvil, y la ficha de un día). Seis copias rotas fuera del repositorio dan su error: excepción al pintar, pestaña vacía, `undefined`, `NaN`, scroll horizontal en móvil y página colgada (tiempo agotado a los 30 s). Sin navegador y sin Node: aviso y código 0. Durante una comprobación hay 14 procesos de Edge con el perfil temporal; al terminar, 0, y ningún perfil en la carpeta temporal, también tras la página colgada. La generación pasa de unos 1,4 s a unos 6 s.
- **Durante el cambio:** las primeras pruebas no detectaban `undefined` ni `NaN` en los títulos, porque el CSS los pone en mayúsculas y el texto visible llega como «UNDEFINED»; ahora la búsqueda no distingue mayúsculas. Tampoco detectaban el scroll en móvil, porque la emulación móvil amplía `innerWidth` cuando algo desborda; ahora se compara con el ancho fijo de 375 px. Las esperas entre pestañas se acortaron de 250 a 120 ms (de 7,7 a 5 s).
- **Backlog:** `0005/B1` → `hecho (spec 0016, T5)`.

## 2026-11-24 — Umbral, VO2 máx, predicciones y peso como objetos con nombre (spec 0015)
- **Qué:** `PL.lt` pasa a `{fecha, velocidad, fc, potencia}`, `PL.vo2` a `{fecha, valor}`, `PL.pred` a `{fecha, t5k, t10k, media, maraton}` y `PL.weight.series` a `{fecha, kg}`. Se construyen así en `build_dashboard.py` y el JS (`ltCard`, `ltCharts`, `vo2Card`, `predCard`, `ago()`, gráficas de Forma, `renderNu`) y `coach.py` los leen por nombre. Las tablas `LTS` y `DS` guardan la clave en vez del índice; `LTS` conserva el número de cada gráfica para no cambiar el HTML. `data/weight/manual.json` no cambia.
- **Por qué:** resuelve 0007/B2. Eran los últimos datos de `PL` leídos por posición.
- **Ficheros:** `build_dashboard.py`, `coach.py`, regla `plan.md`, `ARQUITECTURA.md` (§4, §4.1, §10), `specs/0015-forma-y-peso-con-nombre/`, backlog de 0007.
- **Verificación:** sin fechas repetidas en los cuatro bloques, así que el orden no cambia; convertidos de vuelta a listas, son idénticos a los de antes. Huellas SHA-256 iguales en 12 puntos (7 pestañas con sus 8 gráficas de Forma y la de peso, plan, «Qué hacer» de cada día, fichas de Zara y Alcobendas, Resumen). `coach.py` viejo y nuevo dan el mismo Resumen con los mismos datos. Escritorio y móvil sin errores; las gráficas se redibujan al cambiar el tamaño. Ningún valor de salud sale del equipo ni se escribe en el repositorio.
- **Backlog:** `0007/B2` → `hecho (spec 0015, T5)`.

## 2026-11-24 — Semanas y carreras de `plan.json` como objetos con nombre (spec 0014)
- **Qué:** en `plan.json`, cada semana pasa de lista a objeto `{n, lunes, fase, km, larga, clave, cuestas, carrera}` y cada carrera a `{fecha, nombre, distancia, provisional}`. El dashboard (`PL.weeks`, `PL.races`) y `coach.py` las leen por nombre. `comprobar.py plan` exige el formato nuevo: rechaza una lista con un mensaje que dice que es el formato antiguo, nombra el campo que falta o está mal, y avisa de un campo desconocido.
- **Por qué:** resuelve 0007/B1. Había que contar posiciones para saber qué era cada valor, y el código leía `w[3]`, `r[2]`…: un campo movido de sitio lo desplazaba todo sin dar error.
- **Ficheros:** `plan.json`, `build_dashboard.py`, `coach.py`, `comprobar.py`, regla `plan.md`, skill `cambiar-plan`, `CLAUDE.md`, `ARQUITECTURA.md` (§4.1, §6.1, §10), `specs/0014-semanas-y-carreras-con-nombre/`, backlog de 0007.
- **Verificación:** convertido con un script; de vuelta a listas, las 22 semanas y las 6 carreras son idénticas al original. Huellas SHA-256 iguales antes y después en 13 puntos: el HTML de las 7 pestañas, `dayPlan()`, `steps()` en los 154 días, las fichas de Zara y Alcobendas y el Resumen. El Resumen se comparó además ejecutando `coach.py` viejo y nuevo con los mismos datos: idéntico. Siete copias rotas de `plan.json` dan su error o aviso. Escritorio y móvil sin errores de consola ni scroll horizontal.
- **Durante el cambio:** la primera comparación del Resumen salió distinta. `coach.py` tenía dos `n, start, … = cur` que, con un objeto, cogían los nombres de los campos en vez de los valores, sin dar error. La búsqueda de accesos por posición no lo veía; lo detectó la huella. Corregido y anotado en la regla `plan.md`. Además, la huella de la pestaña Nutrición variaba entre pasadas por un envoltorio de tabla que `ui/mobile.js` añade solo a veces; se calcula quitando ese envoltorio.
- **Backlog:** `0007/B1` → `hecho (spec 0014, T6)`.

## 2026-11-24 — Textos de las sesiones en `plan.json` (spec 0013)
- **Qué:** nueva sección `textos` en `plan.json` con las rutinas de fuerza en casa y de gimnasio (antes `STR` y `GYM`), la estrategia de cada carrera (`RACE`), la tabla km a km de Zara (`ZARA`) y 17 bloques fijos de la ficha «Qué hacer» de `steps()`. El código solo decide qué texto toca cada día (`TX`, `TS`). `cargar_plan()` exige la sección y `comprobar.py plan` valida su forma y que existan todas las claves `TS.nombre` que usa el código. Se quita una línea muerta de `steps()` (el caso «Pilates antes de Zara» estaba repetido).
- **Por qué:** resuelve 0006/B1. Para cambiar una frase de una rutina o de una carrera había que tocar el JavaScript.
- **Ficheros:** `plan.json`, `build_dashboard.py`, `comprobar.py`, regla `plan.md`, skill `cambiar-plan`, `ARQUITECTURA.md` (§6.1, §6.4, §6.5, §10), `specs/0013-textos-de-sesion-a-datos/`, backlog de 0006.
- **Verificación:** los textos se sacaron ejecutando el propio código en Node, no a mano. Huellas SHA-256 iguales antes y después para `steps()` en los 154 días del plan, para 858 sesiones inventadas (39 casos, uno por rama, en cada una de las 22 semanas) y para el HTML de la ficha de Zara. `comprobar.py plan` pasa con el plan real y falla con su mensaje en seis copias rotas. Dashboard sin errores de consola; las 7 pestañas con contenido; en móvil, sin scroll horizontal.
- **Durante el cambio:** la primera expresión regular de `comprobar.py` cogía un comentario del código como clave y no veía la clave escrita tras `...`. Corregido antes de verificar.
- **Backlog:** `0006/B1` → `hecho (spec 0013, T5)`. Nuevos: `0013/B1` (plantillas para los textos con datos) y `0013/B2` (tarjetas fijas de la pestaña Plan).

## 2026-11-24 — Módulo común para los scripts de entrenamientos (spec 0012)
- **Qué:** nuevo `scripts/entrenamientos/garmin_comun.py` con `proteger`, `conectar`, `PACE`, `RUN`, `ritmo`, `rango`, `borrar` y `subir`. Los 5 scripts de entrenamientos lo usan y ya no repiten la protección `--ejecutar`, el login, las constantes ni las funciones de ritmo (antes con tres nombres: `rango`, `t` y `target`). README de la carpeta, skill `crear-entrenamiento-garmin` y regla `python.md`: un script nuevo usa el módulo.
- **Por qué:** resuelve 0002/B2. Cada script copiaba unas 15 líneas iguales; un cambio en la ruta de los tokens o en el formato del ritmo había que hacerlo en cinco sitios.
- **Ficheros:** `scripts/entrenamientos/` (módulo nuevo, los 5 scripts y README), `.claude/skills/crear-entrenamiento-garmin/SKILL.md`, `.claude/rules/python.md`, `ARQUITECTURA.md` (§2.2, §12), `specs/0012-modulo-comun-entrenamientos/`, backlog de 0002.
- **Verificación:** arnés fuera del repositorio que bloquea la red y sustituye `garminconnect.Garmin` por un falso que anota las llamadas. Los 5 scripts, ejecutados con `--ejecutar` dentro del arnés, hacen las mismas llamadas con los mismos datos antes y después (huella SHA-256 del JSON de borrados, entrenamientos subidos, fechas y envíos: 5 de 5 iguales). Comprobado que el arnés bloquea una conexión real. Sin `--ejecutar`, los 5 salen con «no se ha tocado Garmin». Ninguna llamada llegó a Garmin.
- **Cambio de comportamiento menor:** los borrados de `create_workout_300_800.py` y `create_club_november.py` ahora avisan y siguen si fallan, como ya hacían los otros dos. Algunos mensajes de consola cambian de texto.
- **Backlog:** `0002/B2` → `hecho (spec 0012, T4)`. Nuevo: `0012/B1` (llevar el arnés al repositorio como comprobación).

## 2026-11-24 — Reglas de Python y lanzadores sin los ficheros de `.venv` (spec 0011)
- **Qué:** `python.md` pasa de `**/*.py` a los 9 `.py` de la raíz por nombre más `scripts/**/*.py`. `lanzadores.md` pasa de `*.bat` a los 2 `.bat` por nombre. Nota de mantenimiento en las reglas y en `ARQUITECTURA.md` §12: un `.py` o `.bat` nuevo en la raíz se añade a su regla.
- **Por qué:** resuelve 0001/B3. `**/*.py` se aplicaba a 769 ficheros de `.venv`, y `*.bat` a `activate.bat` y `deactivate.bat` (esto último descubierto al preparar la spec). Acortar a `*.py` no bastaba, porque la herramienta de búsqueda aplica ese patrón también a subcarpetas.
- **Ficheros:** `.claude/rules/python.md`, `.claude/rules/lanzadores.md`, `CLAUDE.md`, `ARQUITECTURA.md`, `specs/0011-reglas-sin-venv/`, backlog de 0001.
- **Verificación:** con la herramienta de búsqueda, los patrones nuevos coinciden con los 14 `.py` y los 2 `.bat` del proyecto y con ninguno de `.venv` (antes, 783 y 4). Ningún nombre listado existe dentro de `.venv`. El emparejador interno de Claude Code no se puede probar directamente; los nombres exactos no dependen de él.
- **Backlog:** `0001/B3` → `hecho (spec 0011, T3)`. Nuevo: `0011/B1` (comprobar automáticamente que cada fichero del proyecto está cubierto por su regla).

## 2026-11-24 — Validación del formato de `plan.json` (spec 0010)
- **Qué:** nuevo modo `comprobar.py plan`. Valida carreras, semanas, detalle y días: fechas válidas, lunes que caen en lunes y consecutivos, semanas numeradas sin huecos, tipos de día (leídos del mapa `COL` del código), `km` numérico, `w` de una semana existente, pasos `[texto, texto]` y variantes `fv` conocidas. Un campo desconocido o una fecha fuera del plan dan aviso sin parar. `build_dashboard.py` lo ejecuta justo después de cargar el plan y se para si hay errores.
- **Por qué:** resuelve 0006/B2. Una errata en `plan.json` hacía desaparecer una sesión del calendario sin ningún aviso.
- **Ficheros:** `comprobar.py`, `build_dashboard.py`, skill `cambiar-plan`, regla `plan.md`, `ARQUITECTURA.md` (§2.3, §4, §6.1, §10), `README.md`, `specs/0010-validar-plan-json/`, backlog de 0006.
- **Verificación:** el `plan.json` real pasa sin errores ni avisos. Diez copias con un error distinto cada una fallan con su mensaje y código 1; dos copias con avisos dan código 0. Con un plan roto, `build_dashboard.py` se para con código 1 sin tocar `dashboard.html`. Un tipo de día nuevo añadido a `COL` se acepta sin tocar `comprobar.py`.
- **Durante el cambio:** la primera versión informaba una semana saltada con 18 errores (uno por cada semana posterior). Se cambió para comparar cada semana con la anterior; ahora da 3 errores claros.
- **Backlog:** `0006/B2` → `hecho (spec 0010, T4)`.

## 2026-11-24 — Decimales con coma en todo el dashboard (spec 0009)
- **Qué:** nuevas funciones `fN(v, d)` (decimales fijos con coma) y `fR(v)` (valor ya redondeado, solo cambia el separador) en el JavaScript, y `_n(x, d)` en `coach.py`. Se sustituyen 31 `toFixed` que se mostraban, los valores sin formatear (VO2 máx, peso, W/kg, diferencias, eje de Entrenamientos) y 9 formatos del texto del Resumen. Las 4 coordenadas SVG siguen con `toFixed`.
- **Por qué:** resuelve 0008/B1. El dashboard en español mostraba «0.0 de 18 km», «TE 3.7», «51.5».
- **Ficheros:** `build_dashboard.py`, `coach.py`, `ARQUITECTURA.md` (§7.4, §7.6), `.claude/rules/interfaz.md`, `.claude/rules/resumen.md`, `specs/0009-decimales-con-coma/`, backlog de 0008.
- **Verificación:** escaneo del texto visible (7 pestañas, vistas de la gráfica de Hoy, Agenda con 60 días, detalle de actividad y sesión del plan): de 258 decimales con punto a 0, con la misma secuencia de números en cada vista. Coordenadas SVG con la misma huella. 38 textos emergentes de 14 gráficas sin punto decimal. Resumen idéntico salvo el separador en 5 textos. `comprobar.py dashboard` OK y sin errores de consola.
- **Backlog:** `0008/B1` → `hecho (spec 0009, T5)`.

## 2026-11-24 — Diseño: jerarquía de Hoy, Agenda compacta y colores de estado (spec 0008)
- **Qué:**
  - **Hoy:** la valoración de recuperación pasa justo bajo la sesión del día; en móvil, carrera y semana van en una fila compacta.
  - **Agenda:** hoy primero, los dos días siguientes en una franja «Próximos días» y la recuperación de cada día en una sola línea; en móvil, menos relleno y letra más pequeña en líneas secundarias.
  - **Colores:** cuatro variables de estado (`--ok`, `--warn`, `--bad`, `--neutral`) con versión oscura, que sustituyen 46 colores fijos.
  - **Pestañas:** al cambiar de pestaña, la página vuelve arriba.
- **Por qué:** resuelve 0003/B4. Lo importante de cada pantalla no se veía primero y los colores de estado usaban dos tonos distintos sin variante oscura.
- **Ficheros:** `build_dashboard.py`, `ui/mobile.css`, `ARQUITECTURA.md` (§7.6, §8), `specs/0008-diseno-hoy-agenda-colores/`, backlog de 0003.
- **Verificación (375 × 812 y escritorio, temas claro y oscuro):** la valoración de recuperación pasa de quedar cortada por la barra inferior (y=615–758, barra en 748) a verse entera (y=276–426). La tarjeta del 23/11 de la Agenda pasa de 422 px a 310 px (−26,5 %). Los 62 días de la Agenda conservan sus valores (60 tarjetas idénticas y 2 días futuros en la franja). Los tonos de estado solo quedan en las variables, los mapas de tipo y las series de gráficas. Volver arriba comprobado en tres cambios de pestaña. Sin desplazamiento horizontal, sin errores de consola y `comprobar.py dashboard` OK.
- **Durante el cambio:** se aclaró con el usuario que los colores de las series de gráficas se quedan (CA5). El primer intento de volver arriba usaba desplazamiento suave y no terminaba; se cambió a salto instantáneo.
- **Backlog:** `0003/B4` → `hecho (spec 0008, T6)`. Nuevos: `0008/B1` (decimales con coma) y `0008/B2` (marcas del eje de sueño).

## 2026-11-24 — Recuperación y pasos como objetos con nombre (spec 0007)
- **Qué:** las filas de `PL.health` (15 campos) y `PL.stats` (5 campos) pasan de listas a objetos con nombre (`fecha`, `sueno_h`, `bb_despertar`, `kcal`…). Se cambian todas sus lecturas por posición: 123 en el JavaScript (pestañas Hoy, Nutrición y Agenda) y 15 en `coach.py`. Las sustituciones se hicieron función por función para no tocar otras listas con índices (nivel de alerta, pasos de sesión, serie de peso).
- **Por qué:** resuelve la parte más frágil de 0003/B5. Un cambio de columna ya no rompe lecturas sin aviso.
- **Ficheros:** `build_dashboard.py`, `coach.py`, `ARQUITECTURA.md` (§4, §4.1, §10), `.claude/rules/plan.md`, skill `revision-semanal`, `specs/0007-objetos-con-nombre/`, backlogs de 0003 y 0007.
- **Verificación:** HTML de cada pestaña idéntico antes y después (11 huellas: 7 pestañas, 3 vistas de la gráfica de Hoy y la Agenda con 60 días), sin «undefined» ni «NaN» y sin errores de consola. Salida de `coach()` idéntica. Búsqueda sin lecturas por posición restantes. El HTML crece de 1.325 KB a 1.362 KB.
- **Backlog:** `0003/B5` → hecho para `health` y `stats`; el resto (`semanas`, `carreras`, `pred`, `lt`, `vo2`, peso) pasa a `0007/B1` y `0007/B2`.

## 2026-11-24 — Plan de entrenamiento en `plan.json` (spec 0006)
- **Qué:** los datos del plan salen del código a `plan.json`: `carreras`, `semanas`, `detalle` y `dias` (las 12 sesiones por fecha que estaban escritas en `dayPlan()`). `build_dashboard.py` lo lee con `cargar_plan()`, que convierte las claves de `detalle` a número y se para con un mensaje claro si el JSON está mal. `dayPlan()` aplica `PL.dias` después de la semana tipo. La semana tipo y los textos de sesión siguen en el código.
- **Por qué:** resuelve 0003/B2. Cambiar el plan ya no exige tocar código.
- **Ficheros:** `plan.json` (nuevo), `build_dashboard.py`, `.claude/rules/plan.md`, skills `cambiar-plan` y `revision-semanal`, `CLAUDE.md`, `ARQUITECTURA.md` (§2.3, §4, §6, §10, §12), `README.md`, `specs/0006-plan-en-json/`, `specs/0003-backlog-al-cierre/backlog.md`.
- **Verificación:** calendario de `dayPlan()` idéntico antes y después en los 154 días (misma huella SHA-256); `coach` y el resto de `PL` idénticos campo a campo; las notas no llegan al calendario. Cuatro casos de error (sintaxis, sección que falta, clave de detalle no numérica, fichero inexistente) paran la carga con su mensaje. `comprobar.py dashboard` OK; las 7 pestañas con contenido y sin errores de consola.
- **Backlog:** `0003/B2` → `hecho (spec 0006, T6)`. Nuevos: `0006/B1` (textos de sesión del front a datos) y `0006/B2` (validar el formato de `plan.json`).
- **Nota:** el comentario de la semana posterior a Zara incluía el peso del usuario; al pasarlo a `nota` se quitó ese dato.

## 2026-11-24 — Comprobación automática del dashboard y de las specs (spec 0005)
- **Qué:** nuevo `comprobar.py` con dos modos. `dashboard`: JavaScript por `node --check` (cada bloque y todos unidos), JSON incrustado válido y cada pestaña con contenedor y función en `setTab()`. `specs`: en las specs cerradas, criterios marcados, tareas hechas, «Revisión al cierre» y estado `hecho` de los ítems de backlog resueltos. `build_dashboard.py` lo ejecuta al terminar y sale con error si falla. Skills `verificar-dashboard` y `cambio-sdd` lo usan.
- **Por qué:** resuelve 0003/B3 (un HTML roto, como con `fH`, pasaba desapercibido) y 0003/B1 (specs cerradas sin revisar el backlog).
- **Ficheros:** `comprobar.py` (nuevo), `build_dashboard.py`, `.claude/skills/verificar-dashboard/SKILL.md`, `.claude/skills/cambio-sdd/SKILL.md`, `ARQUITECTURA.md`, `README.md`, `specs/0005-comprobacion-automatica/`, `specs/0003-backlog-al-cierre/backlog.md`.
- **Verificación:** el dashboard real pasa (código 0). Cuatro copias manipuladas fallan con código 1 y el motivo correcto: `const` duplicada, pestaña sin contenedor, choque entre bloques y JSON roto. Las specs reales pasan; una copia con una spec cerrada sin revisión y otra con un ítem de backlog sin marcar fallan. Todas las pruebas, sobre copias en el scratchpad.
- **Backlog:** `0003/B3` → `hecho (spec 0005, T3)`; `0003/B1` → `hecho (spec 0005, T5)`. Nuevo `0005/B1`: comprobar el contenido de las pestañas en un navegador sin ventana.

## 2026-11-24 — Backlog por spec, con estado que sigue a las tareas (spec 0004, sustituye a 0003)
- **Qué:** se elimina el backlog global (`BACKLOG.md`). Cada spec vuelve a tener solo su backlog. Los ítems tienen estado `pendiente`, `en curso (spec NNNN, Tn)`, `hecho (spec NNNN, Tn)` o `descartado`, y cambian en el momento en que cambia la tarea que los resuelve. `tareas.md` tiene una columna «Backlog» con el ítem que resuelve cada tarea. Las cuatro mejoras propuestas el 24/11 pasan al backlog de 0003 (B2–B5).
- **Por qué:** el usuario no quiere backlog global y quiere que el estado del backlog se actualice al terminar las tareas.
- **Ficheros:** `BACKLOG.md` (eliminado), backlogs de 0001, 0002 y 0003, `specs/_plantilla/` (backlog, tareas y spec), `specs/README.md`, `.claude/rules/sdd.md`, `.claude/skills/cambio-sdd/SKILL.md`, `ARQUITECTURA.md`, `specs/0003-backlog-al-cierre/spec.md` (sustituida).
- **Verificación:** no queda ninguna referencia a `BACKLOG.md` fuera del histórico. Los 10 ítems de los backlogs están en `pendiente`, que es su estado real: ninguno se ha resuelto todavía.

## 2026-11-24 — El backlog se actualiza al cerrar cada spec (spec 0003, sustituida por 0004)
- **Qué:** nuevo backlog global `BACKLOG.md` con IDs `BL-NNN`. Revisión del backlog obligatoria antes de cerrar una spec (sección «Revisión al cierre» y criterio fijo `CA-cierre` en la plantilla). Proceso actualizado en `specs/README.md`, la regla `sdd.md` y el skill `cambio-sdd`. Revisión a posteriori de los backlogs de 0001 y 0002.
- **Por qué:** al cerrar 0001 y 0002 su backlog no se revisó y los pendientes de specs cerradas dejaban de verse.
- **Ficheros:** `BACKLOG.md` (nuevo), `specs/_plantilla/backlog.md`, `specs/_plantilla/spec.md`, `specs/README.md`, `.claude/rules/sdd.md`, `.claude/skills/cambio-sdd/SKILL.md`, backlogs de 0001, 0002 y 0003, `ARQUITECTURA.md`.
- **Verificación:** CA1–CA6 comprobados. `BACKLOG.md` tiene 10 ítems abiertos: 5 de 0001 y 0002, 4 propuestas de mejora y 1 de la propia 0003. Las tres specs tienen su «Revisión al cierre». Enlaces relativos comprobados.

## 2026-11-24 — Scripts de entrenamientos como referencia versionada (spec 0002)
- **Qué:** los cinco `create_*.py` pasan de la raíz a `scripts/entrenamientos/` y se suben a git. Cada uno localiza los tokens en la raíz del proyecto y no toca Garmin salvo que se ejecute con `--ejecutar`. Los IDs de entrenamientos antiguos quedan marcados como `OBSOLETO`. README nuevo en la carpeta con el patrón que enseña cada script. Documentación, skills y reglas apuntan a la nueva carpeta.
- **Por qué:** el usuario quiere tener los scripts en el repositorio como referencia para crear sesiones nuevas.
- **Ficheros:** `scripts/entrenamientos/*.py` (movidos y protegidos), `scripts/entrenamientos/README.md` (nuevo), `.gitignore`, `ARQUITECTURA.md` (§2.2, §2.5, §10, §12 y diagrama), `README.md`, `CLAUDE.md`, `.claude/rules/python.md`, skills `crear-entrenamiento-garmin` y `actualizar-dashboard`.
- **Verificación:** los cinco scripts, ejecutados sin `--ejecutar`, salen con el mensaje y sin iniciar sesión (código 1, sin nuevas líneas en `sync.log`). La ruta calculada apunta a `.garmin_tokens` de la raíz. Ninguna referencia a la ruta antigua. Ningún script se ejecutó contra Garmin.
- **Fuera de alcance:** `assign_novablast.py` sigue local y fuera de git (backlog B1).
- **Commit:** `3046c88` (cambio) y el siguiente (cierre de la spec).

## 2026-11-24 — Reglas del proyecto en `.claude/rules/` (spec 0001)
- **Qué:** siete ficheros de reglas por tema. Dos se aplican siempre (`privacidad.md`, `sdd.md`) y cinco solo a los ficheros que les corresponden, con `paths:` (`python.md`, `plan.md`, `interfaz.md`, `resumen.md`, `lanzadores.md`). `CLAUDE.md` queda con lo general y un índice.
- **Por qué:** las reglas estaban mezcladas en un único fichero y Claude no distinguía cuándo aplicaban.
- **Ficheros:** `.claude/rules/*.md` (nuevos), `CLAUDE.md`, `ARQUITECTURA.md`, `specs/0001-reglas-del-proyecto/`.
- **Verificación:** CA1–CA5 comprobados. Los `paths:` coinciden con ficheros reales. Ninguna regla de la versión anterior de `CLAUDE.md` quedó sin sitio. Pendiente B3: `python.md` también se aplica a `.venv`.
- **Commit:** pendiente de subir.

## 2026-11-24 — Cada spec tiene SDD, backlog y plan de tareas (sin spec: cambio del propio proceso)
- **Qué:** cada spec pasa a ser una carpeta con `spec.md`, `backlog.md` y `tareas.md`. Se sustituye la plantilla suelta por `specs/_plantilla/`.
- **Por qué:** el usuario quiere que cada cambio tenga su SDD, su backlog y su plan de tareas.
- **Ficheros:** `specs/README.md`, `specs/_plantilla/` (nuevo), `specs/_plantilla.md` (eliminado), `.claude/skills/cambio-sdd/SKILL.md`, `CLAUDE.md`, `ARQUITECTURA.md`.
- **Verificación:** revisión de los ficheros y de los enlaces entre ellos.
- **Commit:** pendiente de subir en el mismo commit que esta entrada.

## 2026-11-24 — Todo el proceso manual: se elimina la tarea programada (sin spec, anterior al SDD)
- **Qué:** se elimina la tarea `GarminDailySync` (07:00). Se quitan las referencias en documentación, skills y en un texto del pie del dashboard.
- **Por qué:** el usuario quiere ejecutar todo a mano.
- **Ficheros:** `ARQUITECTURA.md`, `CLAUDE.md`, `README.md`, `run_sync.bat`, `Actualizar dashboard.bat`, `build_dashboard.py`, skills `arreglar-sincronizacion` y `documentar-cambios`.
- **Verificación:** la tarea ya no aparece en el Programador de tareas; búsqueda de referencias sin resultados.
- **Commit:** `7df3690`, `1933a93`.

## 2026-11-24 — Rutina manual y orden de los skills (sin spec)
- **Qué:** tabla de rutina en `CLAUDE.md` (qué skill usar en cada momento y qué va después). README describe el uso manual.
- **Por qué:** que las skills tengan sentido en un flujo sin automatizar.
- **Ficheros:** `CLAUDE.md`, `README.md`.
- **Verificación:** revisión de texto.
- **Commit:** `6cc429b`.

## 2026-11-24 — Cuatro skills nuevos (sin spec)
- **Qué:** `revision-semanal`, `arreglar-sincronizacion`, `crear-entrenamiento-garmin` (con confirmación previa) y `ajustar-resumen`.
- **Por qué:** faltaban procedimientos para las tareas habituales.
- **Ficheros:** `.claude/skills/*/SKILL.md`, `ARQUITECTURA.md` (inventario).
- **Verificación:** nombre y enlaces comprobados. Pendiente de probar en una sesión nueva.
- **Commit:** `f1b8a93`.

## 2026-11-24 — Configuración para Claude (sin spec)
- **Qué:** `CLAUDE.md` con reglas del proyecto y cuatro skills: `actualizar-dashboard`, `cambiar-plan`, `verificar-dashboard`, `documentar-cambios`. `.gitignore` deja subir `.claude/` salvo la configuración local.
- **Por qué:** dejar el proyecto listo para trabajar con Claude.
- **Ficheros:** `CLAUDE.md`, `.claude/skills/`, `.gitignore`, `ARQUITECTURA.md`.
- **Verificación:** enlaces entre skills comprobados.
- **Commit:** `4f10f08`.

## 2026-11-24 — README (sin spec)
- **Qué:** README con instalación, primer uso, uso diario, estructura y privacidad.
- **Ficheros:** `README.md`.
- **Commit:** `d9914a0`.

## 2026-11-24 — Repositorio en GitHub (sin spec)
- **Qué:** repositorio inicial con solo el código. Visibilidad cambiada de pública a privada. Datos, tokens, dashboard generado y logs excluidos.
- **Ficheros:** `.gitignore` y todo el código fuente.
- **Commit:** `5359bc2`.

## 2026-11-24 — Documentación completa (sin spec)
- **Qué:** `ARQUITECTURA.md` con el mapa completo del proyecto: datos, generación, motor del Resumen, plan, front-end, lanzadores y puntos frágiles.
- **Ficheros:** `ARQUITECTURA.md`.

## 2026-11-24 — Agenda y resumen diario (sin spec)
- **Qué:** nueva pestaña Agenda con una tarjeta por día: plan, actividades, recuperación, valoración y resumen escrito con consejo para el día siguiente. Entrada en la barra móvil.
- **Por qué:** el usuario quería ver cada día con su resumen.
- **Ficheros:** `build_dashboard.py`, `ui/mobile.js`.
- **Verificación:** navegador en escritorio y móvil, sin errores de consola tras corregir un identificador duplicado.

## 2026-11-24 — Lanzador con doble clic (sin spec)
- **Qué:** `Actualizar dashboard.bat` ejecuta sincronización, detalles y generación, y abre el dashboard.
- **Por qué:** actualizar todo con un clic.
- **Ficheros:** `Actualizar dashboard.bat`, `run_sync.bat`.
- **Verificación:** ejecutado con éxito.

## 2026-11-24 — Corrección del registro de logs (sin spec)
- **Qué:** la salida de consola de `run_sync.bat` va a `sync_output.log` en lugar de `sync.log`, para evitar un `PermissionError`.
- **Ficheros:** `run_sync.bat`.
- **Verificación:** ejecución de prueba sin error.
