# Inventario funcional y técnico del frontend

**Spec**: 0093 — Modernización integral del frontend
**Auditoría estática**: 2026-12-08
**Datos inspeccionados**: solo fuentes, contratos versionados y pruebas con fixtures; no se abrieron `.env`, `.garmin_tokens`, `data/`, `dashboard.html`, snapshots reales ni PostgreSQL.

## Alcance y fuentes revisadas

Se revisaron las entradas de `frontend/src/`, su plantilla, estilos, cliente HTTP y pruebas; módulos JavaScript compartidos de `ui/` (excluido `ui/vendor/swagger-ui/`); endpoints y schemas de `backend/app/api/v1/` y `backend/app/schemas/`; servicios de dashboard, vistas y snapshots; CLI de generación y servidor local; contrato `docs/openapi-v1.json`; tests sintéticos frontend/backend; fuentes Android, `android/paridad.json`, Connect IQ y CI. La auditoría de consumidores y pipeline de distribución se amplía en [matriz-impacto.md](matriz-impacto.md).

## Funcionalidades y correspondencia objetivo

| Área visible | Páginas/componentes actuales | Funcionalidad, formularios y acciones observadas | Equivalencia React prevista | Datos/contrato |
|---|---|---|---|---|
| Navegación y estado común | `pages/plantilla.html`, `pages/dashboard.js`, `components/navegacion.js`, `components/mobile.js`, `components/base.js` | Diez pestañas; menú compacto; cerrar con exterior/Escape; foco al cerrar; scroll superior; tema automático/claro/oscuro con preferencia local; estado de API; error y reintento; indicador/acción/progreso de sincronización; aviso de coherencia del plan; recarga fresca | `app/router.tsx`, `components/layout/`, `ThemeProvider`, `SyncButton`, estados comunes | `/health`, `/dashboard`, `/vistas`, `POST /sync`; fuente de negocio en respuestas FastAPI |
| Hoy | `pages/hoy.js`, `ui/salud.js`, `ui/nutricion.js` | Sesión del día/siguiente, recuperación/sueño, VFC y FC en reposo, sincronización, próximos entrenamientos/competición, progreso diario, comida del día y estados sin datos | `features/hoy/`, `TrainingCard`, `RecoveryCard`, `RaceCard` | Dashboard/vistas; la lógica de recuperación y comida diaria actual existe en módulos `ui/` sin DOM |
| Resumen | `pages/resumen.js`, `ui/resumen.js` | Veredicto, avisos, indicadores, objetivo y cumplimiento semanal, volumen planificado/real, pasos/calorías; alternancia de tabla/gráfica para datos diarios | `features/resumen/`, `MetricCard`, `ChartCard`, tabla accesible | Dashboard/vistas del backend; `ui/resumen.js` calcula series derivadas para clientes actuales |
| Agenda | `pages/agenda.js`, `ui/agenda.js` | Calendario por semana; avanzar 30 días; elegir fecha; resumen diario; sesiones/actividades; recuperación; cumplimiento; abrir ficha de día/sesión/actividad | `features/agenda/`, `Calendar`, `WeekCalendar`, `DateRangeSelector` | `views.agenda` y datos del dashboard; `ui/agenda.js` agrupa/describe días |
| Forma | `pages/forma.js`, `ui/forma.js`, `ui/salud.js` | VO2 máx. y cambio temporal; predicciones; VFC/sueño/recuperación; estado/equilibrio y carga Garmin; umbral de lactato; marcas/series; zapatillas y desgaste; abrir actividades relacionadas; selección de periodo de recuperación | `features/forma/`, métricas, gráficas ECharts y enlaces a actividad | Dashboard/vistas; se detectan cálculos JavaScript en umbral, marcas/series, agregados y recuperación |
| Actividad — listado | `pages/actividad.js`, `ui/actividad.js`, `components/vistas.js`, `components/navegacion.js` | KPIs; periodos; chips por deporte/tipo; unidad; buscar por nombre/tipo/lugar; ordenar por fecha/distancia/duración/calorías; cargar más; ver volumen y distribución/calendario por periodo | `features/actividad/ActivityListPage.tsx`, filtros, `DataTable` y gráficas | `views.actividad.periodos`, datos de actividad/dashboard; búsqueda y orden son presentación; agregados precomputados son respuesta backend |
| Actividad — detalle | `components/detalle.js`, `pages/actividad.js`, `components/graficos.js` | Abrir/cerrar por botón/fondo/Escape; resumen y KPIs; ritmo, FC, cadencia, potencia y elevación si existen; zonas; vueltas/series; clima; campos parciales; valores nulos diferenciados; selector/carga de más | `ActivityDetailPage`, `ActivityCard`, ECharts, tablas de vueltas/series | `views.actividad.detalle` y datos/detalles de actividad |
| Comparación de actividades | `pages/comparar.js`, `ui/comparar.js`, `ui/comparar_pruebas.js` | Con conexión: elegir dos actividades compatibles, revisar diferencias y resumen copiable; en snapshot: acción deshabilitada con «Requiere conexión», sin petición ni cálculo | `features/actividad/ActivityComparison.tsx` | Conectado: `GET /api/v1/comparacion?a=&b=` y `vistas_service.comparacion`. `ui/comparar.js` calcula hoy la comparación offline; el propietario aprobó que React exija conexión. |
| Plan | `pages/plan.js`, `ui/plan.js` | Calendario y semanas; sesiones/pasos; objetivo, carreras/competición, fases; detalle de sesión/día; cumplimiento y actividad realizada; navegación por fechas | `features/plan/PlanPage.tsx` y componentes de calendario/detalle | `/plan` para lectura y mutaciones si están en la UI; datos de plan y dashboard; reglas de negocio deben quedar en backend |
| Nutrición | `pages/nutricion.js`, `pages/nutricion-calendario.js`, `ui/nutricion.js` | Menús/texto del plan; días y calendario; calorías/carbohidratos; consulta nutricional y comida del día; estados sin peso/sin datos | `features/nutricion/`, `NutritionPage`, calendario y tarjetas | Dashboard/vistas; menú y objetivos son datos de backend/plan; no recalcular nutrición en React |
| Comidas (formulario dentro de Nutrición) | `pages/comidas.js`, lógica de formularios en `pages/nutricion.js`, `ui/comidas.js` | Cambiar fecha/momento; crear comida con borrador; editar; guardar/cancelar; borrar con confirmación; errores y reintento; maxlength y orden diario | `features/nutricion/MealForm.tsx`, `MealCalendar.tsx` | `GET/POST/PATCH/DELETE /api/v1/comidas`; textos nunca a logs ni fixtures |
| Notas | `pages/notas.js`, `pages/apuntes.js`, `ui/notas.js` | Agenda por fecha; crear/editar/cancelar; validar; borrar con confirmación; conservar borrador tras fallo; reintentar; contexto offline informativo | `features/notas/NotasPage.tsx`, `NoteForm.tsx` | `GET/POST/PATCH/DELETE /api/v1/notas`; la escritura conectada solo por API local |
| Peso y báscula | `pages/peso.js`, `ui/peso.js` | Última medición, evolución, diferencias frente a anterior; peso, grasa, músculo, agua y otras series disponibles; huecos; actualización visual | `features/peso/`, gráficas y tabla accesible | `GET /api/v1/peso`, `GET /api/v1/bascula`; escritura por `PUT/DELETE` solo si existe capacidad visible en el inventario detallado |
| Artículos | `pages/articulos.js`, `ui/articulos.js` | Índice ordenado; abrir/volver; texto y bloques; listas/tablas; referencias a fechas/sesiones y navegación; contenido vacío | `features/articulos/ArticulosPage.tsx`, renderizado tipado y seguro | Dashboard/vistas derivados del plan; escapar o sanear contenido, no activar HTML arbitrario |

