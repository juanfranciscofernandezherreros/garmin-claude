# Informe de rendimiento — 0096

**Fecha**: 10/12/2026. **Qué es**: una medición. No se ha optimizado nada ni cambiado código de producción.

Datos inventados (500 actividades salvo que se diga otra cosa), base PostgreSQL desechable, Windows 11, 16 hilos, 32 GB, con otros programas trabajando a la vez (CPU ocupada entre el 15 % y el 66 %). «Móvil» es un navegador emulado con la CPU frenada ×4, no un teléfono. Las cifras son medianas (p50). Índice de ficheros y variabilidad: [evidencias/indice.md](evidencias/indice.md).

## En resumen

- En el ordenador, con el dashboard ya abierto, **va bien**: cambiar de pestaña tarda 20–30 ms (Forma, 0,2 s).
- Abrirlo tarda **3,5–4 s**, y **10 s** si hay que compilar la web (tras actualizar el código).
- Cada petición a la API cuesta **0,1–0,2 s aunque no haya cambiado nada**, casi todo en abrir una conexión nueva a la base y en revisar los ficheros del código.
- Cada carga descarga **7 MB**, y crece con el historial: 30 MB con 2500 actividades, 59 MB con 5000.
- La base de datos **no** es lenta: ninguna consulta pasa de 3 ms de ejecución. Lo lento es traer y convertir todos los datos.

## Línea base

| Qué | p50 | Evidencia (`scenario_id`) |
|---|---|---|
| Abrir, compilando la web | 10,2 s (6,6–6,9 s son compilar) | `arranque.frio` |
| Abrir, sin compilar | 3,4–3,9 s | `arranque.reapertura` |
| API: nada ha cambiado | 172 ms (p95 228) | `api.http.dashboard.caliente` |
| API: «no ha cambiado» (304) | 138 ms | `api.http.dashboard.304` |
| API: hay datos nuevos | 1,0 s | `api.http.dashboard.invalidado` |
| API: vistas tras datos nuevos | 1,6–1,7 s | `api.http.vistas.invalidado` |
| API: listas (notas, peso…) | 86–98 ms | `api.http.notas`, `.peso` |
| Web en escritorio, carga con la API caliente | 255–564 ms según la pestaña | `web.conectado.escritorio-light-cpu1.*.carga` |
| Web en móvil emulado, carga | 0,9–2,8 s | `web.conectado.movil-light-cpu4.*.carga` |
| Forma en móvil: cargar / cambiar a ella | 2,8 s / 1,2 s | `…movil-light-cpu4.forma.*` |
| Abrir una actividad: escritorio / móvil | 84 ms / 787 ms | `…actividad.detalle` |
| Filtrar actividades: escritorio / móvil | 46 ms / 323 ms | `…actividad.filtro` |
| Paquete de la web | 1,11 MB (358 kB comprimido) | `frontend-conectado.json` → `paquete` |
| Sincronizar, incremental (Garmin simulado) | 26 s, de ellos 0,3 s propios | `sync.representativo.incremental` |

Sin desbordamiento horizontal ni errores de consola en las 140 combinaciones medidas de la web.

## En qué se va el tiempo

**Una petición en la que nada ha cambiado** (~170 ms):

| Fase | ms | Evidencia |
|---|---|---|
| Abrir una conexión nueva a la base | 80–100 | `perfil.abrir_conexion`, `perfil.conexion.*` |
| Revisar los ficheros del código | 35–45 | `perfil.escaneo_de_codigo` |
| La consulta que mira si hay cambios | ~6 | `sql.json` |
| El resto: responder 2,9 MB | la diferencia con el 304 (~35) | `api.http.dashboard.304` |

Con la conexión ya abierta, una consulta tarda 0,25 ms. Quitar TLS solo ahorra unos 15 ms: lo caro es abrir y autenticar.

**Reconstruir el dashboard** (1,0–1,4 s según la sesión):

