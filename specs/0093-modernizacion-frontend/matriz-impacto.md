# Matriz de impacto y consumidores

**Spec**: 0093 — Modernización integral del frontend  
**Fecha**: 2026-12-08  
**Método**: búsqueda de referencias en código versionado y lectura de scripts/configuración. No se abrieron `dashboard.html`, `apk/www/index.html`, Android `datos.json`, `connectiq/resources/jsonData/`, `.env`, `.garmin_tokens` ni datos PostgreSQL.

## Flujo de datos y empaquetado actual

```mermaid
flowchart LR
  DB[(PostgreSQL local)] --> FASTAPI[FastAPI v1]
  FASTAPI --> APIWEB[frontend/src/http + Vanilla]
  APIWEB --> DIST[frontend/ensamblar.py dist]
  DIST --> SERVE[frontend/serve.py :5180]
  DB --> CLI[generar_dashboard.py]
  CLI --> SNAP[snapshot_service / vistas_service]
  SNAP --> HTML[ensamblar.py pagina]
  HTML --> DASH[dashboard.html]
  DASH --> CORDOVA[apk/www/index.html + Cordova]
  SNAP --> ANDROID[android/app/src/main/assets/datos.json]
  ANDROID --> CONNECTIQ[watch_snapshot -> connectiq/resources/jsonData]
  SRC[frontend/src] --> ASSEMBLER[ensamblar.py]
  UI[ui/*.js] --> ASSEMBLER
  UI --> GOLDEN[tests de comparación golden]
```

La generación no sincroniza Garmin por sí sola, pero lee PostgreSQL local y escribe artefactos generados con datos. No se ejecutó esa orden durante la auditoría. `Actualizar dashboard.bat` y `run_sync.bat` sí sincronizan Garmin y no deben usarse en pruebas ni para comparar versiones.

## Matriz de consumidores