## Gráficas y visualizaciones observadas

Las gráficas manuales usan `components/graficos.js` y SVG construido en código. Las páginas crean leyendas, formatos y tooltips, y algunas usan tablas alternativas. La migración debe cubrir, según disponibilidad de datos: barras de sueño; evolución de VFC/FC en reposo; VO2; predicciones; carga/equilibrio; volumen semanal planificado/real; pasos y calorías con tabla/gráfica; umbral/lactato; series de ritmo/FC/cadencia/potencia/elevación/eficiencia; zonas cardíacas; vueltas/series; actividad por periodo/tipo/calendario; comparación; recuperación; peso y composición corporal. No todas las series están presentes en cada actividad; `null` representa dato ausente, nunca cero inventado.

## Formularios, filtros e interacciones transversales

- Formulario de nota: fecha, texto, longitud máxima, crear/editar/guardar/cancelar, confirmación de borrado, errores recuperables conservando texto.
- Formulario de comida: fecha, momento, texto, borrador durante edición, crear/editar/guardar/cancelar/borrar y confirmación; agenda ordenada por fecha/momento.
- Sincronización manual: acción conectada que comunica curso, éxito/error y recuentos del backend; nunca se dispara por cambiar de pestaña ni se ejecuta durante generación de fixtures/snapshots.
- Filtros de actividad: consulta, periodo, tipo/deporte, unidad, orden y paginación/carga incremental; comparación dispone de modo y selección independientes.
- Fechas: navegación semanal/diaria, mes/periodo, selección de día y vuelta desde fichas; visualización es-ES y valores/unidades actuales.
- Capa común: espera/carga, vacío, error/reintento, API caída, datos no sincronizados, edad del snapshot, validación/conflicto y modo conectado/offline.