| Fase | ms | Evidencia |
|---|---|---|
| Leer todo de la base y convertir el JSON | 680 | `perfil.leer_todo` (78 MB de memoria) |
| Calcular los datos | 216 | `perfil.componer_datos` |
| Leer el plan y validarlo | ~100 | `perfil.leer_plan`, `.validar_plan` |
| Convertir la respuesta a JSON | 33 | `perfil.serializar_dashboard` |
| Calcular las vistas (aparte, otra petición) | 726 | `perfil.componer_vistas` |

## Cómo crece

| Actividades | Reconstruir | Nada cambiado | Descarga por carga | Memoria máx. de la API | Carga de Hoy (escritorio) |
|---|---|---|---|---|---|
| 100 | 0,4 s | 123 ms | 2,7 MB | 106 MB | 0,35 s |
| 500 | 0,6 s | 124 ms | 7,4 MB | 206 MB | 0,33 s |
| 2500 | 2,3 s | 200 ms | 30 MB | 643 MB | 0,64 s |
| 5000 | 4,4 s | 287 ms | 59 MB | 1,17 GB | 0,76 s |
| 20000 | **no medido** | | | proyectado: más de 4 GB | |

Evidencia: `escala.json` (`escala.<n>.*`). El caso de 20000 no se ejecutó: la guarda de memoria calculó 8 GB con 6,6 GB libres. La proyección sale de la tendencia medida, no de una medición.

## Hipótesis

| Hipótesis (FR-010) | Veredicto | Evidencia |
|---|---|---|
| `leer_todo` domina la reconstrucción | **Confirmada**: 680 ms de ~1,0–1,4 s; unos 600 ms son convertir JSON | `perfil.leer_todo`, `perfiles.json` (cProfile) |
| La huella de datos es cara | **Confirmada a medias**: la consulta son 6 ms; lo caro es la conexión que abre | `sql.json`, `perfil.huella_sql` |
| Revisar el código en cada petición cuesta | **Confirmada**: 35–45 ms por petición | `perfil.escaneo_de_codigo` |
| La caché no funciona bien | **Descartada**: acierta, invalida con cada cambio y reparte la misma versión a peticiones simultáneas | `test_cache.py`, `api.*.dashboard.*` |
| Recomponer las vistas es caro | **Confirmada**: 0,7 s con 500; 4,1 s la primera vez con 5000 | `perfil.componer_vistas`, `escala.5000.api.vistas.primera` |
| Se envían demasiados datos | **Confirmada** en volumen: `/dashboard` 2,9 MB y `/vistas` 3,3 MB en todas las pestañas | `frontend-conectado.json`, `escala.json` |
| `/dashboard` y `/vistas` repiten datos | **No concluyente**: no se ha comparado su contenido campo a campo | — |
| Filtrar es lento | **Descartada en escritorio** (46 ms; 157 ms con 5000); **confirmada en móvil emulado** (323 ms) | `…actividad.filtro` |
| Pintar es lento | **Confirmada en Forma**: 6655 elementos en la página, la más lenta con diferencia | `…forma.carga`, `nodosDom` |
| Faltan índices en la base | **Descartada** con estos volúmenes: ninguna consulta pasa de 3 ms de ejecución | `sql.json` → `planes` |

## Presupuestos propuestos

Son una **propuesta**, no un requisito, y no bloquean nada en CI. Margen: la línea base más un 30–40 %, por la variabilidad medida. Condiciones: este equipo, 500 actividades, los comandos de [quickstart.md](quickstart.md).