| Consumidor/fichero | Uso actual detectado | Impacto de React | Condición para retirarlo o cambiarlo |
|---|---|---|---|
| `frontend/ensamblar.py` | Ensambla HTML conectado desde `frontend/src/`; reemplaza marcas con `ui/formato.js`, `notas.js`, `comidas.js`, `tipos.js`, `comparar.js`; otra ruta compone HTML offline con datos | Sustituir su responsabilidad por build Vite y empaquetado autocontenido, o conservar un wrapper temporal para no cambiar el CLI de golpe | Mantener ambos flujos temporales hasta que React sirva conectado/offline y Cordova con pruebas equivalentes; revisar cada marca `/*__*_JS__*/` |
| `frontend/src/` | App web Vanilla: páginas, plantilla HTML, estilos, cliente HTTP y componentes DOM | Superficie objetivo de migración a `src/**/*.tsx` y CSS/tokens; no eliminar durante el build progresivo | Retirar solo tras matriz al 100 %, ausencia de rutas legacy y referencias revisadas |
| `ui/formato.js`, `ui/tipos.js` | Formatos/tipos compartidos por página actual y herramientas JS | React puede sustituir formatos visuales; el backend ya tiene `formato_es.py` para sus datos | Conservar si lo requieren comprobaciones/scripts hasta cambiar esos consumidores en la misma tarea |
| `ui/notas.js`, `ui/comidas.js` | Agrupaciones/orden y llamadas antiguas; los formularios web están repartidos entre `pages/notas.js`, `pages/apuntes.js`, `pages/comidas.js`, `pages/nutricion.js` | CRUD migra a rutas v1, queries/mutaciones tipadas y formularios React | Mantener código temporal solo mientras pase la salida Vanilla; no copiar validaciones de negocio |
| `ui/comparar.js` | Fallback offline de comparación; `comprobar.py comparar` lo ejecuta vía `ui/comparar_pruebas.js`; golden captures generan pares sintéticos | Conectado usa `/api/v1/comparacion`; por decisión del propietario, React deshabilita la comparación en snapshot con un mensaje | Retirar solo después de migrar sus consumidores de pruebas golden/herramientas y comprobar referencias por fichero; no portarlo a React |
| `ui/plan.js` y módulos `ui/*.js` | Código de cálculos/datos de la UI y consumidores de comprobación; algunos nombres siguen apareciendo en golden y pruebas históricas | El dominio backend tiene equivalentes Python (`backend/app/domain/calculations/`) y genera `snapshot_service` | Clasificar referencia por referencia: función usada en página, comparación de referencia o utilidad de prueba; no borrar solo por nombre |
| `ui/exportar_app.js` | Sigue siendo ejecutable: `backend/tests/integration/test_snapshots.py` lo invoca para comparar el snapshot actual; `frontend/tests/pagina_offline.py` usa `generar_dashboard.exportar_app`; `comprobar.py android` compara sus versiones con `Datos.kt` y `snapshot_service.py`; golden tests de nutrición/actividad/resumen lo usan como entorno de evaluación | Separar la generación de snapshot de la presentación y sustituir cada consumidor de verificación antes de retirarlo; su estado no es solo histórico | No retirar hasta migrar las comparaciones de snapshot, pruebas golden y control de versión Android en la misma tarea, y comprobar referencias por fichero |
| `backend/app/services/snapshot_service.py` y `vistas_service.py` | Calculan/componen vistas y snapshot offline; `vistas_service.comparacion` llama al comparador de dominio | Se mantienen como fuente de datos/reglas; no se amplía snapshot para comparación offline, que requiere conexión por decisión del propietario | No modificar su contrato para esta decisión; cualquier otro campo/ruta nueva exige revisar OpenAPI/tests y aprobación de spec |
| `backend/app/cli/generar_dashboard.py` | Lee servicios, genera `dashboard.html`, `apk/www/index.html`, Android `datos.json` y recursos Connect IQ | Debe seguir siendo dueño de snapshots; invoca ensamblador del frontend para renderizar HTML | Mantener salidas y ruta de prueba de destino temporal; nunca generar sobre dashboard personal como prueba sintética |
| `backend/app/cli/servidor_local.py` | Prepara `frontend/dist/`, inicia servidor estático :5180 y API loopback :5182, cierra ambos y detecta puertos | Cambiar comando de build desde Python al nuevo artefacto estático, sin proceso Node permanente | Pruebas existentes `frontend/tests/test_lanzador.py`; no abrir API a LAN |
| `frontend/serve.py` | Sirve directorio en loopback sin caché; el CLI de servidor lo usa en producción local | Puede seguir sirviendo `dist/` estático de Vite | Verificar MIME, rutas y cierre; conservar loopback y caché segura |
| `frontend/tests/*` | Pruebas de cliente, ensamblador/lanzador, regresión UI, fixtures y offline | Reescribir/regenerar pruebas por paridad; conservar las pruebas aplicables de seguridad y offline | Eliminar solo después de que una prueba React sintética cubra el mismo caso; no bajar assertions |
| `backend/tests/golden/*` y `tests/unit/test_topologia.py` | Golden sintéticos comparan resultados Python con referencias de JS; topología verifica límites de frontend | Pueden permanecer como regresión del backend aunque ya no haya UI JS | Conservar capturas históricas como tests, no como runtime; revisar referencias rígidas a ficheros antes de retirar |
| `comprobar.py` | Comandos `topologia`, `contrato`, `dashboard`, `navegador`, `apk`, `android`, `connectiq`, `comparar`, `ci`, `specs`, `docs`; `ci` corre matriz existente | Ampliar controles para npm/OpenAPI/React/offline y retirar supuestos de ensamblado Vanilla cuando haya paridad | Cambiar junto con tests; los comandos y comprobaciones no pueden debilitarse para pasar |
| `comprobar_navegador.js` | Automatiza navegador para el dashboard HTML y opciones; invocado por comprobaciones | Reorientar al artefacto React conectado/offline sintético o dejar wrapper compatible | No ejecutar sobre `dashboard.html` real; verificar fixture temporal |
| `Abrir dashboard.bat` | Ejecuta `backend/app/cli/servidor_local.py --abrir`, no sincroniza | Seguir abriendo web local compilada | Probar puertos 5180/5182, mensajes y cierre |
| `Actualizar dashboard.bat` | Sincroniza Garmin, baja detalles, genera dashboard y compila Cordova/nativa | Actualizar pasos de build con Node durante desarrollo; mantener sync solo por pedido del usuario y no tocarlo para tests | Nunca ejecutar en esta migración; mantener aprobaciones de escrituras Garmin |
| `run_sync.bat` | Ejecuta sincronización/descarga/generación y builds en segundo plano | Revisar que build React no provoque tareas duplicadas ni procesos Node residentes | Nunca ejecutar durante implementación/verificación |
| `apk/config.xml`, `apk/package.json`, `apk/compilar.ps1` | Cordova usa `www/index.html` generado, cordova-android 15; scripts verifican dashboard y compilan/instalan | `www/index.html` debe contener el mismo bundle HTML autocontenido React; sin Capacitor | No abrir ni compilar el `www` generado con datos; pruebas con carpeta temporal/fixture |
| `android/paridad.json` | Tabla de tarjetas comunes dashboard/nativa; comprobador exige que tarjetas web existan en Kotlin o quedan pendientes; menú es diferencia intencional | Verificar semántica/tarjetas que se migran y no convertir cambios de diseño web en reescritura Android | Prueba de paridad con cada tarjeta; no eliminar tarjetas ni bajar estados para satisfacer CI |
| `android/app/src/main/java/.../ui/*.kt` y `Datos.kt` | Jetpack Compose lee snapshot JSON y dibuja app nativa | No se reescribe; mantener formato/versión del snapshot | Mantener `comprobar.py android` y build tests si forman parte del entorno; no abrir `assets/datos.json` |
| `connectiq/source/*.mc`, `manifest.xml`, `monkey.jungle`, `compilar.ps1` | App Connect IQ consume JSON local generado, sin red; target Forerunner 255 | No migrar su UI/cálculos ni cambiar formato sin necesidad | Conservar generación y comprobar versionado/tamaños; no abrir `resources/jsonData/` ni compilar con clave |
| `.github/workflows/ci.yml` | CI ejecuta `comprobar.py ci`, con Python 3.14 y Node 22 | Actualizar Node a 24 e incluir npm CI, generación de tipos, pruebas React y controles offline según tarea T054 | Conservar matriz backend, privacidad, docs, Git, Android y Connect IQ; no convertir errores a warnings |
| `README.md`, `ARQUITECTURA.md`, `docs/fuente/*`, `docs/generar.py` | Documentan ensamblado, snapshot, móvil, runtime y referencias por fichero | Actualizar en T062/T067 al retirar o añadir archivos; regenerar HTML documental solo mediante script oficial | No editar `docs/ingenieria-inversa.html` a mano |