## Endpoints y schemas observados

El router de FastAPI (`backend/app/api/router.py`, `backend/app/api/v1/*.py`) monta `/api/v1/`:

| Ruta | Uso actual o capacidad contratada | Mutación |
|---|---|---|
| `GET /health` | Estado y disponibilidad local | No |
| `GET /dashboard` y `?fresco=true` | Datos principales; ETag/If-None-Match/304 | No |
| `GET /vistas` | Vistas preparadas, con ETag | No |
| `GET /comparacion?a=&b=` | Comparación preparada, errores 404/422 | No |
| `POST /sync` | Sincronización manual, solo acción explícita | Sí, provoca sincronización real; prohibida en pruebas y generación |
| `/notas` GET/POST/PATCH/DELETE | Agenda CRUD de notas | Sí |
| `/comidas` GET/POST/PATCH/DELETE | Agenda CRUD de comidas | Sí |
| `/plan` GET/PATCH y `/{seccion}/{clave}` PUT/DELETE | Lectura y cambios versionados del plan | Sí |
| `/peso` GET y `/{fecha}` PUT/DELETE | Lectura y cambios de peso | Sí |
| `/bascula` GET y `/{fecha}` PUT/DELETE | Lectura y cambios de medición | Sí |

Los schemas Pydantic/OpenAPI revisados incluyen `DashboardResponse`, `HealthResponse`, `VistasResponse`, `ComparacionResponse`, `Notas`/`NotaNueva`/`NotaCambio`, `Comidas`/`ComidaNueva`/`ComidaCambio`, `PlanResponse`/`PlanCambio`/`PlanVersion`, schemas de `peso`, `bascula`, errores y sincronización. `docs/openapi-v1.json` es el contrato generado existente. FastAPI aplica cabecera local, validación de Host/Origin, CORS limitado y loopback según specs 0089/0091; no se propone cambiarlo en esta auditoría.

## Cálculos JavaScript localizados y límites de migración

| Módulo | Responsabilidad actual | Destino o tratamiento previsto |
|---|---|---|
| `ui/formato.js`, `ui/tipos.js` | Presentación: fecha, hora, número, ritmo, etiquetas y color de deporte | Sustituir en web con formatters tipados/`Intl`; conservar módulos comunes mientras Android, Connect IQ o tests los consuman |
| `ui/salud.js` | Recuperación y medias/tendencias de señales diarias | Migrar consumo a campos/vistas preparados por backend; no reimplementar reglas de recuperación |
| `ui/plan.js` | Semana tipo, sesiones y cumplimiento/calendario | Presentar datos de API/snapshot; auditar toda función por dominio y consumidor antes de retirar |
| `ui/forma.js`, `ui/resumen.js`, `ui/actividad.js`, `ui/agenda.js`, `ui/peso.js`, `ui/nutricion.js`, `ui/articulos.js` | Agregación, clasificación, series, objetivos, calendarios y textos para el dashboard/app | El snapshot/`vistas` ya compone resultados de servicios/domain calculations del backend; React no debe copiar estas fórmulas |
| `ui/comparar.js` | Selección, métricas derivadas, diferencias, umbrales de cautela y resumen interpretativo | Backend conectado ya implementa `app/domain/calculations/comparar.py`; UI offline lo reimplementa actualmente. No reutilizar ni volver a portar esa lógica sin resolver la brecha con aprobación. |
| `ui/comidas.js`, `ui/notas.js` | Agrupación/orden visual por fecha/momento y adaptadores antiguos | Consultas y orden de presentación desde TanStack Query; no leer ni escribir DB |
| `ui/exportar_app.js` | Exporta/calcula snapshots derivados para consumidores móviles desde funciones comunes de `ui/` | Backend ya genera snapshots con `snapshot_service.py` y `watch_snapshot.py`; auditar y sustituir consumidor solo tras paridad nativa |

