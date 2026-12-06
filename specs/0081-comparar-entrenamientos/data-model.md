# Modelo de datos: Comparar entrenamientos (spec 0081)

No hay tablas ni columnas nuevas. Todo se calcula en memoria a partir de dos elementos de `D` (las actividades que el dashboard ya recibe de Supabase) y no se guarda.

## Entrada: actividad (de `D`)

| Campo | Unidad | Uso |
|---|---|---|
| `activityId` | — | Identificar la selección |
| `type` | tipo de Garmin | Deporte y familia de métricas |
| `startTimeLocal` | fecha y hora | Decidir la referencia (la más antigua) |
| `distance` | m | Distancia (km al enseñar) |
| `duration` | s | Tiempo |
| `averageSpeed` | m/s | Ritmo (s/km o s/100 m) o velocidad (km/h) |
| `averageHR`, `maxHR` | ppm | FC media y máxima |
| `elevationGain` | m | Desnivel positivo |
| `calories` | kcal | Calorías |

## Salida: comparación (`compararActividades(a, b)`)

| Campo | Tipo | Descripción |
|---|---|---|
| `comparable` | booleano | `false` si los tipos son distintos; entonces solo hay `motivo` |
| `motivo` | texto | «No son comparables: Ciclismo y Carrera» |
| `ref`, `nueva` | actividad | La más antigua y la más reciente |
| `deporte` | texto | Nombre en español del tipo |
| `dias` | número | Días entre las dos |
| `parecidas` | booleano | Condiciones parecidas (distancia y desnivel) |
| `avisos` | lista de textos | Cautela por distancia o desnivel |
| `filas` | lista de filas | Una por métrica del deporte, en orden |

### Fila

| Campo | Tipo | Descripción |
|---|---|---|
| `clave` | texto | `dist`, `tiempo`, `ritmo`, `velocidad`, `ritmo100`, `fc`, `fcmax`, `desnivel`, `kcal` |
| `etiqueta` | texto | «Ritmo medio», «FC media»… |
| `ref`, `nueva` | número o `null` | Valor en la unidad de comparación (s/km, km, s, ppm, m, kcal, km/h) |
| `dif` | número o `null` | `nueva − ref`; `null` si falta alguno |
| `pct` | número o `null` | `dif / ref × 100`; `null` si `ref` es 0 o falta |
| `sentido` | `mejor` · `peor` · `igual` · `null` | Lectura de la diferencia (solo si se puede interpretar) |
| `color` | `ok` · `bad` · `neutral` | Según la tabla de interpretación de la spec |
| `sinDatos` | booleano | Falta alguno de los dos valores → «Sin datos» |

## Estado de la interfaz (`st.cmp`)

| Campo | Descripción |
|---|---|
| `null` | Fuera del modo de selección |
| `{sel: [id, …]}` | En modo de selección, con 0, 1 o 2 actividades marcadas |

Transiciones: botón «Comparar entrenamientos» → `{sel: []}`; tocar → marca o desmarca (máximo 2, mismo tipo); «Comparar» con 2 → abre la pantalla; «← Volver» → `{sel: []}`; «Cancelar» → `null`. Al regenerar o recargar, `null`.