| Escenario | Estadístico | Base | Presupuesto hoy | Referencia de la spec | Objetivo tras optimizar |
|---|---|---|---|---|---|
| API, nada cambiado | p95, n=50 | 228 ms | ≤ 300 ms | 50 ms: **no se cumple** | ≤ 60 ms (propuestas 1 y 2) |
| API en frío (`dashboard.frio`) | p50, n=5 | 766–949 ms | ≤ 1,2 s | 500 ms: **no se cumple** | ≤ 600 ms (propuesta 4) |
| Dashboard visible, API caliente, escritorio | p50, n=10 | 321 ms | ≤ 450 ms | 800 ms: se cumple | mantener |
| Dashboard visible tras arrancar | p50, n=5 | 1,5–2,1 s | ≤ 2,5 s | 800 ms: **no se cumple** | ≤ 1,2 s |
| Navegación entre pestañas, escritorio (sin Forma) | p50, n=10 | 17–82 ms | ≤ 110 ms | 50 ms: se cumple salvo Actividad (82) | mantener |
| Cambiar a Forma, escritorio | p50, n=10 | 194 ms | ≤ 260 ms | 50 ms: **no se cumple** | ≤ 100 ms |
| Filtrar, escritorio | p50, n=10 | 46 ms | ≤ 100 ms | 100 ms: se cumple | mantener |
| Filtrar, móvil emulado | p50, n=10 | 323 ms | ≤ 430 ms | 100 ms: **no se cumple** | ≤ 150 ms |
| Memoria máxima de la API | máximo | 206 MB | ≤ 270 MB | — | no crecer con el historial |

**Cómo detectar una regresión**: mismo equipo y mismo comando, y solo contar como regresión un empeoramiento de más del 30 % en dos sesiones seguidas. Lo que no depende del reloj (bytes descargados, número de consultas y conexiones) es estable y serviría como control automático en una spec posterior.

## Qué arreglaría, por orden

Ninguna está hecha. Cada una necesita su spec y tu aprobación.

| # | Propuesta | Ganancia esperada (según lo medido) | Esfuerzo | Riesgo | Cómo se comprobaría | Pendiente |
|---|---|---|---|---|---|---|
| 1 | Reutilizar la conexión a la base | 80–100 ms en **cada** petición | Bajo–medio | Medio: transacciones y usuario por conexión | `api.http.dashboard.caliente` | P1 |
| 2 | No revisar los ficheros del código en cada petición | 35–45 ms en cada petición | Bajo | Bajo: no perder el aviso de «reinicia» | `perfil.escaneo_de_codigo` | P1 |
| 3 | Pestaña Forma: pintar menos de golpe | Lo más lento de la web (2,8 s en móvil) | Medio | Bajo | `…forma.carga` y `nodosDom` | P2 |
| 4 | No leer el detalle de todas las actividades al reconstruir | Buena parte de los 680 ms y de la memoria | Alto | Alto: toca cálculos | `perfil.leer_todo`, memoria en `escala` | P1 |
| 5 | Enviar a cada pestaña solo lo que usa (detalle bajo demanda) | De 7 MB a una fracción; frena el crecimiento | Alto | Alto: cambia el contrato de la API | bytes por carga | P1, P2 |
| 6 | Abrir una actividad más rápido en móvil | 787 ms hoy | Medio | Bajo | `…actividad.detalle` | P2 |

Empezaría por la **1 y la 2**: poco trabajo y se notan en todo.

No propongo acelerar la sincronización: más del 98 % de su tiempo simulado es esperar a Garmin y las pausas, que protegen tu cuenta.

## Otros hallazgos (no son de velocidad)

- Si falla la lista de actividades de Garmin, la sincronización **termina como si hubiera ido bien** (queda en el registro, pero no se avisa). → pendiente **0096/P11**.
- El benchmark antiguo de la web no arranca. → pendiente **0096/P10**.
- La caché no detecta un cambio hecho a mano en la base que no actualice la fecha de modificación. La aplicación siempre la actualiza: no es un problema hoy.
- Con la base apagada, la API tarda 2 s en responder el error, sin mostrar datos de la conexión.

## Lo que no se ha medido

20000 actividades; un teléfono de verdad; tiempos reales de Garmin; la respuesta real de usuarios (INP); tus datos (a propósito); cambiar de rango en Forma, consultar una nota y el detalle de Peso; `POST /sync` de extremo a extremo.