La tabla distingue operaciones de presentación (ordenar una lista, agrupar, formatear) de lógica de negocio. La auditoría de detalle debe cotejar cada función con `backend/app/domain/calculations/`, `backend/app/services/snapshot_service.py` y schemas; no se trasladará una fórmula a React solo porque exista en la UI antigua.

## Decisión aprobada: comparación conectada

La comparación conectada usa `GET /api/v1/comparacion?a=&b=`, cuyo servicio invoca `backend/app/domain/calculations/comparar.py` y entrega resultado, filas, resumen y texto. El flujo offline actual de `frontend/src/pages/comparar.js` llama directamente a `ui/comparar.js`. La salida de snapshot no incluye un resultado precomputado para cada pareja seleccionable.

El propietario decide que la comparación requiere conexión. React utilizará la respuesta de FastAPI en modo conectado y, en snapshot, deshabilitará la acción, mostrará «Requiere conexión» y no intentará una petición ni calculará la comparación. El resto de los datos del snapshot seguirá disponible offline. No se amplía el contrato de FastAPI ni el snapshot para esta capacidad. La lógica legacy se mantiene hasta migrar sus consumidores de pruebas.

## Pruebas existentes y estado de referencia

| Archivo | Alcance observado | Datos |
|---|---|---|
| `frontend/tests/http-client.test.js` | Rutas, cabecera `X-Notas`, validación y errores del cliente | Stubs |
| `frontend/tests/test_ensamblar.py` | Ensamblado conectado, origen API local y pestañas | Plantilla/fixtures |
| `frontend/tests/test_lanzador.py` | Arranque y cierre del lanzador/procesos | Stubs de proceso |
| `frontend/tests/dashboard-regression.js` | Diez pestañas, ancho 375, temas, consola, scroll, formularios y API caída | `servidor_prueba.py` y datos inventados |
| `frontend/tests/offline-regression.js`, `pagina_offline.py` | Snapshot offline, navegación y ausencia de llamadas API | `backend/tests/integration/test_snapshots.py` sintético |
| Backend `tests/contract/test_openapi.py`, `test_dashboard.py`, `tests/integration/test_snapshots.py`, `test_vistas.py` | OpenAPI, defensas API, vistas y salidas de snapshot | Fixtures inventados |
| `comprobar.py comparar`/`ui/comparar_pruebas.js` | Casos de comparación local (tipos, faltantes, métricas, cautelas y texto) | Objetos JS inventados |

No se ejecutaron capturas ni mediciones de referencia en esta auditoría estática. Se completarán en T003–T005 antes de migrar una vista. No se han leído valores de usuario.

## Criterio de aceptación acordado

La comparación de actividades funciona conectada; en snapshot debe mostrar «Requiere conexión» y no emitir solicitudes. Esta decisión se probará con datos sintéticos. Antes de retirar `ui/comparar.js`, se migrarán o conservarán explícitamente sus referencias de pruebas golden y herramientas.

## Flujos reales de compilación, servidor, API, snapshot y Cordova (T006)

**Revisado**: 2026-12-08, leyendo `frontend/ensamblar.py`, `frontend/serve.py`, `backend/app/cli/generar_dashboard.py`, `backend/app/cli/servidor_local.py`, `backend/app/api/`, `backend/app/config/settings.py` y `docs/openapi-v1.json`. No se abrió ningún snapshot, dashboard ni la base.

### Web conectada

