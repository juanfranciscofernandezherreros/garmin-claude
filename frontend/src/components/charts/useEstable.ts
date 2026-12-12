import { useState } from 'react';

/**
 * Devuelve el valor anterior mientras el nuevo sea igual: la página crea sus series de nuevo en cada renderizado y
 * sin esto cada gráfica se rehacía aunque los datos no hubieran cambiado (spec 0096, P22/P23).
 */
export function useEstable<T>(valor: T, iguales: (a: T, b: T) => boolean): T {
  const [estable, setEstable] = useState(valor);
  if (estable !== valor && !iguales(estable, valor)) setEstable(valor);
  return iguales(estable, valor) ? estable : valor;
}

export const iguales = <T,>(a: readonly T[], b: readonly T[], uno: (x: T, y: T) => boolean = Object.is) =>
  a === b || (a.length === b.length && a.every((x, i) => uno(x, b[i] as T)));
