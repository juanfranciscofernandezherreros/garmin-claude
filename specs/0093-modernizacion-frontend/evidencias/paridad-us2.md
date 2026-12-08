# Paridad de actividad y gráficas (spec 0093, T034 y T036)

**Fecha**: 2026-12-09 · Datos inventados · Rutas de prueba relativas a `frontend/tests/`.

## Gráficas de la web anterior y su equivalente

| Gráfica anterior | En la web nueva |
|---|---|
| Actividad: volumen semanal (km, horas, sesiones) | `ActivityCharts.tsx` |
| Forma: VO2 máx. y predicción | `Vo2yPrediccion.tsx` |
| Forma: ritmo, FC media y eficiencia en carrera | `FormaPage.tsx` |
| Forma: umbral de lactato | `UmbralLactato.tsx` |
| Forma: sueño, VFC y pulso, pasos y calorías | `Diario.tsx` |
| Resumen: volumen semanal real y plan | `ResumenPage.tsx` |
| Nutrición: peso | `NutricionPage.tsx` |
| Peso: evolución y composición | `WeightCharts.tsx` |
| Ficha: series de la actividad | `ActivityDetailPage.tsx` |

Vueltas, series y comparación eran tablas y siguen siéndolo. No queda ningún dibujo SVG hecho a mano en el código React.

## Actividad, fila a fila del inventario

| Capacidad | Prueba |
|---|---|
| Indicadores, periodos y tipos | `unit/features/actividad/filtros.test.ts`, rendimiento (filtro por tipo) |
| Búsqueda y orden | `integration/features/actividad.test.tsx` |
| Cargar más | `actividad.test.tsx` (de veinte en veinte) |
| Unidad del volumen | `actividad.test.tsx` (km, horas, sesiones) |
| Volumen, reparto y calendario | `e2e/charts.spec.ts` y capturas |
| Ficha: abrir y cerrar | `actividad.test.tsx`, `e2e/layout.spec.ts` |
| Ficha: huecos y ceros | `integration/features/parciales.test.tsx` |
| Comparación con conexión y sin ella | `actividad.test.tsx`, `e2e/actividad.spec.ts`, `e2e/offline-file.spec.ts` |

Sin datos inventados para probar en pantalla: cadencia, potencia, altitud y series de fuerza.

## Fallos encontrados al comparar y corregidos

- Resumen repetía el «Umbral de lactato», que en la web anterior solo está en Forma. La primera comparación de textos no lo vio porque solo buscaba lo que faltaba, no lo que sobraba.
- A 375 px el nombre de cada actividad salía cortado; ahora, como antes, en el móvil se ven distancia y tiempo.

## Diferencias visuales pendientes de tu visto bueno (T028)

- La cabecera toma la fecha de la media del plan (antes iba escrita a mano en la plantilla).
- En el móvil, los indicadores van en una columna (antes en dos).
- Estilo de botones, selectores, ejes y colores de las tarjetas.

Capturas de la web nueva en `capturas/`; las de la anterior, en `frontend/tests/visual/referencias/`. Rendimiento en `rendimiento-final.md`.

Repetir las capturas, en `frontend/` y con las dos compilaciones hechas:

```powershell
$env:GARMIN_CAPTURAS = '..\specs\0093-modernizacion-frontend\evidencias\capturas'; npx playwright test charts
```