1. `Abrir dashboard.bat` ejecuta `servidor_local.py --abrir` (no sincroniza).
2. Si 5180 y 5182 están ocupados, solo abre el navegador; si lo está uno, sale con error.
3. `ensamblar.py dist` escribe `frontend/dist/`: `index.html` sin datos, `pagina.js` (los 17 trozos de `PAGINA_JS` con `ui/{formato,notas,comidas,tipos,comparar}.js` insertados), `config.js` y las copias `client.js`, `api.js`, `app.js`, `notas.js`, `comidas.js`, `dashboard.js` y `mobile.js`. Los estilos van dentro de `index.html`. No hay otra «compilación».
4. Arranca `serve.py` (5180, `frontend/dist/`, `no-store`) y `uvicorn app.main:app` (5182, 127.0.0.1, sin registro de accesos). Al cerrarse la API o la ventana, cierra los dos.
5. `app.js` pide `dashboard` (con `If-None-Match`) y, si no es 304, `vistas`; deja los datos en la página y carga el resto de guiones. Marca `body[data-lista="1"]`.
6. Al cambiar de pestaña repite la petición condicional. **Solo `/dashboard` contesta 304**; `/vistas` lleva `ETag` pero no admite revalidación, y la página solo la pide cuando el dashboard ha cambiado.

### Página con los datos dentro y Cordova

1. `generar_dashboard.py` lee la base (`dashboard_service.construir`), calcula las vistas y las recorta con `vistas_service.para_pagina` (sin la lista ni las series de actividad; deja `kpis`, `zonasPct` y `sp`).
2. Pasa `{D, X, PL, V, leido}` por la entrada de `ensamblar.py pagina`, que devuelve un solo HTML con cuatro bloques `application/json` (`dj`, `xj`, `pj`, `vj`), escapando `</`.
3. Escribe `dashboard.html` y, si existe `apk/config.xml`, `apk/www/index.html` = el mismo HTML con `<script src="cordova.js">` (`comprobar.html_apk`).
4. Escribe `android/app/src/main/assets/datos.json` (`snapshot_service.offline`) y, desde él, `connectiq/resources/jsonData/` (`watch_snapshot.reloj`).
5. Termina con `comprobar.py` `coherencia`, `dashboard` y `navegador`. `apk/compilar.ps1` exige antes `comprobar.py apk`.

La página suelta no lleva el cliente HTTP, notas ni comidas: las explica sin llamar a nada.

### Contrato local real

- OpenAPI 3.1.0, base `http://127.0.0.1:5182`, 23 operaciones bajo `/api/v1/`.
- Toda petición exige host `127.0.0.1` o `localhost`, `X-Notas: 1` (salvo la documentación) y, si llega, `Origin` de 5180. Cuerpo máximo 20 000 bytes; textos, 2000 caracteres. Todas las respuestas llevan `no-store`.
- Errores con la forma `{code, message, request_id, field_errors}`. Códigos: `sin_base` (503, la base no responde), `sin_datos` (503), `sin_sincronizar` (503), `validacion` (422), `regla` (400), `demasiado_grande` (400), `no_existe` (404), `conflicto` (409), `no_permitido` (403), `peticion` e `interno` (500). Hay un ejemplo de los principales en `frontend/tests/fixtures/errores.json`.
- La base caída da `sin_base` porque la caché mira primero la huella de la base. La página de hoy no usa el código: enseña `message`.

### Hallazgos que afectan a tareas posteriores

1. **El contrato no describe los datos principales (afecta a FR-004, SC-008 y T011–T014).** En OpenAPI, `DashboardResponse.data`, `details` y `plan`, `VistasResponse.views`, `PlanResponse.plan` y `ref`, `nueva` y `filas` de la comparación son `array` u `object` sin forma. `openapi-typescript` solo podrá tiparlos como desconocidos. La spec pide tipos generados sin definiciones manuales paralelas: hace falta decidir antes de T011 si se amplían los schemas del backend (cambio de contrato, con aprobación) o si se admite otra solución.
2. **La web de hoy no escribe peso, báscula ni plan.** El cliente HTTP no tiene esas operaciones y los únicos formularios son notas, comidas, búsqueda y orden de actividad y el texto para copiar de la comparación. Según su propio enunciado («solo si la auditoría confirma» y «solo si la UI y contrato actual las ofrecen»), T039 y T040 no tienen nada que migrar.
3. **Fallo de la ficha de carrera (spec, pendiente P6).** La página conectada no abre la ficha de una carrera con serie de ritmo: espera `sp` (la forma recortada de la página suelta) y la API da `s.sp`.
