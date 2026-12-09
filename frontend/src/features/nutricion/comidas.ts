// Mismos momentos y orden que la app nativa: el número es lo que se guarda y ordena dentro del día.
import type { Comida } from '@/api/types';

export const MOMENTOS = [
  [1, 'Desayuno'],
  [2, 'Media mañana'],
  [3, 'Comida'],
  [4, 'Merienda'],
  [5, 'Cena'],
  [6, 'Otro'],
] as const;

export const nombreMomento = (m: number) => MOMENTOS.find(([n]) => n === m)?.[1] ?? 'Otro';

export const comidasDelDia = (lista: Comida[], fecha: string) =>
  lista.filter((c) => c.fecha === fecha).sort((a, b) => a.momento - b.momento || a.id - b.id);

export function diasConComidas(lista: Comida[], cuantos: number) {
  const n = new Map<string, number>();
  for (const c of lista) n.set(c.fecha, (n.get(c.fecha) ?? 0) + 1);
  return [...n.keys()]
    .sort()
    .reverse()
    .slice(0, cuantos)
    .map((fecha) => ({ fecha, apuntes: n.get(fecha) ?? 0 }));
}

/** El momento según la hora; si ya hay algo apuntado en él, «Otro». */
export function momentoPropuesto(hora: number, delDia: Comida[]) {
  const porHora = hora < 11 ? 1 : hora < 13 ? 2 : hora < 16 ? 3 : hora < 20 ? 4 : 5;
  return delDia.some((c) => c.momento === porHora) ? 6 : porHora;
}
