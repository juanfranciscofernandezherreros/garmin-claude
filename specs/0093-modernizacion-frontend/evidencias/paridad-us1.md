# Paridad de textos entre la web anterior y la nueva (spec 0093, T027)

**Fecha**: 2026-12-09 · Mismos datos inventados en las dos, comparando el texto de las diez pestañas.

## Corregido

- Nutrición: la agenda de comidas decía el tipo de día repitiendo «día» y sin las calorías.
- Peso: las diferencias citaban la fecha larga en lugar de la corta.

## Diferencias que quedan

Son de presentación; el propietario no las ha revisado en pantalla (T028).

- Las etiquetas de los ejes están ahora dentro del dibujo de la gráfica.
- Los símbolos ✓, ! y ➕ son ahora iconos.
- La leyenda de la gráfica de Resumen cambia de redacción.
- La tabla de Plan añade un «sí» que solo lee el lector de pantalla.

El recorrido completo está en `frontend/tests/e2e/dashboard.spec.ts` y `full-regression.spec.ts`.
