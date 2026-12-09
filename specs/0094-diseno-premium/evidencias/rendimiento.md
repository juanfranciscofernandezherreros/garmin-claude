# Rendimiento antes y después (spec 0094, SC-009)

Mismo harness (`frontend/tests/performance/benchmark.cjs`), mismo equipo, Edge 158.0.4370.61, fixtures sintéticos, viewport 375×812, CPU ×4 y 5 repeticiones; se compara la mediana. «Antes» es `rendimiento-inicial.json` (main con la web de la spec 0093) y «después» `rendimiento-final.json`.

| Medida | Antes | Después | Cambio |
|---|---|---|---|
| Arranque (ms) | 235,0 | 168,6 | −28 % |
| Carga con datos pintados (ms) | 633,9 | 1643,2 | **+159 %** |
| Bytes de carga | 606 711 | 989 338 | **+63 %** |
| Peticiones al cargar | 6 | 7 | +1 (la fuente Inter) |
| Cambio de pestaña (ms) | 624,7 | 34,9 | −94 % |
| Primera gráfica (ms) | 1993,1 | 29,4 | −99 % |
| Filtrado (ms) | 369,4 | 555,6 | **+50 %** |
| Memoria móvil (bytes) | 7 468 004 | 6 996 352 | −6 % |
| Nodos del DOM | 452 | 558 | +23 % |
| Compilación (ms) | 9176,4 | 10171,5 | +11 % |

## Lectura

- Mejoran el arranque, el cambio de pestaña y la primera gráfica (la gráfica de Hoy se monta solo al acercarse a la pantalla y ECharts va en un trozo aparte).
- **Empeoran de forma medible** la carga con datos pintados, los bytes (la fuente Inter variable pesa unos 345 KB) y el filtrado. La spec no acepta una regresión medible sin aprobación del propietario: queda **pendiente de su decisión** (aceptarla, o pedir una optimización como subconjunto de la fuente o menos pesos).
- Una primera medición, antes de cargar la gráfica de Hoy bajo demanda, dio 1,58 MB y 1783,9 ms de carga.
