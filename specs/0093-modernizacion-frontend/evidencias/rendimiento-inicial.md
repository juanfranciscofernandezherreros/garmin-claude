# Rendimiento inicial (spec 0093, T005; SC-007)

**Fecha**: 2026-12-08 · **Qué se mide**: la web conectada de hoy (Vanilla) con los fixtures `completo/`, antes de migrar nada.

## Cómo se repite

```powershell
node frontend\tests\performance\benchmark.cjs --json <fichero>
```

Cinco ejecuciones por flujo, caché desactivada, vista de móvil (375 × 812) y CPU frenada 4×. Equipo de la referencia: Edge 158, Windows 11 (10.0.26300). La salida completa está en `frontend/tests/performance/referencia.json`. Al migrar solo se cambian en el guion los selectores de cada flujo (`FLUJOS`, la marca `data-lista`, las pestañas) y la orden de compilación (`--build`).

## Referencia (mediana de cinco)

| Flujo o dato | Referencia | Límite de SC-007 (+10 %) |
|---|---|---|
| Arranque (documento leído) | 57,7 ms | 63,5 ms |
| Carga (datos pintados) | 205,8 ms | 226,4 ms |
| Cambio de pestaña (Resumen) | 53,4 ms | 58,7 ms |
| Gráfica (Forma) | 150,9 ms | 166,0 ms |
| Filtrado (Actividad) | 37,1 ms | 40,8 ms |
| Compilación (montaje de hoy) | 274,9 ms | 302,4 ms |
| Peticiones en la carga (de ellas, a la API) | 12 (2) | — |
| Peticiones al cambiar de pestaña / filtrar | 1 / 0 | — |
| Bytes recibidos en la carga | 263 151 | — |
| Memoria de JavaScript en móvil, tras las diez pestañas | 1 409 332 bytes | — |
| Nodos del DOM | 3908 | — |

## Repetibilidad: aviso para SC-007

Cuatro tandas iguales seguidas, sin cambiar nada:

| Flujo | Medianas de las cuatro tandas (ms) | Diferencia entre la menor y la mayor |
|---|---|---|
| Arranque | 66,9 · 68,8 · 72,1 · 57,7 | 25 % |
| Carga | 264,4 · 246,5 · 208,1 · 205,8 | 28 % |
| Cambio de pestaña | 50,5 · 44,2 · 49,4 · 53,4 | 21 % |
| Gráfica | 148,1 · 158,2 · 124,0 · 150,9 | 28 % |
| Filtrado | 30,1 · 47,3 · 32,9 · 37,1 | 57 % |
| Compilación | 289,7 · 318,4 · 269,8 · 274,9 | 18 % |

Peticiones, bytes y nodos salen idénticos; la memoria varía menos de un 0,1 %.

**Conclusión**: con tiempos de decenas de milisegundos, el ruido del equipo es mayor que el margen del 10 %. Comparar una medición futura con las cifras de la tabla puede dar una regresión o una mejora que no existen. Sin frenar la CPU ocurría lo mismo (carga 77 y 101 ms en dos tandas). El requisito no se ha cambiado: queda pendiente de que el propietario decida antes de la primera comparación (por ejemplo, medir la versión anterior y la nueva alternadas en la misma sesión, con más repeticiones).

Además, la primera de las cinco ejecuciones de «cambio de pestaña» y de «gráfica» tarda entre dos y cuatro veces más que las otras (navegador en frío); la mediana la descarta.