## Hallazgos sobre el perímetro nativo

- Cordova usa actualmente el dashboard HTML generado más `cordova.js`; `apk/www/index.html` está ignorado y lleva datos, por lo que se excluyó de la lectura. `apk/config.xml` declara el punto de entrada local y `apk/package.json` fija Cordova/Android; no se ejecutó instalación ni compilación.
- Android nativo recibe `android/app/src/main/assets/datos.json`, escrito por el CLI mediante servicios Python. Solo se leyó `android/paridad.json`, que contiene nombres de tarjeta y destinos Kotlin, no datos de salud. Hay filas marcadas `pendiente`; la migración no debe empeorar esa línea base ni marcarlas hechas sin implementación y prueba real.
- Connect IQ recibe salidas generadas en `connectiq/resources/jsonData/`; solo se leyó código de generación/configuración, no esos JSON. `connectiq/compilar.ps1` requiere SDK/clave/datos y puede compilar o abrir simulador, por lo que no se ejecutó.
- Las pruebas y golden fixtures versionados tienen carácter sintético y comparan el backend con referencias anteriores de `ui/`; preservarlas sirve para la paridad de cálculos sin cargar JavaScript legacy como aplicación.
- La búsqueda de consumidores confirma referencias activas a `ui/exportar_app.js` desde `comprobar.py`, pruebas de snapshot y pruebas golden; el fichero también contiene código que evalúa módulos JS de `ui/` sin DOM. Su sustitución requiere migrar esas comprobaciones y no se puede tratar como una eliminación cosmética.
- `.github/workflows/ci.yml` instala Node 22 y delega la matriz en `comprobar.py ci`; la actualización a Node 24 y la instalación/pruebas npm son impacto previsto de T054, no un consumidor adicional del runtime legacy.

## Acciones afectadas y bloqueadas

1. T047/T048 deben cambiar lanzador y scripts con pruebas, pero no llamar a sincronización desde la instalación/build React.
2. T049 empaqueta el mismo HTML React sin inspeccionar el `www` personal ni permitir URL localhost/CDN.
3. T050 debe validar la paridad de tarjetas `android/paridad.json` con los datos preparados, sin reescribir Android nativo. Verificar cada tarjeta añadida o modificada contra su destino Kotlin y documentar las filas pendientes preexistentes.
4. T051 mantiene el formato del reloj y no usa red/credenciales.
5. T060 depende del grafo de referencias anterior: no eliminar `ui/*.js`, fixtures golden o `comprobar.py` a partir de un `rg` textual simple; clasificar uso runtime, verificación y fuente histórica.
6. La comparación React requiere conexión por decisión del propietario; T033 y T052 deben verificar el mensaje offline y cero peticiones. T060 debe conservar o migrar primero las referencias de `ui/comparar.js` desde pruebas/herramientas.
