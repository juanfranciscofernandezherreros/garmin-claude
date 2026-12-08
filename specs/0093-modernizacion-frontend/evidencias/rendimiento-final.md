# Rendimiento con la web nueva (spec 0093, SC-007)

**Fecha**: 2026-12-09 · **Resultado**: **SC-007 no se cumple.** El propietario lo acepta así (2026-12-09, registro de la spec).

## Cómo se ha medido

La web anterior y la nueva, con los mismos fixtures inventados, en la misma sesión y el mismo equipo (Edge 158, Windows 11), cinco ejecuciones por flujo, móvil 375 × 812 y CPU frenada 4×:

```powershell
node frontend\tests\performance\benchmark.cjs
```

```powershell
node frontend\tests\performance\benchmark.cjs --react
```

El servidor de pruebas no comprime: los bytes son sin gzip. En el uso real los ficheros salen del propio ordenador.

## Medianas

| Flujo o dato | Anterior | Nueva | Diferencia |
|---|---|---|---|
| Arranque (documento leído) | 131,5 ms | 169,4 ms | +29 % |
| Carga (datos pintados) | 381,4 ms | 628,3 ms | +65 % |
| Cambio de pestaña (Resumen) | 113,7 ms | 737,2 ms | ×6 |
| Gráfica (Forma) | 245 ms | 1 734 ms | ×7 |
| Filtrado (Actividad) | 67,8 ms | 261,5 ms | ×4 |
| Compilación | 483 ms | 8 357 ms | ×17 |
| Peticiones en la carga (a la API) | 12 (2) | 6 (2) | — |
| Bytes en la carga | 263 151 | 1 181 360 | ×4,5 |
| Memoria de JavaScript tras las diez pestañas | 1,4 MB | 7,5 MB | ×5 |
| Nodos del DOM | 3 908 | 452 | — |

Las diferencias son mucho mayores que el ruido anotado en `rendimiento-inicial.md` (hasta un 57 % entre tandas iguales): no son casualidad. La web anterior deja las diez pestañas pintadas y la nueva monta cada una al entrar.

## Qué se ha probado

- **Sin animación en las gráficas** (aplicado): en dos mediciones seguidas el cambio de pestaña bajó de unos 770–1 050 ms a 500–740 ms. El resto apenas cambia.
- **Dibujar solo las gráficas a la vista** (probado y retirado): deja sin dibujar las que están fuera de pantalla y los flujos «Resumen» y «Forma» ya no se pueden comparar con la misma condición.

## Qué queda

El propietario ha aceptado estas cifras. Si más adelante se quiere optimizar, por dónde empezar (reutilizar las gráficas entre pestañas, dibujarlas por turnos, separar ECharts de la carga inicial y revisar el filtrado). No se ha medido en un móvil real ni sin frenar la CPU.

## Después: ECharts con la primera gráfica (T030, 2026-12-09)

La web conectada carga ECharts cuando va a dibujar; el HTML sin conexión lo lleva dentro. Medido con la misma orden `--react`, en otra sesión:

| Dato | Antes | Después |
|---|---|---|
| Arranque | 169,4 ms | 120,6 ms |
| Carga | 628,3 ms | 496,6 ms |
| Bytes en la carga | 1 181 360 | 606 653 |
| Cambio de pestaña | 737,2 ms | 772,6 ms |
| Gráfica | 1 734 ms | 1 557,6 ms |
| Filtrado | 261,5 ms | 224,6 ms |
| Memoria | 7,5 MB | 7,6 MB |

Arranque, carga y bytes mejoran; el resto está dentro del ruido. SC-007 sigue sin cumplirse.
