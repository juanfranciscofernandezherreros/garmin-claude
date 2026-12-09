# Rendimiento antes y después (spec 0094, SC-009)

Mismo harness (`frontend/tests/performance/benchmark.cjs`), mismo equipo, Edge 158.0.4370.61, fixtures sintéticos, viewport 375×812, CPU ×4 y 5 repeticiones; se compara la mediana. «Antes» es `rendimiento-inicial.json` (main con la web de la spec 0093) y «después» `rendimiento-final.json`, ya con las optimizaciones.

| Medida | Antes | Después | Cambio |
|---|---|---|---|
| Arranque (ms) | 235,0 | 137,9 | −41 % |
| Carga con datos pintados (ms) | 633,9 | 1192,0 | **+88 %** (rango 827–1346) |
| Bytes de carga | 606 711 | 693 922 | +14 % |
| Peticiones al cargar | 6 | 7 | +1 (la fuente) |
| Cambio de pestaña (ms) | 624,7 | 28,8 | −95 % |
| Primera gráfica (ms) | 1993,1 | 22,6 | −99 % |
| Filtrado (ms) | 369,4 | 534,5 | **+45 %** (rango 360–557) |
| Memoria móvil (bytes) | 7 468 004 | 7 082 248 | −5 % |
| Nodos del DOM | 452 | 562 | +24 % |
| Compilación (ms) | 9176,4 | 9981,7 | +9 % |

## Optimizaciones aplicadas
1. Inter reducida a un subconjunto Latin (de 352 KB a 59 KB; `InterLatin.woff2`, con las tildes, ñ, ¿ ¡, símbolos usados y el eje de peso variable).
2. La gráfica de Hoy se monta solo al acercarse a la pantalla (ECharts va en un trozo aparte).
3. Sin fondo fijo ni desenfoques (`backdrop-filter`) en cabecera, barra lateral y navegación, que cuestan pintado con el freno de CPU.

Estado de la primera medición (sin ellas): 1,58 MB, carga 1783,9 ms. Con solo 1 y 2: 0,99 MB y 1643,2 ms; con 1 y 2 y la fuente reducida: 696 KB y 1378,7 ms.

## Lectura
- Mejoran arranque, cambio de pestaña, primera gráfica y memoria.
- **Siguen peor** la carga con datos pintados y el filtrado: Hoy pinta ahora más contenido (seis tarjetas con iconos y líneas, semana de siete días) y el equipo con CPU ×4 es ruidoso (los rangos de arriba se solapan con la base en el filtrado). SC-009 exige aprobación del propietario para una regresión medible: **aceptada por el propietario el 2026-12-09** (registrado en `spec.md`).
