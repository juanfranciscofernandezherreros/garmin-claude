# Investigación: IMC en la báscula

## Guardar el valor de la báscula

- **Decisión**: columna propia con el número que da la báscula.
- **Motivo**: FR-004; no hay altura de la que fiarse en cada medición y la báscula puede redondear a su manera.
- **Descartado**: calcularlo con peso y altura.

## Límites y sentido de la mejora

- **Decisión**: de 10 a 80, un decimal; bajar es mejora, como el peso.
- **Motivo**: FR-002 y FR-005.

## Equivalencia con `ui/peso.js`

- **Decisión**: `ui/peso.js` y `casos_bascula.json` no se tocan. La prueba de equivalencia quita la columna `imc`
  antes de comparar y pruebas propias cubren el campo nuevo.
- **Motivo**: la referencia recoge el comportamiento trasladado; el IMC es posterior. Con datos sin IMC, la única
  diferencia es su columna en el historial.
- **Descartado**: añadir el campo a `ui/peso.js` y volver a capturar (la referencia copiaría al código que vigila).

## Base sin migrar

- **Decisión**: sin lectura de respaldo; se migra antes de actualizar el código (ver plan).
- **Motivo**: la migración es aditiva y de una sola columna.
- **Descartado**: detectar la columna en cada lectura.
